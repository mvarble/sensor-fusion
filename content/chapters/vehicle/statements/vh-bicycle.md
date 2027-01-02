---
type: statement
kind: definition
title: The kinematic bicycle model
---

Let a car have wheelbase $L$, and let its body frame have its origin at the middle of the rear axle, with heading $\psi$ in the plane.
The *kinematic bicycle model* merges each axle's two wheels into one, assumes that the wheels roll without slipping sideways, and gives the front wheel a steering angle $\delta$.
With speed $v$ at the rear axle,

$$
	\dot x = v \cos\psi , \qquad \dot y = v \sin\psi , \qquad \dot \psi = \frac{v \tan\delta}{L} .
$$

At the rear axle, the velocity lies along the body's $x$ axis: the lateral velocity is zero.
