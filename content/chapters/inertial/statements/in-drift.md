---
type: statement
kind: proposition
title: How dead reckoning drifts
---

Let a level IMU at rest be integrated from its true state, with constant biases $b_g$ and $b_a$ and white noises of densities $N$ (angular random walk) and $V$ (velocity random walk).
To first order in the errors, the position error along one horizontal axis is the sum of four independent terms, with standard deviations

$$
	\tfrac{1}{2} \sigma_{b_a} t^2 , \qquad
	\tfrac{1}{\sqrt 3} V t^{3/2} , \qquad
	\tfrac{1}{6} \abs{g} \, \sigma_{b_g} t^3 , \qquad
	\tfrac{1}{\sqrt{20}} \abs{g} N t^{5/2} ,
$$

from the accelerometer bias, the velocity random walk, the gyro bias about the other horizontal axis, and the angular random walk about it, where $\sigma_{b_a}$ and $\sigma_{b_g}$ are the standard deviations of the biases.
