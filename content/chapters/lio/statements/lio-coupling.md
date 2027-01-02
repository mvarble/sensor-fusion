---
type: statement
kind: definition
title: Loose and tight coupling
---

Let an estimator's state include the pose $x$ of the sensor at a sweep's reference time, with a prior $\calN$-distributed right error of covariance $P^-$ about the IMU's prediction $\hat x^-$.

- A *loosely coupled* estimator registers the deskewed sweep to the map, starting from $\hat x^-$, and fuses the registered pose $z$ as a measurement $z = x \oplus \bfv$, with a covariance $R$ supplied by the registration.
- A *tightly coupled* estimator makes each correspondence's residual, such as $n_i^\T (x \, \tilde p_i - q_i)$ with variance $\sigma^2$, a measurement of the state, and finds the posterior mode

$$
	\hat x = \argmin_x \Big( \tfrac{1}{2} \norm{x \ominus \hat x^-}^2_{(P^-)^\inv} + \tfrac{1}{2 \sigma^2} \sum_i \big( n_i^\T (x \, \tilde p_i - q_i) \big)^2 \Big)
$$

by Gauss–Newton, re-deskewing and re-associating as the estimate moves; a filter that does this is an *iterated* extended Kalman filter.
