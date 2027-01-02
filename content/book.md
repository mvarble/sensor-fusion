---
title: Sensor Fusion
subtitle: Localization, tracking and calibration for autonomous vehicles, with the code that runs them
parts:
    - title: Sensors
      chapters: [frames, inertial, gnss, vehicle, perception]
    - title: Registration and localization
      chapters: [registration, lidar-odometry, localization, lio]
    - title: Tracking
      chapters: [motion-models, data-association, multitarget]
    - title: Time and calibration
      chapters: [clocks, calibration]
    - title: Evaluation and learning
      chapters: [evaluation, learned]
---

A vehicle that drives itself has to answer three questions many times a second.
Where is it?
What else is on the road, and where is that going?
And can the numbers its sensors report be trusted, in time, in frame and in value?
The mathematics behind the answers is the mathematics of state estimation, which the companion volume, [*State Estimation*](https://mvarble.github.io/state-estimation/), develops: Gaussian inference, least squares, filtering and smoothing, factor graphs and estimation on Lie groups.
This book is about what has to be added to that mathematics before it can drive a car.

What has to be added is of three kinds.
The first is the sensors themselves: what a lidar, a radar, a camera, an inertial unit and a satellite receiver measure, how each one errs, and how its measurement becomes a likelihood.
The second is the problems that the sensors create and that the general theory does not mention: which point of one scan corresponds to which of another, which detection belongs to which track, which clock a timestamp was read from, and where one sensor sits on the vehicle relative to another.
The third is the practice: how the algorithms that solve these problems behave on real data, how they fail, and how the failures are detected.

## What the reader is assumed to know

The reader is assumed to know the companion volume, or its equivalent, together with the coursework of a doctoral student in mathematics.
Nothing from the companion volume is derived again.
Where a result from it is used, it is cited by chapter and section, as in *State Estimation*, §11.4, and its notation is kept, except that rotations and poses are written in lowercase: uncertain quantities are bold, a function is never named by its argument, increments on a Lie group compose on the right, and a twist lists its translation before its rotation.

No knowledge of the sensors, of the engineering of autonomous vehicles or of its vocabulary is assumed.
Every term of art is defined before it is used.

## The code

Every algorithm in the book is implemented in a small Python package, `fusion`, which lives beside the text in the same repository.
The text quotes the package rather than paraphrasing it: each listing is an excerpt of a file that is tested, and its caption names the file and the lines and links to them.
The figures are computed by the same code, from simulated sensors whose true states are known, so that every claim an experiment makes about an algorithm's accuracy can be checked against the truth.
The package is written to be read beside the text, with its names following the text's symbols, and it trades speed for clarity wherever the two conflict.

## What the book does

The book is being written a part at a time, and the plan is as follows.

- **Sensors:** frames, clocks and timestamps; inertial sensing and its error models; satellite navigation, its geometry and its integrity monitoring; wheel odometry and the kinematics of a car; and the measurement models of cameras and radar.
- **Registration and localization:** point-set registration; lidar odometry and the distortion that a moving sensor introduces into its own scan; localization against a prior map, and the detection of degenerate geometry; and lidar-inertial odometry.
- **Tracking:** motion models of other road users; data association, and why the identities of tracks are swapped; and tracking many targets at once.
- **Time and calibration:** clock synchronization; extrinsic and temporal calibration between sensors; and continuous-time trajectories.
- **Learning and evaluation:** learned components inside estimators; and the evaluation of localization and the guarantees of integrity.

The chapters present so far are listed in the contents.

## Notation, in brief

The conventions of the companion volume are kept, with one change: rotations, poses and navigation states are elements of groups, not matrices, and are written in lowercase.
A point is written $x$, an uncertain quantity $\bfx$, and its law $\mu_{\bfx}$.
A pose of a frame $\mathrm{B}$ in a frame $\mathrm{A}$ is an element $x \in \SE(3)$ that carries coordinates in $\mathrm{B}$ to coordinates in $\mathrm{A}$, acting on a point $p$ by $x p \defeq r p + t$ for $x = (r, t)$.
An increment $\tau = (\rho, \theta) \in \bbR^6$ acts by $x \oplus \tau \defeq x \Exp(\tau)$, which moves the frame by $\tau$ expressed in the frame itself.
