---
type: statement
kind: proposition
title: What a plane pins down
---

At a pose $X = (R, t)$, let $m_i \defeq R^\T n_{\pi(i)}$ be the normal of the $i$-th correspondence expressed in the source frame.
The Gauss–Newton matrix of the point-to-plane cost in the coordinates $\tau = (\rho, \theta)$ of a right increment is

$$
	H = \sum_i a_i a_i^\T , \qquad a_i \defeq \begin{bmatrix} m_i \\ p_i \times m_i \end{bmatrix} .
$$

A direction $(\rho, \theta)$ is in the kernel of $H$ exactly when $m_i^\T \rho + (p_i \times m_i)^\T \theta = 0$ for every $i$, that is, when the infinitesimal motion $\rho + \theta \times p_i$ of every source point is tangent to its plane.
