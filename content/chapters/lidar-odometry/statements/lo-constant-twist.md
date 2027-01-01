---
type: statement
kind: definition
title: Constant-twist deskewing
---

Let $\xi \in \bbR^6$ be the twist of the sensor's motion over one sweep period, so that the motion is modelled by $X(t_{\mathrm{ref}})^\inv X(t) = \Exp\big( (t - t_{\mathrm{ref}}) \, \xi / T \big)$.
*Constant-twist deskewing* replaces each $p_k$ by

$$
	\tilde p_k \defeq \Exp(s_k \xi) \, p_k , \qquad s_k \defeq \frac{t_k - t_{\mathrm{ref}}}{T} .
$$
