---
type: statement
kind: definition
title: Scan-to-map lidar odometry
---

*Scan-to-map lidar odometry* keeps an estimate $\hat X_k$ of the sensor's pose at a reference time of each sweep, in a fixed *odometry frame* defined by the first sweep, together with a *local map*, a set of points in that frame.
For each new sweep $k$ it

1. **predicts** the motion over the sweep as the previous one, $\hat \xi \defeq \hat X_{k-1} \ominus \hat X_{k-2}$, and the pose as $\hat X_{k-1} \oplus \hat \xi$;
2. **deskews** the sweep with the twist $\hat \xi$ and reduces it with a voxel filter;
3. **registers** it to the local map from the predicted pose, with a correspondence distance adapted to the recent accuracy of the prediction, to obtain $\hat X_k$; and
4. **inserts** the registered points into the local map, discarding points far from the sensor and keeping a bounded number per voxel.
