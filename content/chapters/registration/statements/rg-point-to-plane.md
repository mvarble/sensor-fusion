---
type: statement
kind: definition
title: Point-to-plane cost
---

Let each target point $q_j$ carry a unit normal $n_j$ of the surface it samples.
Given correspondences $(p_i, q_{\pi(i)})$, the *point-to-plane* cost of a pose $x$ is

$$
	\sum_{i} \big( n_{\pi(i)}^\T (x p_i - q_{\pi(i)}) \big)^2 ,
$$

the sum of squared distances from the transformed source points to the tangent planes of the target at their correspondents.
*Point-to-plane ICP* alternates association, as in [%full](statement:rg-icp), with one Gauss–Newton step on this cost.
