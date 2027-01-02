import numpy as np

from fusion.evaluation import ate, body_errors, rpe
from fusion.lie import exp_so3, pose


def _path(n=200):
    t = np.linspace(0, 20, n)
    poses = np.array([pose(exp_so3([0, 0, 0.1 * s]), [10 * np.sin(0.1 * s) * 10, 10 * (1 - np.cos(0.1 * s)) * 10, 0]) for s in t])
    return poses


def test_ate_alignment_removes_rigid_offset():
    truth = _path()[:, :3, 3]
    x = pose(exp_so3([0, 0, 0.02]), [3, -1, 0])
    est = truth @ x[:3, :3].T + x[:3, 3]
    assert ate(est, truth) < 1e-9 and ate(est, truth, aligned=False) > 1


def test_rpe_zero_for_rigidly_moved_trajectory():
    truth = _path()
    x = pose(exp_so3([0, 0, 0.3]), [5, 2, 1])
    est = np.array([x @ p for p in truth])
    assert np.allclose(rpe(est, truth, 10.0), 0, atol=1e-9)


def test_body_errors_rotate_into_vehicle_frame():
    truth = _path()
    lateral = np.array([p[:3, :3] @ [0, 0.5, 0] for p in truth])
    e = body_errors(truth[:, :3, 3] + lateral, truth)
    assert np.allclose(e, [0, 0.5, 0])
