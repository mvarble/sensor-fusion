---
type: statement
kind: definition
title: Gaussian negative log-likelihood
---

Let a measurement with features $f$ have an error $e$ against a reference, and let a model predict the log-variance $s_\phi(f)$ of that error, with parameters $\phi$.
The *Gaussian negative log-likelihood* of a set of pairs $(f_k, e_k)$, up to a constant, is

$$
	\ell(\phi) \defeq \frac1n \sum_{k=1}^n \frac12 \Big( s_\phi(f_k) + e_k^2 \, \exp\big(-s_\phi(f_k)\big) \Big) .
$$
