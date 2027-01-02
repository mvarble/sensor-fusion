"""Tracking many targets at once: track scores and sequential tests, ranked
assignments, multiple hypothesis tracking, and the Gaussian mixture PHD
filter, with the OSPA metric that compares sets of states.

Targets use the constant-velocity state ``(x, y, vx, vy)``.
"""

import heapq
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment

from .association import ekf_update, innovations

BIG = 1e9


# ANCHOR: score
def hit_score(d2, s, pd, clutter_density):
    """The log-likelihood ratio, target against clutter, of a detection with
    squared Mahalanobis distance ``d2`` and innovation covariance ``s``."""
    return np.log(pd / clutter_density) - 0.5 * d2 - 0.5 * np.linalg.slogdet(2 * np.pi * s)[1]


def miss_score(pd):
    """The log-likelihood ratio of a scan in which the track was not detected."""
    return np.log1p(-pd)


def sprt_thresholds(alpha, beta):
    """Wald's thresholds on the score: delete below the first, confirm above
    the second, for false confirmations ``alpha`` and lost targets ``beta``."""
    return np.log(beta / (1 - alpha)), np.log((1 - beta) / alpha)
# ANCHOR_END: score


# ANCHOR: partial
def partial_cost(cost, miss_cost):
    """The ``n x (m + n)`` matrix whose one-to-one assignments of rows are the
    partial injections from ``n`` tracks to ``m`` detections: column ``m + t``
    is track ``t``'s own column for a miss. Forbidden entries are ``BIG``."""
    n, m = cost.shape
    out = np.full((n, m + n), BIG)
    out[:, :m] = np.where(np.isfinite(cost), cost, BIG)
    out[np.arange(n), m + np.arange(n)] = miss_cost
    return out
# ANCHOR_END: partial


# ANCHOR: murty
def _solve(cost, forced, forbidden):
    """The best assignment of rows to columns under the constraints, or None."""
    c = cost.copy()
    for r, col in forbidden:
        c[r, col] = BIG
    for r, col in forced:
        keep = c[r, col]
        c[r, :] = BIG
        c[:, col] = BIG
        c[r, col] = keep
    rows, cols = linear_sum_assignment(c)
    total = c[rows, cols].sum()
    return (total, tuple(cols)) if total < BIG else None


def k_best(cost, k):
    """The ``k`` assignments of the rows of ``cost`` of least total cost, in
    increasing order, by Murty's partition of the solution space. Each is
    ``(total, cols)`` with ``cols[r]`` the column of row ``r``."""
    first = _solve(cost, (), ())
    if first is None:
        return []
    heap = [(first[0], first[1], (), ())]
    out = []
    while heap and len(out) < k:
        total, cols, forced, forbidden = heapq.heappop(heap)
        out.append((total, cols))
        # Partition what is left: the j-th child agrees with this solution on
        # its first j free rows and differs from it on the next.
        free = [r for r in range(len(cols)) if r not in {f[0] for f in forced}]
        for j, r in enumerate(free):
            child_forced = forced + tuple((q, cols[q]) for q in free[:j])
            child_forbidden = forbidden + ((r, cols[r]),)
            child = _solve(cost, child_forced, child_forbidden)
            if child is not None:
                heapq.heappush(heap, (child[0], child[1], child_forced, child_forbidden))
    return out
# ANCHOR_END: murty


# ANCHOR: mht
@dataclass
class Hypothesis:
    """A global hypothesis: a state for every track, its log-weight, and the
    detection given to each track at every scan (``-1`` for a miss)."""

    tracks: list
    log_weight: float = 0.0
    history: tuple = ()


def mht_step(hypotheses, z, f, q, h, r, pd, clutter_density, gate, k, window, branch=4):
    """One scan of hypothesis-oriented MHT with a fixed set of tracks: expand
    every hypothesis by its ``branch`` best assignments, keep the ``k`` best
    children, and commit to the best hypothesis's decisions of ``window``
    scans ago by pruning every hypothesis that disagrees with them."""
    children = []
    for hyp in hypotheses:
        tracks = [(f @ m, f @ p @ f.T + q) for m, p in hyp.tracks]
        innov = innovations(tracks, z, h, r)
        cost = np.array([np.where(d2 < gate, -2 * hit_score(d2, s, pd, clutter_density), np.inf) for _, s, d2, _ in innov])
        square = partial_cost(cost, -2 * miss_score(pd))
        for total, cols in k_best(square, branch):
            given = tuple(c if c < len(z) else -1 for c in cols)
            updated = [ekf_update(m, p, z[j], h, r) if j >= 0 else (m, p) for (m, p), j in zip(tracks, given)]
            children.append(Hypothesis(updated, hyp.log_weight - 0.5 * total, hyp.history + (given,)))
    children = sorted(children, key=lambda c: -c.log_weight)[:k]
    best = children[0]
    if len(best.history) > window:
        decided = best.history[-window - 1]
        children = [c for c in children if c.history[-window - 1] == decided]
    top = children[0].log_weight
    for c in children:
        c.log_weight -= top
    return children
