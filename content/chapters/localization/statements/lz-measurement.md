---
type: statement
kind: definition
title: Registration as a measurement
---

Let $\hat X$ minimise the point-to-plane cost of a scan against a prior map, and let $H$ be the Gauss–Newton matrix of that cost at $\hat X$, with each residual divided by the standard deviation $\sigma$ of a point's distance to its plane.
The *registration measurement* is $\hat X$, read as the true pose $X$ perturbed on the right, $\hat X = X \oplus \bfv$, with *claimed information* $H$, that is $\bfv \sim \calN(0, H^\inv)$ when $H \succ 0$.
