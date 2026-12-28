#!/usr/bin/env python3
"""PS-02 One Person, Many Phones: finds fraud rings in a file of loan applications.

    python run.py --input applications.csv --output scores.csv

Needs only Python's standard library. Same input, same output. How it works: detector/README.md
"""
import argparse
import csv
import sys

from detector.judge import detect


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    result, _, rings = detect(rows)
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["application_id", "fraud_score", "ring_id"])
        for r in rows:
            score, ring = result[r["application_id"]]
            w.writerow([r["application_id"], "%.6f" % score, ring])
    print("%d applications, %d rings found" % (len(rows), len(rings)), file=sys.stderr)


if __name__ == "__main__":
    main()
