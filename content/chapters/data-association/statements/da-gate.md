---
type: statement
kind: definition
title: Gate
---

Let a track have predicted measurement $\hat y$ and innovation covariance $S$.
Its *gate* of size $\gamma > 0$ is the set of measurements $y$ with

$$
	(y - \hat y)^\T S^\inv (y - \hat y) < \gamma .
$$

If the track is correct and the model holds, a measurement of its target falls inside the gate with probability $\rmP(\chi^2_d < \gamma)$, where $d$ is the dimension of the measurement.
