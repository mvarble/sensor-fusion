"""Point-set registration: closed-form alignment, ICP and its variants, NDT.

Every function takes the source points ``p`` (rows, in the source frame), the
target points ``q`` (rows, in the target frame) and an initial pose ``x0`` of
the source frame in the target frame, and returns the pose that aligns them.
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.spatial import cKDTree

from .lie import log_se3, oplus, pose, transform


# ANCHOR: align
def align(p, q, w=None):
    """The pose ``x`` minimising ``sum_i w_i |x p_i - q_i|^2`` (Kabsch, Umeyama)."""
    w = np.ones(len(p)) if w is None else np.asarray(w, dtype=float)
    w = w / w.sum()
    p_bar, q_bar = w @ p, w @ q
    m = (q - q_bar).T @ (w[:, None] * (p - p_bar))  # sum_i w_i q'_i p'_i^T
    u, _, vt = np.linalg.svd(m)
    d = np.sign(np.linalg.det(u @ vt))
    r = u @ np.diag([1.0, 1.0, d]) @ vt
    return pose(r, q_bar - r @ p_bar)
# ANCHOR_END: align


@dataclass
class Result:
    """A registration's answer, and how it got there."""

    x: np.ndarray
    iterations: int
    history: list = field(default_factory=list)  # the pose after each iteration
    converged: bool = False


# ANCHOR: voxel
def voxel_downsample(points, size):
    """One point per occupied cube of side ``size``: the mean of those in it."""
    keys = np.floor(points / size).astype(np.int64)
    _, cell, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    sums = np.zeros((len(counts), 3))
    np.add.at(sums, cell.ravel(), points)
    return sums / counts[:, None]
# ANCHOR_END: voxel


# ANCHOR: correspond
def correspond(tree, y, max_distance):
    """The nearest target point to each transformed source point ``y_i``,
    keeping only the pairs closer than ``max_distance``."""
    distance, j = tree.query(y, distance_upper_bound=max_distance)
    i = np.flatnonzero(np.isfinite(distance))
    return i, j[i]
# ANCHOR_END: correspond


def _small(delta, tolerance):
    return np.linalg.norm(delta[:3]) < tolerance and np.linalg.norm(delta[3:]) < tolerance


# ANCHOR: icp
def icp(p, q, x0, max_distance=1.0, iterations=50, tolerance=1e-6):
    """Point-to-point ICP (Besl and McKay)."""
    tree = cKDTree(q)
    x = x0.copy()
    result = Result(x, 0, [x.copy()])
    for k in range(iterations):
        i, j = correspond(tree, transform(x, p), max_distance)
        x_new = align(p[i], q[j])
        delta = log_se3(np.linalg.inv(x) @ x_new)
        x = x_new
        result.history.append(x.copy())
        if _small(delta, tolerance):
            result.converged = True
            break
    result.x, result.iterations = x, k + 1
    return result
# ANCHOR_END: icp


# ANCHOR: local-shape
def local_shape(q, neighbours=10):
    """The covariance of each target point's nearest neighbours, and its
    eigenvectors, smallest eigenvalue first: the first is the surface normal."""
    tree = cKDTree(q)
    _, idx = tree.query(q, k=neighbours)
    nbrs = q[idx]  # (n, k, 3)
    centred = nbrs - nbrs.mean(axis=1, keepdims=True)
    cov = np.einsum("nki,nkj->nij", centred, centred) / neighbours
    values, vectors = np.linalg.eigh(cov)  # ascending
    return cov, values, vectors


def normals(q, neighbours=10):
    """A unit normal at each target point."""
    _, _, vectors = local_shape(q, neighbours)
    return vectors[:, :, 0]
# ANCHOR_END: local-shape


# ANCHOR: point-jacobian
def point_jacobian(x, p):
    """The Jacobians of ``tau -> (x (+) tau) p_i`` at ``tau = 0``, one 3x6
    block per point: ``[R, -R hat(p_i)]``."""
    r = x[:3, :3]
    hats = np.zeros((len(p), 3, 3))
    hats[:, 0, 1], hats[:, 0, 2], hats[:, 1, 2] = -p[:, 2], p[:, 1], -p[:, 0]
    hats -= hats.transpose(0, 2, 1)
    rp = np.einsum("ij,njk->nik", r, hats)
    return np.concatenate([np.broadcast_to(r, (len(p), 3, 3)), -rp], axis=2)
# ANCHOR_END: point-jacobian


# ANCHOR: point-to-plane
def point_to_plane(p, q, n, x0, max_distance=1.0, iterations=50, tolerance=1e-6):
    """Point-to-plane ICP (Chen and Medioni), by Gauss-Newton on SE(3)."""
    tree = cKDTree(q)
    x = x0.copy()
    result = Result(x, 0, [x.copy()])
    for k in range(iterations):
        y = transform(x, p)
        i, j = correspond(tree, y, max_distance)
        e = np.einsum("ni,ni->n", n[j], y[i] - q[j])  # signed distances
        jac = np.einsum("ni,nij->nj", n[j], point_jacobian(x, p[i]))  # (m, 6)
        delta = np.linalg.solve(jac.T @ jac, -jac.T @ e)
        x = oplus(x, delta)
        result.history.append(x.copy())
        if _small(delta, tolerance):
            result.converged = True
            break
    result.x, result.iterations = x, k + 1
    return result
