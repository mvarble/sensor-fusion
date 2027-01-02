"""Calibration between two sensors on one rigid body: the extrinsic pose from
pairs of relative motions (hand-eye calibration), and the time offset between
two streams of angular rate."""

import numpy as np

from .lie import log_so3, pose


# ANCHOR: hand-eye-rotation
def hand_eye_rotation(ra, rb):
    """The rotation ``r`` minimising ``sum_i |alpha_i - r beta_i|^2``, where
    ``alpha_i`` and ``beta_i`` are the rotation vectors of the relative
    rotations ``ra[i]`` and ``rb[i]`` of the two sensors. Also returns the
    singular values of the cross-covariance, whose second tells whether the
    rotation axes span more than one direction."""
    alpha = np.array([log_so3(r) for r in ra])
    beta = np.array([log_so3(r) for r in rb])
    u, s, vt = np.linalg.svd(alpha.T @ beta)
    d = np.sign(np.linalg.det(u @ vt))
    return u @ np.diag([1.0, 1.0, d]) @ vt, s
# ANCHOR_END: hand-eye-rotation


# ANCHOR: hand-eye-translation
def hand_eye_translation(ra, ta, tb, r):
    """The translation ``t`` minimising ``sum_i |(ra_i - I) t - (r tb_i - ta_i)|^2``,
    and the singular values of the stacked ``ra_i - I``."""
    a = np.concatenate([rai - np.eye(3) for rai in ra])
    b = np.concatenate([r @ tbi - tai for tai, tbi in zip(ta, tb)])
    t = np.linalg.lstsq(a, b, rcond=None)[0]
    return t, np.linalg.svd(a, compute_uv=False)
# ANCHOR_END: hand-eye-translation


def hand_eye(ua, ub):
    """The pose ``x`` of sensor b in sensor a, from relative motions ``ua[i]``
    of a and ``ub[i]`` of b over the same intervals, so that ``ua x = x ub``."""
    ra, ta = [u[:3, :3] for u in ua], [u[:3, 3] for u in ua]
    rb, tb = [u[:3, :3] for u in ub], [u[:3, 3] for u in ub]
    r, _ = hand_eye_rotation(ra, rb)
    t, _ = hand_eye_translation(ra, ta, tb, r)
    return pose(r, t)


# ANCHOR: time-offset
def time_offset(ta, wa, tb, wb, candidates):
    """The offset ``d`` such that the stream b, stamped at ``tb``, is late by
    ``d``: its sample stamped ``s`` was measured at ``s - d``. Compares the norms
    of the angular rates, which do not depend on the rotation between the
    sensors, at each candidate offset, and refines the best by a parabola.
    Returns the offset and the correlation at each candidate."""
    na, nb = np.linalg.norm(wa, axis=1), np.linalg.norm(wb, axis=1)
    score = []
    for d in candidates:
        m = np.interp(ta + d, tb, nb, left=np.nan, right=np.nan)
        ok = ~np.isnan(m)
        score.append(np.corrcoef(na[ok], m[ok])[0, 1])
    score = np.array(score)
    k = int(np.clip(np.argmax(score), 1, len(candidates) - 2))
    y0, y1, y2 = score[k - 1 : k + 2]
    h = candidates[k + 1] - candidates[k]
    step = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) if y0 - 2 * y1 + y2 < 0 else 0.0
    return candidates[k] + step * h, score
# ANCHOR_END: time-offset
