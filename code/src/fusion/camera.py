"""The pinhole camera: projection, its Jacobians, and the depth of a point
seen by a rectified stereo pair.

Camera coordinates have z along the optical axis, x to the right and y down.
"""

import numpy as np

from .lie import hat


# ANCHOR: project
def project(k, p):
    """The pixel coordinates of the camera-frame points ``p`` (rows) under the
    intrinsic matrix ``k``."""
    uvw = p @ k.T
    return uvw[:, :2] / uvw[:, 2:3]


def project_jacobians(k, x, w):
    """For a camera with pose ``x`` in the world and a world point ``w``, the
    Jacobians of the pixel with respect to the point and to a right increment
    ``(rho, theta)`` of the pose."""
    r, t = x[:3, :3], x[:3, 3]
    pc = r.T @ (w - t)  # the point in the camera frame
    fx, fy = k[0, 0], k[1, 1]
    X, Y, Z = pc
    d_pc = np.array([[fx / Z, 0.0, -fx * X / Z**2], [0.0, fy / Z, -fy * Y / Z**2]])
    # (x Exp(tau))^-1 w = Exp(-tau) pc, whose derivative at tau = 0 is [-I, pc^].
    return d_pc @ r.T, d_pc @ np.hstack([-np.eye(3), hat(pc)])
# ANCHOR_END: project


# ANCHOR: stereo
def stereo_depth(focal, baseline, disparity):
    """The depth of a point whose images in a rectified pair are ``disparity``
    pixels apart."""
    return focal * baseline / disparity
# ANCHOR_END: stereo
