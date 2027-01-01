"""The figures of the chapter on point-set registration.

Two scans of the simulated street, taken 1.5 m and 4 degrees apart, are
registered by each method from the same initial guess, the identity.
"""

import numpy as np

from fusion.lie import ominus, pose, transform, yaw
from fusion.registration import NdtGrid, gicp, icp, ndt, normals, point_to_plane, voxel_downsample
from fusion.scene import scan_static, street


# ANCHOR: setup
def two_scans():
    scene = street()
    a = pose(None, [0.0, 0.0, 1.8])  # where the target scan was taken
    b = pose(yaw(np.deg2rad(4.0)), [1.5, 0.3, 1.8])  # and the source scan
    q = scan_static(scene, a, rng=np.random.default_rng(1))
    p = scan_static(scene, b, rng=np.random.default_rng(2))
    truth = np.linalg.inv(a) @ b  # the pose of the source frame in the target frame
    return voxel_downsample(p, 0.5), voxel_downsample(q, 0.2), q, truth, a
# ANCHOR_END: setup


def errors(history, truth):
    d = np.array([ominus(x, truth) for x in history])
    return np.linalg.norm(d[:, :3], axis=1), np.rad2deg(np.linalg.norm(d[:, 3:], axis=1))


# ANCHOR: compare
def convergence():
    p, q, q_full, truth, _ = two_scans()
    x0 = np.eye(4)
    runs = {
        "point-to-point": icp(p, q, x0, max_distance=2.0, iterations=60),
        "point-to-plane": point_to_plane(p, q, normals(q), x0, max_distance=2.0),
        "GICP": gicp(p, q, x0, max_distance=2.0),
    }
    history = [x0]  # NDT from coarse cells to fine ones
    for size in (8.0, 4.0, 2.0, 1.0):
        history += ndt(p, NdtGrid.build(q_full, size=size), history[-1]).history[1:]
    runs["NDT"] = history
    out = {}
    for name, run in runs.items():
        steps = run if isinstance(run, list) else run.history
        translation, rotation = errors(steps, truth)
        out[name] = {"translation": translation, "rotation": rotation}
    return out
# ANCHOR_END: compare


def top_view():
    """The two scans from above, with the point-to-point and point-to-plane
    estimates after each iteration, for the slider in the figure."""
    p, q, _, truth, a = two_scans()
    rng = np.random.default_rng(0)
    near = lambda pts: pts[np.linalg.norm(pts[:, :2], axis=1) < 35]
    ps = near(p[rng.choice(len(p), 700, replace=False)])
    qs = near(q[rng.choice(len(q), 1500, replace=False)])
    world = lambda x, pts: np.round(transform(a @ x, pts)[:, :2], 2)
    tracks = {}
    for name, run in {
        "point-to-point": icp(p, q, np.eye(4), max_distance=2.0, iterations=30),
        "point-to-plane": point_to_plane(p, q, normals(q), np.eye(4), max_distance=2.0),
    }.items():
        tracks[name] = [world(x, ps) for x in run.history[:10]]
    return {"target": world(np.eye(4), qs), "tracks": tracks, "truth": world(truth, ps)}


# ANCHOR: bias
def bias():
    """Point-to-point ICP started at the true pose, with and without the ground."""
    scene = street()
    a = pose(None, [0.0, 0.0, 1.8])
    b = pose(yaw(np.deg2rad(4.0)), [1.5, 0.3, 1.8])
    q = scan_static(scene, a, rng=np.random.default_rng(1))
    p = scan_static(scene, b, rng=np.random.default_rng(2))
    truth = np.linalg.inv(a) @ b
    above = lambda pts, x: pts[transform(x, pts)[:, 2] > 0.3]  # drop the ground
    out = {}
    for name, (ps, qs) in {
        "with ground": (p, q),
        "without ground": (above(p, b), above(q, a)),
    }.items():
        run = icp(voxel_downsample(ps, 0.5), voxel_downsample(qs, 0.2), truth, 2.0, 100)
        out[name] = ominus(run.x, truth)[:3]  # where it settles, in metres
    return out
# ANCHOR_END: bias


FIGURES = {"convergence": convergence, "top-view": top_view, "bias": bias}

if __name__ == "__main__":
    for name, figure in FIGURES.items():
        print(name, figure() if name == "bias" else "...")
