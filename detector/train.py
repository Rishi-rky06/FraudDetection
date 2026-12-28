"""Trains the judge and saves it to models/judge.json. Only needed to rebuild the model (pip install scikit-learn).

    python -m detector.train            train on our worlds and the other-team styles, and save the model
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ENTRY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ENTRY / "generator"), str(ENTRY)]

from detector.judge import FEATURES, MODEL, measure  # noqa: E402
from detector.links import Table, propose  # noqa: E402
from other_styles import make_other  # noqa: E402
from world import make_world  # noqa: E402

COLUMNS = ("application_id", "ts", "name", "dob", "pin_code", "device_id", "sim_hash", "payout_account_hash", "ifsc",
           "amount", "channel")


def load(source):
    preset, seed = source
    rows = make_other(seed) if preset == "other" else make_world(preset, seed)[0]
    return [{k: str(r[k]) for k in COLUMNS} for r in rows], {r["application_id"]: (r["ring_id"], r["scenario"])
                                                             for r in rows}


def lessons(source):
    """Every proposed group in one world: its measurements, the right answers, and the attack family inside it."""
    rows, truth = load(source)
    t = Table(rows)
    ring = [truth[a][0] for a in t.id]
    family = {truth[a][0]: truth[a][1] for a in t.id if truth[a][0]}
    sizes = {}
    for r in ring:
        sizes[r] = sizes.get(r, 0) + 1
    out = []
    for g in propose(t):
        inside = [ring[i] for i in g if ring[i]]
        top = max(set(inside), key=lambda r: (inside.count(r), r)) if inside else None
        overlap = inside.count(top) / (len(g) + sizes[top] - inside.count(top)) if top else 0.0
        out.append((measure(t, g), len(inside) / len(g) >= 0.5, overlap >= 0.5, family.get(top, "")))
    return out


def gather(sources, workers=4):
    with ProcessPoolExecutor(workers) as pool:
        worlds = list(pool.map(lessons, sources))
    return [(x, f, m, family, 1000.0 / len(world)) for world in worlds for x, f, m, family in world]


def fit(data, without=None, trees=150):
    """Trains both judges. `without` hides one attack family, to test how we do on an attack never seen before."""
    from sklearn.ensemble import GradientBoostingClassifier
    X, fraud, match, _, weight = zip(*[d for d in data if d[3] != without or without is None])
    saved = {"features": FEATURES}
    for name, y in (("fraud", fraud), ("match", match)):
        m = GradientBoostingClassifier(n_estimators=trees, max_depth=4, learning_rate=0.1, subsample=0.6,
                                       min_samples_leaf=25, max_features=8, random_state=0)
        m.fit(X, y, sample_weight=weight)
        share = sum(w for w, v in zip(weight, y) if v) / sum(weight)
        saved[name] = {"start": math.log(share / (1 - share)), "rate": 0.1, "trees": [
            [[int(f) for f in e.tree_.feature], [round(float(v), 6) for v in e.tree_.threshold],
             [int(v) for v in e.tree_.children_left], [int(v) for v in e.tree_.children_right],
             [round(float(v[0][0]), 5) for v in e.tree_.value]] for e in m.estimators_[:, 0]]}
    return saved


TRAINING = [("random", s) for s in range(100, 130)] + [("hard", s) for s in range(400, 406)] + \
           [("other", s) for s in range(100, 136)]


if __name__ == "__main__":
    saved = fit(gather(TRAINING))
    MODEL.write_text(json.dumps(saved, separators=(",", ":")), encoding="utf-8")
    print("saved", MODEL, "%.1f MB" % (MODEL.stat().st_size / 1e6))
