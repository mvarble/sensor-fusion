---
type: statement
kind: definition
title: Track score
---

Let a track be followed over scans $1, \dots, k$, with detection probability $P_D$ and a uniform density $\lambda$ of false detections.
At each scan the track is either given a detection $j$, with Gaussian density $g_j$ under the track's prediction, or none.
The *track score* is

$$
	L_k \defeq \sum_{\text{hits}} \log \frac{P_D \, g_j}{\lambda} + \sum_{\text{misses}} \log (1 - P_D) .
$$

It is the logarithm of the likelihood ratio of the track's detections under two hypotheses: $H_1$, that they come from one target moving as the model says, against $H_0$, that they are all clutter.
