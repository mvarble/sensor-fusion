---
type: statement
kind: definition
title: Least-delay clock filter
---

Given exchanges at times $t^{(k)}$ with offset estimates $\hat\theta^{(k)}$ and round-trip delays $\delta^{(k)}$, the *least-delay filter* estimates the offset at exchange $k$ by fitting a line $\theta + s \, t$ by least squares to the $m$ exchanges of least delay among the last $w$, and evaluating the line at $t^{(k)}$.
