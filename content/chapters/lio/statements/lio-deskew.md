---
type: statement
kind: definition
title: Deskewing with an IMU
---

Let a sweep start at $t_0$, and let the estimator supply, in the sensor frame at $t_0$, the sensor's velocity $v_0$ and the gravity vector $g_0$.
Integrating the IMU's samples from $t_0$ by strapdown integration in that frame, as in [%full](statement:in-mechanization) with $g_0$ in place of $g$ and starting from the identity pose and $v_0$, gives the sensor's pose $x(t)$ relative to its pose at $t_0$, at every time of the sweep.
The point $p_k$, measured at $t_k$ in the sensor's frame at that time, is *deskewed* to the reference time $t_{\mathrm{ref}}$ by

$$
	\tilde p_k \defeq x(t_{\mathrm{ref}})^\inv \, x(t_k) \, p_k .
$$
