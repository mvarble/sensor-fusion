---
type: statement
kind: definition
title: Constant turn rate and velocity
---

The *CTRV* model has state $(x, y, \psi, v, \omega)$: a position in the plane, a heading, a speed and a turn rate.
Its deterministic motion is $\dot x = v \cos\psi$, $\dot y = v \sin\psi$, $\dot\psi = \omega$, with $v$ and $\omega$ constant, so over a step $\Delta$ with $\omega \ne 0$ the target moves along a circular arc:

$$
	\begin{aligned}
	x &\leftarrow x + \frac{v}{\omega} \big( \sin(\psi + \omega \Delta) - \sin\psi \big) , \\
	y &\leftarrow y + \frac{v}{\omega} \big( \cos\psi - \cos(\psi + \omega \Delta) \big) , \\
	\psi &\leftarrow \psi + \omega \Delta ,
	\end{aligned}
$$

with the limit $x \leftarrow x + v \Delta \cos\psi$, $y \leftarrow y + v \Delta \sin\psi$ as $\omega \to 0$.
Process noise enters as white noise on $\dot v$ and $\dot \omega$.
