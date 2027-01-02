---
type: statement
kind: definition
title: Residual-based RAIM and the protection level
---

*Receiver autonomous integrity monitoring*, RAIM, by the residual test raises an alarm when $\norm{\bfe}^2 / \sigma^2$ exceeds the threshold $T$ at which the central $\chi^2_{n-4}$ law has tail probability $P_{\mathrm{FA}}$, the allowed probability of false alarm.
Given an allowed probability of missed detection $P_{\mathrm{MD}}$, let $\lambda_{\mathrm{det}}$ be the noncentrality at which $\rmP(\chi^2_{n-4}(\lambda_{\mathrm{det}}) \le T) = P_{\mathrm{MD}}$.
The *horizontal protection level* is

$$
	\mathrm{HPL} \defeq \max_i \mathrm{slope}_i \, \sqrt{\lambda_{\mathrm{det}}} ,
$$

the largest horizontal error that a fault on a single satellite can cause before the test detects it with probability $1 - P_{\mathrm{MD}}$.
