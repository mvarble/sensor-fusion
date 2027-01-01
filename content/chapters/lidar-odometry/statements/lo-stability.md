---
type: statement
kind: proposition
title: Stability of deskewing with the previous motion
---

Consider one direction of the motion, and suppose that registering a sweep deskewed with a twist whose component in that direction is in error by $d$ returns a pose in error by $-c \, d$ in that direction, for a constant $c$.
Suppose further that each sweep is deskewed with the difference of the two previous estimates, the constant-velocity prediction, and that the true motion is the same from sweep to sweep.
Then the errors $e_k$ of the estimates satisfy

$$
	e_k = -c \, (e_{k-1} - e_{k-2}) ,
$$

and they tend to zero from every initial condition if and only if $-1 < c < \tfrac{1}{2}$.
