---
type: statement
kind: definition
title: Global nearest neighbour
---

Given tracks $t = 1, \dots, n$ and detections $j = 1, \dots, m$, let $c_{tj}$ be the negative log-likelihood of detection $j$ under track $t$, infinite outside the gate, and let $c_0$ be the cost of leaving a track without a detection.
*Global nearest neighbour* association solves

$$
	\min_{\pi} \Big( \sum_{t \in \operatorname{dom} \pi} c_{t \pi(t)} + c_0 \, \big( n - \abs{\operatorname{dom} \pi} \big) \Big)
$$

over the partial injections $\pi$ from tracks to detections, and updates each track $t$ with detection $\pi(t)$.
