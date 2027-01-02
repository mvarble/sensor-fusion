---
type: statement
kind: definition
title: Normal distributions transform
---

Partition $\bbR^3$ into cubes of side $s$.
For each cube $c$ containing enough target points, let $\mu_c$ and $\Sigma_c$ be their sample mean and covariance.
For a pose $x$, let $c(i)$ be the cube containing $x p_i$.
The *NDT cost* is

$$
	\tfrac{1}{2} \sum_{i} \norm{x p_i - \mu_{c(i)}}^2_{\Sigma_{c(i)}} ,
$$

summed over the source points that fall in occupied cubes, and it is minimised by Gauss–Newton, with the cubes $c(i)$ recomputed at each step.
