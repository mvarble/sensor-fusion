---
type: statement
kind: definition
title: Registration as a measurement
---

Let $\hat x$ minimise the point-to-plane cost of a scan against a prior map, and let $H$ be the Gauss–Newton matrix of that cost at $\hat x$, with each residual divided by the standard deviation $\sigma$ of a point's distance to its plane.
The *registration measurement* is $\hat x$, read as the true pose $x$ perturbed on the right, $\hat x = x \oplus \bfv$, with *claimed information* $H$, that is $\bfv \sim \calN(0, H^\inv)$ when $H \succ 0$.
