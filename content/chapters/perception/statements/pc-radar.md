---
type: statement
kind: definition
title: A radar detection
---

A radar detection, in the sensor's plane, is a *range* $\varrho$, an *azimuth* $\alpha$ and a *range rate* $\dot \varrho$, of a reflecting point at $\varrho \, u(\alpha)$ with $u(\alpha) \defeq (\cos\alpha, \sin\alpha)$.
If the sensor moves with velocity $v$ and the point with velocity $v_{\mathrm{target}}$, both in the sensor's frame at that instant,

$$
	\dot \varrho = u(\alpha)^\T (v_{\mathrm{target}} - v) .
$$

The range rate is measured from the Doppler shift of the reflected wave, directly and accurately; the azimuth is measured from the phases across an array of antennas, and is far less accurate than the range.
