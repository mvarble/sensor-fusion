---
type: statement
kind: definition
title: Murty's ranking of assignments
---

Let $C$ be a matrix with at least as many columns as rows.
A *subproblem* is the set of assignments of the rows to distinct columns that contain a given set of *forced* pairs and none of a given set of *forbidden* pairs.
*Murty's algorithm* keeps a priority queue of subproblems keyed by the cost of their best assignment, starting from the unconstrained problem, and repeats:

1. pop the subproblem whose best assignment $\sigma$ is cheapest, and output $\sigma$;
2. let $r_1, \dots, r_l$ be the rows that the subproblem does not force, and for $i = 1, \dots, l$ push the subproblem that also forces $(r_1, \sigma(r_1)), \dots, (r_{i-1}, \sigma(r_{i-1}))$ and forbids $(r_i, \sigma(r_i))$, if it has an assignment of finite cost.

The assignments it outputs are all the assignments of $C$, in order of increasing cost [](cite:murty1968).
