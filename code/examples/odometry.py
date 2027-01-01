"""The figures of the chapter on lidar odometry.

A car pulls away from rest on the simulated street, accelerating to 20 m/s
while it changes lane, and its lidar sweeps ten times a second.
"""

import numpy as np

from fusion.lie import ominus, transform
from fusion.odometry import LidarOdometry, LocalMap, deskew, register
from fusion.registration import normals, voxel_downsample
from fusion.scene import Lidar, lane_change, street, sweeps

PERIOD = Lidar().period


def drive():
    return street(length=160.0), lane_change()


# ANCHOR: distortion
def distortion():
    """One sweep at full speed, as the lidar reports it and deskewed with the
    true motion, from above, with each point's time within the sweep."""
    scene, pose_at = drive()
    t0 = 4.0  # at 20 m/s, well into the run
    points, times = Lidar().scan(scene, pose_at, t0)
    twist = ominus(pose_at(t0 + PERIOD), pose_at(t0))  # the true motion over the sweep
    fixed = deskew(points, times, t0, PERIOD, twist)
    rng = np.random.default_rng(0)
    keep = rng.choice(len(points), 2500, replace=False)
    keep = keep[np.linalg.norm(points[keep, :2], axis=1) < 30]
    return {
        "raw": np.round(points[keep, :2], 2),
        "deskewed": np.round(fixed[keep, :2], 2),
        "fraction": np.round((times[keep] - t0) / PERIOD, 3),
        "speed": np.linalg.norm(twist[:3]) / PERIOD,
        "largest": np.max(np.linalg.norm(fixed - points, axis=1)),
    }
# ANCHOR_END: distortion


# ANCHOR: sensitivity
def sensitivity():
    """How far registration moves the estimate when the deskewing twist is
    wrong by ``d`` metres per sweep along the street: for deskewing to the
    start and to the middle of the sweep."""
    scene, pose_at = drive()
    data = list(sweeps(scene, pose_at, 41))
    out = {}
    for reference in (0.0, 0.5):
        stamp = lambda k: k * PERIOD + reference * PERIOD
        origin = pose_at(stamp(0))
        world = lambda k: np.linalg.inv(origin) @ pose_at(stamp(k))
        local = LocalMap()
        for k in range(30, 40):  # a map from correctly deskewed sweeps at the true poses
            points, times, t0 = data[k]
            true_twist = ominus(world(k + 1), world(k))
            fixed = deskew(points, times, stamp(k), PERIOD, true_twist)
            local.add(transform(world(k), voxel_downsample(fixed, 0.5)), world(k)[:3, 3])
        points, times, t0 = data[40]
        true_twist = ominus(world(41), world(40))
        errors = np.linspace(-0.6, 0.6, 7)
        shifts = []
        for d in errors:
            twist = true_twist + np.r_[d, 0, 0, 0, 0, 0]
            p = voxel_downsample(deskew(points, times, stamp(40), PERIOD, twist), 0.5)
            x = register(p, local.points, normals(local.points), world(40), max_distance=1.0)
            shifts.append(ominus(x, world(40))[0])
        out[f"{reference}"] = {"errors": errors, "shifts": np.array(shifts)}
    return out
# ANCHOR_END: sensitivity


# ANCHOR: drift
def drift():
    """The position error of lidar odometry along the run, without
    deskewing, deskewing to the start of each sweep, and to its middle."""
    scene, pose_at = drive()
    data = list(sweeps(scene, pose_at, 60))
    out = {}
    for name, options in {
        "no deskewing": dict(deskewing=False),
        "deskewed to the start": dict(reference=0.0),
        "deskewed to the middle": dict(reference=0.5),
    }.items():
        odometry = LidarOdometry(**options)
        offset = odometry.reference * PERIOD if odometry.deskewing else 0.0
        origin = pose_at(offset)
        errors, travelled = [], []
        for points, times, t0 in data:
            x = odometry.step(points, times, t0)
            truth = np.linalg.inv(origin) @ pose_at(t0 + offset)
            errors.append(np.linalg.norm(ominus(x, truth)[:3]))
            travelled.append(np.linalg.norm(truth[:3, 3]))
            if errors[-1] > 10:  # diverged: stop here
                break
        out[name] = {"error": np.array(errors), "distance": np.array(travelled)}
    return out
# ANCHOR_END: drift


FIGURES = {"distortion": distortion, "sensitivity": sensitivity, "drift": drift}
