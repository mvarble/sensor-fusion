"""The figures of the chapter on data association.

Two targets drive at 10 m/s on straight paths that cross at a small angle, and
they reach the crossing at the same moment. Both are detected at every step,
with position noise of half a metre, and a radar to the side of the crossing
can also measure each detection's range rate.
"""

import numpy as np

from fusion.association import (
    assign,
    cost_matrix,
    ekf_update,
    innovations,
    jpda_update,
    jpda_weights,
)
from fusion.tracking import constant_velocity

DT, SPEED, SIGMA, SIGMA_RATE = 0.1, 10.0, 0.5, 0.2
RADAR = np.array([0.0, -40.0])
GATE = 13.8  # the 0.999 quantile of chi-squared with two degrees of freedom


# ANCHOR: crossing
def crossing(angle, rng, duration=6.0):
    """The true states of two targets whose paths cross at ``angle`` radians,
    both at the origin at half of ``duration``."""
    times = DT * np.arange(int(duration / DT) + 1)
    paths = []
    for sign in (1, -1):
        v = SPEED * np.array([np.cos(sign * angle / 2), np.sin(sign * angle / 2)])
        paths.append(np.column_stack([np.outer(times - duration / 2, v), np.tile(v, (len(times), 1))]))
    return np.stack(paths, axis=1)  # (time, target, state)
# ANCHOR_END: crossing


def position(s):
    return s[:2]


def position_and_rate(s):
    """Position, and the range rate seen by a radar at ``RADAR``."""
    los = s[:2] - RADAR
    return np.r_[s[:2], los @ s[2:] / np.linalg.norm(los)]


# ANCHOR: run
def track(truth, rng, method="gnn", rate=False):
    """Track the two targets from their true initial states and report
    whether their identities were swapped at the end."""
    f, q = constant_velocity(DT, 1.0)
    h = position_and_rate if rate else position
    r = np.diag([SIGMA**2, SIGMA**2] + ([SIGMA_RATE**2] if rate else []))
    tracks = [(truth[0, t].copy(), np.diag([0.25, 0.25, 1.0, 1.0])) for t in range(2)]
    for k in range(1, len(truth)):
        tracks = [(f @ m, f @ p @ f.T + q) for m, p in tracks]
        z = np.array([h(s) for s in truth[k]])
        z = z + rng.standard_normal(z.shape) * np.sqrt(np.diag(r))
        z = z[rng.permutation(2)]  # detections come unlabelled
        innov = innovations(tracks, z, h, r)
        if method == "gnn":
            pairs = assign(cost_matrix(innov, GATE), miss_cost=GATE + 10.0)
            tracks = [ekf_update(m, p, z[pairs[t]], h, r) if t in pairs else (m, p) for t, (m, p) in enumerate(tracks)]
        else:
            beta = jpda_weights(innov, len(z), pd=0.99, clutter_density=1e-4, gate=GATE)
            tracks = [jpda_update(m, p, innov[t], beta[t], r) for t, (m, p) in enumerate(tracks)]
    final = np.array([m[:2] for m, _ in tracks])
    straight = np.linalg.norm(final - truth[-1, :, :2], axis=1).sum()
    crossed = np.linalg.norm(final - truth[-1, ::-1, :2], axis=1).sum()
    return crossed < straight, np.linalg.norm(final[0] - final[1])
# ANCHOR_END: run


# ANCHOR: swaps
def swaps(runs=100):
    """The fraction of runs in which the identities were swapped, and the
    mean distance between the two final estimates, against the crossing
    angle, for three trackers."""
    angles = np.deg2rad([2.0, 5.0, 10.0, 20.0, 40.0])
    out = {"angles": np.rad2deg(angles), "separation": {}}
    for name, options in {
        "GNN": dict(method="gnn"),
        "JPDA": dict(method="jpda"),
        "GNN with range rate": dict(method="gnn", rate=True),
    }.items():
        rates, gaps = [], []
        for angle in angles:
            rng = np.random.default_rng(1)
            truth = crossing(angle, rng)
            results = [track(truth, rng, **options) for _ in range(runs)]
            rates.append(np.mean([swapped for swapped, _ in results]))
            gaps.append(np.mean([gap for _, gap in results]))
        out[name] = np.array(rates)
        out["separation"][name] = np.array(gaps)
    out["separation"]["truth"] = [np.linalg.norm(np.diff(crossing(a, None)[-1, :, :2], axis=0)) for a in angles]
    return out
# ANCHOR_END: swaps


FIGURES = {"swaps": swaps}
