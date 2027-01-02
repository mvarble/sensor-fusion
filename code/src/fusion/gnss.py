"""Satellite navigation with pseudoranges: a simulated constellation, the
least-squares position and clock fix, dilution of precision, and receiver
autonomous integrity monitoring (RAIM) by the residual test.

Positions are ECEF, in metres. The clock term is the receiver's clock offset
times the speed of light, also in metres.
"""

import numpy as np
from scipy.stats import chi2, ncx2
from scipy.optimize import brentq

ORBIT_RADIUS = 26_560e3  # GPS orbits, about 20,200 km above the surface


# ANCHOR: constellation
def constellation(origin, rng, n, mask=np.deg2rad(5.0)):
    """``n`` satellites on the GPS orbit's sphere, spread over the sky seen
    from the ENU frame ``origin``, above the elevation ``mask``. Returns their
    ECEF positions and their elevations."""
    azimuth = rng.uniform(0, 2 * np.pi, n)
    elevation = np.arcsin(rng.uniform(np.sin(mask), 1.0, n))
    u_enu = np.column_stack([np.cos(elevation) * np.sin(azimuth), np.cos(elevation) * np.cos(azimuth), np.sin(elevation)])
    u = u_enu @ origin[:3, :3].T
    p = origin[:3, 3]
    # The range along u at which the line of sight meets the orbit's sphere.
    b = u @ p
    rho = -b + np.sqrt(b**2 - p @ p + ORBIT_RADIUS**2)
    return p + rho[:, None] * u, elevation
# ANCHOR_END: constellation


# ANCHOR: fix
def geometry(sats, p):
    """The Jacobian of the pseudoranges with respect to ``(p, clock)``: rows of
    minus the unit line of sight, and a one for the clock."""
    los = sats - p
    u = los / np.linalg.norm(los, axis=1, keepdims=True)
    return np.column_stack([-u, np.ones(len(sats))])


def fix(sats, pseudoranges, p0, iterations=8):
    """The least-squares position and clock offset by Gauss-Newton, with the
    geometry matrix and the residuals at the solution."""
    x = np.concatenate([p0, [0.0]])
    for _ in range(iterations):
        predicted = np.linalg.norm(sats - x[:3], axis=1) + x[3]
        g = geometry(sats, x[:3])
        x = x + np.linalg.lstsq(g, pseudoranges - predicted, rcond=None)[0]
    residuals = pseudoranges - (np.linalg.norm(sats - x[:3], axis=1) + x[3])
    return x[:3], x[3], geometry(sats, x[:3]), residuals
# ANCHOR_END: fix


# ANCHOR: dop
def dop(g, origin):
    """Horizontal and vertical dilution of precision, in the ENU frame at
    ``origin``."""
    q = np.linalg.inv(g.T @ g)[:3, :3]
    q_enu = origin[:3, :3].T @ q @ origin[:3, :3]
    return np.sqrt(q_enu[0, 0] + q_enu[1, 1]), np.sqrt(q_enu[2, 2])
# ANCHOR_END: dop


# ANCHOR: raim
def residual_test(residuals, sigma, p_false_alarm):
    """The RAIM test statistic, the sum of squared residuals over the noise
    variance, with its threshold for the given false alarm probability."""
    dof = len(residuals) - 4
    return residuals @ residuals / sigma**2, chi2.ppf(1 - p_false_alarm, dof)


def slopes(g, origin, sigma):
    """For each satellite, the horizontal position error per unit of the
    square root of the test statistic's noncentrality that a bias on that
    satellite alone causes."""
    a = np.linalg.pinv(g)  # (g^T g)^-1 g^T: how each pseudorange moves the fix
    a_enu = origin[:3, :3].T @ a[:3]
    s = np.eye(len(g)) - g @ a  # the projection onto the residuals
    return np.linalg.norm(a_enu[:2], axis=0) * sigma / np.sqrt(np.diag(s))


def protection_level(g, origin, sigma, p_false_alarm, p_missed):
    """The horizontal protection level: the largest horizontal error that a
    bias on one satellite can cause while being detected with probability
    less than ``1 - p_missed``."""
    dof = len(g) - 4
    threshold = chi2.ppf(1 - p_false_alarm, dof)
    # The noncentrality at which the test detects with probability 1 - p_missed.
    lam = brentq(lambda l: ncx2.cdf(threshold, dof, l) - p_missed, 1e-6, 1e4)
    return slopes(g, origin, sigma).max() * np.sqrt(lam)
# ANCHOR_END: raim
