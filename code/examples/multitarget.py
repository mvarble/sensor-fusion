"""The figures of the chapter on tracking many targets.

The first experiment repeats the crossing of the chapter on data association
with multiple hypothesis tracking. The second follows a stretch of road that
cars enter and leave, seen by a sensor that misses some of them and reports
clutter, with the Gaussian mixture PHD filter.
"""

import numpy as np

# The crossing scenario and its constants, from the previous chapter's figures.
from association import DT, GATE, SIGMA, crossing, position
from fusion.association import assign, cost_matrix, ekf_update, innovations
from fusion.multitarget import (
    Hypothesis,
    Mixture,
    extract,
    mht_step,
    ospa,
    phd_predict,
    phd_update,
    prune_and_merge,
)
from fusion.tracking import constant_velocity

PD, CLUTTER = 0.99, 1e-4


# ANCHOR: crossing
def track_crossing(truth, rng, window, q_model=1.0, k=8):
    """Track the two crossing targets with MHT that commits to its decisions
    ``window`` scans late, with a constant-velocity model of intensity
    ``q_model``, and report whether the identities were swapped."""
    f, q = constant_velocity(DT, q_model)
    r = SIGMA**2 * np.eye(2)
    start = [(truth[0, t].copy(), np.diag([0.25, 0.25, 1.0, 1.0])) for t in range(2)]
    hyps = [Hypothesis(start)]
    for k_scan in range(1, len(truth)):
        z = truth[k_scan, :, :2] + SIGMA * rng.standard_normal((2, 2))
        z = z[rng.permutation(2)]
        hyps = mht_step(hyps, z, f, q, position, r, PD, CLUTTER, GATE, k, window)
    final = np.array([m[:2] for m, _ in hyps[0].tracks])
    straight = np.linalg.norm(final - truth[-1, :, :2], axis=1).sum()
    crossed = np.linalg.norm(final - truth[-1, ::-1, :2], axis=1).sum()
    return crossed < straight
# ANCHOR_END: crossing


# ANCHOR: swaps
def mht_swaps(runs=50):
    """The fraction of runs with swapped identities against the crossing
    angle, committing at once or 15 scans late, with a loose and a tight
    constant-velocity model."""
    angles = np.deg2rad([2.0, 5.0, 10.0, 20.0])
    out = {"angles": np.rad2deg(angles)}
    for q_model in (1.0, 0.1):
        for window in (0, 15):
            rates = []
            for angle in angles:
                rng = np.random.default_rng(1)
                truth = crossing(angle, rng)
                rates.append(np.mean([track_crossing(truth, rng, window, q_model) for _ in range(runs)]))
            out[f"q = {q_model}, {window} scans"] = np.array(rates)
    return out
# ANCHOR_END: swaps


# ANCHOR: road
ROAD = dict(dt=0.2, length=200.0, width=40.0, clutter=10.0, pd=0.9, ps=0.99)


def road_truth(rng, steps=150):
    """Cars on a two-lane road, each entering at one end at a random time
    and leaving at the other: eastbound at y = -2, westbound at y = 2.
    Returns, for each step, the array of the states present."""
    dt, half = ROAD["dt"], ROAD["length"] / 2
    cars = [(rng.uniform(0, 60), sign) for sign in (1, -1) for _ in range(4)]
    frames = []
    for k in range(steps):
        present = []
        for entry, sign in cars:
            travelled = (k - entry) * dt * 10.0
            if 0 <= travelled <= 2 * half:
                present.append([-sign * half + sign * travelled, -2.0 * sign, 10.0 * sign, 0.0])
        frames.append(np.array(present).reshape(-1, 4))
    return frames


def road_scans(frames, rng):
    """Detections of each car with probability ``pd``, plus Poisson clutter
    spread uniformly over the road."""
    half, width = ROAD["length"] / 2, ROAD["width"] / 2
    scans = []
    for states in frames:
        seen = states[rng.uniform(size=len(states)) < ROAD["pd"], :2]
        seen = seen + 0.5 * rng.standard_normal(seen.shape)
        n = rng.poisson(ROAD["clutter"])
        clutter = np.column_stack([rng.uniform(-half, half, n), rng.uniform(-width, width, n)])
        scans.append(np.vstack([seen, clutter]))
    return scans
# ANCHOR_END: road


# ANCHOR: phd-run
def run_phd(scans):
    """The GM-PHD filter over the scans, with births at the two ends of the
    road. Returns the intensity's mass and the estimates at each step."""
    dt, half = ROAD["dt"], ROAD["length"] / 2
    f, q = constant_velocity(dt, 0.5)
    hmat, r = np.eye(2, 4), 0.25 * np.eye(2)
    birth = Mixture(
        np.array([0.02, 0.02]),
        np.array([[-half, -2.0, 10.0, 0.0], [half, 2.0, -10.0, 0.0]]),
        np.array([np.diag([9.0, 1.0, 4.0, 1.0])] * 2),
    )
    clutter_intensity = ROAD["clutter"] / (ROAD["length"] * ROAD["width"])
    d, mass, estimates = Mixture(), [], []
    for z in scans:
        d = phd_predict(d, f, q, ROAD["ps"], birth)
        d = prune_and_merge(phd_update(d, z, hmat, r, ROAD["pd"], clutter_intensity))
        mass.append(d.w.sum())
        estimates.append(extract(d))
    return np.array(mass), estimates
# ANCHOR_END: phd-run


def phd_road():
    """One run for the cardinality plot, and the OSPA error over many."""
    rng = np.random.default_rng(4)
    frames = road_truth(rng)
    mass, estimates = run_phd(road_scans(frames, rng))
    out = {
        "time": ROAD["dt"] * np.arange(len(frames)),
        "truth": [len(s) for s in frames],
        "mass": mass,
        "extracted": [len(e) for e in estimates],
    }
    errors = []
    for _ in range(10):
        frames = road_truth(rng)
        _, estimates = run_phd(road_scans(frames, rng))
        errors.append([ospa(e[:, :2], s[:, :2], c=10.0) for e, s in zip(estimates, frames)])
    out["ospa"] = float(np.mean(errors))
    truth, extracted = np.array(out["truth"]), np.array(out["extracted"])
    out["under"] = float(np.mean(extracted < truth))
    out["over"] = float(np.mean(extracted > truth))
    return out


FIGURES = {"mht_swaps": mht_swaps, "phd_road": phd_road}
