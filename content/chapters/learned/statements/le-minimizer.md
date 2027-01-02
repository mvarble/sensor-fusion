---
type: statement
kind: proposition
title: What the likelihood learns
---

For a fixed value of the features, let the error $\bfe$ have second moment $m = \EE[\bfe^2]$, and consider the expected loss $\frac12 \EE\big[ s + \bfe^2 \exp(-s) \big]$ as a function of a single number $s$.
It is minimized at $\exp(s) = m$.
In particular, if the reference has its own error of variance $g$, independent of the measurement's error of variance $v$ and both of mean zero, the learned variance is $v + g$.
