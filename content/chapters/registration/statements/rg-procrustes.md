---
type: statement
kind: theorem
title: Optimal rotation (Kabsch, Umeyama)
---

Let $M \in \bbR^{3 \times 3}$ have a singular value decomposition $M = U S V^\T$ with $S = \diag(s_1, s_2, s_3)$ and $s_1 \ge s_2 \ge s_3 \ge 0$, and let $D = \diag(1, 1, \det(U V^\T))$.
Then

$$
	\max_{R \in \SO(3)} \tr(R^\T M) = s_1 + s_2 + \det(U V^\T) \, s_3 ,
$$

and the maximum is attained at $R^\star = U D V^\T$.
The maximiser is unique if $\rank M \ge 2$ and, in the case $\det(U V^\T) = -1$, also $s_2 > s_3$.
