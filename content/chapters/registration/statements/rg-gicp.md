---
type: statement
kind: definition
title: Generalized ICP
---

Suppose each source point is a sample $\bfp_i \sim \calN(\hat p_i, C^p_i)$ and each target point a sample $\bfq_j \sim \calN(\hat q_j, C^q_j)$, all independent, and that the correspondence $(i, j)$ means $X \hat p_i = \hat q_j$.
Then $\bfq_j - X \bfp_i \sim \calN(0, C^q_j + R C^p_i R^\T)$, and the negative log-likelihood of the correspondences is, up to a constant,

$$
	\tfrac{1}{2} \sum_i \norm{q_{\pi(i)} - X p_i}^2_{C^q_{\pi(i)} + R C^p_i R^\T} .
$$

*Generalized ICP* alternates association with Gauss–Newton steps on this cost.
In *plane-to-plane* GICP each covariance is a thin disc, $C = V \diag(\epsilon, 1, 1) V^\T$, where the first column of the orthogonal matrix $V$ is the local normal and $\epsilon$ is small.
