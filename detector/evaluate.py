"""Scores the detector with the official formula, split by attack family.

    python -m detector.evaluate                       our worlds, other-team styles and the outside dataset
"""
import csv
import math
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ENTRY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ENTRY / "generator"), str(ENTRY)]

from detector.judge import Trees, detect, load_model  # noqa: E402
from detector.train import load  # noqa: E402


def read_folder(folder):
    with open(folder / "applications.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(folder / "truth.csv", encoding="utf-8", newline="") as f:
        return rows, {r["application_id"]: (r["ring_id"], r["scenario"]) for r in csv.DictReader(f)}


def official_score(truth, result):
    """The published formula: 50 x recall at 2% false alarms + 25 x ring precision + 25 x ring recall."""
    honest = sorted((s for a, (s, _) in result.items() if not truth[a][0]), reverse=True)
    line = honest[math.floor(0.02 * len(honest))]
    rings, found = defaultdict(set), defaultdict(set)
    for a, (s, label) in result.items():
        if truth[a][0]:
            rings[truth[a][0]].add(a)
        if label:
            found[label].add(a)
    good = lambda x, others: any(len(x & o) / len(x | o) >= 0.5 for o in others)
    caught, tally = 0, defaultdict(lambda: [0, 0])
    for a, (ring, story) in truth.items():
        hit = result[a][0] > line
        caught += hit and bool(ring)
        tally[("ring " if ring else "honest ") + story][0] += hit
        tally[("ring " if ring else "honest ") + story][1] += 1
    for ring, members in rings.items():
        k = "found " + truth[min(members)][1]
        tally[k][0] += good(members, found.values())
        tally[k][1] += 1
    recall = caught / sum(map(len, rings.values()))
    precision = sum(good(f, rings.values()) for f in found.values()) / len(found) if found else 0.0
    ring_recall = sum(good(r, found.values()) for r in rings.values()) / len(rings)
    return {"score": 50 * recall + 25 * precision + 25 * ring_recall, "recall": recall, "precision": precision,
            "ring_recall": ring_recall, "tally": {k: tuple(v) for k, v in tally.items()}}


def run_one(job):
    source, saved = job
    rows, truth = read_folder(Path(source)) if isinstance(source, str) else load(source)
    model = (Trees(saved["fraud"]), Trees(saved["match"])) if saved else load_model()
    return source, official_score(truth, detect(rows, model)[0])


def run(sources, saved=None, workers=4):
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(run_one, [(s, saved) for s in sources]))


def average(results, key="score"):
    return sum(r[key] for _, r in results) / len(results)


def by_story(results):
    total = defaultdict(lambda: [0, 0])
    for _, r in results:
        for k, (hit, n) in r["tally"].items():
            total[k][0] += hit
            total[k][1] += n
    return {k: total[k] for k in sorted(total)}


GROUPS = {
    "easy": [("easy", s) for s in range(900, 903)],
    "medium": [("medium", s) for s in range(900, 903)],
    "hard": [("hard", s) for s in range(900, 904)],
    "starter-kit style": [("kit", s) for s in range(900, 903)],
    "other-team styles": [("other", s) for s in range(900, 916)],
    "outside dataset": [str(ENTRY / "data" / "outside_travel")],
}

if __name__ == "__main__":
    everything = []
    print("%-20s %6s %8s %10s %12s" % ("data", "score", "recall", "precision", "ring recall"))
    for name, sources in GROUPS.items():
        results = run(sources)
        everything += results
        print("%-20s %6.1f %8.2f %10.2f %12.2f" % (name, *(average(results, k) for k in
                                                          ("score", "recall", "precision", "ring_recall"))))
    print("\nring = members caught, honest = wrongly flagged (both at the 2% line), found = whole rings reported")
    for k, (hit, n) in by_story(everything).items():
        print("  %-28s %5d of %5d  %5.1f%%" % (k, hit, n, 100 * hit / n))
