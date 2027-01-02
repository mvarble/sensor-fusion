---
type: statement
kind: definition
title: Constraints as measurements
---

A *pseudo-measurement* is a relation that the state satisfies because of how the vehicle moves, used in a filter as if it were a measurement, with a small noise that covers how far the relation fails.

- The *non-holonomic constraint*: the velocity of the rear axle's centre, in the body frame, has no lateral and no vertical component, $(0, 1, 0) \, v_{\mathrm{body}} = 0$ and $(0, 0, 1) \, v_{\mathrm{body}} = 0$.
- The *zero-velocity update*, ZUPT, when the vehicle is known to be at rest: $v = 0$.
- The *zero angular rate update*, ZARU, at rest: the gyroscopes measure their biases, $\tilde \omega = b_g + \bfn_g$.
