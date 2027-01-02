---
type: statement
kind: proposition
title: The depth error of stereo
---

A rectified stereo pair with focal length $f$ and baseline $B$ sees a point at depth $Z$ with disparity $d = f B / Z$, and estimates its depth by $\hat Z = f B / \tilde d$ from a measured disparity $\tilde d = d + \bfeta$, with $\bfeta$ of mean zero and standard deviation $\sigma_d$.
To leading order in $\sigma_d / d$, the standard deviation and the bias of $\hat Z$ are

$$
	\frac{Z^2 \sigma_d}{f B} \qquad \text{and} \qquad \frac{Z^3 \sigma_d^2}{(f B)^2} .
$$
