"""Steps 4 and 5: measure each proposed group, decide ring or innocent sharing, and write scores.

The judge never looks at which names, religions, towns or phone brands are involved, only at how alike or unlike the
members of a group are.
"""
import json
import math
from collections import Counter
from pathlib import Path

from .links import DAY, IDS, Table, alike, propose

MODEL = Path(__file__).resolve().parent.parent / "models" / "judge.json"
RING_LINE = 0.5       # a group needs at least this score to be reported as a ring
LEFT_OUT = 0.45       # keeps people linked to a ring, but judged not part of it, below the ring line
FAMILY_CAP = 0.30     # highest score a small group gets when a shared phone is the only evidence

FEATURES = ["size", "phones_per_row", "sims_per_row", "accounts_per_row", "top_phone", "top_sim", "top_account",
            "id_types_shared", "rows_with_shared_id", "people_per_row", "respelled_pairs", "mean_alike", "same_surname",
            "close_birthdays", "top_birthday", "pins_per_row", "pin_points", "branches_per_row", "branch_points",
            "span_days", "span_share", "median_gap_h", "gaps_under_1h", "gap_unevenness", "crowding", "same_amount",
            "amount_level", "office_hours", "ties_outside", "accounts_per_phone", "sims_per_phone", "same_person_rows"]


def measure(t, g):
    n = len(g)
    top = lambda values: max(Counter(values).values()) / n
    distinct = lambda values: len(set(values)) / n
    ids = {k: [t.ids[k][i] for i in g] for k in IDS}
    counts = {k: Counter(ids[k]) for k in IDS}
    shared = [any(counts[k][t.ids[k][i]] > 1 for k in IDS) for i in g]
    some = g if n <= 14 else [g[int(x * n / 14)] for x in range(14)]
    pairs = [(a, b) for x, a in enumerate(some) for b in some[:x]]
    likeness = [alike(t.name[a], t.name[b]) for a, b in pairs]
    different = [t.person[a] != t.person[b] for a, b in pairs]
    births = [abs(t.born[a] - t.born[b]) for a, b in pairs]
    people = Counter(t.person[i] for i in g)
    times = [t.t[i] for i in g]
    span = times[-1] - times[0]
    gaps = [(b - a) / 3600 for a, b in zip(times, times[1:])]
    mean_gap = sum(gaps) / len(gaps)
    wobble = math.sqrt(sum((x - mean_gap) ** 2 for x in gaps) / len(gaps)) / (mean_gap + 0.01)
    members = set(g)
    outside = {j for k in IDS for v in counts[k] for j in t.holders[k].get(v, ()) if j not in members}
    pin, pin_n = Counter(t.pin[i] for i in g).most_common(1)[0]
    ifsc, ifsc_n = Counter(t.ifsc[i] for i in g).most_common(1)[0]
    pay, pay_n = Counter(t.amount[i] for i in g).most_common(1)[0]
    phones = len(counts["device_id"])
    return [
        n, phones / n, len(counts["sim_hash"]) / n, len(counts["payout_account_hash"]) / n,
        *(max(counts[k].values()) / n for k in IDS),
        sum(max(counts[k].values()) > 1 for k in IDS), sum(shared) / n, len(people) / n,
        sum(d and s >= 0.8 for d, s in zip(different, likeness)) / len(pairs), sum(likeness) / len(pairs),
        top([t.surname[i] for i in g]), sum(d and b <= 31 for d, b in zip(different, births)) / len(pairs),
        top([t.born[i] for i in g]),
        distinct([t.pin[i] for i in g]), (pin_n - 1) / n * math.log2(t.n / t.pin_count[pin]),
        distinct([t.ifsc[i] for i in g]), (ifsc_n - 1) / n * math.log2(t.n / t.ifsc_count[ifsc]),
        span / DAY, span / DAY / t.window, sorted(gaps)[len(gaps) // 2], sum(x < 1 for x in gaps) / len(gaps), wobble,
        math.log2(n / (g[-1] - g[0] + 1)), (pay_n - 1) / n * math.log2(t.n / t.amount_count[pay]),
        sum(t.amount_rank[i] for i in g) / n, sum(9 <= (x % DAY) / 3600 < 20 for x in times) / n,
        len(outside) / n, len(counts["payout_account_hash"]) / phones, len(counts["sim_hash"]) / phones,
        max(people.values()) / n]


def only_a_shared_phone(t, g):
    """A few different people, own SIMs and accounts, days apart. Sharing a phone is not fraud by itself."""
    if len(g) > 4 or t.t[g[-1]] - t.t[g[0]] < DAY:
        return False
    own = lambda k: len({t.ids[k][i] for i in g}) == len(g)
    if len({t.ids["device_id"][i] for i in g}) != 1 or not own("sim_hash") or not own("payout_account_hash"):
        return False
    return not any(alike(t.name[a], t.name[b]) >= 0.8 for a in g for b in g if a < b)


class Trees:
    """Boosted decision trees saved as plain JSON, so no machine-learning package is needed at run time."""

    def __init__(self, saved):
        self.start, self.rate, self.trees = saved["start"], saved["rate"], saved["trees"]

    def __call__(self, x):
        total = self.start
        for feature, limit, left, right, value in self.trees:
            at = 0
            while feature[at] >= 0:
                at = left[at] if x[feature[at]] <= limit[at] else right[at]
            total += self.rate * value[at]
        return 1 / (1 + math.exp(-max(-30.0, min(30.0, total))))


def load_model(path=MODEL):
    saved = json.loads(Path(path).read_text(encoding="utf-8"))
    return Trees(saved["fraud"]), Trees(saved["match"])


def choose(groups):
    """Pick non-overlapping rings, best first."""
    taken, chosen = set(), []
    for g, fraud, match in sorted(groups, key=lambda x: (-round(x[2], 2), -len(x[0]), x[0])):
        if match >= RING_LINE and len(g) >= 3 and not taken.intersection(g):
            taken.update(g)
            chosen.append((g, match))
    return chosen


def judge(t, model):
    groups = []
    for g in propose(t):
        x = measure(t, g)
        fraud, match = model[0](x), model[1](x)
        if only_a_shared_phone(t, g):
            fraud, match = min(fraud, FAMILY_CAP), 0.0
        groups.append((g, fraud, match))
    return groups


def detect(rows, model=None):
    """Returns ({application_id: (score, ring_id)}, table, rings)."""
    if not rows:
        return {}, None, []
    t = Table(rows)
    groups = judge(t, model or load_model())
    rings = choose(groups)
    label = {}
    for number, (g, _) in enumerate(sorted(rings), 1):
        for i in g:
            label[i] = "G%d" % number
    best, support = [0.0] * t.n, [0.0] * t.n
    for g, fraud, _ in groups:
        touches_ring = any(i in label for i in g)
        for i in g:
            # someone linked to a ring but left out of it, such as the phone's honest previous owner
            own = fraud * LEFT_OUT if touches_ring and i not in label else fraud
            support[i] += own * own
            best[i] = max(best[i], own)
    result = {}
    for i in range(t.n):
        # many tied scores would make the 2% false-alarm line fall in a bad place, so spread them slightly
        spread = 0.8 * support[i] / (1 + support[i]) + 0.2 * t.amount_rank[i]
        result[t.id[i]] = (0.97 * best[i] + 0.03 * spread, label.get(i, ""))
    return result, t, sorted(rings)
