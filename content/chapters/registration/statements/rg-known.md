---
type: statement
kind: definition
title: Registration with known correspondences
---

Let $p_1, \dots, p_n \in \bbR^3$ be *source* points and $q_1, \dots, q_n \in \bbR^3$ *target* points, with weights $w_1, \dots, w_n > 0$ summing to $1$.
The pair $(p_i, q_i)$ is a *correspondence*: the two points are measurements of one point of the world, in the source frame and in the target frame.
The *registration problem with known correspondences* is to find

$$
	\hat x \in \argmin_{x \in \SE(3)} \; \sum_{i=1}^n w_i \norm{x p_i - q_i}^2 .
$$
