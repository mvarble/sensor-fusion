---
type: statement
kind: definition
title: OSPA distance
---

Let $c > 0$, $p \ge 1$, and let $\{x_1, \dots, x_a\}$ and $\{y_1, \dots, y_b\}$ be finite sets of points with $a \le b$ and $b \ge 1$.
Their *optimal subpattern assignment distance* with cut-off $c$ and order $p$ is

$$
	\bar d_c^{(p)} \defeq \Big( \frac{1}{b} \Big( \min_{\sigma} \sum_{i=1}^a \min\big(\norm{x_i - y_{\sigma(i)}}, c\big)^p + c^p \, (b - a) \Big) \Big)^{1 / p} ,
$$

the minimum over injections $\sigma$ from $\{1, \dots, a\}$ into $\{1, \dots, b\}$, and it is $0$ between two empty sets [](cite:schuhmacher2008).
