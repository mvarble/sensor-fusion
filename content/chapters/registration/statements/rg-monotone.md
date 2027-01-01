---
type: statement
kind: proposition
title: ICP descends a truncated cost
---

Let

$$
	F(X) \defeq \sum_{i=1}^n \min\Big( \min_{1 \le j \le m} \norm{X p_i - q_j}^2, \; d^2 \Big) .
$$

The iterates of point-to-point ICP satisfy $F(X_{k+1}) \le F(X_k)$ for every $k$, so the costs $F(X_k)$ converge.
