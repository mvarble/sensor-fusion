---
type: statement
kind: definition
title: The measurements of an inertial unit
---

Let the body of an *inertial measurement unit*, IMU, have attitude $r \in \SO(3)$ in a local level frame in which gravity is $g$, angular velocity $\omega$ in its own frame, and acceleration $a$ in the local frame.
Its *gyroscopes* measure

$$
	\tilde \omega = \omega + b_g + \bfn_g ,
$$

and its *accelerometers* measure the *specific force*, the acceleration less gravity in the body frame,

$$
	\tilde f = r^\T (a - g) + b_a + \bfn_a ,
$$

where the *biases* $b_g$ and $b_a$ vary slowly and the *noises* $\bfn_g$ and $\bfn_a$ are white.
