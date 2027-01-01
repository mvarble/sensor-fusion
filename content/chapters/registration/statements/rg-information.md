---
type: statement
kind: proposition
title: What known correspondences pin down
---

In the setting of [%full](statement:rg-known), with equal weights, suppose the target points are exact and each source point is measured with independent noise $\calN(0, \sigma^2 I)$.
In the coordinates $\tau = (\rho, \theta)$ of a right increment at the true pose, the Fisher information about the rotation, once the translation is marginalised out, is

$$
	\frac{1}{\sigma^2} \sum_{i=1}^n \big( \norm{p_i'}^2 I - p_i' p_i'^\T \big), \qquad p_i' \defeq p_i - \bar p ,
$$

where the $p_i$ are the noiseless source points and $\bar p$ is their centroid.
This is $\sigma^{-2}$ times the inertia tensor of the source points about their centroid.
A rotation vector $\theta$ is in its kernel exactly when every $p_i'$ is parallel to $\theta$.
So the information is singular exactly when the points are collinear, and the rotations it cannot see are those about their line.
