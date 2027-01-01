---
type: statement
kind: definition
title: Interacting multiple model filter
---

The *IMM filter* keeps, for each mode $j$, a Gaussian $\calN(m_j, P_j)$ approximating the law of the state given the measurements and $\bfr_{k-1} = j$, and the mode probabilities $\mu_j$.
One cycle, on the arrival of $y_k$:

1. **Mix:** with $c_j \defeq \sum_i \pi_{ij} \mu_i$ and $\mu_{i \mid j} \defeq \pi_{ij} \mu_i / c_j$, start filter $j$ from the moment-matched mixture
   $$
   	m_j^0 \defeq \sum_i \mu_{i \mid j} m_i , \qquad P_j^0 \defeq \sum_i \mu_{i \mid j} \big( P_i + (m_i - m_j^0)(m_i - m_j^0)^\T \big) .
   $$
2. **Filter:** run the (extended) Kalman filter of mode $j$ from $(m_j^0, P_j^0)$ through one prediction and the update by $y_k$, giving $(m_j, P_j)$ and the likelihood $\Lambda_j$ of the innovation.
3. **Reweight:** set $\mu_j \propto \Lambda_j c_j$, normalised to sum to one.
4. **Combine,** for output only: $m \defeq \sum_j \mu_j m_j$, with covariance $\sum_j \mu_j \big( P_j + (m_j - m)(m_j - m)^\T \big)$.
