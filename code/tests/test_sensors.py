import numpy as np

from fusion.camera import project, project_jacobians, stereo_depth
from fusion.lie import exp_se3, pose, yaw
from fusion.radar import ego_velocity, ego_velocity_ransac, range_rates

K = np.array([[1000.0, 0, 640], [0, 1000.0, 360], [0, 0, 1]])


def test_projection_jacobians_match_finite_differences():
    x = pose(yaw(0.2), [1.0, -0.5, 0.3])
    w = np.array([4.0, 1.0, 12.0])
    pix = lambda x, w: project(K, (x[:3, :3].T @ (w - x[:3, 3]))[None])[0]
    jw, jx = project_jacobians(K, x, w)
    eps = 1e-6
    jw_num = np.column_stack([(pix(x, w + eps * e) - pix(x, w)) / eps for e in np.eye(3)])
    jx_num = np.column_stack([(pix(x @ exp_se3(eps * e), w) - pix(x, w)) / eps for e in np.eye(6)])
    assert np.allclose(jw, jw_num, atol=1e-3) and np.allclose(jx, jx_num, atol=1e-3)


def test_stereo_depth():
    assert np.isclose(stereo_depth(1000.0, 0.3, 10.0), 30.0)


def test_ego_velocity_with_and_without_movers():
    rng = np.random.default_rng(0)
    az = rng.uniform(-1.0, 1.0, 40)
    v = np.array([12.0, 0.5])
    rate = range_rates(az, v) + 0.05 * rng.standard_normal(40)
    assert np.allclose(ego_velocity(az, rate), v, atol=0.1)
    rate[:8] = range_rates(az[:8], v, np.array([15.0, 0.0]))  # cars driving alongside
    fit, inliers = ego_velocity_ransac(az, rate, 0.2, rng)
    assert np.allclose(fit, v, atol=0.1) and not inliers[:8].any()
