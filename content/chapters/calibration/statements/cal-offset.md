---
type: statement
kind: definition
title: Time offset from angular rates
---

Let sensor a report angular rates $\omega_a$ at times $t_k$, and sensor b report angular rates $\omega_b$ stamped at times $s_j$ that are late by an unknown offset $d$, so that the sample stamped $s_j$ was measured at $s_j - d$.
For a candidate offset $\delta$, let $m_k(\delta)$ be the norm of $\omega_b$ interpolated to the stamp $t_k + \delta$.
The *correlation estimate* of $d$ is the candidate $\delta$ that maximizes the sample correlation between $\abs{\omega_a(t_k)}$ and $m_k(\delta)$ over $k$.
