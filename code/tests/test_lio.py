import numpy as np

from fusion.lie import exp_se3, exp_so3, pose
from fusion.lio import deskew_with_poses, fuse_along_track, integrate_sweep


def test_integration_of_a_constant_turn_matches_the_exponential():
    dt, n = 0.005, 20
    w, v = np.array([0.0, 0.0, 0.5]), np.array([10.0, 0.0, 0.0])
    gravity = np.array([0.0, 0.0, -9.81])
    # Specific force on a circle: centripetal acceleration minus gravity.
    accel = np.tile(np.cross(w, v) - gravity, (n, 1))
    poses = integrate_sweep(np.tile(w, (n, 1)), accel, dt, v, gravity)
    expected = exp_se3(np.r_[v, w] * n * dt)
    assert np.allclose(poses[-1], expected, atol=2e-3)


def test_deskew_with_exact_poses_is_exact():
    poses = np.array([exp_se3(np.r_[1.0, 0, 0, 0, 0, 0.2] * k * 0.01) for k in range(11)])
    world = np.array([[5.0, 1.0, 0.0], [3.0, -2.0, 1.0]])
    times = np.array([0.02, 0.07])
    measured = np.array([np.linalg.inv(exp_se3(np.r_[1.0, 0, 0, 0, 0, 0.2] * t))[:3] @ np.r_[w, 1] for w, t in zip(world, times)])
    out = deskew_with_poses(measured, times, 0.0, 0.01, poses, 0.0)
    assert np.allclose(out, world, atol=1e-6)


def test_naive_filter_is_overconfident_in_degenerate_geometry():
    rng = np.random.default_rng(0)
    n, dt = 600, 0.1
    degenerate = np.zeros(n, bool)
    degenerate[100:400] = True
    accel = 0.2 * rng.standard_normal(n) / np.sqrt(dt)
    reg = 0.05 * rng.standard_normal(n)
    naive = fuse_along_track(accel, reg, degenerate, dt, 0.2, 0.05**2, aware=False)
    aware = fuse_along_track(accel, reg, degenerate, dt, 0.2, 0.05**2, aware=True)
    k = 399
    assert naive["std"][k] < 0.1 < abs(naive["error"][k]) or abs(naive["error"][k]) > 3 * naive["std"][k]
    assert aware["std"][k] > 1.0
