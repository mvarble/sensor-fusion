---
type: statement
kind: definition
title: Monte Carlo localization with a likelihood field
---

The state is a planar pose $(x, y, \psi)$, represented by weighted particles.
The *likelihood field* of a map is the function $\delta$ giving, for each point of the plane, the distance to the nearest point of the map.
A scan of beam endpoints $b_1, \dots, b_m$ in the body frame has, at a particle placing the body at pose $x$, the likelihood

$$
	\prod_{k=1}^m \Big( (1 - \eta) \exp\big( -\tfrac{1}{2} \delta(x b_k)^2 / \sigma^2 \big) + \eta \Big) ,
$$

where $\sigma$ is the scale of a beam's error and $\eta \in (0, 1)$ the weight of a uniform component for beams that hit something not in the map.
*Monte Carlo localization* is the particle filter (*State Estimation*, §12.6) with the odometry as its dynamics and this likelihood.
