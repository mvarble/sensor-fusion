---
type: statement
kind: proposition
title: What the residuals see of a fault
---

In the linearised model $\bfy = G \xi + \bfepsilon$, with $\bfepsilon \sim \calN(f, \sigma^2 I)$ for a *fault* vector $f$, let $A \defeq (G^\T G)^\inv G^\T$ and $S \defeq I - G A$, the projection onto the orthogonal complement of the range of $G$.
The least-squares residuals are $\bfe = S \bfepsilon$, and

$$
	\frac{\norm{\bfe}^2}{\sigma^2} \sim \chi^2_{n - 4}(\lambda) , \qquad \lambda = \frac{f^\T S f}{\sigma^2} ,
$$

a noncentral $\chi^2$ law with $n - 4$ degrees of freedom and noncentrality $\lambda$.
The estimate is displaced by $A f$.
For a fault $f = b \, e_i$ on satellite $i$ alone, the horizontal displacement is $\abs{b} \, \norm{A_{\mathrm{H}} e_i}$, with $A_{\mathrm{H}}$ the horizontal rows of $A$ in a local frame, and $\lambda = b^2 S_{ii} / \sigma^2$, so

$$
	\text{horizontal displacement} = \mathrm{slope}_i \sqrt{\lambda} , \qquad \mathrm{slope}_i \defeq \frac{\sigma \, \norm{A_{\mathrm{H}} e_i}}{\sqrt{S_{ii}}} .
$$
