---
type: statement
kind: definition
title: Joint probabilistic data association
---

A *joint association event* $\theta$ assigns to each track $t$ either a detection $\theta(t)$ inside its gate or none, with no detection assigned to two tracks.
With detection probability $P_D$, a uniform density $\lambda$ of false detections, and $g_{tj}$ the Gaussian density of detection $j$ under track $t$, the posterior probability of $\theta$ is proportional to

$$
	\prod_{t : \theta(t) \ne \varnothing} \frac{P_D \, g_{t \theta(t)}}{\lambda} \prod_{t : \theta(t) = \varnothing} (1 - P_D) .
$$

The *association probabilities* are the marginals $\beta_{tj} \defeq \sum_{\theta : \theta(t) = j} \rmP(\theta)$, and $\beta_{t0}$ for no detection.
*JPDA* updates track $t$ with the combined innovation $e_t \defeq \sum_j \beta_{tj} e_{tj}$, and covariance

$$
	\beta_{t0} P + (1 - \beta_{t0}) (P - K S K^\T) + K \Big( \sum_j \beta_{tj} e_{tj} e_{tj}^\T - e_t e_t^\T \Big) K^\T .
$$
