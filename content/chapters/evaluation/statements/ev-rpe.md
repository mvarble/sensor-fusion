---
type: statement
kind: definition
title: Relative pose error
---

Let an estimator report poses $\hat x_k$ and a reference report $x_k$.
For a distance $\Delta$, let $j(i)$ be the first index at which the reference has travelled at least $\Delta$ beyond $x_i$.
The *relative pose error* of segment $i$ is the translation of

$$
	\big( x_i^\inv x_{j(i)} \big)^\inv \big( \hat x_i^\inv \hat x_{j(i)} \big) ,
$$

the discrepancy between the estimated and the true motion over the segment.
