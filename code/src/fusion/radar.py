"""An automotive radar in the plane: detections of range, azimuth and range
rate, and the sensor's own velocity estimated from the range rates of the
static world, with RANSAC to reject moving targets."""

import numpy as np


# ANCHOR: doppler
def range_rates(azimuth, velocity, target_velocity=None):
    """The range rates of detections at ``azimuth`` (sensor frame) for a sensor
    moving with ``velocity``; targets may move with ``target_velocity``."""
    u = np.column_stack([np.cos(azimuth), np.sin(azimuth)])
    relative = -velocity if target_velocity is None else target_velocity - velocity
    return np.einsum("ni,ni->n", u, np.broadcast_to(relative, u.shape))


def ego_velocity(azimuth, rate):
    """The least-squares sensor velocity if every detection is static."""
    u = np.column_stack([np.cos(azimuth), np.sin(azimuth)])
    return np.linalg.lstsq(-u, rate, rcond=None)[0]


def ego_velocity_ransac(azimuth, rate, threshold, rng, trials=50):
    """RANSAC: fit the velocity to random pairs of detections, keep the fit
    that most detections agree with to within ``threshold``, and refit by least
    squares on those. Returns the velocity and the inliers."""
    best = np.zeros(len(rate), bool)
    u = np.column_stack([np.cos(azimuth), np.sin(azimuth)])
    for _ in range(trials):
        pair = rng.choice(len(rate), 2, replace=False)
        if abs(np.linalg.det(u[pair])) < 0.05:
            continue  # nearly the same azimuth: the pair cannot fix two components
        v = np.linalg.solve(-u[pair], rate[pair])
        inliers = np.abs(rate + u @ v) < threshold
        if inliers.sum() > best.sum():
            best = inliers
    return ego_velocity(azimuth[best], rate[best]), best
# ANCHOR_END: doppler
