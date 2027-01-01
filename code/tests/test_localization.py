import numpy as np

from fusion.lie import exp_se3, ominus, pose, yaw
from fusion.localization import (
    LikelihoodField,
    PoseFilter,
    adjoint,
    from_planar,
    mcl_step,
    planar_pose,
    registration_information,
    remap,
    weak_directions,
)
from fusion.registration import normals, voxel_downsample
from fusion.scene import Lidar, scan_static, street, survey, tunnel


def test_the_adjoint_moves_an_increment_across_a_pose():
    rng = np.random.default_rng(0)
    x, tau = exp_se3(rng.standard_normal(6)), rng.standard_normal(6) * 0.3
    assert np.allclose(exp_se3(adjoint(x) @ tau), x @ exp_se3(tau) @ np.linalg.inv(x))


def test_a_precise_measurement_pulls_the_filter_to_it():
    f = PoseFilter(np.eye(4), np.eye(6))
    z = exp_se3([0.5, -0.2, 0.1, 0.02, 0.0, 0.1])
    f.update(z, 1e-8 * np.eye(6))
    assert np.allclose(ominus(f.x, z), 0, atol=1e-6)
    assert np.all(np.diag(f.p) < 1e-6)


def test_prediction_grows_the_covariance_by_the_process_noise():
    f = PoseFilter(np.eye(4), np.zeros((6, 6)))
    u = exp_se3([1.0, 0, 0, 0, 0, 0.1])
    f.predict(u, 0.01 * np.eye(6))
    assert np.allclose(f.x, u) and np.allclose(f.p, 0.01 * np.eye(6))


def test_a_tunnel_leaves_the_translation_along_it_unmeasured():
    scene = tunnel(length=400.0)
    x = pose(None, [0.0, 0.0, 1.8])
    q = survey(scene, [pose(None, [s + 0.37, np.sin(s), 1.8]) for s in np.arange(-30.0, 31.0, 3.0)])
    p = voxel_downsample(scan_static(scene, x), 0.5)
    h = registration_information(x, p, q, normals(q), 1.0, 0.05)
    values, weak = weak_directions(h, 1e-3 * np.max(weak_directions(h, 0)[0]))
    assert weak.shape[1] == 1
    assert abs(weak[0, 0]) > 0.99  # translation along x
    step = np.array([1.0, 0.2, 0, 0, 0, 0])
    assert abs(remap(step, h, 1e-3 * values[-1])[0]) < 1e-3


def test_monte_carlo_localization_finds_the_car_on_the_street():
    rng = np.random.default_rng(0)
    scene = street(length=160.0)
    lidar = Lidar(elevations=np.array([0.0]), steps=90)
    # The map: a planar slice of a survey of the street.
    world = survey(scene, [pose(None, [s, 0.0, 1.8]) for s in range(-70, 71, 10)])
    slice_ = world[(world[:, 2] > 1.0) & (world[:, 2] < 2.6)][:, :2]
    field = LikelihoodField.build(slice_, (-90, -40), (90, 40))
    m = 3000
    particles = np.column_stack(
        [rng.uniform(-60, 60, m), rng.uniform(-6, 6, m), rng.uniform(-np.pi, np.pi, m)]
    )
    weights = np.full(m, 1.0 / m)
    truth = np.array([-40.0, 2.0, 0.0])
    u = np.array([2.0, 0.0, 0.0])
    for _ in range(25):
        truth = planar_pose(from_planar(truth) @ pose(None, [u[0], 0, 0]))
        scan = scan_static(scene, from_planar(truth), lidar, rng)[:, :2]
        particles, weights = mcl_step(particles, weights, u, scan, field, rng, [0.1, 0.05, 0.02])
    estimate = weights @ particles[:, :2]
    assert np.linalg.norm(estimate - truth[:2]) < 0.5
