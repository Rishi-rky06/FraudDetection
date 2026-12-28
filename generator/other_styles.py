"""Datasets built the way ANOTHER team might build them, to test that our detector is not tied to our own generator.

It shares no code with world.py on purpose. Every world picks its own ID format, name list, clock, bank codes, ring
types, ring sizes (3 to 150) and honest noise.
"""
import datetime as dt
import random

FIRST = ("Aarav Vihaan Aditya Arjun Sai Rohan Ishaan Kabir Ananya Diya Saanvi Aadhya Kavya Riya Neha Pooja Rahul Amit Vijay "
         "Sunil Anita Sunita Rajesh Suresh Ramesh Mohan Lakshmi Meera Imran Fatima Joseph Gurpreet Harish Nitin").split()
LAST = ("Sharma Verma Gupta Singh Kumar Patel Reddy Nair Iyer Das Bose Khan Joshi Mehta Yadav Mishra Pillai Rao Naidu "
        "Chopra Malhotra Kapoor Banerjee Saxena Tiwari Shetty Gowda Fernandes Gill Bora").split()
RINGS = ["phone_star", "account_star", "sim_star", "tight", "pool", "path", "respelled", "branch_burst", "part_hidden",
         "sleeper"]


class Style:
    def __init__(self, seed, rows=5000, kinds=None):
        r = self.r = random.Random("other-%d" % seed)
        self.n, self.rows, self.count = rows, [], 0
        self.fmt = r.choice(["hex", "number", "uuid"])
        self.days = r.choice([30, 60, 88])
        self.clock = r.choice(["any", "day"])
        self.pins = [str(r.randint(110001, 855999)) for _ in range(r.choice([20, 80, 400, 3000]))]
        self.ifscs = ["%s0%06d" % (r.choice(["SBIN", "HDFC", "ICIC", "PUNB", "BARB", "UTIB", "CNRB"]), r.randint(1, 999999))
                      for _ in range(r.choice([15, 60, 400, 4000]))]
        self.money = r.choice(["even", "round", "small"])
        self.share = r.uniform(0.02, 0.10)
        self.biggest = r.choice([8, 15, 40, 150])
        self.noise = r.choice([0, 0.02, 0.06, 0.15])
        self.cafes = r.choice([0, 0, 2, 5])
        self.kinds = kinds or r.sample(RINGS, r.randint(2, 5))

    def new(self, prefix):
        self.count += 1
        if self.fmt == "number":
            return "%s_%06d" % (prefix, self.r.randint(0, 10 ** 6 - 1) * 10 + self.count % 10)
        return "%s%032x" % (prefix[0], self.r.getrandbits(128)) if self.fmt == "uuid" else "%016x" % self.r.getrandbits(64)

    def time(self):
        hour = self.r.uniform(0, 24) if self.clock == "any" else self.r.uniform(8, 23)
        return self.r.randrange(self.days) * 86400 + hour * 3600

    def amount(self):
        r = self.r
        if self.money == "even":
            return r.randint(1000, 50000)
        if self.money == "round":
            return r.randint(1, 50) * 1000
        return min(50000, max(1000, int(r.lognormvariate(8.9, 0.7)) // 100 * 100))

    def row(self, **fixed):
        r = self.r
        born = dt.date(1965, 1, 1) + dt.timedelta(days=r.randint(0, 14900))
        row = dict(name="%s %s" % (r.choice(FIRST), r.choice(LAST)), dob=born, pin_code=r.choice(self.pins),
                   device_id=self.new("dev"), sim_hash=self.new("sim"), payout_account_hash=self.new("acc"),
                   ifsc=r.choice(self.ifscs), amount=self.amount(), channel=r.choices(["android", "ios", "web"], [80, 8, 12])[0],
                   t=self.time(), ring_id="", scenario="honest")
        row.update(fixed)
        self.rows.append(row)
        return row

    def respell(self, name):
        a, b = name.split()[0], name.split()[-1]
        i = self.r.randint(1, len(a) - 1)
        return self.r.choice(["%s %s" % (a[:i] + a[i - 1] + a[i:], b), "%s %s" % (a, b + "a"), "%s. %s" % (a[0], b),
                              "%s %s" % (a, b[0]), "%s %s" % (a[:i] + a[i + 1:], b)])

    def ring(self, kind, n, ring_id):
        r = self.r
        rows = [self.row(ring_id=ring_id, scenario=kind) for _ in range(n)]
        start, pace = self.time(), r.choice([600, 3600, 6 * 3600, 86400])
        if kind == "sleeper":
            pace = self.days * 86400 / n
        elif kind == "branch_burst":
            pace = min(pace, 3600)
        if r.random() < 0.8 or kind in ("branch_burst", "respelled"):
            t = start
            for x in rows:
                x["t"] = t % (self.days * 86400)
                t += pace * r.uniform(0.3, 1.7)
        if r.random() < 0.3:
            pay = self.amount()
            for x in rows:
                x["amount"] = pay
        elif r.random() < 0.3:
            for x in rows:
                x["amount"] = max(x["amount"], r.randint(30, 50) * 1000)
        if kind == "respelled" or r.random() < 0.25:
            for x in rows[1:]:
                x["name"], x["dob"] = self.respell(rows[0]["name"]), rows[0]["dob"] + dt.timedelta(days=r.randint(-2, 2))
        share = lambda group, key: [x.__setitem__(key, group[0][key]) for x in group]
        if kind == "phone_star":
            share(rows, "device_id")
        elif kind in ("account_star", "sleeper"):
            share(rows, "payout_account_hash"), share(rows, "ifsc")
        elif kind == "sim_star":
            share(rows, "sim_hash")
        elif kind == "tight":
            for x in rows:
                for key in r.sample(["device_id", "sim_hash", "payout_account_hash"], 2):
                    x[key] = rows[0][key]
        elif kind == "pool":
            for key in ("device_id", "payout_account_hash"):
                pool = [self.new("p") for _ in range(max(1, n // 4))]
                for x in rows:
                    x[key] = r.choice(pool)
        elif kind == "path":
            for a, b in zip(rows, rows[1:]):
                key = r.choice(["device_id", "sim_hash", "payout_account_hash"])
                b[key] = a[key]
        elif kind == "branch_burst":
            share(rows, "ifsc"), share(rows, "pin_code")
        elif kind == "part_hidden":  # a third of the ring only shares the branch
            share(rows, "ifsc"), share(rows[: max(3, 2 * n // 3)], r.choice(["device_id", "payout_account_hash"]))

    def build(self):
        r, left, i = self.r, int(self.n * self.share), 0
        while left >= 3 or i < 3:
            n = min(max(left, 3), max(3, int(r.triangular(3, self.biggest, 5))), max(3, int(self.n * self.share / 3)))
            i += 1
            self.ring(self.kinds[i % len(self.kinds)], n, "ring-%d" % i)
            left -= n
        target = len(self.rows) + int(self.n * self.noise)
        while len(self.rows) < target:  # innocent sharing
            a = self.row(scenario="sharing")
            kind = r.choice(["device_id", "device_id", "payout_account_hash", "again"])
            for _ in range(r.choice([1, 1, 2])):
                b = self.row(scenario="sharing", pin_code=a["pin_code"])
                if kind == "again":
                    b.update({k: a[k] for k in ("name", "dob", "device_id", "sim_hash", "payout_account_hash", "ifsc")})
                else:
                    b[kind] = a[kind]
                    b["name"] = b["name"].split()[0] + " " + a["name"].split()[-1]
        for _ in range(self.cafes):
            phone, pin = self.new("dev"), r.choice(self.pins)
            for _ in range(r.randint(8, 30)):
                self.row(device_id=phone, pin_code=pin, scenario="cafe")
        while len(self.rows) < self.n:
            self.row()
        r.shuffle(self.rows)
        for i, x in enumerate(self.rows, 1):
            x.update(application_id="A%05d" % i, dob=x["dob"].isoformat(), kind="ring" if x["ring_id"] else "honest",
                     ts=(dt.datetime(2026, 7, 1) + dt.timedelta(seconds=int(x["t"]))).isoformat())
        return self.rows


def make_other(seed, kinds=None):
    return Style(seed, kinds=kinds).build()
