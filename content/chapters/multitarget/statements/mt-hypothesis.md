---
type: statement
kind: definition
title: Global hypothesis
---

For a fixed set of tracks, a *global hypothesis* after $k$ scans is a sequence $\theta_1, \dots, \theta_k$ of association events, each a partial injection from tracks to that scan's detections, as in [%full](statement:da-jpda).
Its *weight* is the posterior probability of the sequence given the detections, which by the Markov property factorises over scans:

$$
	w(\theta_{1:k}) \propto w(\theta_{1:k-1}) \prod_{t \in \operatorname{dom} \theta_k} \frac{P_D \, g_{t \theta_k(t)}}{\lambda} \prod_{t \notin \operatorname{dom} \theta_k} (1 - P_D) ,
$$

where $g_{tj}$ is the Gaussian density of detection $j$ under track $t$'s prediction given $\theta_{1:k-1}$.
*Multiple hypothesis tracking* keeps a few global hypotheses of largest weight, each with its own filtered state for every track.
