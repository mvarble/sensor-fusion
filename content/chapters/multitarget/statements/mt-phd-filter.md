---
type: statement
kind: theorem
title: The PHD recursion
---

Suppose that each target survives a scan with probability $P_S$ and then moves by a transition density $f$, that new targets appear as a Poisson process of intensity $\gamma$, that each target is detected with probability $P_D$ and then gives one detection with density $g(z \mid x)$, and that the false detections are a Poisson process of intensity $\kappa$, everything independent.
If the multi-target state before a scan is a Poisson process with intensity $D$, then the multi-target state after the motion is a Poisson process with intensity

$$
	D^-(x) = \gamma(x) + P_S \int f(x \mid x') \, D(x') \dd x' ,
$$

and, given the set $\bfz = z_{1:m}$ of the scan's detections, the multi-target state has intensity

$$
	D^+(x) = (1 - P_D) \, D^-(x) + \sum_{j=1}^m \frac{P_D \, g(z_j \mid x) \, D^-(x)}{\kappa(z_j) + \int P_D \, g(z_j \mid \xi) \, D^-(\xi) \dd \xi} .
$$

The *PHD filter* applies these two maps at every scan, treating the multi-target state as Poisson with the current intensity each time [](cite:mahler2003).
