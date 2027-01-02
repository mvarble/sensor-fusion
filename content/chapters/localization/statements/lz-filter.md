---
type: statement
kind: definition
title: A pose filter with a right error
---

The state is an estimate $\hat x \in \SE(3)$ and a covariance $P$, read as $x = \hat x \oplus \bfe$ with $\bfe \sim \calN(0, P)$.
Given an odometry increment $u$ with error covariance $Q$, the *prediction* is

$$
	\hat x \leftarrow \hat x u , \qquad P \leftarrow \Ad_{u^\inv} P \Ad_{u^\inv}^\T + Q .
$$

Given a measured pose $z = x \oplus \bfv$ with $\bfv \sim \calN(0, R)$, the *update* forms the innovation $y \defeq z \ominus \hat x$ and sets

$$
	K \defeq P (P + R)^\inv , \qquad \hat x \leftarrow \hat x \oplus K y , \qquad P \leftarrow (I - K) P .
$$
