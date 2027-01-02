---
type: statement
kind: proposition
title: The Jacobians of projection
---

Let $x = (r, t)$ be a camera pose and $w$ a world point, let $p \defeq x^\inv w$, which is $r^\T (w - t)$, with $p = (X, Y, Z)$ and $Z > 0$, and let

$$
	D \defeq \begin{bmatrix} f_x / Z & 0 & -f_x X / Z^2 \\ 0 & f_y / Z & -f_y Y / Z^2 \end{bmatrix}
$$

be the derivative of $\pi$ at $p$.
The derivative of $\pi(x^\inv w)$ with respect to $w$ is $D \, r^\T$, and with respect to a right increment $\tau = (\rho, \theta)$ of the pose, $x \oplus \tau$, it is

$$
	D \, \big[ -I \;\; p^\wedge \big] .
$$
