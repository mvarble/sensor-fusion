import numpy as np

from fusion.inertial import G, allan_deviation, exp_so3_batch, rate_noise, strapdown
from fusion.lie import exp_so3


def test_allan_deviation_of_white_noise_and_random_walk():
    rng = np.random.default_rng(0)
    dt, n = 0.01, 400_000
    white = allan_deviation(rate_noise(n, dt, rng, white=0.1), dt, [1.0, 10.0])
    assert np.allclose(white, 0.1 / np.sqrt([1.0, 10.0]), rtol=0.05)
    walk = allan_deviation(rate_noise(n, dt, rng, white=0.0, random_walk=0.01), dt, [10.0, 30.0])
    assert np.allclose(walk, 0.01 * np.sqrt(np.array([10.0, 30.0]) / 3), rtol=0.25)


def test_batched_exponential_matches_single():
    theta = np.array([[0.1, -0.2, 0.3], [0.0, 0.0, 0.0], [1e-10, 0.0, 0.0]])
    for t, r in zip(theta, exp_so3_batch(theta)):
        assert np.allclose(r, exp_so3(t))


def test_strapdown_is_still_at_rest_with_perfect_sensors_and_recovers_a_circle():
    r, v, p = np.eye(3)[None], np.zeros((1, 3)), np.zeros((1, 3))
    for _ in range(1000):
        r, v, p = strapdown(r, v, p, np.zeros(3), np.array([0.0, 0.0, G]), 0.01)
    assert np.allclose(p, 0.0) and np.allclose(v, 0.0)
    # A circle of radius 10 m at 5 m/s, body x along the velocity.
    w, speed, dt = 0.5, 5.0, 0.001
    r, v, p = np.eye(3)[None], np.array([[speed, 0.0, 0.0]]), np.zeros((1, 3))
    for _ in range(int(2 * np.pi / w / dt)):
        r, v, p = strapdown(r, v, p, np.array([0.0, 0.0, w]), np.array([0.0, speed * w, G]), dt)
    assert np.linalg.norm(p) < 0.05
