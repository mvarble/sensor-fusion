---
type: statement
kind: proposition
title: ICP descends a truncated cost
---

Let

$$
	F(x) \defeq \sum_{i=1}^n \min\Big( \min_{1 \le j \le m} \norm{x p_i - q_j}^2, \; d^2 \Big) .
$$

The iterates of point-to-point ICP satisfy $F(x_{k+1}) \le F(x_k)$ for every $k$, so the costs $F(x_k)$ converge.
