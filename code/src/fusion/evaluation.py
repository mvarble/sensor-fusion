"""Evaluating a trajectory against a reference: absolute and relative errors,
errors in the vehicle's own frame, and the normalized error squared."""

import numpy as np

from .registration import align


# ANCHOR: ate
def ate(estimate, truth, aligned=True):
    """The absolute trajectory error: the root-mean-square distance between
    the estimated and true positions (rows), after the rigid alignment that
    minimizes it if ``aligned``, else as they are."""
    if aligned:
        x = align(estimate, truth)
        estimate = estimate @ x[:3, :3].T + x[:3, 3]
    return float(np.sqrt(np.mean(np.sum((estimate - truth) ** 2, axis=1))))
# ANCHOR_END: ate


# ANCHOR: rpe
def rpe(est_poses, true_poses, distance):
    """The relative pose errors over segments of ``distance`` metres of
    travel: for each start ``i``, the first ``j`` at least ``distance``
    further along the true path, and the translation of
    ``(true_i^-1 true_j)^-1 (est_i^-1 est_j)``. Returns the norms."""
    p = true_poses[:, :3, 3]
    travelled = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    ends = np.searchsorted(travelled, travelled + distance)
    out = []
    for i, j in enumerate(ends):
        if j >= len(p):
            break
        du_true = np.linalg.inv(true_poses[i]) @ true_poses[j]
        du_est = np.linalg.inv(est_poses[i]) @ est_poses[j]
        out.append(np.linalg.norm((np.linalg.inv(du_true) @ du_est)[:3, 3]))
    return np.array(out)
# ANCHOR_END: rpe


# ANCHOR: body-errors
def body_errors(est_positions, true_poses):
    """The position errors resolved in the true vehicle frame: longitudinal,
    lateral and vertical."""
    e = est_positions - true_poses[:, :3, 3]
    return np.einsum("kji,kj->ki", true_poses[:, :3, :3], e)
# ANCHOR_END: body-errors
