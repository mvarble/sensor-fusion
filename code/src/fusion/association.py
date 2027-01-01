"""Data association: gating, global nearest neighbour, and joint probabilistic
data association, for targets with the constant-velocity state
``(x, y, vx, vy)``."""

import itertools

import numpy as np
from scipy.optimize import linear_sum_assignment

from .tracking import jacobian


# ANCHOR: gate
def innovations(tracks, detections, h, r):
    """For each track ``(m, p)`` and detection ``z``, the innovation
    ``z - h(m)``, its covariance ``H p H^T + r`` and its squared Mahalanobis
    distance. ``h`` is a function of the state; its Jacobian is computed."""
    out = []
    for m, p in tracks:
        hm, jh = h(m), jacobian(h, m)
        s = jh @ p @ jh.T + r
        e = detections - hm
        d2 = np.einsum("ni,ij,nj->n", e, np.linalg.inv(s), e)
        out.append((e, s, d2, jh))
    return out


def cost_matrix(innov, gate):
    """The negative log-likelihood of each pairing, ``d2 + log det 2 pi S``,
    or infinity outside the gate ``d2 < gate``."""
    rows = []
    for _, s, d2, _ in innov:
        rows.append(np.where(d2 < gate, d2 + np.linalg.slogdet(2 * np.pi * s)[1], np.inf))
    return np.array(rows)
# ANCHOR_END: gate


# ANCHOR: gnn
def assign(cost, miss_cost):
    """Global nearest neighbour: the one-to-one assignment of tracks to
    detections of least total cost, where leaving a track unassigned costs
    ``miss_cost``. Returns a dict from track to detection."""
    n, m = cost.shape
    big = 1e12
    augmented = np.full((n + m, m + n), big)
    augmented[:n, :m] = np.where(np.isfinite(cost), cost, big)
    augmented[:n, m:] = np.where(np.eye(n) > 0, miss_cost, big)  # track i unassigned
    augmented[n:, :m] = np.where(np.eye(m) > 0, 0.0, big)  # detection j unused
    augmented[n:, m:] = 0.0
    rows, cols = linear_sum_assignment(augmented)
    return {i: j for i, j in zip(rows, cols) if i < n and j < m and augmented[i, j] < big}
# ANCHOR_END: gnn


# ANCHOR: jpda
def jpda_weights(innov, n_detections, pd, clutter_density, gate):
    """The probability ``beta[t, j]`` that detection ``j`` came from track
    ``t``, and ``beta[t, -1]`` that no detection did, by enumerating every
    joint association event in which each detection has at most one source
    and each track at most one detection."""
    n = len(innov)
    likelihood = np.zeros((n, n_detections))
    for t, (e, s, d2, _) in enumerate(innov):
        norm = np.sqrt(np.linalg.det(2 * np.pi * s))
        likelihood[t] = np.where(d2 < gate, pd * np.exp(-0.5 * d2) / norm, 0.0)
    beta = np.zeros((n, n_detections + 1))
    options = [[-1] + [j for j in range(n_detections) if likelihood[t, j] > 0] for t in range(n)]
    for event in itertools.product(*options):
        used = [j for j in event if j >= 0]
        if len(used) != len(set(used)):
            continue  # a detection claimed by two tracks
        weight = 1.0
        for t, j in enumerate(event):
            weight *= likelihood[t, j] / clutter_density if j >= 0 else (1 - pd)
        for t, j in enumerate(event):
            beta[t, j] += weight
    return beta / beta.sum(axis=1, keepdims=True)


def jpda_update(m, p, innov_t, beta_t, r):
    """The update of one track by all its gated detections at once, weighted
    by ``beta_t``, with the extra spread that the uncertain origin adds."""
    e, s, _, jh = innov_t
    k = p @ jh.T @ np.linalg.inv(s)
    weights = beta_t[:-1]
    combined = weights @ e
    spread = np.einsum("j,ji,jk->ik", weights, e, e) - np.outer(combined, combined)
    p_updated = p - k @ s @ k.T
    p_new = beta_t[-1] * p + (1 - beta_t[-1]) * p_updated + k @ spread @ k.T
    return m + k @ combined, p_new
# ANCHOR_END: jpda


def ekf_update(m, p, z, h, r):
    """The extended Kalman update by ``z = h(x) + v``, ``v ~ N(0, r)``."""
    jh = jacobian(h, m)
    s = jh @ p @ jh.T + r
    k = p @ jh.T @ np.linalg.inv(s)
    return m + k @ (z - h(m)), p - k @ s @ k.T
