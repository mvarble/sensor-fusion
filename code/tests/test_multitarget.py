import itertools

import numpy as np

from fusion.multitarget import (
    Hypothesis,
    Mixture,
    extract,
    k_best,
    mht_step,
    ospa,
    partial_cost,
    phd_predict,
    phd_update,
    prune_and_merge,
    sprt_thresholds,
)
from fusion.tracking import constant_velocity


def position(s):
    return s[:2]


def test_k_best_matches_enumeration():
    rng = np.random.default_rng(0)
    cost = rng.uniform(0, 10, (3, 2))
    cost[0, 1] = np.inf  # gated out
    square = partial_cost(cost, 6.0)
    brute = sorted(
        sum(square[r, c] for r, c in enumerate(cols))
        for cols in itertools.permutations(range(square.shape[1]), square.shape[0])
        if all(square[r, c] < 1e8 for r, c in enumerate(cols))
    )
    ranked = [total for total, _ in k_best(square, 50)]
    assert np.allclose(ranked, brute)


def test_ospa():
    x = np.array([[0.0, 0.0], [10.0, 0.0]])
    assert ospa(x, x, c=5.0) == 0.0
    assert np.isclose(ospa(x, x[:1], c=5.0), np.sqrt(25.0 / 2))
    assert np.isclose(ospa(x, x + [3.0, 4.0], c=10.0), 5.0)


def test_sprt_thresholds_order():
    low, high = sprt_thresholds(0.01, 0.1)
    assert low < 0 < high


def test_phd_counts_one_target():
    dt = 0.2
    f, q = constant_velocity(dt, 0.5)
    hmat = np.eye(2, 4)
    r = 0.25 * np.eye(2)
    birth = Mixture(np.array([0.1]), np.array([[0.0, 0.0, 10.0, 0.0]]), np.diag([4.0, 4.0, 4.0, 4.0])[None])
    d = Mixture()
    rng = np.random.default_rng(3)
    x = np.array([0.0, 0.0, 10.0, 0.0])
    for _ in range(30):
        x = f @ x
        d = phd_predict(d, f, q, 0.99, birth)
        z = (hmat @ x + 0.5 * rng.standard_normal(2))[None]
        d = prune_and_merge(phd_update(d, z, hmat, r, 0.95, 1e-4))
    est = extract(d)
    assert len(est) == 1
    assert np.linalg.norm(est[0, :2] - x[:2]) < 1.0


def test_mht_keeps_identities_when_targets_are_apart():
    f, q = constant_velocity(0.1, 1.0)
    r = 0.25 * np.eye(2)
    truth = [np.array([0.0, 0.0, 10.0, 0.0]), np.array([0.0, 20.0, 10.0, 0.0])]
    hyps = [Hypothesis([(t.copy(), np.eye(4)) for t in truth])]
    rng = np.random.default_rng(0)
    for _ in range(20):
        truth = [f @ t for t in truth]
        z = np.array([t[:2] for t in truth])[::-1] + 0.5 * rng.standard_normal((2, 2))
        hyps = mht_step(hyps, z, f, q, position, r, 0.99, 1e-4, 13.8, 8, 5)
    best = hyps[0]
    assert all(given == (1, 0) for given in best.history)
    assert np.linalg.norm(best.tracks[0][0][:2] - truth[0][:2]) < 1.0
