"""Steps 1 to 3: clean the rows, find links between them, and propose groups that might be rings.

Entity resolution, written down:
    same phone, SIM or account   the ID is exactly equal. IDs are scrambled, so "almost equal" means nothing.
    same person                  same name (ignoring case, dots, spelling of similar sounds) and same date of birth
    maybe the same person        names at least 80% alike and birth dates within 12 days, or same day in another year
    soft link                    points added up from: rare bank branch or pin in common, applied close together in the
                                 queue, similar name, close birth date. The rarer the coincidence, the more points.
"""
import datetime as dt
import math
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache

IDS = ("device_id", "sim_hash", "payout_account_hash")
DAY = 86400.0
SAME_ID_GAPS = (None, 21, 7, 2, 0.25)   # days; None = any gap. A phone reused months later is a weaker link.
SOFT_LEVELS = (12, 15, 18, 21)          # points needed for a soft link, from loose to strict
MAX_GROUP = 600


@lru_cache(maxsize=None)
def words(name):
    """'Ramesh KALITA' -> ('kalita', 'rames'): lower case, similar sounds merged, doubled letters removed, sorted."""
    s = re.sub(r"[^a-z ]", " ", name.lower())
    for old, new in (("ee", "i"), ("oo", "u"), ("sh", "s"), ("w", "v"), ("aa", "a")):
        s = s.replace(old, new)
    return tuple(sorted(re.sub(r"(.)\1", r"\1", s).split()))


@lru_cache(maxsize=200000)
def alike(a, b):
    """How alike two names are, 0 to 1. Initials count as a near match."""
    a, b = sorted((words(a), words(b)), key=lambda w: (len(w), w))
    if not a:
        return 0.0
    if a == b:
        return 1.0
    left, total = list(b), 0.0
    for x in sorted(a, key=len, reverse=True):
        best, at = 0.0, None
        for i, y in enumerate(left):
            if x == y:
                s = 1.0
            elif len(x) == 1 or len(y) == 1:
                s = 0.8 if x[0] == y[0] else 0.0
            else:
                s = SequenceMatcher(None, x, y).ratio()
                s = s if s >= 0.75 else 0.0
            if s > best:
                best, at = s, i
        if at is not None:
            left.pop(at)
        total += best
    return total / len(a) * (0.8 if len(a) == 1 < len(b) else 1.0)


def to_seconds(text):
    try:
        t = dt.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
        return (t.replace(tzinfo=None) - dt.datetime(2020, 1, 1)).total_seconds()
    except ValueError:
        return 0.0


def to_day(text):
    try:
        return dt.date.fromisoformat(text.strip()[:10]).toordinal()
    except ValueError:
        return 0


class Table:
    """The input file, cleaned, in time order. Everything else refers to rows by their position here."""

    def __init__(self, rows):
        rows = sorted(rows, key=lambda r: (to_seconds(r["ts"]), r["application_id"]))
        self.rows, self.n = rows, len(rows)
        self.id = [r["application_id"] for r in rows]
        self.t = [to_seconds(r["ts"]) for r in rows]
        self.name = [r["name"].strip() for r in rows]
        self.born = [to_day(r["dob"]) for r in rows]
        self.person = [(words(n), b) for n, b in zip(self.name, self.born)]
        self.surname = [(words(n.split()[-1]) or ("",))[0] if n else "" for n in self.name]
        self.pin = [r["pin_code"] for r in rows]
        self.ifsc = [r["ifsc"].upper() for r in rows]
        self.amount = [float(r["amount"]) for r in rows]
        self.channel = [r["channel"] for r in rows]
        self.ids = {k: [r[k] for r in rows] for k in IDS}
        self.window = max(1.0, (self.t[-1] - self.t[0]) / DAY) if rows else 1.0
        self.pin_count, self.ifsc_count = Counter(self.pin), Counter(self.ifsc)
        self.amount_count = Counter(self.amount)
        ranked = sorted(self.amount)
        first = {}
        for i, a in enumerate(ranked):
            first.setdefault(a, i)
        self.amount_rank = [first[a] / max(1, self.n) for a in self.amount]
        self.holders = {}
        for k in IDS:
            self.holders[k] = defaultdict(list)
            for i, v in enumerate(self.ids[k]):
                self.holders[k][v].append(i)
            for v in [v for v, who in self.holders[k].items() if len(who) > max(30, 0.1 * self.n)]:
                del self.holders[k][v]  # shared by over 10% of the file: a blank or placeholder, not a real phone

    def rarity(self, counts, value, cap):
        """Points for having this value in common: 10 points means a 1-in-1,000 coincidence."""
        return min(cap, math.log2(self.n / counts[value]))


