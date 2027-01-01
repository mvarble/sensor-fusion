---
type: statement
kind: definition
title: A pose filter with a right error
---

The state is an estimate $\hat X \in \SE(3)$ and a covariance $P$, read as $X = \hat X \oplus \bfe$ with $\bfe \sim \calN(0, P)$.
Given an odometry increment $U$ with error covariance $Q$, the *prediction* is

$$
	\hat X \leftarrow \hat X U , \qquad P \leftarrow \Ad_{U^\inv} P \Ad_{U^\inv}^\T + Q .
$$

Given a measured pose $Z = X \oplus \bfv$ with $\bfv \sim \calN(0, R)$, the *update* forms the innovation $y \defeq Z \ominus \hat X$ and sets

$$
	K \defeq P (P + R)^\inv , \qquad \hat X \leftarrow \hat X \oplus K y , \qquad P \leftarrow (I - K) P .
$$
