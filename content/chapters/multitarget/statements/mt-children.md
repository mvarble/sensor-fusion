---
type: statement
kind: proposition
title: The best children of a hypothesis
---

Fix a global hypothesis $\theta_{1:k-1}$ and the detections of scan $k$.
Let $C$ be the $n \times (m + n)$ matrix with $c_{tj} \defeq -2 \log (P_D \, g_{tj} / \lambda)$ for a detection $j$ in track $t$'s gate, $c_{t, m + t} \defeq -2 \log (1 - P_D)$, and $+\infty$ elsewhere.
The one-to-one assignments of the rows of $C$ to its columns correspond to the association events $\theta_k$, with a track's own extra column standing for a miss, and

$$
	\log w(\theta_{1:k}) = \log w(\theta_{1:k-1}) - \tfrac{1}{2} \sum_{t} c_{t \sigma(t)} + \text{const}
$$

for the assignment $\sigma$ of $\theta_k$, with the constant the same for all children.
So the children of largest weight are the assignments of least cost.
