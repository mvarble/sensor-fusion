---
type: statement
kind: proposition
title: The cost of a timestamp error
---

Let a sensor move with pose $x(s)$, of rotation $r(s)$, in a fixed frame, with body twist $(v, \omega)$ at time $s$, so that $\tfrac{\rmd}{\rmd s} x(s) = x(s) \, (v, \omega)^\wedge$.
Let it measure, at time $s$, a point $p$ in its own frame, of a static object at $w = x(s) \, p$.
If the measurement is stamped $s + \delta$ and placed in the fixed frame with the pose at the stamp, the point is placed at $w' = x(s + \delta) \, p$, and

$$
	w' - w = \delta \, r(s) \, (v + \omega \times p) + O(\delta^2) .
$$
