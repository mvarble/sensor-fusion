"""The figures of the chapter on cameras and radar.

A rectified stereo pair with a focal length of 1000 pixels and a baseline of
30 cm measures depth with half a pixel of noise in each image. A radar looking
ahead sees the static world and a few moving cars, with range rates measured
to 0.1 m/s and azimuths to 1°.
"""

import numpy as np

from fusion.camera import stereo_depth
from fusion.radar import ego_velocity, ego_velocity_ransac, range_rates

FOCAL, BASELINE, PIXEL = 1000.0, 0.3, 0.5


# ANCHOR: stereo-run
def stereo(draws=20_000):
    """The error of stereo depth against range: its standard deviation and its
    mean, simulated and predicted to first and second order."""
    rng = np.random.default_rng(1)
    sigma_d = np.sqrt(2) * PIXEL  # the disparity is a difference of two pixels
    out = {"range": [], "std": [], "bias": [], "std_theory": [], "bias_theory": []}
    for z in (5.0, 10.0, 20.0, 30.0, 40.0, 60.0, 80.0):
        d = FOCAL * BASELINE / z + sigma_d * rng.standard_normal(draws)
        estimate = stereo_depth(FOCAL, BASELINE, d[d > 0])
        out["range"].append(z)
        out["std"].append(estimate.std())
        out["bias"].append(estimate.mean() - z)
        out["std_theory"].append(z**2 * sigma_d / (FOCAL * BASELINE))
        out["bias_theory"].append(z**3 * sigma_d**2 / (FOCAL * BASELINE) ** 2)
    return out
# ANCHOR_END: stereo-run


# ANCHOR: radar-scan
def scan(rng, velocity=np.array([14.0, 0.0])):
    """One radar scan: static detections over the field of view, and the
    detections of a car overtaking and a car oncoming."""
    az_static = rng.uniform(-1.0, 1.0, 50)
    az_moving = np.concatenate([rng.uniform(0.1, 0.3, 6), rng.uniform(-0.5, -0.3, 6)])
    movers = np.concatenate([np.tile([20.0, 0.0], (6, 1)), np.tile([-12.0, 0.0], (6, 1))])
    rate = np.concatenate([
        range_rates(az_static, velocity),
        np.array([range_rates(a[None], velocity, m)[0] for a, m in zip(az_moving, movers)]),
    ])
    azimuth = np.concatenate([az_static, az_moving])
    measured_az = azimuth + np.deg2rad(1.0) * rng.standard_normal(len(azimuth))
    measured_rate = rate + 0.1 * rng.standard_normal(len(rate))
    moving = np.r_[np.zeros(50, bool), np.ones(12, bool)]
    return measured_az, measured_rate, moving
# ANCHOR_END: radar-scan


def doppler(runs=300):
    """One scan with the fits of least squares and RANSAC, and the velocity
    errors of both over many scans."""
    rng = np.random.default_rng(6)
    truth = np.array([14.0, 0.0])
    az, rate, moving = scan(rng)
    ls = ego_velocity(az, rate)
    ransac, inliers = ego_velocity_ransac(az, rate, 0.4, rng)
    errors = {"least squares": [], "RANSAC": []}
    for _ in range(runs):
        a, r, _ = scan(rng)
        errors["least squares"].append(np.linalg.norm(ego_velocity(a, r) - truth))
        errors["RANSAC"].append(np.linalg.norm(ego_velocity_ransac(a, r, 0.4, rng)[0] - truth))
    return {
        "azimuth": az, "rate": rate, "moving": moving, "inliers": inliers,
        "truth": truth, "ls": ls, "ransac": ransac,
        "rms": {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in errors.items()},
    }


FIGURES = {"stereo": stereo, "doppler": doppler}
