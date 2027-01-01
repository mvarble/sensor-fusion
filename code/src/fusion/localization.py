"""Localization in a prior map: registration as a measurement, its information
and degeneracy, a pose filter on SE(3), and Monte Carlo localization in the
plane."""

from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from .lie import exp_so3, hat, ominus, oplus, pose, transform
from .registration import correspond, point_jacobian


# ANCHOR: information
def registration_information(x, p, q, n, max_distance, sigma):
    """The Gauss-Newton matrix of the point-to-plane cost at ``x``, divided by
    the variance ``sigma**2`` of a point's distance to its plane: the
    information about a right increment that the registration claims."""
    i, j = correspond(cKDTree(q), transform(x, p), max_distance)
    a = np.einsum("ni,nij->nj", n[j], point_jacobian(x, p[i]))
    return a.T @ a / sigma**2
# ANCHOR_END: information


# ANCHOR: degeneracy
def _scaled(h, length):
    """The information in units where a rotation by theta counts as a
    displacement of ``length * theta``: metres throughout."""
    s = np.diag([1.0, 1.0, 1.0, 1.0 / length, 1.0 / length, 1.0 / length])
    return s @ h @ s, s


def weak_directions(h, threshold, length=10.0):
    """The eigenvalues of the information ``h``, with rotations scaled by
    ``length``, in increasing order, and the directions (as increments
    ``(rho, theta)``) whose eigenvalues fall below ``threshold``."""
    hs, s = _scaled(h, length)
    values, vectors = np.linalg.eigh(hs)
    weak = s @ vectors[:, values < threshold]
    return values, weak / np.linalg.norm(weak, axis=0)


def remap(delta, h, threshold, length=10.0):
    """Zhang, Kaess and Singh's solution remapping: keep the part of the step
    ``delta`` that lies in the well-determined eigenspace of ``h``."""
    hs, s = _scaled(h, length)
    values, vectors = np.linalg.eigh(hs)
    strong = vectors[:, values >= threshold]
    d = np.linalg.solve(s, delta)  # the step in the scaled units
    return s @ strong @ (strong.T @ d)
# ANCHOR_END: degeneracy


# ANCHOR: adjoint
def adjoint(x):
    """The adjoint of the pose ``x`` on twists ``(rho, theta)``."""
    r, t = x[:3, :3], x[:3, 3]
    a = np.zeros((6, 6))
    a[:3, :3] = r
    a[:3, 3:] = hat(t) @ r
    a[3:, 3:] = r
    return a
# ANCHOR_END: adjoint


# ANCHOR: pose-filter
@dataclass
class PoseFilter:
    """A Kalman filter on SE(3) with a right error: the pose is ``x (+) e`` with
    ``e ~ N(0, p)``. Odometry increments drive the prediction, and registered
    poses, with their covariances, are the measurements."""

    x: np.ndarray
    p: np.ndarray

    def predict(self, u, q):
        """Compose with the odometry increment ``u``, whose error has covariance ``q``."""
        a = adjoint(np.linalg.inv(u))
        self.x = self.x @ u
        self.p = a @ self.p @ a.T + q

    def update(self, z, r):
        """Fuse a measured pose ``z = x (+) v`` with ``v ~ N(0, r)``, to first order."""
        y = ominus(z, self.x)  # the innovation, in the tangent space at x
        s = self.p + r
        k = self.p @ np.linalg.inv(s)
        self.x = oplus(self.x, k @ y)
        self.p = (np.eye(6) - k) @ self.p
        return y, s
# ANCHOR_END: pose-filter


# ANCHOR: likelihood-field
@dataclass
class LikelihoodField:
    """The distance from each cell of a planar grid to the nearest point of
    the map, computed once, so that a beam's likelihood is a lookup."""

    origin: np.ndarray
    resolution: float
    distance: np.ndarray

    @classmethod
    def build(cls, points, lo, hi, resolution=0.2):
        nx, ny = np.ceil((np.asarray(hi) - lo) / resolution).astype(int)
        gx, gy = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
        centres = np.asarray(lo) + resolution * (np.stack([gx, gy], axis=-1) + 0.5)
        d, _ = cKDTree(points).query(centres.reshape(-1, 2))
        return cls(np.asarray(lo, float), resolution, d.reshape(nx, ny))

    def lookup(self, xy):
        ij = np.floor((xy - self.origin) / self.resolution).astype(int)
        inside = np.all((ij >= 0) & (ij < self.distance.shape), axis=-1)
        ij = np.clip(ij, 0, np.array(self.distance.shape) - 1)
        return np.where(inside, self.distance[ij[..., 0], ij[..., 1]], np.inf)
# ANCHOR_END: likelihood-field


# ANCHOR: mcl
def mcl_step(particles, weights, u, scan, field, rng, motion_noise, sigma=0.3, z_random=0.05):
    """One step of Monte Carlo localization in the plane. ``particles`` are
    rows ``(x, y, heading)``, ``u`` the odometry increment ``(dx, dy, dheading)``
    in the body frame, and ``scan`` the planar points of one scan in the body
    frame. Returns the new particles and weights, resampled when the
    effective sample size falls below half the number of particles."""
    m = len(particles)
    # Propagate each particle through the noisy odometry.
    du = u + rng.standard_normal((m, 3)) * motion_noise
    c, s = np.cos(particles[:, 2]), np.sin(particles[:, 2])
    particles = particles + np.stack(
        [c * du[:, 0] - s * du[:, 1], s * du[:, 0] + c * du[:, 1], du[:, 2]], axis=1
    )
    # Weight by the likelihood field: each beam's endpoint, placed by the
    # particle, is scored by its distance to the map.
    c, s = np.cos(particles[:, 2]), np.sin(particles[:, 2])
    ends = np.stack(
        [
            particles[:, None, 0] + c[:, None] * scan[:, 0] - s[:, None] * scan[:, 1],
            particles[:, None, 1] + s[:, None] * scan[:, 0] + c[:, None] * scan[:, 1],
        ],
        axis=-1,
    )
    d = field.lookup(ends)
    beam = (1 - z_random) * np.exp(-0.5 * (d / sigma) ** 2) + z_random
    log_w = np.log(weights) + np.log(beam).sum(axis=1)
    weights = np.exp(log_w - log_w.max())
    weights /= weights.sum()
    # Resample, systematically, when the weights have degenerated.
    if 1.0 / np.sum(weights**2) < m / 2:
        positions = (rng.random() + np.arange(m)) / m
        index = np.minimum(np.searchsorted(np.cumsum(weights), positions), m - 1)
        particles, weights = particles[index], np.full(m, 1.0 / m)
    return particles, weights
# ANCHOR_END: mcl


def planar_pose(x):
    """The ``(x, y, heading)`` of a pose whose rotation is about the vertical."""
    return np.array([x[0, 3], x[1, 3], np.arctan2(x[1, 0], x[0, 0])])


def from_planar(v, height=1.8):
    return pose(exp_so3([0.0, 0.0, v[2]]), [v[0], v[1], height])
