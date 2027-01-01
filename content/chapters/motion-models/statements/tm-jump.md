---
type: statement
kind: definition
title: Jump Markov model
---

A *jump Markov model* has a discrete *mode* $\bfr_k \in \{1, \dots, M\}$, a Markov chain with transition probabilities $\pi_{ij} \defeq \rmP(\bfr_k = j \mid \bfr_{k-1} = i)$, and a continuous state whose transition and measurement depend on the current mode:

$$
	\bfx_k = f_{\bfr_k}(\bfx_{k-1}) + \bfw_k , \qquad \bfy_k = h(\bfx_k) + \bfv_k ,
$$

with $\bfw_k \sim \calN(0, Q_{\bfr_k})$ and $\bfv_k \sim \calN(0, R)$ independent of everything else.
