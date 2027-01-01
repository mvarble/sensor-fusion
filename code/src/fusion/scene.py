"""A synthetic street and a spinning lidar that scans it.

The street is made of the shapes that matter to a lidar on a road: a flat
ground, buildings as boxes, and poles as vertical cylinders. The lidar fires a
column of beams at each azimuth step while it spins, so every point it returns
has its own timestamp, which is what makes motion distortion possible later.
"""

from dataclasses import dataclass, field

import numpy as np

from .lie import exp_so3, pose, transform


@dataclass
class Scene:
    """Axis-aligned boxes ``(lo, hi)``, vertical poles ``(x, y, radius, height)``
    and the ground plane ``z = 0``."""

    boxes: list = field(default_factory=list)
    poles: list = field(default_factory=list)

    def cast(self, origins, directions, max_range):
        """The distance along each ray to the first surface, or ``inf``."""
        best = np.full(len(origins), np.inf)
        # The ground.
        with np.errstate(divide="ignore", invalid="ignore"):
            s = -origins[:, 2] / directions[:, 2]
        best = np.where((s > 0) & (s < best), s, best)
        # Boxes, by the slab method.
        for lo, hi in self.boxes:
            with np.errstate(divide="ignore", invalid="ignore"):
                a = (np.asarray(lo) - origins) / directions
                b = (np.asarray(hi) - origins) / directions
            near = np.nanmax(np.minimum(a, b), axis=1)
            far = np.nanmin(np.maximum(a, b), axis=1)
            hit = (near <= far) & (near > 0)
            best = np.where(hit & (near < best), near, best)
        # Poles: a circle in the plane, cut off at the pole's height.
        for x, y, radius, height in self.poles:
            o = origins[:, :2] - [x, y]
            d = directions[:, :2]
            a = np.einsum("ij,ij->i", d, d)
            b = 2 * np.einsum("ij,ij->i", o, d)
            c = np.einsum("ij,ij->i", o, o) - radius**2
            disc = b**2 - 4 * a * c
            with np.errstate(invalid="ignore", divide="ignore"):
                s = (-b - np.sqrt(disc)) / (2 * a)
            z = origins[:, 2] + s * directions[:, 2]
            hit = (disc > 0) & (s > 0) & (z > 0) & (z < height)
            best = np.where(hit & (s < best), s, best)
        return np.where(best < max_range, best, np.inf)


def street(rng=None, length=120.0, poles=True):
    """A straight street along x, with buildings on both sides and poles."""
    rng = np.random.default_rng(0) if rng is None else rng
    boxes = []
    for side in (-1, 1):
        x = -length / 2
        while x < length / 2:
            width = rng.uniform(8, 20)
            depth = rng.uniform(8, 15)
            setback = rng.uniform(9, 13)
            height = rng.uniform(6, 20)
            y0, y1 = sorted((side * setback, side * (setback + depth)))
            boxes.append(((x, y0, 0.0), (x + width, y1, height)))
            x += width + rng.uniform(1, 5)
    pole_list = []
    if poles:
        for x in np.arange(-length / 2 + 5, length / 2, 12.0):
            for side in (-1, 1):
                pole_list.append((x + rng.uniform(-1, 1), side * 7.5, 0.15, 6.0))
    return Scene(boxes, pole_list)


