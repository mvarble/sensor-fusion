"""The figures of the chapter on evaluation.

Three localizers drive the same ten-minute route. The first has an error that
wanders smoothly; the second has the same size of error but holds it and then
jumps, as a localizer does when it relocalizes; the third is the first, in a
map frame that is rotated by half a degree from the truth's.
"""

import numpy as np

from fusion.evaluation import ate, body_errors, rpe
from fusion.lie import exp_so3, pose

DT = 0.1
SIGMA = 0.3  # metres, each horizontal axis of the vehicle frame


# ANCHOR: route
def route(duration=600.0, speed=15.0):
    """A route at constant speed whose heading wanders smoothly."""
    t = np.arange(0, duration, DT)
    heading = 0.6 * np.sin(2 * np.pi * t / 90) + 0.3 * np.sin(2 * np.pi * t / 37)
    xy = np.cumsum(speed * DT * np.stack([np.cos(heading), np.sin(heading)], axis=1), axis=0)
    return t, np.array([pose(exp_so3([0, 0, h]), [p[0], p[1], 0.0]) for h, p in zip(heading, xy)])
# ANCHOR_END: route


# ANCHOR: localizers
def smooth_error(rng, n, tau=30.0):
    """An Ornstein-Uhlenbeck error of standard deviation SIGMA per axis."""
    a = np.exp(-DT / tau)
    e = np.zeros((n, 2))
    e[0] = SIGMA * rng.normal(size=2)
    for k in range(1, n):
        e[k] = a * e[k - 1] + SIGMA * np.sqrt(1 - a * a) * rng.normal(size=2)
    return e


def jumpy_error(rng, n, mean_hold=15.0):
    """An error of the same spread that holds, and jumps to a new value at the
    times of a Poisson process, plus 2 cm of white noise."""
    jumps = rng.random(n) < DT / mean_hold
    values = SIGMA * rng.normal(size=(n, 2))
    index = np.maximum.accumulate(np.where(jumps | (np.arange(n) == 0), np.arange(n), 0))
    return values[index] + 0.02 * rng.normal(size=(n, 2))
# ANCHOR_END: localizers


def _apply(poses, body_error):
    """Estimated poses: the true rotation, the position moved by an error
    given in the vehicle frame."""
    e3 = np.concatenate([body_error, np.zeros((len(body_error), 1))], axis=1)
    est = poses.copy()
    est[:, :3, 3] += np.einsum("kij,kj->ki", poses[:, :3, :3], e3)
    return est


def _rotated(est, angle_deg):
    x = pose(exp_so3([0, 0, np.deg2rad(angle_deg)]))
    return np.array([x @ p for p in est])


def compare():
    rng = np.random.default_rng(8)
    t, truth = route()
    smooth = _apply(truth, smooth_error(rng, len(t)))
    jumpy = _apply(truth, jumpy_error(rng, len(t)))
    rotated = _rotated(smooth, 0.5)
    p = truth[:, :3, 3]
    r_smooth, r_jumpy = rpe(smooth, truth, 10.0), rpe(jumpy, truth, 10.0)
    lat_s = body_errors(smooth[:, :3, 3], truth)[:, 1]
    lat_j = body_errors(jumpy[:, :3, 3], truth)[:, 1]
    keep = slice(0, 2000, 2)
    exceed = np.logspace(-3.5, 0, 60)  # the fraction of segments above each value
    q = 1 - exceed
    return {
        "time": t[keep],
        "smooth": lat_s[keep],
        "jumpy": lat_j[keep],
        "exceed": exceed,
        "rpe_smooth": np.quantile(r_smooth, q),
        "rpe_jumpy": np.quantile(r_jumpy, q),
        "ate_smooth": ate(smooth[:, :3, 3], p),
        "ate_jumpy": ate(jumpy[:, :3, 3], p),
        "ate_rotated": ate(rotated[:, :3, 3], p),
        "ate_rotated_raw": ate(rotated[:, :3, 3], p, aligned=False),
        "ate_smooth_raw": ate(smooth[:, :3, 3], p, aligned=False),
        "p95_smooth": float(np.quantile(r_smooth, 0.95)),
        "p95_jumpy": float(np.quantile(r_jumpy, 0.95)),
        "p99_smooth": float(np.quantile(r_smooth, 0.99)),
        "p99_jumpy": float(np.quantile(r_jumpy, 0.99)),
        "max_smooth": float(r_smooth.max()),
        "max_jumpy": float(r_jumpy.max()),
        "lat99_smooth": float(np.quantile(np.abs(lat_s), 0.99)),
        "lat99_jumpy": float(np.quantile(np.abs(lat_j), 0.99)),
        "length_km": float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)) / 1e3),
    }


FIGURES = {"compare": compare}
