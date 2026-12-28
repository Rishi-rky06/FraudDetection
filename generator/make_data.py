"""Writes datasets to disk.

    python generator/make_data.py                                      build every standard dataset
    python generator/make_data.py --preset hard --seed 7 --out my_set  build one dataset

Each dataset folder holds:
    applications.csv   what a detector may read
    labels.csv         the answers, in the official format
    truth.csv          our own notes: which story each row came from (never given to a detector)
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

from world import ATTACKS, COLUMNS, LOOKALIKES, PRESETS, make_world

ENTRY = Path(__file__).resolve().parent.parent

STANDARD = [("data/train_%02d" % i, "random", 100 + i) for i in range(1, 7)]
STANDARD += [("data/check_%02d" % i, "random", 200 + i) for i in range(1, 3)]
STANDARD += [("data/test_%s" % p, p, 300 + i) for i, p in enumerate(["easy", "medium", "hard", "kit"])]
SUBMISSION = ("testcases", "final", 2027)


def write_csv(path, columns, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns)
        w.writerows([row[c] for c in columns] for row in rows)


def write_dataset(folder, rows, truth=True):
    folder.mkdir(parents=True, exist_ok=True)
    write_csv(folder / "applications.csv", COLUMNS, rows)
    write_csv(folder / "labels.csv", ["application_id", "ring_id"], [r for r in rows if r["ring_id"]])
    if truth:
        write_csv(folder / "truth.csv", ["application_id", "kind", "scenario", "group", "ring_id"], rows)


def describe(name, rows):
    kinds = Counter(r["kind"] for r in rows)
    rings = {r["ring_id"]: r["scenario"] for r in rows if r["ring_id"]}
    families = Counter(rings.values())
    return "%-16s ring rows %4d (%.1f%%)  rings %3d  lookalikes %4d  | %s" % (
        name, kinds["ring"], 100 * kinds["ring"] / len(rows), len(rings), kinds["lookalike"],
        ", ".join("%s %d" % (a, families[a]) for a in ATTACKS if families[a]))


TITLES = {
    "shared_account": "Many people and phones, one bank account",
    "device_farm": "One phone (or a few), new SIMs, changed names",
    "chain": "Each application shares just one thing with the one before",
    "slow_drip": "Small pools of phones, SIMs and accounts, mixed over weeks",
    "ghost": "No shared phone, SIM or account at all: only branch, similar people and timing",
    "family_phone": "A family sharing one phone",
    "joint_account": "A couple with one bank account",
    "second_hand_phone": "A phone sold to someone else",
    "helper_shop": "A shop applying on behalf of real villagers",
    "repeat_applicant": "The same honest person applying again",
    "camp_day": "A sign-up camp: many neighbours on one day",
}


def write_examples(path, rows):
    """One real example of every story, with repeated phones, SIMs and accounts given short letters."""
    out = ["# One example of every story", "",
           "Taken from `data/test_medium`. IDs are shortened: **the same label in a column means the same phone, SIM or "
           "account**. A dash means it appears only once in the group.", ""]
    for part, names in (("Fraud rings (labelled)", ATTACKS), ("Honest lookalikes (not labelled)", LOOKALIKES)):
        out += ["## " + part, ""]
        for scenario in names:
            groups = {}
            for r in rows:
                if r["scenario"] == scenario:
                    groups.setdefault(r["group"], []).append(r)
            target = 6 if scenario in ("helper_shop", "camp_day") else 5
            group = min(groups.values(), key=lambda g: (abs(len(g) - target), g[0]["application_id"]))
            out += ["### %s: %s" % (scenario, TITLES[scenario]), "",
                    "| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |",
                    "|---|---|---|---|---|---|---|---|---|"]
            labels = {}
            for column, letter in (("device_id", "P"), ("sim_hash", "S"), ("payout_account_hash", "B")):
                counts = Counter(r[column] for r in group)
                shared = [v for v in dict.fromkeys(r[column] for r in group) if counts[v] > 1]
                labels[column] = {v: "**%s%d**" % (letter, i) for i, v in enumerate(shared, 1)}
            for r in group[:8]:
                out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %d |" % (
                    r["ts"][5:16].replace("T", " "), r["name"], r["dob"], r["pin_code"],
                    *(labels[c].get(r[c], "-") for c in labels), r["ifsc"], r["amount"]))
            if len(group) > 8:
                out.append("\n(%d more rows)" % (len(group) - 8))
            out.append("")
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", choices=sorted(PRESETS) + ["random"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.preset or a.out:
        if not (a.preset and a.out):
            ap.error("--preset and --out go together")
        rows, _ = make_world(a.preset, a.seed)
        write_dataset(a.out, rows)
        print(describe(a.out.name, rows))
        return
    for folder, preset, seed in STANDARD:
        rows, _ = make_world(preset, seed)
        write_dataset(ENTRY / folder, rows)
        print(describe(Path(folder).name, rows))
        if folder == "data/test_medium":
            write_examples(ENTRY / "data" / "EXAMPLES.md", rows)
    folder, preset, seed = SUBMISSION
    rows, _ = make_world(preset, seed)
    write_dataset(ENTRY / folder, rows, truth=False)
    write_csv(ENTRY / "data" / "testcases_truth.csv", ["application_id", "kind", "scenario", "group", "ring_id"], rows)
    print(describe(folder, rows))


if __name__ == "__main__":
    main()
