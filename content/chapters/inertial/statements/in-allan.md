---
type: statement
kind: definition
title: Allan variance
---

Let $\bfy$ be a stationary rate signal, or one with stationary increments, and for an averaging time $\tau > 0$ let $\bar \bfy_k \defeq \tau^\inv \int_{k \tau}^{(k + 1) \tau} \bfy_s \dd s$ be its average over the $k$-th interval of length $\tau$.
The *Allan variance* at $\tau$ is

$$
	\sigma^2(\tau) \defeq \tfrac{1}{2} \EE \big[ (\bar \bfy_{k+1} - \bar \bfy_k)^2 \big] ,
$$

and its square root $\sigma(\tau)$ is the *Allan deviation*.
From samples, it is estimated by averaging the squared differences over every pair of adjacent intervals, overlapping or not.
