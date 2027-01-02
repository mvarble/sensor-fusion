import numpy as np

from fusion.learned import NoiseNet, train


def test_gradient_matches_finite_differences():
    rng = np.random.default_rng(0)
    net = NoiseNet(2, hidden=5)
    f, e = rng.normal(size=(20, 2)), rng.normal(size=20)
    _, g = net.loss_and_grad(f, e)
    for k in ["w1", "b2", "w3"]:
        p = net.params[k]
        i = (0,) * p.ndim
        old = p[i]
        p[i] = old + 1e-6
        up = net.loss_and_grad(f, e)[0]
        p[i] = old - 1e-6
        down = net.loss_and_grad(f, e)[0]
        p[i] = old
        assert np.isclose(g[k][i], (up - down) / 2e-6, rtol=1e-4, atol=1e-8)


def test_learns_heteroscedastic_variance():
    rng = np.random.default_rng(1)
    f = rng.uniform(-1, 1, size=(4000, 1))
    sigma = 0.1 + 0.5 * (f[:, 0] + 1)
    e = sigma * rng.normal(size=4000)
    net = NoiseNet(1, seed=2)
    train(net, f, e, epochs=60)
    est = np.exp(0.5 * net.log_variance(np.array([[-0.9], [0.9]])))
    assert np.allclose(est, [0.15, 1.05], rtol=0.15)
