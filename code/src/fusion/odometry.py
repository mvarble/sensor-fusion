"""Lidar odometry: deskewing a sweep, a local map, and the registration loop.

A scan's points are timestamped across its sweep. The odometry estimates the
pose of the sensor at one instant of each sweep, a fraction ``reference`` of
the way through it, in a fixed odometry frame, and deskews every point to that
instant before registering it.
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial import cKDTree

from .lie import exp_se3, ominus, oplus, transform
from .registration import correspond, normals, point_jacobian, voxel_downsample


# ANCHOR: deskew
def deskew(points, times, t0, period, twist):
    """Express each point in the sensor frame at time ``t0``, assuming the
    sensor moved with the constant twist ``twist`` per ``period`` seconds:
    the pose at time ``t`` relative to ``t0`` is ``exp(s * twist)`` with
    ``s = (t - t0) / period``."""
    stamps, which = np.unique(times, return_inverse=True)
    out = np.empty_like(points)
    for k, t in enumerate(stamps):
        mask = which == k
        out[mask] = transform(exp_se3((t - t0) / period * twist), points[mask])
    return out
# ANCHOR_END: deskew


# ANCHOR: local-map
@dataclass
class LocalMap:
    """Recent deskewed points in the odometry frame, at most ``per_voxel`` in
    each cube of side ``voxel``, and none farther than ``radius`` from the
    sensor."""

    voxel: float = 1.0
    per_voxel: int = 10
    radius: float = 50.0
    points: np.ndarray = field(default_factory=lambda: np.empty((0, 3)))

    def add(self, points, origin):
        cloud = np.vstack([self.points, points])
        cloud = cloud[np.linalg.norm(cloud - origin, axis=1) < self.radius]
        keys = np.floor(cloud / self.voxel).astype(np.int64)
        _, cell = np.unique(keys, axis=0, return_inverse=True)
        cell = cell.ravel()
        order = np.argsort(cell, kind="stable")  # old points first within a cell
        rank = np.empty_like(order)
        starts = np.r_[0, np.flatnonzero(np.diff(cell[order])) + 1]
        counts = np.diff(np.r_[starts, len(order)])
        rank[order] = np.arange(len(order)) - np.repeat(starts, counts)
        self.points = cloud[rank < self.per_voxel]
# ANCHOR_END: local-map


# ANCHOR: register
def register(p, q, n, x0, max_distance, iterations=20, tolerance=1e-5):
    """Point-to-plane Gauss-Newton of the source ``p`` against the map points
    ``q`` with normals ``n``, from ``x0``."""
    tree = cKDTree(q)
    x = x0
    for _ in range(iterations):
        y = transform(x, p)
        i, j = correspond(tree, y, max_distance)
        e = np.einsum("ni,ni->n", n[j], y[i] - q[j])
        a = np.einsum("ni,nij->nj", n[j], point_jacobian(x, p[i]))
        delta = np.linalg.solve(a.T @ a + 1e-9 * np.eye(6), -a.T @ e)
        x = oplus(x, delta)
        if np.linalg.norm(delta) < tolerance:
            break
    return x
# ANCHOR_END: register


# ANCHOR: odometry
@dataclass
class LidarOdometry:
    """Scan-to-map lidar odometry with a constant-velocity motion model,
    in the manner of KISS-ICP, but with a point-to-plane cost."""

    period: float = 0.1
    voxel: float = 0.5
    deskewing: bool = True
    reference: float = 0.5  # deskew to the middle of the sweep
    sigma0: float = 2.0  # the initial correspondence scale, in metres
    range_max: float = 60.0
    map: LocalMap = field(default_factory=LocalMap)
    poses: list = field(default_factory=list)  # the pose at each sweep's reference time
    deviations: list = field(default_factory=list)

    def threshold(self):
        """Three times the root-mean-square deviation of the registration
        from the motion model so far: the adaptive correspondence distance."""
        if not self.deviations:
            return 3 * self.sigma0
        return 3 * np.sqrt(np.mean(np.square(self.deviations)))

    def step(self, points, times, t0):
        if not self.poses:  # the first sweep defines the odometry frame
            self.poses.append(np.eye(4))
            self.map.add(voxel_downsample(points, self.voxel), np.zeros(3))
            return self.poses[-1]
        last = self.poses[-1]
        twist = ominus(last, self.poses[-2]) if len(self.poses) > 1 else np.zeros(6)
        prediction = last @ exp_se3(twist)  # constant velocity
        if self.deskewing:
            t_ref = t0 + self.reference * self.period
            points = deskew(points, times, t_ref, self.period, twist)
        p = voxel_downsample(points, self.voxel)
        q = self.map.points
        x = register(p, q, normals(q), prediction, self.threshold())
        d = ominus(x, prediction)
        self.deviations.append(np.linalg.norm(d[:3]) + self.range_max * np.linalg.norm(d[3:]))
        self.poses.append(x)
        self.map.add(transform(x, p), x[:3, 3])
        return x
# ANCHOR_END: odometry
