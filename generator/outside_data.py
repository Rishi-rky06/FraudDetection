"""Turns TravelFraudBench (Bhavana Sajja, 2026, MIT licence) into our application format.

    https://huggingface.co/datasets/bsajja7/travel-fraud-graphs

    python generator/outside_data.py <folder with the medium CSV files> data/outside_travel

One user becomes one application. A user's device, IP address and card stand in for phone, SIM and bank account; when a
user has several, one is picked at random. That dataset has no names, dates or branches, so we fill those with random
values that carry no clue: only the shared IDs can reveal a ring. We keep 5,000 users and about 7% ring members.
"""
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

from make_data import write_dataset
from world import PRESETS, World


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def convert(folder, seed=1):
    r = random.Random(seed)
    folder = Path(folder)
    links = {}
    for column, name in (("device_id", "user__uses_device__device"), ("sim_hash", "user__uses_ip__ip_address"),
                         ("payout_account_hash", "user__owns_card__payment_card")):
        links[column] = defaultdict(list)
        for e in read(folder / (name + ".csv")):
            links[column][e["src_id"]].append(e["dst_id"])
    rings, honest = defaultdict(list), []
    for u in read(folder / "user.csv"):
        (rings[u["ring_id"]] if u["ring_id"] != "-1" else honest).append(u)
    chosen = r.sample(sorted(rings), len(rings) // 4)
    users = [u for k in chosen for u in rings[k]]
    users += r.sample([u for u in honest if u["is_fraud"] == "0"], 5000 - len(users))
    kinds = {"1": "ticketing", "2": "ghost_hotel", "3": "account_takeover"}
    filler, rows = World(PRESETS["easy"], seed), []
    for u in users:
        p = filler.person()
        filler.apply(p, filler.moment(), "ring" if u["ring_id"] != "-1" else "ordinary",
                     kinds.get(u["ring_type"], "ordinary"), "T" + u["ring_id"] if u["ring_id"] != "-1" else "")
        for column in links:
            if links[column][u["node_id"]]:
                filler.rows[-1][column] = "%s_%s" % (column[:3], r.choice(links[column][u["node_id"]]))
    return filler._finish()


if __name__ == "__main__":
    out = convert(sys.argv[1])
    write_dataset(Path(sys.argv[2]), out)
    print(len(out), "rows,", sum(bool(x["ring_id"]) for x in out), "in", len({x["ring_id"] for x in out} - {""}), "rings")