# ANCHOR_END: point-to-plane


# ANCHOR: gicp-covariance
def plane_covariances(points, neighbours=10, epsilon=1e-3):
    """Each point's covariance as a thin disc in its local surface:
    variance ``epsilon`` along the normal and 1 in the plane."""
    _, _, vectors = local_shape(points, neighbours)
    flat = np.array([epsilon, 1.0, 1.0])
    return np.einsum("nij,j,nkj->nik", vectors, flat, vectors)
# ANCHOR_END: gicp-covariance


# ANCHOR: gicp
def gicp(p, q, x0, cp=None, cq=None, max_distance=1.0, iterations=50, tolerance=1e-6):
    """Generalized ICP (Segal, Haehnel and Thrun): each pair's residual is
    weighted by the inverse of ``cq_j + R cp_i R^T``."""
    cp = plane_covariances(p) if cp is None else cp
    cq = plane_covariances(q) if cq is None else cq
    tree = cKDTree(q)
    x = x0.copy()
    result = Result(x, 0, [x.copy()])
    for k in range(iterations):
        r = x[:3, :3]
        y = transform(x, p)
        i, j = correspond(tree, y, max_distance)
        cov = cq[j] + np.einsum("ij,njk,lk->nil", r, cp[i], r)
        info = np.linalg.inv(cov)  # (m, 3, 3)
        e = q[j] - y[i]
        jac = -point_jacobian(x, p[i])  # de/dtau, (m, 3, 6)
        h = np.einsum("nji,njk,nkl->il", jac, info, jac)
        g = np.einsum("nji,njk,nk->i", jac, info, e)
        delta = np.linalg.solve(h, -g)
        x = oplus(x, delta)
        result.history.append(x.copy())
        if _small(delta, tolerance):
            result.converged = True
            break
    result.x, result.iterations = x, k + 1
    return result
# ANCHOR_END: gicp


# ANCHOR: ndt-grid
@dataclass
class NdtGrid:
    """The target as a grid of Gaussians, one per occupied cube of side ``size``."""

    size: float
    means: dict
    infos: dict  # inverse covariances

    @classmethod
    def build(cls, q, size=2.0, min_points=6):
        keys = np.floor(q / size).astype(int)
        order = np.lexsort(keys.T)
        keys, q = keys[order], q[order]
        cuts = np.flatnonzero(np.any(np.diff(keys, axis=0), axis=1)) + 1
        means, infos = {}, {}
        for cell, pts in zip(np.split(keys, cuts), np.split(q, cuts)):
            if len(pts) < min_points:
                continue
            cov = np.cov(pts.T)
            values, vectors = np.linalg.eigh(cov)
            values = np.maximum(values, 1e-2 * values[-1])  # keep it invertible
            key = tuple(cell[0])
            means[key] = pts.mean(axis=0)
            infos[key] = vectors @ np.diag(1.0 / values) @ vectors.T
        return cls(size, means, infos)

    def lookup(self, y):
        """The mean and information of the cell containing each point, and
        which points fell in an occupied cell."""
        keys = [tuple(k) for k in np.floor(y / self.size).astype(int)]
        hit = np.array([k in self.means for k in keys], dtype=bool)
        cells = [k for k, h in zip(keys, hit) if h]
        mu = np.array([self.means[k] for k in cells]).reshape(-1, 3)
        info = np.array([self.infos[k] for k in cells]).reshape(-1, 3, 3)
        return mu, info, hit
# ANCHOR_END: ndt-grid


# ANCHOR: ndt
def ndt(p, grid, x0, iterations=50, tolerance=1e-6, gate=9.0):
    """NDT (Biber and Strasser; Magnusson): Gauss-Newton on the negative
    log-likelihood of the source points under the cells' Gaussians, ignoring
    points whose squared Mahalanobis distance exceeds ``gate``."""
    x = x0.copy()
    result = Result(x, 0, [x.copy()])
    for k in range(iterations):
        y = transform(x, p)
        mu, info, hit = grid.lookup(y)
        e = y[hit] - mu
        m2 = np.einsum("ni,nij,nj->n", e, info, e)
        keep = m2 < gate
        e, info = e[keep], info[keep]
        jac = point_jacobian(x, p[hit][keep])
        h = np.einsum("nji,njk,nkl->il", jac, info, jac)
        g = np.einsum("nji,njk,nk->i", jac, info, e)
        delta = np.linalg.solve(h, -g)
        x = oplus(x, delta)
        result.history.append(x.copy())
        if _small(delta, tolerance):
            result.converged = True
            break
    result.x, result.iterations = x, k + 1
    return result
# ANCHOR_END: ndt
