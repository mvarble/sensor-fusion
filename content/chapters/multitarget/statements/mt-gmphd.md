---
type: statement
kind: proposition
title: The Gaussian mixture PHD filter
---

Suppose that $f(x \mid x') = \varphi(x; F x', Q)$, $g(z \mid x) = \varphi(z; H x, R)$, $P_S$ and $P_D$ are constants, and $\gamma$ and $D$ are Gaussian mixtures, $D = \sum_i w_i \, \varphi(\cdot\,; m_i, P_i)$.
Then $D^-$ and $D^+$ are Gaussian mixtures.
$D^-$ has the components of $\gamma$ and the components $P_S w_i \, \varphi(\cdot\,; F m_i, F P_i F^\T + Q)$.
With $D^- = \sum_i w_i \, \varphi(\cdot\,; m_i, P_i)$ and, for each component, the Kalman quantities $S_i = H P_i H^\T + R$, $K_i = P_i H^\T S_i^\inv$ and $P_i^+ = P_i - K_i H P_i$, $D^+$ has the components $(1 - P_D) w_i \, \varphi(\cdot\,; m_i, P_i)$ and, for each detection $z_j$, the components

$$
	w_{ij} \, \varphi\big(\cdot\,; m_i + K_i (z_j - H m_i), P_i^+\big) ,
	\qquad
	w_{ij} \defeq \frac{P_D w_i \, \varphi(z_j; H m_i, S_i)}{\kappa(z_j) + \sum_l P_D w_l \, \varphi(z_j; H m_l, S_l)} .
$$
