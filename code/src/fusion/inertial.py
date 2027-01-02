"""Inertial sensing: the Allan deviation of a rate signal, a simulated
inertial measurement unit, and strapdown integration in a local level frame.

The local frame is east-north-up, in which gravity is ``(0, 0, -G)``. An
accelerometer measures the specific force ``f = r^T (a - g)``, which for a unit
at rest and level is ``(0, 0, G)``.
"""

import numpy as np

G = 9.80665
GRAVITY = np.array([0.0, 0.0, -G])


# ANCHOR: allan
def allan_deviation(rate, dt, taus):
    """The overlapping Allan deviation of samples ``rate`` taken every ``dt``,
    at the averaging times ``taus`` (rounded to whole numbers of samples)."""
    angle = np.concatenate([[0.0], np.cumsum(rate) * dt])  # the integral of the rate
    out = []
    for tau in taus:
        m = int(round(tau / dt))
        d = angle[2 * m :] - 2 * angle[m:-m] + angle[: -2 * m]
        out.append(np.sqrt(np.mean(d**2) / (2 * (m * dt) ** 2)))
    return np.array(out)
# ANCHOR_END: allan


# ANCHOR: noise
def rate_noise(n, dt, rng, white, random_walk=0.0, markov=0.0, correlation_time=1.0):
    """``n`` samples of a sensor's error: white noise of density ``white``
    (units per square-root second), a random walk of density ``random_walk``,
    and a first-order Gauss-Markov process of standard deviation ``markov``
    and the given correlation time."""
    out = white / np.sqrt(dt) * rng.standard_normal(n)
    out += random_walk * np.sqrt(dt) * np.cumsum(rng.standard_normal(n))
    if markov > 0:
        phi = np.exp(-dt / correlation_time)
        drive = markov * np.sqrt(1 - phi**2) * rng.standard_normal(n)
        state, gm = markov * rng.standard_normal(), np.empty(n)
        for k in range(n):
            state = phi * state + drive[k]
            gm[k] = state
        out += gm
    return out
# ANCHOR_END: noise


def exp_so3_batch(theta):
    """Rodrigues' formula for a stack of rotation vectors ``(..., 3)``."""
    angle = np.linalg.norm(theta, axis=-1)[..., None, None]
    k = np.zeros(theta.shape[:-1] + (3, 3))
    k[..., 0, 1], k[..., 0, 2], k[..., 1, 2] = -theta[..., 2], theta[..., 1], -theta[..., 0]
    k = k - np.swapaxes(k, -1, -2)
    small = angle < 1e-8
    safe = np.where(small, 1.0, angle)
    a = np.where(small, 1.0, np.sin(safe) / safe)
    b = np.where(small, 0.5, (1 - np.cos(safe)) / safe**2)
    return np.eye(3) + a * k + b * k @ k


# ANCHOR: strapdown
def strapdown(r, v, p, gyro, accel, dt):
    """One step of strapdown integration in the local level frame, for a stack
    of states: rotate by the measured rate, then move with the measured
    specific force, rotated into the local frame, plus gravity."""
    a = np.einsum("...ij,...j->...i", r, accel) + GRAVITY
    p = p + v * dt + 0.5 * a * dt**2
    v = v + a * dt
    r = r @ exp_so3_batch(gyro * dt)
    return r, v, p
# ANCHOR_END: strapdown
