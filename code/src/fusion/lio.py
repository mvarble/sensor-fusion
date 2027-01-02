"""Lidar-inertial odometry: deskewing a sweep with an IMU, and what happens
when a filter treats a registration that copied the IMU's prediction as an
independent measurement."""

import numpy as np

from .inertial import exp_so3_batch
from .lie import exp_so3, log_so3, transform


# ANCHOR: imu-deskew
def integrate_sweep(gyro, accel, dt, velocity, gravity):
    """Integrate IMU samples over a sweep in the sensor frame at its start:
    ``velocity`` and ``gravity`` are expressed in that frame. Returns the
    sensor's pose, relative to the start, after each sample, with the start."""
    r, v, p = np.eye(3), np.asarray(velocity, float), np.zeros(3)
    poses = [np.eye(4)]
    for w, f in zip(gyro, accel):
        a = r @ f + gravity
        p = p + v * dt + 0.5 * a * dt**2
        v = v + a * dt
        r = r @ exp_so3_batch(w * dt)
        x = np.eye(4)
        x[:3, :3], x[:3, 3] = r, p
        poses.append(x)
    return np.array(poses)


def deskew_with_poses(points, times, t0, dt, poses, t_ref):
    """Move each point into the sensor frame at ``t_ref``, with the sensor's
    pose at each time interpolated between the integrated poses (the nearest
    earlier pose, moved by the fraction of the sample period elapsed)."""
    def pose_at(t):
        s = (t - t0) / dt
        k = int(np.clip(np.floor(s), 0, len(poses) - 2))
        a, b = poses[k], poses[k + 1]
        frac = s - k
        x = a.copy()
        x[:3, 3] = a[:3, 3] + frac * (b[:3, 3] - a[:3, 3])
        x[:3, :3] = a[:3, :3] @ exp_so3(frac * log_so3(a[:3, :3].T @ b[:3, :3]))
        return x
    reference_inv = np.linalg.inv(pose_at(t_ref))
    stamps, which = np.unique(times, return_inverse=True)
    out = np.empty_like(points)
    for k, t in enumerate(stamps):
        mask = which == k
        out[mask] = transform(reference_inv @ pose_at(t), points[mask])
    return out
# ANCHOR_END: imu-deskew


# ANCHOR: double-count
def fuse_along_track(accel_error, registrations, degenerate, dt, q, r, aware):
    """A one-dimensional filter along a road: position and velocity, predicted
    with an accelerometer whose error has density ``q``, and updated every step
    by a registration of variance ``r``. Where the geometry is ``degenerate``,
    the registration can only return the prediction it was started from; an
    ``aware`` filter then skips the update, and a naive one does not."""
    f = np.array([[1.0, dt], [0.0, 1.0]])
    qd = q**2 * np.array([[dt**3 / 3, dt**2 / 2], [dt**2 / 2, dt]])
    h = np.array([[1.0, 0.0]])
    truth, m, p = np.zeros(2), np.zeros(2), np.diag([r, 0.01])
    out = {"error": [], "std": []}
    for k in range(len(accel_error)):
        truth = f @ truth  # the car's true motion; the filter sees it through the accelerometer
        m = f @ m + np.array([0.5 * dt**2, dt]) * accel_error[k]
        p = f @ p @ f.T + qd
        z = m[0] + registrations[k] if degenerate[k] else truth[0] + registrations[k]
        if not (aware and degenerate[k]):
            s = h @ p @ h.T + r
            gain = p @ h.T / s
            m = m + (gain * (z - m[0])).ravel()
            p = p - gain @ h @ p
        out["error"].append(m[0] - truth[0])
        out["std"].append(np.sqrt(p[0, 0]))
    return {key: np.array(v) for key, v in out.items()}
# ANCHOR_END: double-count
