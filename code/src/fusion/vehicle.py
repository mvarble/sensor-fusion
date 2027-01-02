"""A car in the plane: a filter that integrates a yaw-rate gyro and wheel
speed and is corrected by satellite positions, estimating the wheel speed's
scale factor and the gyro's bias, with a zero-angular-rate update when the
car stands still.

The state is ``(x, y, psi, s, b)``: position, heading, the scale factor by
which the measured wheel speed must be multiplied, and the gyro bias.
"""

import numpy as np


# ANCHOR: predict
def predict(m, p, omega, speed, dt, q):
    """Propagate the estimate through one step of the motion
    ``d(x, y)/dt = s * speed * (cos psi, sin psi)``, ``d psi/dt = omega - b``,
    with the measured yaw rate ``omega`` and wheel speed ``speed``. ``q`` holds
    the densities of the gyro noise, the wheel speed noise, and the random
    walks of the scale factor and the bias."""
    x, y, psi, s, b = m
    v = s * speed
    m = np.array([x + v * dt * np.cos(psi), y + v * dt * np.sin(psi), psi + (omega - b) * dt, s, b])
    f = np.eye(5)
    f[0, 2], f[0, 3] = -v * dt * np.sin(psi), speed * dt * np.cos(psi)
    f[1, 2], f[1, 3] = v * dt * np.cos(psi), speed * dt * np.sin(psi)
    f[2, 4] = -dt
    gyro, wheel, scale_walk, bias_walk = q
    l = np.zeros((5, 4))  # how each noise enters the state
    l[0, 1], l[1, 1] = s * dt * np.cos(psi), s * dt * np.sin(psi)
    l[2, 0], l[3, 2], l[4, 3] = dt, 1.0, 1.0
    qd = np.diag([gyro**2 / dt, wheel**2 / dt, scale_walk**2 * dt, bias_walk**2 * dt])
    return m, f @ p @ f.T + l @ qd @ l.T
# ANCHOR_END: predict


# ANCHOR: update
def update(m, p, z, h, r):
    """The Kalman update by a linear measurement ``z = h x + noise``."""
    s = h @ p @ h.T + r
    k = p @ h.T @ np.linalg.inv(s)
    m = m + k @ (z - h @ m)
    i_kh = np.eye(len(m)) - k @ h
    return m, i_kh @ p @ i_kh.T + k @ r @ k.T  # the Joseph form, for symmetry


GNSS = np.array([[1.0, 0, 0, 0, 0], [0, 1.0, 0, 0, 0]])
ZARU = np.array([[0, 0, 0, 0, 1.0]])  # at rest, the gyro measures its bias
# ANCHOR_END: update


# ANCHOR: observability
def observability_rank(speed, psi, s, omega, tol=1e-9):
    """The rank of the local observability matrix of the position measurement
    at a state, from the measurement and its first two time derivatives,
    holding the wheel speed and the true yaw rate ``omega`` constant."""
    c, n = np.cos(psi), np.sin(psi)
    rows = [
        [1, 0, 0, 0, 0],
        [0, 1, 0, 0, 0],
        [0, 0, -s * speed * n, speed * c, 0],  # d/dt x = s v cos psi
        [0, 0, s * speed * c, speed * n, 0],  # d/dt y = s v sin psi
        [0, 0, -s * speed * c * omega, -speed * n * omega, s * speed * n],  # d2/dt2 x
        [0, 0, -s * speed * n * omega, speed * c * omega, -s * speed * c],  # d2/dt2 y
    ]
    return np.linalg.matrix_rank(np.array(rows, float), tol)
# ANCHOR_END: observability
