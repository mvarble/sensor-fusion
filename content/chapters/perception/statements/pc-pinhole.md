---
type: statement
kind: definition
title: The pinhole camera
---

A camera frame has its origin at the optical centre, its $z$ axis along the optical axis, its $x$ axis to the right of the image and its $y$ axis down.
The *intrinsic matrix* is

$$
	K \defeq \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix} ,
$$

with the focal lengths $f_x, f_y$ and the principal point $(c_x, c_y)$ in pixels.
A point $p = (X, Y, Z)$ in the camera frame with $Z > 0$ projects to the pixel

$$
	\pi(p) \defeq \Big( f_x \frac{X}{Z} + c_x , \; f_y \frac{Y}{Z} + c_y \Big) .
$$

A camera with pose $x$ in the world sees the world point $w$ at $\pi(x^\inv w)$, and the difference between that and a detected pixel is the *reprojection error*.
