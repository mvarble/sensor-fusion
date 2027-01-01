import numpy as np

from fusion.lie import exp_se3, ominus, pose, transform
from fusion.odometry import LidarOdometry, LocalMap, deskew
from fusion.scene import Lidar, lane_change, street, sweeps


def test_deskewing_with_the_true_constant_twist_is_exact():
    scene = street()
    twist = np.array([2.0, 0.1, 0.0, 0.0, 0.0, 0.3])  # per sweep
    start = pose(None, [0.0, 0.0, 1.8])
    lidar = Lidar(steps=256)
    pose_at = lambda t: start @ exp_se3(t / lidar.period * twist)
    points, times = lidar.scan(scene, pose_at, 0.0)
    fixed = deskew(points, times, 0.05, lidar.period, twist)  # to the middle
    reference = np.linalg.inv(pose_at(0.05))
    exact = np.array([transform(reference @ pose_at(t), p[None])[0] for p, t in zip(points, times)])
    assert np.allclose(fixed, exact, atol=1e-9)


def test_the_local_map_keeps_a_bounded_number_of_points_per_voxel():
    rng = np.random.default_rng(0)
    local = LocalMap(voxel=1.0, per_voxel=5, radius=100.0)
    for _ in range(4):
        local.add(rng.uniform(0, 3, (500, 3)), np.zeros(3))
    keys, counts = np.unique(np.floor(local.points).astype(int), axis=0, return_counts=True)
    assert len(keys) == 27 and counts.max() == 5


def test_odometry_deskewed_to_the_middle_tracks_the_car():
    scene, pose_at = street(length=160.0), lane_change()
    odometry = LidarOdometry()
    origin = pose_at(0.05)
    for points, times, t0 in sweeps(scene, pose_at, 20):
        x = odometry.step(points, times, t0)
    truth = np.linalg.inv(origin) @ pose_at(t0 + 0.05)
    assert np.linalg.norm(ominus(x, truth)[:3]) < 0.1