# ANCHOR_END: mht


# ANCHOR: mixture
@dataclass
class Mixture:
    """A Gaussian mixture intensity: weights, means and covariances."""

    w: np.ndarray = field(default_factory=lambda: np.zeros(0))
    m: np.ndarray = field(default_factory=lambda: np.zeros((0, 4)))
    p: np.ndarray = field(default_factory=lambda: np.zeros((0, 4, 4)))

    def __add__(self, other):
        return Mixture(np.concatenate([self.w, other.w]), np.concatenate([self.m, other.m]), np.concatenate([self.p, other.p]))
# ANCHOR_END: mixture


# ANCHOR: phd
def phd_predict(d, f, q, ps, birth):
    """The predicted intensity: survivors moved by the model, plus births."""
    moved = Mixture(ps * d.w, d.m @ f.T, f @ d.p @ f.T + q)
    return moved + birth


def phd_update(d, z, hmat, r, pd, clutter_intensity):
    """The PHD corrector for a linear Gaussian sensor: the missed part of the
    intensity, plus one mixture per detection, normalised so that each
    detection is shared between clutter and the predicted targets."""
    s = hmat @ d.p @ hmat.T + r
    s_inv = np.linalg.inv(s)
    k = d.p @ hmat.T @ s_inv
    p_upd = d.p - k @ hmat @ d.p
    out = Mixture((1 - pd) * d.w, d.m, d.p)
    norm = np.sqrt(np.linalg.det(2 * np.pi * s))
    for zj in z:
        e = zj - d.m @ hmat.T
        d2 = np.einsum("ki,kij,kj->k", e, s_inv, e)
        w = pd * d.w * np.exp(-0.5 * d2) / norm
        w = w / (clutter_intensity + w.sum())
        out = out + Mixture(w, d.m + np.einsum("kij,kj->ki", k, e), p_upd)
    return out
# ANCHOR_END: phd


# ANCHOR: prune
def prune_and_merge(d, threshold=1e-4, distance=4.0, cap=100):
    """Drop components lighter than ``threshold``, merge each group of
    components within squared Mahalanobis ``distance`` of the heaviest, and
    keep at most ``cap`` of them."""
    keep = np.flatnonzero(d.w > threshold)
    w, m, p = d.w[keep], d.m[keep], d.p[keep]
    out_w, out_m, out_p = [], [], []
    left = np.ones(len(w), bool)
    while left.any() and len(out_w) < cap:
        i = np.flatnonzero(left)[np.argmax(w[left])]
        e = m - m[i]
        near = left & (np.einsum("ki,ij,kj->k", e, np.linalg.inv(p[i]), e) <= distance)
        wn = w[near].sum()
        mean = (w[near, None] * m[near]).sum(axis=0) / wn
        spread = m[near] - mean
        cov = (w[near, None, None] * (p[near] + np.einsum("ki,kj->kij", spread, spread))).sum(axis=0) / wn
        out_w.append(wn)
        out_m.append(mean)
        out_p.append(cov)
        left &= ~near
    return Mixture(np.array(out_w), np.array(out_m).reshape(-1, m.shape[1]), np.array(out_p).reshape(-1, m.shape[1], m.shape[1]))


def extract(d, threshold=0.5):
    """The state estimates: the mean of each component of weight over
    ``threshold``, repeated by its rounded weight."""
    return np.array([mean for w, mean in zip(d.w, d.m) if w > threshold for _ in range(max(1, round(w)))]).reshape(-1, d.m.shape[1])
# ANCHOR_END: prune


# ANCHOR: ospa
def ospa(x, y, c, order=2):
    """The optimal subpattern assignment distance between the sets of points
    ``x`` and ``y``, with cut-off ``c``."""
    if len(x) == 0 and len(y) == 0:
        return 0.0
    if len(x) > len(y):
        x, y = y, x
    if len(x) == 0:
        return float(c)
    dist = np.minimum(np.linalg.norm(x[:, None] - y[None], axis=2), c) ** order
    rows, cols = linear_sum_assignment(dist)
    total = dist[rows, cols].sum() + c**order * (len(y) - len(x))
    return float((total / len(y)) ** (1 / order))
# ANCHOR_END: ospa
