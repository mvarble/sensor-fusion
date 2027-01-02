import numpy as np

from fusion.calibration import hand_eye, hand_eye_rotation, time_offset
from fusion.lie import exp_so3, pose


def _motions(rng, n, x, axis_spread=1.0):
    ua, ub = [], []
    for _ in range(n):
        w = rng.normal(size=3) * np.array([axis_spread, axis_spread, 1.0])
        u = pose(exp_so3(0.3 * w), rng.normal(size=3))
        ua.append(u)
        ub.append(np.linalg.inv(x) @ u @ x)
    return ua, ub


def test_hand_eye_recovers_extrinsic():
    rng = np.random.default_rng(0)
    x = pose(exp_so3([0.1, -0.2, 1.3]), [1.2, -0.3, 0.8])
    ua, ub = _motions(rng, 20, x)
    assert np.allclose(hand_eye(ua, ub), x, atol=1e-8)


def test_parallel_axes_are_rank_deficient():
    rng = np.random.default_rng(1)
    x = pose(exp_so3([0.1, -0.2, 1.3]), [1.2, -0.3, 0.8])
    ua, ub = _motions(rng, 20, x, axis_spread=0.0)
    _, s = hand_eye_rotation([u[:3, :3] for u in ua], [u[:3, :3] for u in ub])
    assert s[1] < 1e-9 * s[0]


def test_time_offset():
    t = np.arange(0, 60, 0.01)
    w = np.stack([np.sin(0.7 * t), np.cos(1.3 * t), 0.5 * np.sin(2.1 * t + 1)], axis=1)
    d = 0.023
    tb = t + d
    est, _ = time_offset(t, w, tb, w @ exp_so3([0.3, 0.2, 1.0]).T, np.arange(-0.1, 0.1, 0.005))
    assert abs(est - d) < 1e-3
