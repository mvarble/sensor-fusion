"""The figures of the chapter on localization in a prior map.

The prior maps are surveys: scans taken at known poses, merged and thinned.
The survey poses are offset from the poses later localized, as a real survey's
would be, so that no query scan shares its sampling pattern with the map.
"""

from functools import cache

import numpy as np

from fusion.lie import ominus, pose, yaw
from fusion.localization import (
    LikelihoodField,
    from_planar,
    mcl_step,
    planar_pose,
    registration_information,
    weak_directions,
)
from fusion.odometry import register
from fusion.registration import normals, voxel_downsample
from fusion.scene import Lidar, scan_static, street, survey, tunnel

SIGMA = Lidar().sigma  # the lidar's range noise
LENGTH = 10.0  # metres per radian, for comparing rotations with translations


# ANCHOR: maps
@cache
def maps():
    """A street and a tunnel, each surveyed every 3 m along a weaving path."""
    path = lambda s: pose(yaw(0.02 * np.sin(s)), [s + 0.37, np.sin(s), 1.8])
    out = {}
    for name, scene in {"street": street(length=160.0), "tunnel": tunnel(length=400.0)}.items():
        q = survey(scene, [path(s) for s in np.arange(-36.0, 37.0, 3.0)])
        out[name] = (scene, q, normals(q))
    return out
# ANCHOR_END: maps


# ANCHOR: spectrum
def spectrum():
    """The eigenvalues of the registration's information at the origin of
    each map, with rotations in units of 10 m, and what registration does from
    initial guesses displaced along the road."""
    out = {}
    for name, (scene, q, n) in maps().items():
        x = pose(None, [0.0, 0.0, 1.8])
        p = voxel_downsample(scan_static(scene, x, rng=np.random.default_rng(5)), 0.5)
        h = registration_information(x, p, q, n, 1.0, SIGMA)
        values, weak = weak_directions(h, np.inf, LENGTH)  # every direction, weakest first
        starts = [0.25, 0.5, 1.0]
        ends = [ominus(register(p, q, n, pose(None, [s, 0.0, 1.8]), 1.0, 50), x)[0] for s in starts]
        out[name] = {
            "eigenvalues": values / values[-1],
            "weakest": weak[:, 0],
            "claimed": np.sqrt(np.diag(np.linalg.inv(h)))[:3],  # metres
            "starts": starts,
            "ends": ends,
        }
    return out
# ANCHOR_END: spectrum


# ANCHOR: monte-carlo
def monte_carlo():
    """Monte Carlo localization on the street, from particles spread over the
    whole road: snapshots of the particles as the car drives."""
    rng = np.random.default_rng(0)
    scene, q, _ = maps()["street"]
    flat = q[(q[:, 2] > 1.0) & (q[:, 2] < 2.6)][:, :2]  # a planar slice of the map
    field = LikelihoodField.build(flat, (-90, -40), (90, 40))
    lidar = Lidar(elevations=np.array([0.0]), steps=90)  # one horizontal beam
    m = 3000
    particles = np.column_stack(
        [rng.uniform(-60, 60, m), rng.uniform(-6, 6, m), rng.uniform(-np.pi, np.pi, m)]
    )
    weights = np.full(m, 1.0 / m)
    truth = np.array([-40.0, 2.0, 0.0])
    u = np.array([2.0, 0.0, 0.0])  # two metres forward per step
    snapshots = [(particles, truth)]
    for _ in range(25):
        truth = planar_pose(from_planar(truth) @ pose(None, u))
        scan = scan_static(scene, from_planar(truth), lidar, rng)[:, :2]
        particles, weights = mcl_step(particles, weights, u, scan, field, rng, [0.1, 0.05, 0.02])
        snapshots.append((particles[rng.choice(m, m, p=weights)], truth))
    keep = lambda a: np.round(a[rng.choice(len(a), 600, replace=False), :2], 1)
    return {
        "map": np.round(flat[rng.choice(len(flat), 4000, replace=False)], 1),
        "steps": [{"particles": keep(s), "truth": t[:2]} for s, t in snapshots],
    }
# ANCHOR_END: monte-carlo


FIGURES = {"spectrum": spectrum, "monte-carlo": monte_carlo}
