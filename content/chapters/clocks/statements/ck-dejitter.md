---
type: statement
kind: definition
title: De-jittering
---

Let a sensor fire at times $\tau_0 + k T$ with a known period $T$, and let its $k$-th message arrive at $a_k = \tau_0 + k T + \ell + \bfj_k$, a constant latency $\ell$ plus a nonnegative delay $\bfj_k$.
The *de-jittered* timestamp of message $k$ is

$$
	\hat\tau_k \defeq k T + \min_{k - w < i \le k} \, (a_i - i T) ,
$$

the lower envelope of the arrivals over the last $w$ messages, placed on the grid of the period.
It equals $\tau_0 + k T + \ell + \min_{k - w < i \le k} \bfj_i$.
