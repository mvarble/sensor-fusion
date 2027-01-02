---
type: statement
kind: proposition
title: Composing and inverting uncertain poses
---

Let $\bfx_{ab} = \hat x_{ab} \oplus \bfe_{ab}$ and $\bfx_{bc} = \hat x_{bc} \oplus \bfe_{bc}$ with independent $\bfe_{ab} \sim \calN(0, P_{ab})$ and $\bfe_{bc} \sim \calN(0, P_{bc})$.
To first order in the errors,

$$
	\bfx_{ab} \bfx_{bc} \approx \hat x_{ab} \hat x_{bc} \oplus \bfe_{ac} ,
	\qquad
	\bfe_{ac} \sim \calN\big( 0, \Ad_{\hat x_{bc}^\inv} P_{ab} \Ad_{\hat x_{bc}^\inv}^\T + P_{bc} \big) ,
$$

and

$$
	\bfx_{ab}^\inv \approx \hat x_{ab}^\inv \oplus \bfe_{ba} ,
	\qquad
	\bfe_{ba} \sim \calN\big( 0, \Ad_{\hat x_{ab}} P_{ab} \Ad_{\hat x_{ab}}^\T \big) .
$$
