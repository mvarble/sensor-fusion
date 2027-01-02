---
type: statement
kind: definition
title: Iterative closest point
---

Let $p_1, \dots, p_n$ be source points, $q_1, \dots, q_m$ target points, $d > 0$ a *correspondence distance* and $x_0 \in \SE(3)$ an initial pose.
*Point-to-point ICP* repeats, for $k = 0, 1, 2, \dots$, two steps.

1. **Associate:** for each $i$, let $\pi_k(i)$ index the target point nearest to $x_k p_i$, and keep the pair if $\norm{x_k p_i - q_{\pi_k(i)}} < d$.
   Let $K_k$ be the set of kept indices.
2. **Align:** let $x_{k+1}$ solve the registration problem with the known correspondences $(p_i, q_{\pi_k(i)})$, $i \in K_k$, with equal weights.

It stops when $x_{k+1}$ is within a tolerance of $x_k$.
