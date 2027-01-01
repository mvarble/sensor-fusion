import numpy as np

from fusion.lie import exp_se3, exp_so3, hat, log_se3, log_so3, ominus, oplus, vee


def test_hat_is_the_cross_product():
    rng = np.random.default_rng(0)
    v, u = rng.standard_normal((2, 3))
    assert np.allclose(hat(v) @ u, np.cross(v, u))
    assert np.allclose(vee(hat(v)), v)


def test_exp_and_log_are_inverse():
    rng = np.random.default_rng(1)
    for _ in range(100):
        theta = rng.uniform(-1, 1, 3) * 1.5
        r = exp_so3(theta)
        assert np.allclose(r.T @ r, np.eye(3))
        assert np.isclose(np.linalg.det(r), 1.0)
        assert np.allclose(log_so3(r), theta)
        tau = np.r_[rng.standard_normal(3), theta]
        assert np.allclose(log_se3(exp_se3(tau)), tau)


def test_small_angles():
    theta = np.array([1e-12, -2e-12, 3e-12])
    assert np.allclose(log_so3(exp_so3(theta)), theta, atol=1e-15)


def test_plus_and_minus():
    rng = np.random.default_rng(2)
    x = exp_se3(rng.standard_normal(6))
    y = exp_se3(rng.standard_normal(6) * 0.5) @ x
    assert np.allclose(oplus(x, ominus(y, x)), y)
