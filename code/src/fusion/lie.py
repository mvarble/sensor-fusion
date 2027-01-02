"""Rotations and poses: SO(3) and SE(3) as 3x3 and 4x4 arrays.

The conventions are those of the companion volume *State Estimation*: a twist
is ``tau = (rho, theta)``, translation first, and increments compose on the
right, ``x (+) tau = x @ exp(tau)``.
"""

import numpy as np

_EPS = 1e-9


# ANCHOR: hat
def hat(v):
    """The skew-symmetric matrix of ``v``, so that ``hat(v) @ u == cross(v, u)``."""
    x, y, z = v
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])


def vee(a):
    """The inverse of ``hat``."""
    return np.array([a[2, 1], a[0, 2], a[1, 0]])
# ANCHOR_END: hat


# ANCHOR: so3
def exp_so3(theta):
    """Rodrigues' formula: the rotation by angle ``|theta|`` about ``theta``."""
    angle = np.linalg.norm(theta)
    k = hat(theta)
    if angle < _EPS:
        return np.eye(3) + k + 0.5 * k @ k
    return (
        np.eye(3)
        + np.sin(angle) / angle * k
        + (1.0 - np.cos(angle)) / angle**2 * k @ k
    )


def log_so3(r):
    """The rotation vector of ``r``, for rotations by angles below pi."""
    cos = np.clip(0.5 * (np.trace(r) - 1.0), -1.0, 1.0)
    angle = np.arccos(cos)
    w = vee(r - r.T)
    if angle < 1e-6:
        return 0.5 * w
    return angle / (2.0 * np.sin(angle)) * w
# ANCHOR_END: so3


def _v_matrix(theta):
    """The block V(theta) of exp on SE(3): exp(tau) = [[r, V rho], [0, 1]]."""
    angle = np.linalg.norm(theta)
    k = hat(theta)
    if angle < _EPS:
        return np.eye(3) + 0.5 * k + k @ k / 6.0
    return (
        np.eye(3)
        + (1.0 - np.cos(angle)) / angle**2 * k
        + (angle - np.sin(angle)) / angle**3 * k @ k
    )


# ANCHOR: se3
def pose(r=None, t=None):
    """The 4x4 pose with rotation ``r`` and translation ``t``."""
    x = np.eye(4)
    if r is not None:
        x[:3, :3] = r
    if t is not None:
        x[:3, 3] = t
    return x


def exp_se3(tau):
    """The exponential of the twist ``tau = (rho, theta)``."""
    rho, theta = np.asarray(tau[:3]), np.asarray(tau[3:])
    return pose(exp_so3(theta), _v_matrix(theta) @ rho)


def log_se3(x):
    """The twist of the pose ``x``."""
    theta = log_so3(x[:3, :3])
    rho = np.linalg.solve(_v_matrix(theta), x[:3, 3])
    return np.concatenate([rho, theta])


def oplus(x, tau):
    """The right increment ``x (+) tau``: move by ``tau`` in the body frame."""
    return x @ exp_se3(tau)


def ominus(y, x):
    """The right difference ``y (-) x``, so that ``x (+) (y (-) x) == y``."""
    return log_se3(np.linalg.inv(x) @ y)


def transform(x, points):
    """Apply the pose ``x`` to the rows of ``points``."""
    return points @ x[:3, :3].T + x[:3, 3]
# ANCHOR_END: se3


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


def yaw(angle):
    """A rotation about the z axis."""
    return exp_so3(np.array([0.0, 0.0, angle]))
