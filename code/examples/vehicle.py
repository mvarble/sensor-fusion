"""The figures of the chapter on wheels and the motion of a car.

A car drives straight, turns, stops for half a minute and drives off again.
It has a yaw-rate gyro with a bias, wheel speed sensors whose tyres are 2%
larger than assumed, and a satellite receiver giving positions once a second.
"""

import numpy as np

from fusion.vehicle import GNSS, ZARU, predict, update

DT = 0.1
GYRO_BIAS = np.deg2rad(0.3)  # rad/s
SCALE = 1.02
Q = (np.deg2rad(0.05), 0.05, 1e-5, np.deg2rad(0.001))  # gyro, wheel, scale and bias walks
GNSS_SIGMA = 1.5


# ANCHOR: route
def route():
    """The true speed and yaw rate at each step: straight, a turn, braking to
    a stop, thirty seconds at rest, and away again."""
    t = np.arange(0.0, 120.0, DT)
    speed = np.interp(t, [0, 30, 40, 48, 50, 80, 90, 120], [10, 10, 10, 0, 0, 0, 10, 10])
    yaw_rate = np.where((t >= 30) & (t < 40), 0.15, 0.0)
    return t, speed, yaw_rate
# ANCHOR_END: route


# ANCHOR: run
def run(zaru, seed=3):
    """Simulate the drive and filter it, with or without the zero angular
    rate update while the wheels are still. Returns the standard deviations
    and errors of heading, scale and bias over time."""
    rng = np.random.default_rng(seed)
    t, speed, yaw_rate = route()
    truth = np.array([0.0, 0.0, 0.3, SCALE, GYRO_BIAS])
    m = np.array([0.0, 0.0, 0.3 + np.deg2rad(8.0), 1.0, 0.0])
    p = np.diag([GNSS_SIGMA**2, GNSS_SIGMA**2, np.deg2rad(10.0) ** 2, 0.03**2, np.deg2rad(0.5) ** 2])
    out = {"std": [], "error": []}
    for k in range(len(t)):
        omega = yaw_rate[k] + GYRO_BIAS + Q[0] / np.sqrt(DT) * rng.standard_normal()
        wheel = speed[k] / SCALE + (Q[1] / np.sqrt(DT) * rng.standard_normal() if speed[k] > 0 else 0.0)
        x, y, psi = truth[:3]
        truth = np.array([x + speed[k] * DT * np.cos(psi), y + speed[k] * DT * np.sin(psi), psi + yaw_rate[k] * DT, SCALE, GYRO_BIAS])
        m, p = predict(m, p, omega, wheel, DT, Q)
        if zaru and wheel == 0.0:
            m, p = update(m, p, np.array([omega]), ZARU, np.array([[Q[0] ** 2 / DT]]))
        if k % 10 == 9:
            m, p = update(m, p, truth[:2] + GNSS_SIGMA * rng.standard_normal(2), GNSS, GNSS_SIGMA**2 * np.eye(2))
        out["std"].append(np.sqrt(np.diag(p))[2:])
        out["error"].append((m - truth)[2:])
    std, error = np.array(out["std"]), np.array(out["error"])
    scale = np.array([np.rad2deg(1.0), 100.0, np.rad2deg(1.0)])  # degrees, percent, degrees per second
    return {"std": std * scale, "error": error * scale}
# ANCHOR_END: run


def drive():
    t, speed, _ = route()
    keep = slice(None, None, 5)
    without, with_zaru = run(False), run(True)
    return {
        "time": t[keep],
        "speed": speed[keep],
        "without": {k: v[keep] for k, v in without.items()},
        "with": {k: v[keep] for k, v in with_zaru.items()},
    }


FIGURES = {"drive": drive}
