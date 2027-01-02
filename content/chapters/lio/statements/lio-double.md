---
type: statement
kind: proposition
title: A measurement that repeats the prediction
---

Let a prediction have error $\bfe^-$ of variance $P$, and a measurement error $\bfe_z$ with variance $R_z$ and covariance $C$ with $\bfe^-$.
A Kalman update that assumes the two independent, with a measurement variance $R$, uses the gain $k = P / (P + R)$ and reports the variance $(1 - k) P$.
The error of its estimate, $(1 - k) \bfe^- + k \bfe_z$, has variance

$$
	(1 - k)^2 P + k^2 R_z + 2 k (1 - k) C .
$$

In particular, if the measurement is the prediction plus independent noise of variance $R$, so that $\bfe_z = \bfe^- + \bfn$, then $R_z = P + R$, $C = P$, and the true variance after the update is $P + k^2 R$, at least $P$, while the reported variance is $P R / (P + R)$, less than $R$.
