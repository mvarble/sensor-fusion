"""Frames: composing and inverting uncertain poses, and the Earth's
coordinates, geodetic, Earth-centred and local east-north-up.

Poses are 4x4 arrays, and the covariance of a pose is that of a right error:
``x = x_hat (+) e`` with ``e ~ N(0, p)`` in twist coordinates ``(rho, theta)``.
"""

import numpy as np

from .lie import adjoint, pose


# ANCHOR: uncertain
def compose(x_ab, p_ab, x_bc, p_bc):
    """The pose of ``c`` in ``a``, and its covariance to first order, from
    independent uncertain poses of ``b`` in ``a`` and of ``c`` in ``b``."""
    a = adjoint(np.linalg.inv(x_bc))
    return x_ab @ x_bc, a @ p_ab @ a.T + p_bc


def invert(x_ab, p_ab):
    """The pose of ``a`` in ``b``, and its covariance to first order."""
    a = adjoint(x_ab)
    return np.linalg.inv(x_ab), a @ p_ab @ a.T
# ANCHOR_END: uncertain


# ANCHOR: wgs84
A = 6378137.0  # WGS 84 semi-major axis (m)
F = 1 / 298.257223563  # WGS 84 flattening
E2 = F * (2 - F)  # squared first eccentricity


def geodetic_to_ecef(lat, lon, h):
    """Earth-centred, Earth-fixed coordinates of a latitude and longitude (rad)
    and a height (m) above the ellipsoid."""
    n = A / np.sqrt(1 - E2 * np.sin(lat) ** 2)  # radius of curvature in the prime vertical
    return np.array([
        (n + h) * np.cos(lat) * np.cos(lon),
        (n + h) * np.cos(lat) * np.sin(lon),
        (n * (1 - E2) + h) * np.sin(lat),
    ])


def ecef_to_geodetic(p, iterations=5):
    """The inverse of ``geodetic_to_ecef``, by fixed-point iteration on the
    latitude, which converges to below a nanoradian in a few steps."""
    x, y, z = p
    lon = np.arctan2(y, x)
    rho = np.hypot(x, y)
    lat = np.arctan2(z, rho * (1 - E2))
    for _ in range(iterations):
        n = A / np.sqrt(1 - E2 * np.sin(lat) ** 2)
        h = rho / np.cos(lat) - n
        lat = np.arctan2(z, rho * (1 - E2 * n / (n + h)))
    return lat, lon, h
# ANCHOR_END: wgs84


# ANCHOR: enu
def enu_frame(lat, lon, h):
    """The pose in ECEF of the east-north-up frame at a geodetic point: its
    columns are the east, north and up directions there."""
    east = np.array([-np.sin(lon), np.cos(lon), 0.0])
    north = np.array([-np.sin(lat) * np.cos(lon), -np.sin(lat) * np.sin(lon), np.cos(lat)])
    up = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    return pose(np.column_stack([east, north, up]), geodetic_to_ecef(lat, lon, h))


def to_enu(origin, p_ecef):
    """ENU coordinates, at the frame ``origin``, of an ECEF point."""
    return origin[:3, :3].T @ (p_ecef - origin[:3, 3])
# ANCHOR_END: enu
