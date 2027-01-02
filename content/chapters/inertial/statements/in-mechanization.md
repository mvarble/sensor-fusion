---
type: statement
kind: definition
title: Strapdown integration
---

*Strapdown integration* reconstructs the attitude $r$, velocity $v$ and position $p$ in the local level frame from the measurements, by integrating

$$
	\dot r = r \, \tilde \omega^\wedge , \qquad \dot v = r \tilde f + g , \qquad \dot p = v .
$$

Over a sample period $\Delta t$ with the measurements held constant, one step is

$$
	r \leftarrow r \Exp(\tilde \omega \, \Delta t) , \qquad
	p \leftarrow p + v \, \Delta t + \tfrac{1}{2} (r \tilde f + g) \, \Delta t^2 , \qquad
	v \leftarrow v + (r \tilde f + g) \, \Delta t ,
$$

with $r$ on the right of the last two the attitude at the start of the step.
