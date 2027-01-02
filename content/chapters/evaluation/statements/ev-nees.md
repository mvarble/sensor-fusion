---
type: statement
kind: proposition
title: Normalized error against an imperfect reference
---

Let an estimator report $\hat\bfx$ with covariance $P$, and let its error $\hat\bfx - x$ have mean zero and covariance $P$, so that it is consistent.
Let the reference be $\bfx_{\mathrm{ref}} = x + \bfg$, with $\bfg$ of mean zero and covariance $G$, independent of the estimator's error.
Then the normalized error squared against the reference has mean

$$
	\EE\big[ (\hat\bfx - \bfx_{\mathrm{ref}})^\top P^\inv (\hat\bfx - \bfx_{\mathrm{ref}}) \big] = n + \tr(P^\inv G) ,
$$

where $n$ is the dimension of the state.
