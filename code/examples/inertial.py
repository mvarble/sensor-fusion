"""The figures of the chapter on inertial sensing.

The sensor is modelled on the specifications of an industrial MEMS unit, the
Analog Devices ADIS16470: angular random walk 0.34 deg/sqrt(h), gyro bias
instability 8 deg/h, velocity random walk 0.037 m/s/sqrt(h), accelerometer
bias instability 13 micro-g.
"""

import numpy as np

from fusion.inertial import G, allan_deviation, rate_noise, strapdown

DEG_PER_HOUR = np.deg2rad(1.0) / 3600.0
ARW = np.deg2rad(0.34) / 60.0  # rad / sqrt(s)
GYRO_BIAS = 8.0 * DEG_PER_HOUR  # rad / s
VRW = 0.037 / 60.0  # m / s / sqrt(s)
ACCEL_BIAS = 13e-6 * G  # m / s^2


# ANCHOR: allan-run
def allan():
    """Two hours of a gyro axis at rest: white noise, and a bias that wanders
    as a sum of Gauss-Markov processes with correlation times of 3, 30 and
    300 s, which imitates the flicker noise of a real sensor and is scaled so
    that the Allan deviation levels off near the specified 8 deg/h. Its Allan
    deviation, and what can be read from it."""
    dt, hours = 0.01, 2.0
    rng = np.random.default_rng(2)
    n = int(hours * 3600 / dt)
    rate = rate_noise(n, dt, rng, white=ARW)
    for correlation_time in (3.0, 30.0, 300.0):
        rate += rate_noise(n, dt, rng, white=0.0, markov=GYRO_BIAS / 0.85, correlation_time=correlation_time)
    taus = np.logspace(-1.5, 2.9, 30)  # at most a ninth of the record
    dev = allan_deviation(rate, dt, taus)
    at_one = allan_deviation(rate, dt, [1.0])[0]
    plateau = (taus > 20) & (taus < 200)
    return {
        "tau": taus,
        "deviation": dev / DEG_PER_HOUR,  # deg/h
        "white_line": ARW / np.sqrt(taus) / DEG_PER_HOUR,
        "arw_true": 0.34,
        "arw_read": at_one / (np.deg2rad(1.0) / 60.0),  # deg/sqrt(h)
        "floor": np.median(dev[plateau]) / DEG_PER_HOUR,
    }
# ANCHOR_END: allan-run


# ANCHOR: drift
def drift(runs=200, duration=60.0, dt=0.01):
    """Dead reckoning with the unit at rest and level, from its true state:
    the root-mean-square horizontal position error over the runs against time,
    with biases drawn at the in-run stabilities and constant in each run, and
    the first-order predictions of each error source alone."""
    rng = np.random.default_rng(5)
    r = np.repeat(np.eye(3)[None], runs, axis=0)
    v, p = np.zeros((runs, 3)), np.zeros((runs, 3))
    gyro_bias = GYRO_BIAS * rng.standard_normal((runs, 3))
    accel_bias = ACCEL_BIAS * rng.standard_normal((runs, 3))
    steps = int(duration / dt)
    times, rms = [], []
    for k in range(1, steps + 1):
        gyro = gyro_bias + ARW / np.sqrt(dt) * rng.standard_normal((runs, 3))
        accel = np.array([0.0, 0.0, G]) + accel_bias + VRW / np.sqrt(dt) * rng.standard_normal((runs, 3))
        r, v, p = strapdown(r, v, p, gyro, accel, dt)
        if k % 50 == 0:
            times.append(k * dt)
            rms.append(np.sqrt(np.mean(np.sum(p[:, :2] ** 2, axis=1))))
    t = np.array(times)
    # Per horizontal axis; the horizontal RMS is sqrt(2) times the per-axis value.
    terms = {
        "accelerometer bias": 0.5 * ACCEL_BIAS * t**2,
        "velocity random walk": VRW * t**1.5 / np.sqrt(3),
        "gyro bias": G * GYRO_BIAS * t**3 / 6,
        "angular random walk": G * ARW * t**2.5 / np.sqrt(20),
    }
    total = np.sqrt(2 * sum(v**2 for v in terms.values()))
    return {"time": t, "rms": np.array(rms), "total": total, "terms": {k: np.sqrt(2) * v for k, v in terms.items()}}
# ANCHOR_END: drift


FIGURES = {"allan": allan, "drift": drift}