# ANCHOR: lidar
@dataclass
class Lidar:
    """A spinning lidar: ``beams`` elevation angles, ``steps`` azimuths per
    revolution, one revolution every ``period`` seconds."""

    elevations: np.ndarray = field(
        default_factory=lambda: np.deg2rad(np.linspace(-25, 15, 32))
    )
    steps: int = 1024
    period: float = 0.1
    max_range: float = 100.0
    sigma: float = 0.02

    def scan(self, scene, pose_at, t0=0.0, rng=None):
        """Scan ``scene`` while the sensor moves along ``pose_at(t)``.

        Returns the points in the sensor frame *at the time each was measured*,
        as a real lidar reports them, and those times.
        """
        rng = np.random.default_rng(1) if rng is None else rng
        azimuth = 2 * np.pi * np.arange(self.steps) / self.steps
        times = t0 + self.period * np.arange(self.steps) / self.steps
        az, el = np.meshgrid(azimuth, self.elevations, indexing="ij")
        local = np.stack(
            [np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], axis=-1
        )
        poses = np.stack([pose_at(t) for t in times])  # (steps, 4, 4)
        rays = np.einsum("sij,sbj->sbi", poses[:, :3, :3], local)
        origins = np.broadcast_to(poses[:, None, :3, 3], rays.shape)
        r = scene.cast(origins.reshape(-1, 3), rays.reshape(-1, 3), self.max_range)
        keep = np.isfinite(r)
        r = r[keep] + self.sigma * rng.standard_normal(keep.sum())
        points = local.reshape(-1, 3)[keep] * r[:, None]
        stamps = np.repeat(times, len(self.elevations))[keep]
        return points, stamps
# ANCHOR_END: lidar


def scan_static(scene, x, lidar=None, rng=None):
    """A scan from a sensor standing still at pose ``x``."""
    lidar = Lidar() if lidar is None else lidar
    points, _ = lidar.scan(scene, lambda t: x, rng=rng)
    return points


def to_world(x, points):
    """Points measured at pose ``x``, expressed in the world."""
    return transform(x, points)


# ANCHOR: drive
def lane_change(speed=20.0, ramp=3.0, start=-50.0, offset=3.5, duration=3.0, height=1.8):
    """A car that pulls away from rest, reaching ``speed`` after ``ramp``
    seconds at constant acceleration, and changes lane, moving ``offset`` to
    the left over ``duration`` seconds starting one second in. Returns the
    sensor's pose as a function of time, heading along the path."""

    def x(t):
        a = speed / ramp
        return start + np.where(t < ramp, 0.5 * a * t**2, 0.5 * a * ramp**2 + speed * (t - ramp))

    def y(t):
        s = np.clip((t - 1.0) / duration, 0.0, 1.0)
        return offset * (s - np.sin(2 * np.pi * s) / (2 * np.pi))

    def pose_at(t, h=1e-4):
        dx = (x(t + h) - x(t - h)) / (2 * h)
        dy = (y(t + h) - y(t - h)) / (2 * h)
        heading = np.arctan2(dy, max(dx, 1e-6))
        return pose(exp_so3([0.0, 0.0, heading]), [x(t), y(t), height])

    return pose_at


def sweeps(scene, pose_at, count, lidar=None, rng=None):
    """``count`` consecutive sweeps along ``pose_at``: each a tuple of the
    points, their times and the time the sweep started."""
    lidar = Lidar() if lidar is None else lidar
    rng = np.random.default_rng(3) if rng is None else rng
    for k in range(count):
        t0 = k * lidar.period
        points, times = lidar.scan(scene, pose_at, t0, rng)
        yield points, times, t0
# ANCHOR_END: drive


def tunnel(length=200.0, half_width=6.0, height=6.0):
    """A straight tunnel along x: two walls and a roof, and nothing else."""
    lo, hi = -length / 2, length / 2
    return Scene(
        boxes=[
            ((lo, half_width, 0.0), (hi, half_width + 1.0, height)),
            ((lo, -half_width - 1.0, 0.0), (hi, -half_width, height)),
            ((lo, -half_width - 1.0, height), (hi, half_width + 1.0, height + 1.0)),
        ]
    )


def survey(scene, poses, lidar=None, voxel=0.2, rng=None):
    """A prior map: scans taken at known ``poses``, in the world frame,
    reduced to one point per cube of side ``voxel``."""
    from .registration import voxel_downsample

    rng = np.random.default_rng(7) if rng is None else rng
    world = [transform(x, scan_static(scene, x, lidar, rng)) for x in poses]
    return voxel_downsample(np.vstack(world), voxel)
