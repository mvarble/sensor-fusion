"""Tracking a single target: motion models, the Kalman filter steps that carry
them, and the interacting multiple model filter.

Targets move in the plane. The constant-velocity state is ``(x, y, vx, vy)``;
the turning state is ``(x, y, heading, speed, turn rate)``.
"""

from dataclasses import dataclass

import numpy as np
from scipy.linalg import expm


# ANCHOR: van-loan
def discretize(a, l, qc, dt):
    """The transition matrix and process noise covariance of
    ``dx = A x dt + L dbeta`` over a step ``dt`` (Van Loan)."""
    n = len(a)
    m = np.zeros((2 * n, 2 * n))
    m[:n, :n] = -a
    m[:n, n:] = l @ qc @ l.T
    m[n:, n:] = a.T
    e = expm(m * dt)
    phi = e[n:, n:].T
    return phi, phi @ e[:n, n:]
# ANCHOR_END: van-loan


# ANCHOR: cv
def constant_velocity(dt, q):
    """The planar constant-velocity model: white-noise acceleration of
    intensity ``q`` in each axis."""
    a = np.zeros((4, 4))
    a[0, 2] = a[1, 3] = 1.0
    l = np.zeros((4, 2))
    l[2, 0] = l[3, 1] = 1.0
    return discretize(a, l, q * np.eye(2), dt)
# ANCHOR_END: cv


# ANCHOR: ctrv
def ctrv(s, dt):
    """Constant turn rate and velocity: move along a circular arc for ``dt``."""
    x, y, psi, v, w = s
    if abs(w) > 1e-6:
        x += v / w * (np.sin(psi + w * dt) - np.sin(psi))
        y += v / w * (np.cos(psi) - np.cos(psi + w * dt))
    else:  # the limit of a straight line
        x += v * dt * np.cos(psi)
        y += v * dt * np.sin(psi)
    return np.array([x, y, psi + w * dt, v, w])


def ctrv_noise(s, dt, q_speed, q_turn):
    """The process noise of CTRV, from white noise of intensity ``q_speed``
    on the acceleration and ``q_turn`` on the turn rate's derivative,
    linearised about the state ``s``."""
    _, _, psi, v, _ = s
    a = np.zeros((5, 5))
    a[0, 2], a[0, 3] = -v * np.sin(psi), np.cos(psi)
    a[1, 2], a[1, 3] = v * np.cos(psi), np.sin(psi)
    a[2, 4] = 1.0
    l = np.zeros((5, 2))
    l[3, 0] = l[4, 1] = 1.0
    return discretize(a, l, np.diag([q_speed, q_turn]), dt)[1]
# ANCHOR_END: ctrv


def jacobian(f, s, eps=1e-6):
    """A central-difference Jacobian of ``f`` at ``s``."""
    cols = []
    for i in range(len(s)):
        d = np.zeros(len(s))
        d[i] = eps
        cols.append((f(s + d) - f(s - d)) / (2 * eps))
    return np.array(cols).T


# ANCHOR: steps
def predict(m, p, f, q):
    """The extended Kalman filter's prediction through ``f``, with process
    noise ``q``; for a linear model, pass ``f`` as its matrix."""
    if callable(f):
        jf = jacobian(f, m)
        return f(m), jf @ p @ jf.T + q
    return f @ m, f @ p @ f.T + q


def update(m, p, z, h, r):
    """The Kalman update by a linear measurement ``z = H x + v``, ``v ~ N(0, r)``.
    Returns the posterior, and the innovation's log-likelihood."""
    e = z - h @ m
    s = h @ p @ h.T + r
    k = np.linalg.solve(s, h @ p).T
    log_likelihood = -0.5 * (e @ np.linalg.solve(s, e) + np.linalg.slogdet(2 * np.pi * s)[1])
    return m + k @ e, p - k @ s @ k.T, log_likelihood
# ANCHOR_END: steps


POSITION_CV = np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0]])
POSITION_CTRV = np.array([[1.0, 0, 0, 0, 0], [0, 1.0, 0, 0, 0]])


# ANCHOR: imm-model
@dataclass
class Mode:
    """One model of an IMM bank, on the turning state: its transition and
    the intensities of its process noise."""

    name: str
    q_speed: float
    q_turn: float
    straight: bool = False  # hold the turn rate at zero

    def transition(self, s, dt):
        if self.straight:
            s = s.copy()
            s[4] = 0.0
        return ctrv(s, dt)

    def noise(self, s, dt):
        q = ctrv_noise(s, dt, self.q_speed, self.q_turn)
        if self.straight:  # no turn rate, and a small one kept possible
            q[4, :] = q[:, 4] = 0.0
            q[4, 4] = 1e-4
        return q
# ANCHOR_END: imm-model


# ANCHOR: imm
def imm_step(means, covs, probs, transition, modes, z, r, dt):
    """One cycle of the interacting multiple model filter (Blom and
    Bar-Shalom): mix, predict and update each mode, reweight the modes, and
    combine. ``transition[i, j]`` is the probability of switching from mode
    ``i`` to mode ``j``."""
    n = len(modes)
    # Mixing: each mode's filter starts from a blend of all the estimates.
    c = probs @ transition  # the predicted mode probabilities
    weights = transition * probs[:, None] / c[None, :]  # weights[i, j] = P(i then | j now)
    mixed_means, mixed_covs = [], []
    for j in range(n):
        mj = sum(weights[i, j] * means[i] for i in range(n))
        pj = sum(weights[i, j] * (covs[i] + np.outer(means[i] - mj, means[i] - mj)) for i in range(n))
        mixed_means.append(mj)
        mixed_covs.append(pj)
    # Mode-matched filtering.
    new_means, new_covs, logs = [], [], []
    for j, mode in enumerate(modes):
        f = lambda s, mode=mode: mode.transition(s, dt)
        m, p = predict(mixed_means[j], mixed_covs[j], f, mode.noise(mixed_means[j], dt))
        m, p, log_l = update(m, p, z, POSITION_CTRV, r)
        new_means.append(m)
        new_covs.append(p)
        logs.append(log_l)
    # Mode probabilities, by Bayes' formula.
    logs = np.array(logs) + np.log(c)
    probs = np.exp(logs - logs.max())
    probs /= probs.sum()
    # The combined estimate, for output only.
    mean = sum(probs[j] * new_means[j] for j in range(n))
    cov = sum(probs[j] * (new_covs[j] + np.outer(new_means[j] - mean, new_means[j] - mean)) for j in range(n))
    return new_means, new_covs, probs, mean, cov
# ANCHOR_END: imm


def manoeuvre(dt=0.1, speed=15.0, segments=((5.0, 0.0), (4.0, 0.4), (5.0, 0.0)), rng=None, sigma=0.5):
    """A target that drives straight, turns, and drives straight again:
    ``segments`` are ``(duration, turn rate)``. Returns the true turning
    states and noisy position measurements at each step."""
    rng = np.random.default_rng(0) if rng is None else rng
    s = np.array([0.0, 0.0, 0.0, speed, 0.0])
    states = []
    for duration, w in segments:
        for _ in range(int(round(duration / dt))):
            s[4] = w
            s = ctrv(s, dt)
            states.append(s.copy())
    states = np.array(states)
    return states, states[:, :2] + sigma * rng.standard_normal((len(states), 2))
