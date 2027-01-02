"""The figures of the chapter on calibration.

A lidar sits on a car whose IMU reports the body's motion. The extrinsic pose
of the lidar in the IMU's frame is found from the two sensors' relative
motions over half-second intervals, on drives that roll and pitch the car by
more or less; then the time offset of the lidar's stream is found from the
angular rates.
"""

import numpy as np

from fusion.calibration import hand_eye, time_offset
from fusion.lie import exp_so3, log_so3, pose

EXTRINSIC = pose(exp_so3([0.02, -0.03, 1.57]), [1.1, 0.0, 1.6])  # lidar in IMU
LATENCY = 0.020


# ANCHOR: intervals
def intervals(rng, n, tilt_deg, rot_noise_deg=0.02, trans_noise=0.01):
    """``n`` relative motions of the IMU over half a second: about 5 m forward,
    a yaw drawn with a spread of 0.1 rad, and roll and pitch with a spread of
    ``tilt_deg`` degrees. The lidar's motions follow from the extrinsic; both
    are perturbed by the noise of odometry."""
    ua, ub = [], []
    tilt = np.deg2rad(tilt_deg)
    for _ in range(n):
        theta = np.array([tilt * rng.normal(), tilt * rng.normal(), 0.1 * rng.normal()])
        u = pose(exp_so3(theta), [5.0 + rng.normal(), 0.2 * rng.normal(), tilt * rng.normal()])
        v = np.linalg.inv(EXTRINSIC) @ u @ EXTRINSIC
        for w in (u, v):
            w[:3, :3] = w[:3, :3] @ exp_so3(np.deg2rad(rot_noise_deg) * rng.normal(size=3))
            w[:3, 3] += trans_noise * rng.normal(size=3)
        ua.append(u)
        ub.append(v)
    return ua, ub
# ANCHOR_END: intervals


def excitation(trials=20, n=200):
    rng = np.random.default_rng(11)
    tilts = np.logspace(-2, 1, 13)
    rot, height, lateral = [], [], []
    for tilt in tilts:
        r_err, z_err, y_err = [], [], []
        for _ in range(trials):
            x = hand_eye(*intervals(rng, n, tilt))
            r_err.append(np.rad2deg(np.linalg.norm(log_so3(EXTRINSIC[:3, :3].T @ x[:3, :3]))))
            z_err.append(abs(x[2, 3] - EXTRINSIC[2, 3]))
            y_err.append(abs(x[1, 3] - EXTRINSIC[1, 3]))
        rot.append(np.median(r_err))
        height.append(np.median(z_err))
        lateral.append(np.median(y_err))
    return {"tilt": tilts, "rotation": rot, "height": height, "lateral": lateral}


# ANCHOR: rates
def rates(rng, duration, yaw_amplitude, noise=0.01):
    """The IMU's angular rate at 100 Hz and the lidar odometry's at 10 Hz,
    the lidar's as the mean over each sweep, stamped at the sweep's middle
    plus the latency. The yaw rate swings with ``yaw_amplitude`` rad/s at
    0.4 Hz and the car pitches slightly on a rough road."""
    def omega(t):
        return np.stack([0.01 * np.sin(17 * t), 0.02 * np.sin(19 * t + 1),
                         yaw_amplitude * np.sin(2 * np.pi * 0.4 * t) + 0.02 * np.sin(3.1 * t)], axis=1)
    ta = np.arange(0, duration, 0.01)
    wa = omega(ta) + noise * rng.normal(size=(len(ta), 3))
    starts = np.arange(0, duration - 0.1, 0.1)
    fine = starts[:, None] + np.linspace(0, 0.1, 21)[None, :]
    wb = omega(fine.ravel()).reshape(len(starts), 21, 3).mean(axis=1)
    wb = wb @ EXTRINSIC[:3, :3]  # in the lidar's frame: r^T w, written as rows
    wb += noise * rng.normal(size=wb.shape)
    tb = starts + 0.05 + LATENCY
    return ta, wa, tb, wb
# ANCHOR_END: rates


def offset():
    rng = np.random.default_rng(4)
    candidates = np.arange(-0.1, 0.1001, 0.005)
    out = {"candidates": 1e3 * candidates}
    for name, amplitude in [("slalom", 0.2), ("straight", 0.0)]:
        est, score = time_offset(*rates(rng, 60.0, amplitude), candidates)
        out[name] = {"score": score, "estimate": 1e3 * est}
    return out


FIGURES = {"excitation": excitation, "offset": offset}
