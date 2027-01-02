---
type: statement
kind: definition
title: Clock, offset and skew
---

A *clock* is a function $c$ from true time to the time that it reads.
Against a reference clock $c_0$, over an interval short enough that its rate is constant, a clock reads

$$
	c(t) = c_0(t) + \theta + s \, (t - t_0) ,
$$

where $\theta$ is its *offset* at $t_0$ and $s$ its *skew*, the fractional error of its rate, usually quoted in parts per million.
