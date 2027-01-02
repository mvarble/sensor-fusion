import numpy as np

from fusion.vehicle import GNSS, observability_rank, predict, update


def test_observable_when_moving_not_when_stopped():
    assert observability_rank(10.0, 0.3, 1.0, 0.0) == 5
    assert observability_rank(10.0, 0.3, 1.0, 0.2) == 5
    assert observability_rank(0.0, 0.3, 1.0, 0.0) == 2


def test_jacobian_matches_finite_differences():
    m, p = np.array([1.0, 2.0, 0.4, 1.02, 0.01]), np.eye(5)
    q = (0.0, 0.0, 0.0, 0.0)
    m1, _ = predict(m, p, 0.1, 8.0, 0.1, q)
    eps = 1e-6
    f_num = np.column_stack([(predict(m + eps * e, p, 0.1, 8.0, 0.1, q)[0] - m1) / eps for e in np.eye(5)])
    _, p1 = predict(m, np.eye(5), 0.1, 8.0, 0.1, q)
    assert np.allclose(f_num @ f_num.T, p1, atol=1e-5)


def test_gnss_corrects_a_wrong_scale_factor():
    rng = np.random.default_rng(1)
    truth = np.array([0.0, 0.0, 0.0, 1.03, 0.0])
    m, p = np.array([0.0, 0.0, 0.0, 1.0, 0.0]), np.diag([1.0, 1.0, 0.01, 0.05**2, 1e-4])
    q = (0.001, 0.02, 1e-5, 1e-5)
    for k in range(600):
        truth, _ = predict(truth, np.eye(5), 0.0, 10.0, 0.1, (0, 0, 0, 0))
        m, p = predict(m, p, 0.0, 10.0, 0.1, q)
        if k % 10 == 9:
            m, p = update(m, p, truth[:2] + rng.standard_normal(2), GNSS, np.eye(2))
    assert abs(m[3] - 1.03) < 0.005
