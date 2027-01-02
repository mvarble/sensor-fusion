---
type: statement
kind: definition
title: Absolute trajectory error
---

Let an estimator report positions $\hat p_k$ and a reference report $p_k$, at the same times $k = 1, \ldots, n$.
The *absolute trajectory error* is

$$
	\mathrm{ATE} \defeq \min_{x \in \SE(3)} \Big( \frac1n \sum_{k=1}^n \abs{x \, \hat p_k - p_k}^2 \Big)^{1/2} ,
$$

and the *unaligned* error is the same root mean square with $x$ the identity.
