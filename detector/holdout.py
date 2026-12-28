"""The honest test: hide one attack family from training, then see how much of it we still catch.

    python -m detector.holdout [family ...]      about 2 minutes for all fifteen; writes report/holdout.csv
"""
import csv
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from detector.evaluate import ENTRY, by_story, run_one
from detector.train import TRAINING, fit, gather
from other_styles import RINGS, Style
from world import ATTACKS

CACHE = ENTRY / "data" / "lessons.pkl"  # training examples, kept so repeat runs are quick


def test_sources(family):
    if family in ATTACKS:
        return [("hard", s) for s in range(900, 904)]
    return [("other", s) for s in range(900, 960) if family in Style(s).kinds][:4]


def holdout(family):
    with open(CACHE, "rb") as f:
        model = fit(pickle.load(f), without=family)
    stories = by_story([run_one((s, model)) for s in test_sources(family)])
    return family, stories["ring " + family], stories["found " + family]


def main():
    families = sys.argv[1:] or ATTACKS + RINGS
    if not CACHE.exists():
        CACHE.write_bytes(pickle.dumps(gather(TRAINING)))
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(holdout, families))
    print("%-16s %16s %16s" % ("hidden family", "members caught", "whole rings"))
    for family, (hit, n), (rings, total) in results:
        print("%-16s %6d/%-4d %3.0f%% %8d/%-3d %3.0f%%" % (family, hit, n, 100 * hit / n, rings, total, 100 * rings / total))
    if len(families) > 5:
        with open(ENTRY / "report" / "holdout.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["hidden_family", "members_caught", "members", "rings_found", "rings"])
            w.writerows([name, *a, *b] for name, a, b in results)


if __name__ == "__main__":
    main()
