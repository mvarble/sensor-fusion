"""The figures of the chapter on satellite navigation.

A receiver sees twenty satellites spread over its sky, and pseudoranges with
noise of three metres, of the order of code measurements in the open. The sky
is then masked progressively, as a street of tall buildings masks it, and one
satellite is given a slowly growing bias, as multipath gives it.
"""

import numpy as np
from scipy.stats import chi2, ncx2

from fusion.frames import enu_frame
from fusion.gnss import constellation, dop, fix, geometry, protection_level, residual_test, slopes

SIGMA, P_FA, P_MD = 3.0, 1e-3, 1e-3
ORIGIN = enu_frame(np.deg2rad(40.0), np.deg2rad(-80.0), 200.0)


def sky():
    return constellation(ORIGIN, np.random.default_rng(4), 20)


# ANCHOR: masking
def masking():
    """The number of satellites, the dilutions of precision and the horizontal
    protection level as the elevation mask rises."""
    sats, elevation = sky()
    out = {"mask": [], "count": [], "hdop": [], "vdop": [], "hpl": []}
    for mask in range(5, 55, 5):
        seen = elevation > np.deg2rad(mask)
        if seen.sum() < 6:
            break
        g = geometry(sats[seen], ORIGIN[:3, 3])
        h, v = dop(g, ORIGIN)
        out["mask"].append(mask)
        out["count"].append(int(seen.sum()))
        out["hdop"].append(h)
        out["vdop"].append(v)
        out["hpl"].append(protection_level(g, ORIGIN, SIGMA, P_FA, P_MD))
    return out
# ANCHOR_END: masking


# ANCHOR: ramp
def ramp(mask=35.0, runs=400):
    """A bias on one satellite, growing as multipath does, with the
    satellites above ``mask``: the horizontal error it causes and the
    probability that the residual test detects it, for the satellite whose
    bias is hardest to detect and the one whose bias is easiest, with
    simulated detection rates as a check."""
    sats, elevation = sky()
    sats = sats[elevation > np.deg2rad(mask)]
    p = ORIGIN[:3, 3]
    g = geometry(sats, p)
    dof = len(sats) - 4
    threshold = chi2.ppf(1 - P_FA, dof)
    a_enu = ORIGIN[:3, :3].T @ np.linalg.pinv(g)[:3]
    s = np.eye(len(sats)) - g @ np.linalg.pinv(g)
    slope = slopes(g, ORIGIN, SIGMA)
    biases = np.linspace(0.0, 60.0, 61)
    rng = np.random.default_rng(8)
    out = {"bias": biases, "count": len(sats), "threshold": threshold, "satellites": {}}
    for label, i in (("hardest", int(np.argmax(slope))), ("easiest", int(np.argmin(slope)))):
        error = biases * np.linalg.norm(a_enu[:2, i])
        detection = 1 - ncx2.cdf(threshold, dof, biases**2 * s[i, i] / SIGMA**2)
        checks = []
        for b in biases[::10]:
            hits = 0
            for _ in range(runs):
                rho = np.linalg.norm(sats - p, axis=1) + SIGMA * rng.standard_normal(len(sats))
                rho[i] += b
                stat, _ = residual_test(fix(sats, rho, p)[3], SIGMA, P_FA)
                hits += stat > threshold
            checks.append(hits / runs)
        out["satellites"][label] = {
            "elevation": float(np.rad2deg(elevation[elevation > np.deg2rad(mask)][i])),
            "slope": slope[i],
            "error": error,
            "detection": detection,
            "simulated": checks,
        }
    return out
# ANCHOR_END: ramp


FIGURES = {"masking": masking, "ramp": ramp}
