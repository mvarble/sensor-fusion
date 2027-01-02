import numpy as np

from fusion.frames import compose, ecef_to_geodetic, enu_frame, geodetic_to_ecef, invert, to_enu
from fusion.lie import exp_se3, log_se3, pose, yaw


def test_geodetic_round_trip():
    lat, lon, h = np.deg2rad(34.4), np.deg2rad(-119.8), 12.0
    back = ecef_to_geodetic(geodetic_to_ecef(lat, lon, h))
    assert np.allclose(back, (lat, lon, h), atol=1e-9)


def test_enu_axes_are_orthonormal_and_up_is_the_ellipsoid_normal_direction():
    lat, lon = np.deg2rad(45.0), np.deg2rad(10.0)
    o = enu_frame(lat, lon, 0.0)
    assert np.allclose(o[:3, :3].T @ o[:3, :3], np.eye(3))
    assert np.isclose(np.linalg.det(o[:3, :3]), 1.0)
    above = geodetic_to_ecef(lat, lon, 100.0)
    assert np.allclose(to_enu(o, above), [0.0, 0.0, 100.0], atol=1e-6)


def _sample(x, p, rng, n):
    return [x @ exp_se3(e) for e in rng.multivariate_normal(np.zeros(6), p, n)]


def test_compose_and_invert_match_monte_carlo_for_small_errors():
    rng = np.random.default_rng(0)
    x_ab, x_bc = pose(yaw(0.3), [1.0, 2.0, 0.0]), pose(yaw(-0.7), [5.0, 0.0, 1.0])
    p_ab, p_bc = np.diag([1e-4] * 3 + [1e-6] * 3), np.diag([4e-4] * 3 + [4e-6] * 3)
    x_ac, p_ac = compose(x_ab, p_ab, x_bc, p_bc)
    samples = [a @ b for a, b in zip(_sample(x_ab, p_ab, rng, 4000), _sample(x_bc, p_bc, rng, 4000))]
    errors = np.array([log_se3(np.linalg.inv(x_ac) @ s) for s in samples])
    assert np.allclose(np.cov(errors.T), p_ac, atol=3e-5)
    x_ba, p_ba = invert(x_ab, p_ab)
    errors = np.array([log_se3(np.linalg.inv(x_ba) @ np.linalg.inv(s)) for s in _sample(x_ab, p_ab, rng, 4000)])
    assert np.allclose(np.cov(errors.T), p_ba, atol=3e-5)
