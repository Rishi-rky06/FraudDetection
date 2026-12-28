"""Real-time check: score each application the moment it arrives, using only the applications before it.

    python -m detector.live [seed]       about a minute

run.py sees the whole file at once. A real app does not, so the first member of a ring can never be caught by its links.
This measures how soon we do catch it, and how long one decision takes.
"""
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from detector.judge import detect, load_model
from detector.links import to_seconds
from detector.train import load

HOLD = 0.5  # hold the payout for a human check at or above this score


def start(source):
    global ROWS, MODEL
    ROWS = sorted(load(source)[0], key=lambda r: (to_seconds(r["ts"]), r["application_id"]))
    MODEL = load_model()


def decide(i):
    begin = time.perf_counter()
    result = detect(ROWS[: i + 1], MODEL)[0]
    return i, result[ROWS[i]["application_id"]][0], time.perf_counter() - begin


def main():
    source = ("hard", int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    rows, truth = load(source)
    rows.sort(key=lambda r: (to_seconds(r["ts"]), r["application_id"]))
    place, seen = {}, {}
    for i, r in enumerate(rows):
        ring = truth[r["application_id"]][0]
        if ring:
            place[i] = seen[ring] = seen.get(ring, 0) + 1
    honest = random.Random(0).sample([i for i in range(200, len(rows)) if i not in place], 300)
    with ProcessPoolExecutor(10, initializer=start, initargs=(source,)) as pool:
        out = list(pool.map(decide, sorted(place) + honest, chunksize=4))
    held = {i: score >= HOLD for i, score, _ in out}
    print("place in ring   held before payout")
    for name, low, high in (("1st", 1, 1), ("2nd", 2, 2), ("3rd", 3, 3), ("4th", 4, 4), ("5th or later", 5, 999)):
        who = [i for i, p in place.items() if low <= p <= high]
        print("  %-13s %3d of %3d  %3.0f%%" % (name, sum(held[i] for i in who), len(who),
                                               100 * sum(held[i] for i in who) / len(who)))
    print("all ring members  %3.0f%%" % (100 * sum(held[i] for i in place) / len(place)))
    money = lambda ids: sum(float(rows[i]["amount"]) for i in ids)
    print("ring money held   %3.0f%%" % (100 * money(i for i in place if held[i]) / money(place)))
    print("honest people held %d of %d" % (sum(held[i] for i in honest), len(honest)))
    took = sorted(s for *_, s in out)
    print("time per decision  middle %.1f s, slowest %.1f s" % (took[len(took) // 2], took[-1]))


if __name__ == "__main__":
    main()
