---
type: statement
kind: definition
title: Sweep and deskewing
---

A *sweep* of a lidar is a finite set of timestamped points $(p_k, t_k)$, $k = 1, \dots, n$, with $t_k \in [t_0, t_0 + T]$, where $p_k$ is expressed in the sensor's frame at time $t_k$ and $T$ is the period of the sweep.
If $X(t) \in \SE(3)$ is the pose of the sensor at time $t$ and $t_{\mathrm{ref}} \in [t_0, t_0 + T]$ is a reference time, the *deskewed* sweep is

$$
	\tilde p_k \defeq X(t_{\mathrm{ref}})^\inv X(t_k) \, p_k , \qquad k = 1, \dots, n ,
$$

the same points expressed in the single frame of the sensor at $t_{\mathrm{ref}}$.
