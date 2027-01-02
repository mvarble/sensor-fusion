---
type: statement
kind: proposition
title: The two-way exchange
---

A client sends a request at $t_1$ on its clock, which the server receives at $t_2$ on its own; the server replies at $t_3$, which the client receives at $t_4$.
Let the server's clock be ahead of the client's by a constant $\theta$, and let the request take $d_{\mathrm{out}}$ and the reply $d_{\mathrm{back}}$ in true time.
Then the round-trip delay and the offset estimate

$$
	\delta \defeq (t_4 - t_1) - (t_3 - t_2) ,
	\qquad
	\hat\theta \defeq \frac{(t_2 - t_1) - (t_4 - t_3)}{2}
$$

satisfy $\delta = d_{\mathrm{out}} + d_{\mathrm{back}}$ and

$$
	\hat\theta - \theta = \frac{d_{\mathrm{out}} - d_{\mathrm{back}}}{2} ,
$$

so that $\abs{\hat\theta - \theta} \le \delta / 2$.
