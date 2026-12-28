"""Makes the analyst's ring view: one web page, no internet needed.

    python -m detector.ringview --input testcases/applications.csv --output report/ringview.html
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from .explain import WORD, reasons, why_cleared
from .judge import choose, judge, load_model
from .links import IDS, Table


def picture(t, g):
    """The applications in a group and the things they share, ready to draw."""
    shared, letters = [], Counter()
    linked = set()
    for key, column, word in [(k, t.ids[k], WORD[k]) for k in IDS] + [("ifsc", t.ifsc, "bank branch")]:
        for value, count in Counter(column[i] for i in g).items():
            who = {i for i in g if column[i] == value}
            if count > 1 and (key != "ifsc" or not who <= linked):  # show branches only where they add a link
                linked |= who if key != "ifsc" else set()
                letters[key] += 1
                name = "%s %s" % (word[0].upper() + word[1:], value if key == "ifsc" else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[
                    (letters[key] - 1) % 26])
                shared.append({"kind": key, "name": name, "who": [x for x, i in enumerate(g) if column[i] == value]})
    return {"apps": [{k: t.rows[i][k] for k in ("application_id", "ts", "name", "dob", "pin_code", "ifsc", "amount",
                                                "channel")} for i in g], "shared": shared}


def build(rows):
    t = Table(rows)
    groups = judge(t, load_model())
    rings = choose(groups)
    flagged = [dict(picture(t, g), title="Ring %d" % k, sure=round(100 * m), reasons=reasons(t, g),
                    money=sum(t.amount[i] for i in g))
               for k, (g, m) in enumerate(sorted(rings, key=lambda r: -sum(t.amount[i] for i in r[0])), 1)]
    taken = {i for g, _ in rings for i in g}
    cleared, kinds = [], Counter()
    for g, fraud, _ in sorted(groups, key=lambda x: (-len(x[0]), x[0])):
        title, why = why_cleared(t, g)
        if title and fraud < 0.3 and not taken.intersection(g):
            taken.update(g)
            kinds[title] += 1
            if kinds[title] <= 3:
                cleared.append(dict(picture(t, g), title=title, sure=0, reasons=[why],
                                    money=sum(t.amount[i] for i in g)))
    return {"total": t.n, "rings": flagged, "cleared": sorted(cleared, key=lambda c: c["title"]),
            "cleared_total": sum(kinds.values())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    with open(a.input, encoding="utf-8-sig", newline="") as f:
        data = build(list(csv.DictReader(f)))
    page = Path(__file__).with_name("ringview.html").read_text(encoding="utf-8")
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    Path(a.output).write_text(page.replace("/*DATA*/null", text), encoding="utf-8", newline="\n")
    print("%d rings, %d cleared groups -> %s" % (len(data["rings"]), data["cleared_total"], a.output))


if __name__ == "__main__":
    main()
