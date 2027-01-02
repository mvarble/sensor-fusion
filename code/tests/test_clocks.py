import numpy as np

from fusion.clocks import clock_filter, dejitter, two_way


def test_two_way_recovers_offset_with_symmetric_delays():
    offset, d = 0.0123, 0.004
    t1 = 10.0
    t2 = t1 + d + offset
    t3 = t2 + 0.001
    t4 = t3 - offset + d
    o, delay = two_way(t1, t2, t3, t4)
    assert np.isclose(o, offset) and np.isclose(delay, 2 * d)


def test_clock_filter_fits_skew():
    t = np.arange(100.0)
    offsets = 1e-3 + 20e-6 * t
    est, skew = clock_filter(t, offsets, np.zeros(100))
    assert np.allclose(est[10:], offsets[10:]) and np.allclose(skew[10:], 20e-6)


def test_dejitter_removes_positive_jitter():
    rng = np.random.default_rng(0)
    n, period = 500, 0.1
    truth = 3.0 + period * np.arange(n)
    arrivals = truth + 0.02 + rng.exponential(0.005, n)
    stamps = dejitter(arrivals, period)
    assert np.abs(stamps[100:] - truth[100:] - 0.02).max() < 0.002
