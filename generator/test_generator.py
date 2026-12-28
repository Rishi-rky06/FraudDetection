"""Checks on the generator. Run from the entry folder:  python -m pytest generator -q"""
import datetime as dt
import hashlib
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent / "starter-kit"
sys.path[:0] = [str(HERE), str(KIT)]

from make_data import COLUMNS  # noqa: E402
from world import ATTACKS, PRESETS, World, make_world, random_config  # noqa: E402

WORLDS = [(p, s) for p in PRESETS for s in (1, 2, 3)] + [("random", s) for s in range(1, 13)]
KEYS = ("device_id", "sim_hash", "payout_account_hash")


@pytest.fixture(scope="module", params=WORLDS, ids=lambda w: "%s-%d" % w)
def world(request):
    return make_world(*request.param)


def by_group(rows, *scenarios):
    groups = defaultdict(list)
    for r in rows:
        if r["scenario"] in scenarios:
            groups[r["group"]].append(r)
    return list(groups.values())


def pieces(rows):
    """How many separate pieces a group falls into when only shared phones, SIMs and accounts link it."""
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i

    seen = {}
    for i, r in enumerate(rows):
        for k in KEYS:
            parent[find(i)] = find(seen.setdefault((k, r[k]), i))
    return len({find(i) for i in range(len(rows))})


def test_official_rules(world):
    checker = pytest.importorskip("bfb_checker")
    rows, _ = world
    rep = checker.Report()
    apps = [{c: str(r[c]) for c in COLUMNS} for r in rows]
    labels = [{"application_id": r["application_id"], "ring_id": r["ring_id"]} for r in rows if r["ring_id"]]
    checker.validate_ps02(apps, labels, rep, "Attack family: a\nAttack family: b\n")
    assert rep.errors == []


def test_only_rings_are_labelled(world):
    rows, _ = world
    assert all(bool(r["ring_id"]) == (r["kind"] == "ring") for r in rows)
    assert all(len({r["ring_id"] for r in g}) == 1 for g in by_group(rows, *ATTACKS))


def test_rings_have_at_least_three_members(world):
    rows, _ = world
    assert min(len(g) for g in by_group(rows, *ATTACKS)) >= 3


def test_linked_rings_are_one_piece(world):
    """Every family except ghost can be joined up through shared IDs."""
    rows, _ = world
    for g in by_group(rows, "shared_account", "device_farm", "chain", "slow_drip"):
        assert pieces(g) == 1


def test_ghost_rings_share_no_id(world):
    rows, _ = world
    for g in by_group(rows, "ghost"):
        assert pieces(g) == len(g)
        assert len({r["ifsc"] for r in g}) <= 2


def test_chain_never_reuses_an_id_more_than_twice(world):
    rows, _ = world
    for g in by_group(rows, "chain"):
        assert max(Counter((k, r[k]) for r in g for k in KEYS).values()) == 2


def test_rings_never_touch_each_other(world):
    rows, _ = world
    owner = {}
    for r in rows:
        if r["ring_id"]:
            for k in KEYS:
                assert owner.setdefault((k, r[k]), r["ring_id"]) == r["ring_id"]


def test_one_account_has_one_branch(world):
    rows, cfg = world
    if cfg.kit_style:
        pytest.skip("the starter kit gives one account many branches")
    branch = {}
    assert all(branch.setdefault(r["payout_account_hash"], r["ifsc"]) == r["ifsc"] for r in rows)


def test_application_ids_are_in_time_order(world):
    rows, _ = world
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)
    assert [r["application_id"] for r in rows] == sorted(r["application_id"] for r in rows)


def test_adults_only(world):
    rows, _ = world
    for r in rows:
        age = (dt.date.fromisoformat(r["ts"][:10]) - dt.date.fromisoformat(r["dob"])).days / 365.25
        assert 18 <= age <= 65


def test_honest_names_look_like_ring_names():
    """Guards against a leak we once had: middle names and initials appeared almost only in rings."""
    rows = [r for s in range(1, 7) for r in make_world("hard", s)[0]]
    ring, honest = ([r["name"] for r in rows if (r["kind"] == "ring") == k] for k in (True, False))
    for odd in (lambda n: "." in n, lambda n: len(n.split()) > 2, lambda n: len(n.split()[-1]) == 1):
        assert sum(map(odd, ring)) / len(ring) < 2.5 * sum(map(odd, honest)) / len(honest)


def test_presets_get_harder():
    share = lambda p: sum(r["kind"] == "lookalike" for r in make_world(p, 5)[0])
    assert share("easy") < share("medium") < share("hard")


def test_random_worlds_differ():
    assert len({str(random_config(s)) for s in range(30)}) == 30


def test_different_seeds_share_no_ids():
    a, b = ({r[k] for r in World(PRESETS["hard"], s).build() for k in KEYS} for s in (1, 2))
    assert not a & b


def test_same_seed_same_file_in_a_new_process(tmp_path):
    digests = set()
    for i in range(2):
        out = tmp_path / str(i)
        subprocess.run([sys.executable, str(HERE / "make_data.py"), "--preset", "random", "--seed", "9", "--out", str(out)],
                       check=True, env={**os.environ, "PYTHONHASHSEED": str(i)})
        digests.add(tuple(hashlib.sha256((out / f).read_bytes()).hexdigest()
                          for f in ("applications.csv", "labels.csv", "truth.csv")))
    assert len(digests) == 1
