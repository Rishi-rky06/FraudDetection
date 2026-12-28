"""Builds one synthetic "world": 5,000 loan applications with hidden fraud rings and honest lookalikes.

Order of work (see build()):
    1. rings            five attack families, about 2% to 10% of rows
    2. previous owners  an honest person who used a ring's phone before the ring did
    3. lookalikes       honest people who share a phone, account, branch or day for innocent reasons
    4. ordinary people  everyone else, sharing nothing
    5. sort by time, then number the rows, so the application id gives nothing away

Only Python's standard library is used, and every random choice comes from one seeded generator,
so the same seed always gives the same file.
"""
import datetime as dt
import random
from dataclasses import dataclass, replace

import reference as ref

DAY = 86400
COLUMNS = ["application_id", "ts", "name", "dob", "pin_code", "device_id", "sim_hash", "payout_account_hash", "ifsc",
           "amount", "channel"]

ATTACKS = ["shared_account", "device_farm", "chain", "slow_drip", "ghost"]
LOOKALIKES = ["family_phone", "joint_account", "second_hand_phone", "helper_shop", "repeat_applicant", "camp_day"]


@dataclass
class Config:
    rows: int = 5000
    start: str = "2026-09-01"
    days: int = 88                     # the rules allow at most 90
    ring_share: float = 0.055          # share of rows that belong to a ring
    attacks: tuple = tuple(ATTACKS)
    stealth: tuple = (0.2, 0.7)        # 0 = careless ring, 1 = careful ring; each ring draws its own value
    lookalike_share: float = 0.14      # share of rows that are honest but look suspicious
    previous_owner_rate: float = 0.08  # chance that a ring's phone also has an honest previous owner
    crowd: int = 1                     # how much more often shops and camps appear among the lookalikes
    kit_style: bool = False            # copy the starter kit's quirks: random IFSC on every row, any hour of the day


PRESETS = {
    "easy": Config(stealth=(0.0, 0.3), lookalike_share=0.06, previous_owner_rate=0.0),
    "medium": Config(),
    "hard": Config(stealth=(0.5, 1.0), lookalike_share=0.22, previous_owner_rate=0.15),
    # The set we submit: careful rings, two of them ghosts for every other family, and plenty of shops and camps.
    "final": Config(stealth=(0.6, 1.0), lookalike_share=0.24, previous_owner_rate=0.2, crowd=3, ring_share=0.06,
                    attacks=("ghost", "chain", "shared_account", "ghost", "slow_drip", "device_farm")),
    "kit": Config(stealth=(0.0, 0.5), lookalike_share=0.03, previous_owner_rate=0.0, kit_style=True,
                  attacks=("shared_account", "device_farm", "chain")),
}


def random_config(seed):
    """A world with its settings drawn at random, so a detector cannot learn one world's habits."""
    r = random.Random("config-%d" % seed)
    kit = r.random() < 0.2
    low = r.uniform(0.0, 0.6)
    pool = PRESETS["kit"].attacks if kit else ATTACKS
    chosen = set(r.sample(pool, r.randint(min(3, len(pool)), len(pool))))
    start = dt.date(2026, 9, 1) + dt.timedelta(days=r.randint(0, 20))
    return Config(start=start.isoformat(), days=r.randint(45, 88), ring_share=r.uniform(0.025, 0.09),
                  attacks=tuple(a for a in ATTACKS if a in chosen), stealth=(low, min(1.0, low + 0.4)),
                  lookalike_share=r.uniform(0.04, 0.24), previous_owner_rate=r.uniform(0.0, 0.2), kit_style=kit)


@dataclass
class Person:
    name: str
    surname: str
    community: str     # which name list the person came from, so that families match
    dob: dt.date
    place: tuple
    device: str
    sim: str
    account: str
    ifsc: str


