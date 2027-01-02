import numpy as np

from fusion.frames import enu_frame
from fusion.gnss import constellation, dop, fix, geometry, protection_level, residual_test, slopes


def _setup(n=10, seed=0):
    origin = enu_frame(np.deg2rad(40.0), np.deg2rad(-80.0), 200.0)
    sats, elevation = constellation(origin, np.random.default_rng(seed), n)
    return origin, sats


def test_satellites_are_on_the_orbit_and_above_the_mask():
    origin, sats = _setup()
    assert np.allclose(np.linalg.norm(sats, axis=1), 26_560e3)
    up = (sats - origin[:3, 3]) @ origin[:3, 2]
    assert np.all(up > 0)


def test_fix_recovers_position_and_clock():
    origin, sats = _setup()
    p, clock = origin[:3, 3] + [30.0, -20.0, 10.0], 1234.5
    rho = np.linalg.norm(sats - p, axis=1) + clock
    p_hat, c_hat, g, res = fix(sats, rho, origin[:3, 3])
    assert np.allclose(p_hat, p, atol=1e-4) and np.isclose(c_hat, clock, atol=1e-4)
    assert np.allclose(res, 0.0, atol=1e-4)


def test_bias_moves_fix_by_slope_times_root_noncentrality():
    origin, sats = _setup()
    p = origin[:3, 3]
    g = geometry(sats, p)
    sigma, bias, i = 3.0, 50.0, 2
    rho = np.linalg.norm(sats - p, axis=1)
    rho[i] += bias
    p_hat, _, g, res = fix(sats, rho, p)
    stat, _ = residual_test(res, sigma, 1e-3)
    horizontal = np.linalg.norm((origin[:3, :3].T @ (p_hat - p))[:2])
    assert np.isclose(horizontal, slopes(g, origin, sigma)[i] * np.sqrt(stat), rtol=1e-4)


def test_protection_level_is_positive_and_grows_when_satellites_are_lost():
    origin, sats = _setup(n=12)
    g = geometry(sats, origin[:3, 3])
    full = protection_level(g, origin, 3.0, 1e-3, 1e-3)
    fewer = protection_level(g[:7], origin, 3.0, 1e-3, 1e-3)
    assert 0 < full < fewer
    h, v = dop(g, origin)
    assert 0 < h < 3 and 0 < v < 5
