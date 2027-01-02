---
type: statement
kind: definition
title: Geodetic, Earth-centred and local coordinates
---

The *Earth-centred, Earth-fixed* frame, ECEF, has its origin at the Earth's centre of mass, its $z$ axis along the mean axis of rotation and its $x$ axis through the prime meridian.
The WGS 84 *ellipsoid* is the ellipsoid of revolution about the $z$ axis with semi-major axis $a = 6\,378\,137$ m and flattening $f = 1 / 298.257223563$, with squared eccentricity $e^2 = f (2 - f)$.
A point's *geodetic coordinates* are its latitude $\varphi$, the angle between the equatorial plane and the ellipsoid's normal through the point, its longitude $\lambda$, and its height $h$ above the ellipsoid along that normal.
With $N(\varphi) \defeq a / \sqrt{1 - e^2 \sin^2 \varphi}$, its ECEF coordinates are

$$
	\begin{bmatrix} (N + h) \cos\varphi \cos\lambda \\ (N + h) \cos\varphi \sin\lambda \\ \big( N (1 - e^2) + h \big) \sin\varphi \end{bmatrix} .
$$

The *east-north-up* frame, ENU, at a geodetic point has its origin there, its $z$ axis along the ellipsoid's outward normal, and its $y$ axis toward the north pole in the tangent plane.