class World:
    def __init__(self, cfg, seed):
        self.cfg = cfg
        self.r = random.Random(seed)
        self.rows = []
        self.groups = 0
        self.window = cfg.days * DAY
        self.start = dt.datetime.fromisoformat(cfg.start)
        self.platform = {}  # device -> android / ios
        self._set_up_branches()
        self._set_up_days()

    # ------------------------------------------------------------------ small helpers

    def pick(self, weighted):
        """Pick from a list whose entries end with a weight."""
        choice = self.r.choices(weighted, weights=[w[-1] for w in weighted])[0]
        return choice[0] if len(choice) == 2 else choice

    def common(self, items):
        """Pick from a list ordered from most to least common."""
        return self.r.choices(items, weights=[1 / (i + 3) for i in range(len(items))])[0]

    def chance(self, p):
        return self.r.random() < p

    def new_hash(self):
        return "%016x" % self.r.getrandbits(64)

    def new_device(self):
        d = "d_" + self.new_hash()
        self.platform[d] = "ios" if self.chance(0.06) else "android"
        return d

    def new_group(self, kind):
        self.groups += 1
        return "%s_%03d" % (kind, self.groups)

    # ------------------------------------------------------------------ places, banks, people

    def _set_up_branches(self):
        """Give every town its own bank branches. Neighbours therefore often share an IFSC for honest reasons."""
        self.branches = {}
        for place in ref.PLACES:
            found = []
            for bank, weight in ref.BANKS:
                if self.chance(min(0.95, 0.15 + weight / 12)):
                    for _ in range(self.r.randint(1, 3)):
                        found.append(("%s0%06d" % (bank, self.r.randint(1, 99999)), weight))
            self.branches[place[0]] = found or [("SBIN0%06d" % self.r.randint(1, 99999), 1)]

    def new_ifsc(self, place, local_branch=False):
        if not local_branch:
            if self.chance(0.12):
                return self.pick(ref.NATIONAL_IFSC)
            if self.chance(0.15):  # migrants keep their home-town account
                place = self.pick(ref.PLACES)
        return self.pick(self.branches[place[0]])

    def person(self, place=None, relative=None):
        r = self.r
        place = place or self.pick(ref.PLACES)
        community = place[2] if self.chance(0.92) else r.choice(sorted(ref.NAMES))
        if self.chance(ref.MUSLIM_SHARE):
            community = "muslim"
        if relative:
            community = relative.community
        male, female, surnames = ref.NAMES[community]
        surname = relative.surname if relative else self.common(surnames)
        first = surname
        while first == surname:
            first = self.common(male if self.chance(0.6) else female)
        born = self.start.date() - dt.timedelta(days=int(r.triangular(21, 58, 27) * 365.25))
        if self.chance(0.06):  # official records often default to 1 January when the date is unknown
            born = born.replace(month=1, day=1)
        name = "%s %s" % (first, surname)
        if self.chance(0.3):  # honest people also use initials, middle names and odd spellings
            name = self.misspell(name)
        return Person(name, surname, community, born, place, self.new_device(), self.new_hash(),
                      self.new_hash(), self.new_ifsc(place))

    def amount(self):
        a = self.pick(ref.AMOUNTS)
        if self.chance(0.08):
            a = min(50000, a + 500 * self.r.randint(1, 5))
        return a

    # ------------------------------------------------------------------ disguises

    def misspell(self, name):
        """One small change of the kind a person makes to look like someone new."""
        r = self.r
        first, last = name.split()[0], name.split()[-1]
        kind = r.choice(["drop", "double", "sound", "sound", "initial", "short", "middle", "swap"])
        if kind == "drop" and len(first) > 4:
            i = r.randint(1, len(first) - 2)
            first = first[:i] + first[i + 1:]
        elif kind == "double":
            last += last[-1]
        elif kind == "sound":
            pairs = [("ee", "i"), ("oo", "u"), ("sh", "s"), ("v", "w"), ("i", "ee"), ("u", "oo"), ("a", "aa")]
            for old, new in r.sample(pairs, len(pairs)):
                if old in first[1:]:
                    first = first[0] + first[1:].replace(old, new, 1)
                    break
            else:
                last += "a"
        elif kind == "initial":
            first = first[0] + "."
        elif kind == "short":
            last = last[0]
        elif kind == "middle":
            first += r.choice([" Kumar", " Kr", " Lal", " K"])
        elif kind == "swap":
            first, last = last, first
        return "%s %s" % (first, last)

    def nudge_dob(self, dob):
        if self.chance(0.4):
            return dob
        if self.chance(0.7):
            return dob + dt.timedelta(days=self.r.choice([-3, -2, -1, 1, 2, 3, 10, -10]))
        return (dob - dt.timedelta(days=1 if (dob.month, dob.day) == (2, 29) else 0)).replace(
            year=dob.year + self.r.choice([-1, 1]))

    def identities(self, n, disguise, one_town):
        """The people a ring pretends to be: one person re-spelled, or n different borrowed identities."""
        base = self.person()
        people = []
        for i in range(n):
            place = base.place if one_town else self.pick(ref.PLACES)
            p = self.person(place)
            if disguise:
                p.name = base.name if i == 0 else self.misspell(base.name)
                p.dob = base.dob if i == 0 else self.nudge_dob(base.dob)
            people.append(p)
        return people

    # ------------------------------------------------------------------ time

    def _set_up_days(self):
        """Weight of each day: slow growth, quieter Sundays, busier before festivals."""
        festivals = [dt.date.fromisoformat(f) for f in ref.FESTIVALS]
        self.day_weights = []
        for d in range(self.cfg.days):
            day = self.start.date() + dt.timedelta(days=d)
            w = 1 + 0.3 * d / self.cfg.days
            if day.weekday() == 6:
                w *= 0.8
            if any(0 <= (f - day).days <= 10 for f in festivals):
                w *= 1.7
            self.day_weights.append(1 if self.cfg.kit_style else w)

    def clock(self, first=0, last=23):
        """Seconds after midnight, in an hour between first and last."""
        hours = list(range(first, last + 1))
        weights = [1 if self.cfg.kit_style else ref.HOURS[h] for h in hours]
        return self.r.choices(hours, weights=weights)[0] * 3600 + self.r.randint(0, 3599)

    def day(self, spare=0):
        """A day that leaves at least `spare` days after it."""
        usable = max(1, self.cfg.days - spare)
        return self.r.choices(range(usable), weights=self.day_weights[:usable])[0]

    def moment(self):
        return self.day() * DAY + self.clock()

    def spread(self, gaps):
        """Turn gaps in days between visits into times, each at a normal hour of its own day."""
        offsets = [0.0]
        for g in gaps:
            offsets.append(offsets[-1] + g)
        room = self.cfg.days - 2
        if offsets[-1] > room:
            offsets = [o * room / offsets[-1] for o in offsets]
        first = self.day(spare=int(offsets[-1]) + 1)
        return sorted(int(first + o) * DAY + self.clock() for o in offsets)

    def burst(self, n):
        """All in one go: one application every few minutes."""
        step = self.r.uniform(3, 25) * 60
        t, out = self.day(spare=2) * DAY + self.clock(), []
        for _ in range(n):
            out.append(int(t))
            t += step * self.r.uniform(0.5, 1.7)
        return out

    def sessions(self, n):
        """A few applications at a sitting, sittings some days apart."""
        sizes = []
        while sum(sizes) < n:
            sizes.append(min(self.r.randint(2, 5), n - sum(sizes)))
        starts = self.spread([self.r.uniform(0.6, 5) for _ in sizes[1:]])
        out = []
        for t, size in zip(starts, sizes):
            for _ in range(size):
                out.append(min(int(t), self.window - 1))
                t += self.r.uniform(4, 40) * 60
        return sorted(out)

    def ring_times(self, n, stealth):
        return self.sessions(n) if self.chance(stealth) else self.burst(n)

    # ------------------------------------------------------------------ writing rows

    def apply(self, p, t, kind, scenario, group, amount=None, web=0.05):
        r = self.r
        name = p.name
        style = r.random()  # honest people and rings type their names in the same mix of styles
        if style < 0.05:
            name = name.upper()
        elif style < 0.10:
            name = name.lower()
        elif style < 0.13 and len(name.split()[0]) > 2:
            name = name[0] + ". " + name.split(" ", 1)[1]
        ifsc = self.new_ifsc(self.pick(ref.PLACES), local_branch=True) if self.cfg.kit_style else p.ifsc
        if not 0 <= t < self.window:
            raise ValueError("time outside the window: %s" % t)
        self.rows.append({
            "t": t, "name": name, "dob": p.dob.isoformat(), "pin_code": p.place[0], "device_id": p.device,
            "sim_hash": p.sim, "payout_account_hash": p.account, "ifsc": ifsc, "amount": amount or self.amount(),
            "channel": "web" if self.chance(web) else self.platform[p.device],
            "kind": kind, "scenario": scenario, "group": group})

    def apply_ring(self, people, times, scenario):
        """Write one ring. Amounts copy honest people, repeat one figure, or lean high."""
        style = self.r.choices(["copy", "repeat", "high"], weights=[55, 25, 20])[0]
        fixed = self.amount()
        group = self.new_group(scenario)
        for p, t in zip(people, times):
            a = self.amount()
            if style == "repeat" and self.chance(0.8):
                a = fixed
            elif style == "high":
                a = max(a, self.amount())
            self.apply(p, t, "ring", scenario, group, a)
        if self.chance(self.cfg.previous_owner_rate):
            self.previous_owner(self.r.choice(people).device, min(times), max(times))

    # ------------------------------------------------------------------ the five attack families

    def shared_account(self, n, s):
        """Many people and phones, all paid into one account, or a few accounts that are tied together."""
        people = self.identities(n, disguise=self.chance(0.25), one_town=self.chance(0.4))
        k = max(1, round(n * s * 0.3))
        accounts = [(self.new_hash(), self.new_ifsc(self.r.choice(people).place)) for _ in range(k)]
        for i, p in enumerate(people):
            p.account, p.ifsc = accounts[i % k]
        for i in range(1, k):  # a phone or SIM used once in each half ties two accounts to one operator
            if self.chance(0.5):
                people[i].device = people[i - 1].device
            else:
                people[i].sim = people[i - 1].sim
        self.r.shuffle(people)
        self.apply_ring(people, self.ring_times(n, s), "shared_account")

    def device_farm(self, n, s):
        """One to three phones, a fresh SIM each time, names slightly changed or borrowed."""
        people = self.identities(n, disguise=self.chance(0.55), one_town=self.chance(0.5))
        k = 1 + round(min(2, n / 5) * s * self.r.random())
        phones = [self.new_device() for _ in range(k)]
        for i, p in enumerate(people):
            p.device = phones[i % k]
        for i in range(1, k):
            people[i].sim = people[i - 1].sim
        for i in range(k, n):  # careless reuse of an old SIM or account: the slip that gives a farm away
            if self.chance(0.25):
                other = people[self.r.randrange(i)]
                if self.chance(0.5):
                    people[i].sim = other.sim
                else:
                    people[i].account, people[i].ifsc = other.account, other.ifsc
        self.r.shuffle(people)
        self.apply_ring(people, self.ring_times(n, s), "device_farm")

    def chain(self, n, s):
        """Each application reuses exactly one thing from the one before, so nothing appears more than twice."""
        people = self.identities(n, disguise=self.chance(0.2), one_town=self.chance(0.4))
        last = None
        for before, now in zip(people, people[1:]):
            link = self.r.choice([x for x in ("device", "sim", "account") if x != last])
            setattr(now, link, getattr(before, link))
            if link == "account":
                now.ifsc = before.ifsc
            last = link
        self.apply_ring(people, self.ring_times(n, s), "chain")

    def slow_drip(self, n, s):
        """Small pools of phones, SIMs and accounts, mixed and spread over weeks to avoid any burst."""
        people = self.identities(n, disguise=self.chance(0.5), one_town=self.chance(0.6))
        size = lambda per: max(2, round(n / per))
        phones = [self.new_device() for _ in range(size(3.5 - s))]
        sims = [self.new_hash() for _ in range(size(2.5 - 0.7 * s))]
        accounts = [(self.new_hash(), self.new_ifsc(people[0].place)) for _ in range(size(3.5 - s))]
        for i, p in enumerate(people):
            if i == 0:
                p.device, p.sim, (p.account, p.ifsc) = phones[0], sims[0], accounts[0]
                continue
            p.device, p.sim = self.r.choice(phones), self.r.choice(sims)
            p.account, p.ifsc = self.r.choice(accounts)
            earlier = people[:i]
            if not any(p.device == e.device or p.sim == e.sim or p.account == e.account for e in earlier):
                p.device = self.r.choice(earlier).device
        self.apply_ring(people, self.spread([self.r.uniform(1, 4 + 5 * s) for _ in range(n - 1)]), "slow_drip")

    def ghost(self, n, s):
        """No shared phone, SIM or account. What is left: one or two branches, similar people, steady timing."""
        style = self.r.choices(["disguise", "template", "borrowed"], weights=[50, 35, 15])[0]
        people = self.identities(n, disguise=style == "disguise", one_town=self.chance(0.7))
        if style == "template":  # invented people made from one form: two surnames, birth dates close together
            names = [self.person().surname for _ in range(2)]
            for p in people:
                p.name = "%s %s" % (p.name.split()[0], self.r.choice(names))
                p.dob = people[0].dob + dt.timedelta(days=self.r.randint(-25, 25))
        branches = [self.new_ifsc(people[0].place, local_branch=True) for _ in range(1 + (n > 6 and self.chance(s)))]
        for p in people:
            p.ifsc = self.r.choice(branches)
        times = self.burst(n) if style == "borrowed" else self.ring_times(n, s * 0.7)
        self.apply_ring(people, times, "ghost")

    # ------------------------------------------------------------------ honest lookalikes

    def previous_owner(self, device, first, last):
        """An honest person who sold their phone to the ring, or bought it afterwards."""
        gap = self.r.uniform(8, 25) * DAY
        t = first - gap if first - gap >= 0 else last + gap
        if t < self.window:
            p = self.person()
            p.device = device
            self.apply(p, int(t), "lookalike", "previous_owner", self.new_group("previous_owner"))

    def visit_gaps(self, n, typical):
        """Mostly days or weeks apart, but one time in five on the same day."""
        return [0 if self.chance(0.2) else self.r.uniform(0.3, 2) * typical for _ in range(n - 1)]

    def family_phone(self):
        n = self.r.choices([2, 3, 4], weights=[60, 28, 12])[0]
        head = self.person()
        people = [head]
        for _ in range(n - 1):
            p = self.person(head.place, relative=head if self.chance(0.85) else None)
            p.device = head.device
            if self.chance(0.2):
                p.sim = head.sim
            if self.chance(0.1):
                p.account, p.ifsc = head.account, head.ifsc
            people.append(p)
        self._honest(people, self.spread(self.visit_gaps(n, 12)), "family_phone")

    def joint_account(self):
        a = self.person()
        b = self.person(a.place, relative=a if self.chance(0.8) else None)
        b.account, b.ifsc = a.account, a.ifsc
        self._honest([a, b], self.spread(self.visit_gaps(2, 15)), "joint_account")

    def second_hand_phone(self):
        a = self.person()
        b = self.person(a.place if self.chance(0.7) else None)
        b.device = a.device
        self._honest([a, b], self.spread([self.r.uniform(12, 45)]), "second_hand_phone")

    def helper_shop(self):
        """A shop whose one phone or computer is used to apply for many real villagers, in shop hours."""
        n = self.r.randint(6, 18)
        place, device = self.pick(ref.PLACES), self.new_device()
        people = [self.person(place) for _ in range(n)]
        for p in people:
            p.device = device
        days = sorted(self.day() for _ in range(n))
        self._honest(people, sorted(d * DAY + self.clock(9, 19) for d in days), "helper_shop", web=0.35)

    def repeat_applicant(self):
        """The same honest person coming back, sometimes with a new phone or bank account."""
        n = self.r.choices([2, 3], weights=[80, 20])[0]
        first = self.person()
        people = [first]
        for _ in range(n - 1):
            p = replace(people[-1])
            if self.chance(0.15):
                p.device = self.new_device()
            elif self.chance(0.1):
                p.account, p.ifsc = self.new_hash(), self.new_ifsc(p.place)
            if self.chance(0.1):
                p.name = self.misspell(first.name)
            people.append(p)
        self._honest(people, self.spread([self.r.uniform(5, 30) for _ in range(n - 1)]), "repeat_applicant")

    def camp_day(self):
        """A sign-up camp: many neighbours on one day, many of them with the same local branch."""
        n = self.r.randint(8, 20)
        place = self.pick(ref.PLACES)
        branch = self.new_ifsc(place, local_branch=True)
        people = [self.person(place) for _ in range(n)]
        for p in people:
            if self.chance(0.6):
                p.ifsc = branch
        d = self.day()
        self._honest(people, sorted(d * DAY + self.clock(10, 17) for _ in range(n)), "camp_day")

    def _honest(self, people, times, scenario, web=0.05):
        group = self.new_group(scenario)
        for p, t in zip(people, times):
            self.apply(p, t, "lookalike", scenario, group, web=web)

    # ------------------------------------------------------------------ putting it together

    SIZES = {"shared_account": (4, 22), "device_farm": (3, 18), "chain": (4, 12), "slow_drip": (4, 12),
             "ghost": (4, 14)}
    # How often each honest story appears, counted in groups, not rows.
    STORIES = [("family_phone", 40), ("joint_account", 14), ("second_hand_phone", 14), ("helper_shop", 4),
               ("repeat_applicant", 45), ("camp_day", 3)]

    def build(self):
        cfg, r = self.cfg, self.r
        left, turn = round(cfg.rows * cfg.ring_share), 0
        while left >= 4:
            family = cfg.attacks[turn % len(cfg.attacks)]
            low, high = self.SIZES[family]
            n = min(left, int(r.triangular(low, high + 1, low + 2)))
            getattr(self, family)(n, r.uniform(*cfg.stealth))
            left, turn = left - n, turn + 1

        lookalikes = round(cfg.rows * cfg.lookalike_share)
        honest = lambda: sum(row["kind"] == "lookalike" for row in self.rows)
        stories = [(s, w * (cfg.crowd if s in ("helper_shop", "camp_day") else 1)) for s, w in self.STORIES]
        while honest() < lookalikes:
            getattr(self, self.pick(stories))()

        while len(self.rows) < cfg.rows:
            self.apply(self.person(), self.moment(), "ordinary", "ordinary", "")
        if len(self.rows) != cfg.rows:
            raise ValueError("too many ring and lookalike rows for %d rows" % cfg.rows)
        return self._finish()

    def _finish(self):
        """Shuffle, sort by time and number the rows, then number the rings in order of first appearance."""
        self.r.shuffle(self.rows)
        self.rows.sort(key=lambda row: row["t"])
        ring_ids = {}
        for i, row in enumerate(self.rows, 1):
            row["application_id"] = "A%05d" % i
            row["ts"] = (self.start + dt.timedelta(seconds=row["t"])).isoformat()
            row["ring_id"] = ""
            if row["kind"] == "ring":
                row["ring_id"] = ring_ids.setdefault(row["group"], "R%d" % (len(ring_ids) + 1))
        return self.rows


def make_world(preset, seed):
    cfg = random_config(seed) if preset == "random" else PRESETS[preset]
    return World(cfg, seed).build(), cfg
