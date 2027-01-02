---
type: statement
kind: definition
title: The frames of a vehicle
---

A *frame* is an origin with a right-handed orthonormal basis.
For frames $a$ and $b$, the *pose of $b$ in $a$* is the element $x_{ab} \in \SE(3)$ that carries the coordinates of a point in $b$ to its coordinates in $a$.
Poses compose by $x_{ac} = x_{ab} \, x_{bc}$ and invert by $x_{ba} = x_{ab}^\inv$.
A vehicle carries the following frames.

- The *map frame*, fixed to the Earth, in which the prior map and the global position are expressed.
  The vehicle's pose in it does not drift, but its estimate may jump when a correction arrives.
- The *odometry frame*, fixed to the Earth, in which the vehicle's pose is the integral of its measured motion.
  Its estimate is continuous, but drifts without bound.
- The *body frame*, fixed to the vehicle at a chosen reference point, usually the middle of the rear axle on the ground, with $x$ forward, $y$ left and $z$ up.
- A *sensor frame* for each sensor, fixed to the vehicle, whose pose in the body frame is the sensor's *extrinsic calibration*.
