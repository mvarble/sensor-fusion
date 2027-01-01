"""The figures of the chapter on target motion models.

A target drives straight at 15 m/s for five seconds, turns at 0.4 rad/s for
four, and drives straight again, and its position is measured ten times a
second with a standard deviation of half a metre in each axis.
"""

import numpy as np

from fusion.tracking import (
    POSITION_CV,
    Mode,
    constant_velocity,
    imm_step,
    manoeuvre,
    predict,
    update,
)

DT, R = 0.1, 0.25 * np.eye(2)


# ANCHOR: cv-filter
def cv_filter(z, q):
    """A Kalman filter with the constant-velocity model of intensity ``q``."""
    f, qd = constant_velocity(DT, q)
    m, p = np.array([z[0, 0], z[0, 1], 15.0, 0.0]), np.diag([1.0, 1.0, 4.0, 4.0])
    out = []
    for zk in z[1:]:
        m, p = predict(m, p, f, qd)
        m, p, _ = update(m, p, zk, POSITION_CV, R)
        out.append(m[:2])
    return np.array(out)
# ANCHOR_END: cv-filter


# ANCHOR: imm-filter
def imm_filter(z):
    """An IMM with a straight mode and a turning mode."""
    modes = [Mode("straight", 1.0, 0.0, straight=True), Mode("turning", 1.0, 0.5)]
    transition = np.array([[0.97, 0.03], [0.03, 0.97]])  # a switch every 3 s or so
    s0 = np.array([z[0, 0], z[0, 1], 0.0, 15.0, 0.0])
    p0 = np.diag([1.0, 1.0, 0.1, 4.0, 0.1])
    means, covs, probs = [s0, s0], [p0, p0], np.array([0.5, 0.5])
    out, turning = [], []
    for zk in z[1:]:
        means, covs, probs, m, _ = imm_step(means, covs, probs, transition, modes, zk, R, DT)
        out.append(m[:2])
        turning.append(probs[1])
    return np.array(out), np.array(turning)
# ANCHOR_END: imm-filter


def errors(runs=50):
    """The root-mean-square position error at each time, over independent
    runs, for two constant-velocity filters and the IMM."""
    sq = {"CV, q = 1": 0, "CV, q = 20": 0, "IMM": 0}
    turning = 0
    for seed in range(runs):
        states, z = manoeuvre(rng=np.random.default_rng(seed))
        truth = states[1:, :2]
        estimates, prob = imm_filter(z)
        for name, est in {
            "CV, q = 1": cv_filter(z, 1.0),
            "CV, q = 20": cv_filter(z, 20.0),
            "IMM": estimates,
        }.items():
            sq[name] = sq[name] + np.sum((est - truth) ** 2, axis=1)
        turning = turning + prob
    out = {name: np.round(np.sqrt(v / runs), 3) for name, v in sq.items()}
    return {"time": np.round(DT * np.arange(1, len(truth) + 1), 2), "rmse": out, "turning": np.round(turning / runs, 3)}


FIGURES = {"errors": errors}
