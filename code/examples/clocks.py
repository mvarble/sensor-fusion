"""The figures of the chapter on clock synchronization.

A sensor computer's clock runs 20 parts per million fast against the vehicle's
master clock, and the two exchange timestamps once a second over a network
whose queues delay the replies more than the requests. Then a lidar's
messages are stamped when they arrive at a busy computer.
"""

import numpy as np

from fusion.clocks import clock_filter, dejitter, two_way

SKEW = 20e-6  # the server runs 20 ppm fast


# ANCHOR: exchanges
def exchanges(rng, n=300, base=100e-6, queue_out=0.2e-3, queue_back=1.0e-3):
    """``n`` exchanges, one a second: each leg takes ``base`` plus an
    exponential queuing delay, of mean ``queue_out`` for the request and
    ``queue_back`` for the reply. Returns the times, the true offsets, and the
    offsets and delays that the two-way formula gives."""
    t1 = np.arange(n, dtype=float)
    true_offset = 0.0042 + SKEW * t1  # server minus client
    out = base + rng.exponential(queue_out, n)
    back = base + rng.exponential(queue_back, n)
    t2 = t1 + out + true_offset
    t3 = t2 + 50e-6  # the server's turnaround
    t4 = t3 - true_offset + back
    offset, delay = two_way(t1, t2, t3, t4)
    return t1, true_offset, offset, delay
# ANCHOR_END: exchanges


def sync():
    rng = np.random.default_rng(3)
    t, truth, offset, delay = exchanges(rng)
    filtered, skew = clock_filter(t, offset, delay)
    naive = offset - truth
    good = filtered - truth
    return {
        "time": t,
        "naive": 1e3 * naive,  # milliseconds
        "filtered": 1e3 * good,
        "naive_mean": float(1e3 * naive.mean()),
        "naive_rms": float(1e3 * np.sqrt(np.mean(naive**2))),
        "filtered_rms": float(1e3 * np.sqrt(np.mean(good[20:] ** 2))),
        "skew_ppm": float(1e6 * np.median(skew[20:])),
    }


# ANCHOR: arrivals
def jitter(n=600, period=0.1, latency=0.02, mean_jitter=0.005):
    """A lidar firing every ``period`` seconds whose messages reach a busy
    computer ``latency`` plus an exponential scheduling delay later. The
    errors of arrival stamps and of de-jittered stamps, in milliseconds."""
    rng = np.random.default_rng(5)
    truth = 7.0 + period * np.arange(n)
    arrivals = truth + latency + rng.exponential(mean_jitter, n)
    stamps = dejitter(arrivals, period)
    keep = slice(None, None, 3)
    return {
        "time": (truth - truth[0])[keep],
        "arrival": (1e3 * (arrivals - truth))[keep],
        "dejittered": (1e3 * (stamps - truth))[keep],
        "arrival_std": float(1e3 * np.std(arrivals - truth)),
        "dejittered_std": float(1e3 * np.std((stamps - truth)[50:])),
        "dejittered_mean": float(1e3 * np.mean((stamps - truth)[50:])),
    }
# ANCHOR_END: arrivals


FIGURES = {"sync": sync, "jitter": jitter}
