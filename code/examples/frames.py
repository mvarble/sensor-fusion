"""The figures of the chapter on frames and time.

A car's pose in the map is uncertain, mostly in heading, and a lidar on it
sees a point thirty metres ahead. Where is that point in the map? And how far
does a flat east-north-up map depart from the curved Earth?
"""

import numpy as np

from fusion.frames import A, E2, compose, enu_frame, geodetic_to_ecef, to_enu
from fusion.lie import exp_se3, pose

RANGE = 30.0


# ANCHOR: banana
def point_in_map(sigma_heading, rng, samples=600, sigma_position=0.2):
    """Samples of the map position of a point ``RANGE`` metres ahead of a car
    whose pose has the given uncertainty, and the first-order covariance of
    that position, with the fraction of samples inside its 95% ellipse."""
    x_map_car = pose()
    p_map_car = np.diag([sigma_position**2] * 2 + [1e-6] * 3 + [sigma_heading**2])
    x_car_point = pose(None, [RANGE, 0.0, 0.0])
    x_map_point, p = compose(x_map_car, p_map_car, x_car_point, np.zeros((6, 6)))
    cov = (x_map_point[:3, :3] @ p[:3, :3] @ x_map_point[:3, :3].T)[:2, :2]
    errors = rng.multivariate_normal(np.zeros(6), p_map_car, samples)
    points = np.array([(x_map_car @ exp_se3(e) @ x_car_point)[:2, 3] for e in errors])
    d = points - x_map_point[:2, 3]
    inside = np.mean(np.einsum("ni,ij,nj->n", d, np.linalg.inv(cov), d) < 5.991)
    return points, cov, inside
# ANCHOR_END: banana


def banana():
    rng = np.random.default_rng(3)
    out = {"range": RANGE, "cases": []}
    for degrees in (2.0, 15.0):
        points, cov, inside = point_in_map(np.deg2rad(degrees), rng)
        out["cases"].append({"heading_deg": degrees, "points": points, "cov": cov, "inside": inside})
    return out


# ANCHOR: curvature
def curvature(lat=np.deg2rad(45.0)):
    """How far below the tangent plane at a point the ground lies at a
    distance ``d`` east along the surface, against ``d``."""
    origin = enu_frame(lat, 0.0, 0.0)
    n = A / np.sqrt(1 - E2 * np.sin(lat) ** 2)  # so that d / (n cos lat) is the longitude step
    out = {"distance": [], "drop": []}
    for d in (100.0, 1_000.0, 10_000.0):
        east, north, up = to_enu(origin, geodetic_to_ecef(lat, d / (n * np.cos(lat)), 0.0))
        out["distance"].append(d)
        out["drop"].append(-up)
    return out
# ANCHOR_END: curvature


FIGURES = {"banana": banana, "curvature": curvature}
