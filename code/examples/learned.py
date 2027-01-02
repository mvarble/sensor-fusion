"""The figures of the chapter on learned noise models.

A detector reports an object's lateral position with an error whose spread
grows with the square of the range and with how much of the object is occluded. A
network learns that spread from detections between 5 and 60 m, and is then
asked about detections out to 120 m.
"""

import numpy as np

from fusion.learned import NoiseNet, train

TRAIN_MAX = 60.0


# ANCHOR: detector
def sigma(r, o):
    """The true standard deviation of the detector's error, in metres, at
    range ``r`` with occluded fraction ``o``."""
    return 0.05 + 1e-4 * r**2 + 0.6 * o**2


def features(r, o):
    return np.stack([r / TRAIN_MAX, o], axis=1)


def detections(rng, n, r_max, reference_noise=0.0):
    """``n`` detections at ranges uniform in 5 m to ``r_max`` and occlusions
    uniform in 0 to 1, with their errors against a reference whose own error
    has the standard deviation ``reference_noise``."""
    r, o = rng.uniform(5, r_max, n), rng.uniform(0, 1, n)
    e = sigma(r, o) * rng.normal(size=n) + reference_noise * rng.normal(size=n)
    return r, o, e
# ANCHOR_END: detector


def _fit(rng, reference_noise=0.0):
    r, o, e = detections(rng, 20000, TRAIN_MAX, reference_noise)
    net = NoiseNet(2, seed=3)
    history = train(net, features(r, o), e, epochs=80)
    return net, float(np.sqrt(np.mean(e**2))), history


def coverage():
    rng = np.random.default_rng(12)
    net, fixed, history = _fit(rng)
    r, o, e = detections(rng, 60000, 120.0)
    learned = np.exp(0.5 * net.log_variance(features(r, o)))
    edges = np.linspace(5, 120, 24)
    centre, cov_fixed, cov_learned, ratio = [], [], [], []
    for a, b in zip(edges[:-1], edges[1:]):
        k = (r >= a) & (r < b)
        centre.append(0.5 * (a + b))
        cov_fixed.append(np.mean(np.abs(e[k]) < 1.96 * fixed))
        cov_learned.append(np.mean(np.abs(e[k]) < 1.96 * learned[k]))
        ratio.append(np.median(learned[k] / sigma(r[k], o[k])))
    inside = r < TRAIN_MAX
    # Occlusion in distribution: how well each covers the clear and the occluded.
    clear, hidden = inside & (o < 0.2), inside & (o > 0.8)
    return {
        "range": centre,
        "fixed": cov_fixed,
        "learned": cov_learned,
        "ratio": ratio,
        "loss": history,
        "fixed_sigma": fixed,
        "fixed_clear": float(np.mean(np.abs(e[clear]) < 1.96 * fixed)),
        "fixed_hidden": float(np.mean(np.abs(e[hidden]) < 1.96 * fixed)),
        "learned_clear": float(np.mean(np.abs(e[clear]) < 1.96 * learned[clear])),
        "learned_hidden": float(np.mean(np.abs(e[hidden]) < 1.96 * learned[hidden])),
        "learned_inside": float(np.mean(np.abs(e[inside]) < 1.96 * learned[inside])),
        "ratio_far": float(np.median(learned[r > 110] / sigma(r[r > 110], o[r > 110]))),
    }


# ANCHOR: fusion
def fusion(objects=4000, per_object=8):
    """Each object is seen ``per_object`` times, at ranges and occlusions in
    the training distribution; its position is the mean of its detections,
    weighted equally or by the inverse of the learned variances."""
    rng = np.random.default_rng(21)
    net, _, _ = _fit(rng)
    err_equal, err_learned, z = [], [], []
    for _ in range(objects):
        r, o, e = detections(rng, per_object, TRAIN_MAX)
        w = np.exp(-net.log_variance(features(r, o)))
        err_equal.append(e.mean())
        est = (w * e).sum() / w.sum()
        err_learned.append(est)
        z.append(est * np.sqrt(w.sum()))  # error over its claimed standard deviation
    return np.array(err_equal), np.array(err_learned), np.array(z)
# ANCHOR_END: fusion


def weighting():
    equal, learned, z = fusion()
    rng = np.random.default_rng(31)
    noisy, _, _ = _fit(rng, reference_noise=0.05)
    near = features(np.full(1, 5.0), np.zeros(1))
    return {
        "rms_equal": float(np.sqrt(np.mean(equal**2))),
        "rms_learned": float(np.sqrt(np.mean(learned**2))),
        "z_rms": float(np.sqrt(np.mean(z**2))),
        "true_near": float(sigma(5.0, 0.0)),
        "noisy_near": float(np.exp(0.5 * noisy.log_variance(near))[0]),
    }


FIGURES = {"coverage": coverage, "weighting": weighting}
