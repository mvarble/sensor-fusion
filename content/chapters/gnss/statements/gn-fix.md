---
type: statement
kind: proposition
title: The least-squares fix and its dilution of precision
---

Let $G$ be the $n \times 4$ matrix with rows $(-u_i^\T, 1)$, where $u_i$ is the unit vector from the receiver to satellite $i$, with $n \ge 4$ and $G$ of full rank.
If the $\bfepsilon_i$ are independent with variance $\sigma^2$, the Gauss–Newton estimate of $(p, \beta)$ has, to first order, covariance

$$
	\sigma^2 (G^\T G)^\inv .
$$

With $Q$ the upper-left $3 \times 3$ block of $(G^\T G)^\inv$ expressed in a local east-north-up frame, the *horizontal* and *vertical dilutions of precision* are $\mathrm{HDOP} \defeq \sqrt{Q_{11} + Q_{22}}$ and $\mathrm{VDOP} \defeq \sqrt{Q_{33}}$, so that the horizontal and vertical errors have root-mean-square $\sigma \, \mathrm{HDOP}$ and $\sigma \, \mathrm{VDOP}$.
