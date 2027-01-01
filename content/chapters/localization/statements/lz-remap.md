---
type: statement
kind: definition
title: Degenerate directions and solution remapping
---

Let $H \succeq 0$ be the information of a registration in the coordinates $\tau = (\rho, \theta)$, let $L > 0$ be a length, and let $S \defeq \diag(I_3, L^\inv I_3)$.
The *scaled information* is $H_L \defeq S H S$, the information in coordinates $(\rho, L \theta)$, all in metres.
Given a threshold $\lambda_{\min} > 0$, a *degenerate direction* is an eigenvector of $H_L$ whose eigenvalue is below $\lambda_{\min}$.
If $V$ has as columns the other, *well-determined*, eigenvectors, *solution remapping* replaces a step $\delta$ by $S \, V V^\T S^\inv \delta$, its part along the well-determined directions.
