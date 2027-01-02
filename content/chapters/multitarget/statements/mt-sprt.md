---
type: statement
kind: proposition
title: The sequential test on a track score
---

Let $0 < B < 1 < A$, and let a tentative track be confirmed at the first scan $\tau$ at which $L_\tau \ge \log A$ and deleted at the first at which $L_\tau \le \log B$.
Suppose that $\tau$ is finite almost surely under both hypotheses, and write $\rmP_0$ and $\rmP_1$ for the laws of the detections under $H_0$ and $H_1$.
Then

$$
	\rmP_0(\text{confirmed}) \le \frac{1}{A} \, \rmP_1(\text{confirmed}) \le \frac{1}{A} ,
	\qquad
	\rmP_1(\text{deleted}) \le B \, \rmP_0(\text{deleted}) \le B .
$$

In particular, for target error rates $\alpha$ of confirming clutter and $\beta$ of deleting a target, *Wald's thresholds* $A = (1 - \beta) / \alpha$ and $B = \beta / (1 - \alpha)$ give error rates of at most $\alpha / (1 - \beta)$ and $\beta / (1 - \alpha)$.