def id_links(t):
    """(row, row, days between, column) for each pair of neighbouring uses of the same phone, SIM or account."""
    out = []
    for k in IDS:
        for who in t.holders[k].values():
            out += [(a, b, (t.t[b] - t.t[a]) / DAY, k) for a, b in zip(who, who[1:])]
    return out


def soft_points(t, i, j):
    queue = min(7.0, max(0.0, math.log2(t.n / (2.0 * (abs(i - j) + 1)))))
    ifsc = t.rarity(t.ifsc_count, t.ifsc[i], 9) if t.ifsc[i] == t.ifsc[j] else 0.0
    pin = t.rarity(t.pin_count, t.pin[i], 7) if t.pin[i] == t.pin[j] else 0.0
    place = max(ifsc, pin) + 0.3 * min(ifsc, pin)  # a branch and a pin in the same town are not two coincidences
    name = alike(t.name[i], t.name[j])
    who = 6.0 if name >= 0.95 else 5.0 if name >= 0.8 else 0.0
    gap = abs(t.born[i] - t.born[j])
    born = 9.0 if gap == 0 else 6.0 if gap <= 12 else 4.0 if gap in (365, 366) else 3.0 if gap <= 40 else 0.0
    if gap == 0 and dt.date.fromordinal(max(1, t.born[i])).timetuple().tm_yday == 1:
        born = 3.0  # 1 January is the usual stand-in for an unknown birthday
    return queue + place + who + born


def soft_links(t):
    pairs = set()
    for column in (t.ifsc, t.pin):
        seen = defaultdict(list)
        for i, v in enumerate(column):
            pairs.update((j, i) for j in seen[v][-6:])
            seen[v].append(i)
    by_birth = sorted(range(t.n), key=lambda i: (t.born[i], i))
    for shift in (0, 365, 366):  # nearly the same birth date, or the same day one year apart
        start = 0
        for i in by_birth:
            while start < t.n and t.born[by_birth[start]] < t.born[i] + shift - (12 if shift == 0 else 0):
                start += 1
            k = start
            while k < t.n and t.born[by_birth[k]] <= t.born[i] + shift:
                j = by_birth[k]
                if j != i and (min(i, j), max(i, j)) not in pairs and alike(t.name[i], t.name[j]) >= 0.8:
                    pairs.add((min(i, j), max(i, j)))
                k += 1
    out = []
    for i, j in sorted(pairs):
        p = soft_points(t, i, j)
        if p >= SOFT_LEVELS[0]:
            out.append((i, j, p))
    return out


def connect(n, pairs):
    """Join linked rows into groups (union-find). A chain A-B, B-C, C-D becomes one group."""
    parent = {}

    def find(i):
        while parent.setdefault(i, i) != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in pairs:
        parent[find(a)] = find(b)
    groups = defaultdict(list)
    for i in sorted(parent):
        groups[find(i)].append(i)
    return [tuple(g) for g in groups.values() if 2 <= len(g) <= MAX_GROUP]


def propose(t):
    """Many overlapping guesses at what the rings might be. The judge decides which guesses are right."""
    hard, soft = id_links(t), soft_links(t)
    found = {}

    def add(groups, how):
        for g in groups:
            found.setdefault(g, how)

    for gap in SAME_ID_GAPS:
        add(connect(t.n, [(a, b) for a, b, days, _ in hard if gap is None or days <= gap]), "ids")
    add(connect(t.n, [(a, b) for a, b, _, k in hard if k != "device_id"]), "ids")
    for k in IDS:
        add([tuple(who) for who in t.holders[k].values() if len(who) >= 3], "ids")
    for level in SOFT_LEVELS:
        near = [(a, b) for a, b, p in soft if p >= level]
        add([g for g in connect(t.n, near) if len(g) >= 3], "soft")
        for gap in (None, 7):
            add([g for g in connect(t.n, near + [(a, b) for a, b, days, _ in hard if gap is None or days <= gap])
                 if len(g) >= 3], "both")
    return sorted(found)
