"""Clocks: the offset and delay from a two-way exchange of timestamps, a
filter that keeps the exchanges least disturbed by queuing and fits the
clock's offset and skew, and the removal of scheduling jitter from the
arrival times of a periodic sensor."""

import numpy as np


# ANCHOR: two-way
def two_way(t1, t2, t3, t4):
    """The offset of the server's clock from the client's, and the round trip
    delay, from a request sent at ``t1`` and received at ``t2``, and a reply sent
    at ``t3`` and received at ``t4``; ``t1`` and ``t4`` are read on the client's
    clock, ``t2`` and ``t3`` on the server's."""
    offset = ((t2 - t1) - (t4 - t3)) / 2
    delay = (t4 - t1) - (t3 - t2)
    return offset, delay
# ANCHOR_END: two-way


# ANCHOR: clock-filter
def clock_filter(times, offsets, delays, window=16, keep=4):
    """At each exchange, fit a line, offset plus skew times time, to the
    ``keep`` exchanges of least delay among the last ``window``, and evaluate
    it at the current time. Returns the filtered offsets and skews."""
    out, skews = [], []
    for k in range(len(times)):
        lo = max(0, k - window + 1)
        best = lo + np.argsort(delays[lo : k + 1])[:keep]
        if len(best) >= 2 and np.ptp(times[best]) > 0:
            skew, intercept = np.polyfit(times[best], offsets[best], 1)
        else:
            skew, intercept = 0.0, offsets[best].mean()
        out.append(intercept + skew * times[k])
        skews.append(skew)
    return np.array(out), np.array(skews)
# ANCHOR_END: clock-filter


# ANCHOR: dejitter
def dejitter(arrivals, period, window=50):
    """Timestamps for the messages of a sensor that fires every ``period``
    seconds, from their arrival times: the lower envelope of the arrivals
    over the last ``window`` messages, on the grid of the period. Constant
    latency remains; variable delay is removed."""
    k = np.arange(len(arrivals))
    phase = arrivals - k * period  # the start of the grid, plus each message's delay
    out = np.empty_like(arrivals)
    for i in range(len(arrivals)):
        out[i] = phase[max(0, i - window + 1) : i + 1].min() + i * period
    return out
# ANCHOR_END: dejitter
