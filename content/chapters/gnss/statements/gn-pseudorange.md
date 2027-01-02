---
type: statement
kind: definition
title: Pseudorange
---

Let a receiver at $p \in \bbR^3$, in ECEF, track satellites at known positions $s_1, \dots, s_n$.
The *pseudorange* of satellite $i$ is the signal's travel time, measured by the receiver's clock, times the speed of light:

$$
	\bfy_i = \norm{s_i - p} + \beta + \bfepsilon_i ,
$$

where $\beta$ is the receiver's clock offset times the speed of light, and $\bfepsilon_i$ collects what remains of the satellite's clock and orbit errors, of the atmosphere's delays after correction, of multipath, and of the receiver's noise.
