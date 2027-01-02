"""The figures of the chapter on lidar-inertial odometry.

A car swerves down the street of the earlier chapters at 15 m/s, its heading
swinging by 0.15 rad once a second while a rough road pitches it at 3 Hz.
Its IMU follows the ADIS16470 datasheet, as in the chapter on inertial
sensing. Then a car drives through a tunnel, where the registration can only
return the position it was started from.
"""

import numpy as np

from fusion.inertial import G
from fusion.lie import exp_so3, log_so3, ominus, pose
from fusion.lio import deskew_with_poses, fuse_along_track, integrate_sweep
from fusion.odometry import deskew
from fusion.scene import Lidar, street

SPEED, PERIOD, IMU_DT = 15.0, 0.1, 0.005
ARW, VRW = np.deg2rad(0.34) / 60.0, 0.037 / 60.0
GRAVITY = np.array([0.0, 0.0, -G])


# ANCHOR: swerve
def swerve():
    """The pose of the sensor as a function of time."""
    grid = np.linspace(-0.5, 3.0, 35001)
    heading = 0.15 * np.sin(2 * np.pi * grid)
    x = np.concatenate([[0.0], np.cumsum(SPEED * np.cos(heading[:-1]) * np.diff(grid))]) - 20.0
    y = np.concatenate([[0.0], np.cumsum(SPEED * np.sin(heading[:-1]) * np.diff(grid))])

    def pose_at(t):
        r = exp_so3([0.0, 0.0, 0.15 * np.sin(2 * np.pi * t)]) @ exp_so3([0.0, 0.03 * np.sin(6 * np.pi * t), 0.0])
        return pose(r, [np.interp(t, grid, x), np.interp(t, grid, y), 1.8 + 0.02 * np.sin(6 * np.pi * t)])

    return pose_at
# ANCHOR_END: swerve


def imu_samples(pose_at, t0, n, rng):
    """IMU samples over ``n`` periods from ``t0``: the rate that turns the
    sensor from one sample's attitude to the next, and the specific force of
    the acceleration at the middle of the period, with noise."""
    gyro, accel = [], []
    for k in range(n):
        t = t0 + k * IMU_DT
        a, b = pose_at(t), pose_at(t + IMU_DT)
        gyro.append(log_so3(a[:3, :3].T @ b[:3, :3]) / IMU_DT)
        h = 1e-3
        mid = t + IMU_DT / 2
        acc = (pose_at(mid + h)[:3, 3] - 2 * pose_at(mid)[:3, 3] + pose_at(mid - h)[:3, 3]) / h**2
        accel.append(a[:3, :3].T @ (acc - GRAVITY))
    gyro = np.array(gyro) + ARW / np.sqrt(IMU_DT) * rng.standard_normal((n, 3))
    accel = np.array(accel) + VRW / np.sqrt(IMU_DT) * rng.standard_normal((n, 3))
    return gyro, accel


# ANCHOR: deskew-compare
def deskew_errors(sweeps=20):
    """For each sweep, the RMS distance of the deskewed points from where
    exact deskewing puts them: without deskewing, with the constant twist of
    the previous sweep, and with the IMU, whose integration starts from a
    velocity wrong by 0.1 m/s per axis and a gravity direction wrong by 0.5°."""
    pose_at = swerve()
    scene = street(length=200.0)
    lidar = Lidar()
    rng = np.random.default_rng(11)
    out = {"time": [], "none": [], "constant twist": [], "IMU": []}
    n = int(round(PERIOD / IMU_DT))
    for k in range(sweeps):
        t0 = k * PERIOD
        t_ref = t0 + PERIOD / 2
        points, times = lidar.scan(scene, pose_at, t0, rng)
        exact_poses = np.array([np.linalg.inv(pose_at(t0)) @ pose_at(t0 + i * IMU_DT) for i in range(n + 1)])
        exact = deskew_with_poses(points, times, t0, IMU_DT, exact_poses, t_ref)
        rms = lambda q: np.sqrt(np.mean(np.sum((q - exact) ** 2, axis=1)))
        twist = ominus(pose_at(t_ref), pose_at(t_ref - PERIOD))  # the true motion of the last sweep
        gyro, accel = imu_samples(pose_at, t0, n, rng)
        r0 = pose_at(t0)[:3, :3]
        v0 = r0.T @ (pose_at(t0 + 1e-4)[:3, 3] - pose_at(t0 - 1e-4)[:3, 3]) / 2e-4
        tilt = exp_so3(np.deg2rad(0.5) * np.array([1.0, 0.0, 0.0]))
        imu_poses = integrate_sweep(gyro, accel, IMU_DT, v0 + 0.1 * rng.standard_normal(3), tilt @ r0.T @ GRAVITY)
        out["time"].append(t_ref)
        out["none"].append(rms(points))
        out["constant twist"].append(rms(deskew(points, times, t_ref, PERIOD, twist)))
        out["IMU"].append(rms(deskew_with_poses(points, times, t0, IMU_DT, imu_poses, t_ref)))
    return {k: np.array(v) for k, v in out.items()}
# ANCHOR_END: deskew-compare


# ANCHOR: tunnel-run
def tunnel(seconds=60.0, dt=0.1):
    """A drive of a minute whose middle thirty seconds are in a tunnel, with
    an accelerometer error of density 0.05 m/s^2/sqrt(Hz) along the road and
    registrations of 5 cm. Errors and claimed standard deviations of the naive
    and the aware filter."""
    rng = np.random.default_rng(2)
    n = int(seconds / dt)
    t = dt * np.arange(1, n + 1)
    degenerate = (t > 15) & (t <= 45)
    q, r = 0.05, 0.05**2
    accel = q / np.sqrt(dt) * rng.standard_normal(n)
    reg = np.sqrt(r) * rng.standard_normal(n)
    out = {"time": t, "tunnel": [15.0, 45.0]}
    for name, aware in (("naive", False), ("aware", True)):
        out[name] = fuse_along_track(accel, reg, degenerate, dt, q, r, aware)
    return out
# ANCHOR_END: tunnel-run


FIGURES = {"deskew": deskew_errors, "tunnel": tunnel}
