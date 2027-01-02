---
type: statement
kind: definition
title: Probability hypothesis density
---

Let $\bfx$ be a random finite subset of the single-target state space $\bbX$, the *multi-target state*.
Its *first moment measure* is $A \mapsto \EE \abs{\bfx \cap A}$, the expected number of targets in $A$.
When this measure has a density $D$ with respect to Lebesgue measure, so that

$$
	\EE \abs{\bfx \cap A} = \int_A D(x) \dd x
$$

for every measurable $A \subseteq \bbX$, the function $D$ is the *probability hypothesis density*, PHD, or *intensity* of $\bfx$.
$\bfx$ is a *Poisson process* with intensity $D$ if its number of points is Poisson with mean $\int D$ and, given that number, its points are independent with density proportional to $D$.
