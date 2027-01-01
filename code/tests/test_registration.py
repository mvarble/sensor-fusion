import numpy as np
import pytest

from fusion.lie import exp_se3, exp_so3, ominus, pose, transform, yaw
from fusion.registration import (
    NdtGrid,
    align,
    gicp,
    icp,
    ndt,
    normals,
    point_to_plane,
    voxel_downsample,
)
from fusion.scene import scan_static, street


def test_align_recovers_an_exact_pose():
    rng = np.random.default_rng(0)
    p = rng.standard_normal((20, 3))
    x = exp_se3(rng.standard_normal(6))
    assert np.allclose(align(p, transform(x, p)), x)


def test_align_never_returns_a_reflection():
    rng = np.random.default_rng(1)
    p = rng.standard_normal((20, 3))
    q = p * [1, 1, -1]  # a mirror image: the best rotation is not a reflection
    r = align(p, q)[:3, :3]
    assert np.isclose(np.linalg.det(r), 1.0)


def test_icp_converges_when_both_sets_sample_the_same_points():
    rng = np.random.default_rng(3)
    q = rng.uniform(-5, 5, (400, 3))
    truth = exp_se3([0.3, -0.2, 0.1, 0.05, -0.04, 0.1])
    p = transform(np.linalg.inv(truth), q) + 0.01 * rng.standard_normal(q.shape)
    result = icp(p, q, np.eye(4), max_distance=3.0)
    assert result.converged
    dt, dr = error(result.x, truth)
    assert dt < 0.01 and dr < 0.1


@pytest.fixture(scope="module")
def pair():
    """Two scans of the street from poses 1.5 m and 4 degrees apart."""
    scene = street()
    a = pose(None, [0.0, 0.0, 1.8])
    b = pose(yaw(np.deg2rad(4.0)), [1.5, 0.3, 1.8])
    q = scan_static(scene, a, rng=np.random.default_rng(1))
    p = scan_static(scene, b, rng=np.random.default_rng(2))
    truth = np.linalg.inv(a) @ b  # the source frame in the target frame
    return voxel_downsample(p, 0.5), q, truth


def error(x, truth):
    d = ominus(x, truth)
    return np.linalg.norm(d[:3]), np.rad2deg(np.linalg.norm(d[3:]))


@pytest.mark.parametrize("method", ["point_to_plane", "gicp", "ndt"])
def test_registration_recovers_the_relative_pose(pair, method):
    p, q, truth = pair
    x0 = np.eye(4)
    if method == "point_to_plane":
        qs = voxel_downsample(q, 0.2)
        result = point_to_plane(p, qs, normals(qs), x0, max_distance=2.0)
    elif method == "gicp":
        result = gicp(p, voxel_downsample(q, 0.2), x0, max_distance=2.0)
    else:
        for size in (8.0, 4.0, 2.0, 1.0):  # coarse to fine
            x0 = ndt(p, NdtGrid.build(q, size=size), x0).x
        result = ndt(p, NdtGrid.build(q, size=1.0), x0)
    dt, dr = error(result.x, truth)
    assert result.converged
    assert dt < 0.05 and dr < 0.2, (method, dt, dr, result.iterations)


def test_point_to_point_icp_is_biased_by_the_sampling(pair):
    """The two scans sample the street at different places, and point-to-point
    ICP settles short of the truth along the street, where little constrains it."""
    p, q, truth = pair
    result = icp(p, voxel_downsample(q, 0.2), np.eye(4), max_distance=2.0, iterations=200)
    d = ominus(result.x, truth)
    assert abs(d[0]) > 0.1 and abs(d[1]) < 0.1
