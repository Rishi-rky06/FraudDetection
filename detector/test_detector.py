"""Checks on the detector. Run from the entry folder:  python -m pytest detector -q"""
import csv
import subprocess
import sys
from pathlib import Path

import pytest

ENTRY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ENTRY / "generator"), str(ENTRY)]

from detector.judge import FAMILY_CAP, detect  # noqa: E402
from detector.links import alike  # noqa: E402
from detector.train import COLUMNS, load  # noqa: E402


@pytest.fixture(scope="module")
def crowd():
    """1,500 ordinary applications to hide test cases in."""
    rows, truth = load(("easy", 77))
    return [r for r in rows if truth[r["application_id"]][1] == "ordinary"][:1500]


def person(i, name, born, when, **ids):
    row = dict(application_id="X%d" % i, ts=when, name=name, dob=born, pin_code="781001", device_id="d%d" % i,
               sim_hash="s%d" % i, payout_account_hash="b%d" % i, ifsc="SBIN000%04d" % (i * 37), amount="5000",
               channel="android")
    row.update(ids)
    return row


FAMILY = [person(1, "Bikash Das", "1980-05-02", "2026-09-10T10:00:00", device_id="P"),
          person(2, "Rupali Das", "1984-08-19", "2026-09-28T18:30:00", device_id="P"),
          person(3, "Pranjal Das", "2003-01-23", "2026-10-15T12:10:00", device_id="P")]


def test_family_sharing_a_phone_is_not_fraud(crowd):
    result, _, _ = detect(crowd + FAMILY)
    for r in FAMILY:
        score, ring = result[r["application_id"]]
        assert ring == "" and score <= FAMILY_CAP + 0.03


def test_same_person_applying_again_is_not_fraud(crowd):
    ids = dict(device_id="P", sim_hash="S", payout_account_hash="B", ifsc="SBIN0001234")
    again = [person(i, "Bikash Das", "1980-05-02", "2026-09-%02dT10:00:00" % (i * 9), **ids) for i in (1, 2, 3)]
    result, _, _ = detect(crowd + again)
    assert all(result[r["application_id"]][1] == "" for r in again)


def test_one_phone_with_new_sims_and_respelled_names_is_a_ring(crowd):
    names = ["Ramesh Kalita", "Ramesh Kalitaa", "R. Kalita", "Ramesh K", "Rmesh Kalita"]
    ring = [person(i, n, "1994-03-1%d" % (i % 2 + 1), "2026-10-12T1%d:00:00" % i, device_id="P")
            for i, n in enumerate(names, 1)]
    result, _, _ = detect(crowd + ring)
    assert len({result[r["application_id"]][1] for r in ring} - {""}) == 1
    assert min(result[r["application_id"]][0] for r in ring) > 0.5


def test_chain_is_one_ring(crowd):
    links = [{}, {"device_id": "A"}, {"sim_hash": "B"}, {"payout_account_hash": "C"}, {"device_id": "D"}, {}]
    names = ["Sunil Roy", "Imran Ali", "Meena Shah", "Gopal Rao", "Anil Nath", "Kiran Bora"]
    ring = [person(i, names[i], "19%d-04-1%d" % (70 + 4 * i, i), "2026-10-12T1%d:20:00" % i, **{**links[i],
            **({k: v for k, v in links[i + 1].items()} if i < 5 else {})}) for i in range(6)]
    result, _, _ = detect(crowd + ring)
    assert len({result[r["application_id"]][1] for r in ring[:5]} - {""}) == 1


def test_spelling():
    assert alike("Ramesh Kalita", "KALITA RMESH") >= 0.8
    assert alike("R. Kalita", "Ramesh Kalita") >= 0.8
    assert alike("Pooja Singh", "Puja Singh") == 1.0
    assert alike("Ramesh Kumar", "Sunita Kumar") < 0.8


def test_row_order_does_not_matter(crowd):
    rows = crowd + FAMILY
    assert detect(rows)[0] == detect(rows[::-1])[0]


@pytest.mark.parametrize("count", [0, 1, 2, 7])
def test_tiny_files(crowd, count):
    assert len(detect(crowd[:count])[0]) == count


def test_blank_placeholder_id_does_not_join_everyone(crowd):
    rows = [dict(r, device_id="unknown") if i % 3 == 0 else r for i, r in enumerate(crowd)]
    assert len([1 for _, ring in detect(rows)[0].values() if ring]) < 30


def test_run_py_is_repeatable_and_complete(crowd, tmp_path):
    given = tmp_path / "applications.csv"
    with open(given, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(crowd + FAMILY)
    outs = []
    for i in range(2):
        out = tmp_path / ("scores%d.csv" % i)
        subprocess.run([sys.executable, "run.py", "--input", str(given), "--output", str(out)], cwd=ENTRY, check=True)
        outs.append(out.read_text(encoding="utf-8"))
    assert outs[0] == outs[1]
    assert [r["application_id"] for r in csv.DictReader(outs[0].splitlines())] == \
           [r["application_id"] for r in crowd + FAMILY]
