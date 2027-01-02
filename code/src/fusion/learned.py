"""A learned measurement noise model: a small network that maps the features
of a measurement to the log-variance of its error, trained by the Gaussian
negative log-likelihood with hand-written gradients and Adam."""

import numpy as np


# ANCHOR: network
class NoiseNet:
    """A two-layer tanh network from ``d`` features to one log-variance."""

    def __init__(self, d, hidden=16, seed=0):
        rng = np.random.default_rng(seed)
        self.params = {
            "w1": rng.normal(size=(d, hidden)) / np.sqrt(d),
            "b1": np.zeros(hidden),
            "w2": rng.normal(size=(hidden, hidden)) / np.sqrt(hidden),
            "b2": np.zeros(hidden),
            "w3": rng.normal(size=(hidden, 1)) / np.sqrt(hidden),
            "b3": np.zeros(1),
        }

    def forward(self, f):
        p = self.params
        h1 = np.tanh(f @ p["w1"] + p["b1"])
        h2 = np.tanh(h1 @ p["w2"] + p["b2"])
        s = (h2 @ p["w3"] + p["b3"])[:, 0]  # s = log sigma^2
        return s, (f, h1, h2)

    def log_variance(self, f):
        return self.forward(f)[0]
# ANCHOR_END: network

    # ANCHOR: nll
    def loss_and_grad(self, f, e):
        """The mean of ``(s + e^2 exp(-s)) / 2`` over the batch, and its gradient."""
        s, (f, h1, h2) = self.forward(f)
        loss = 0.5 * np.mean(s + e**2 * np.exp(-s))
        ds = 0.5 * (1 - e**2 * np.exp(-s)) / len(e)  # d loss / d s
        p, g = self.params, {}
        g["w3"] = h2.T @ ds[:, None]
        g["b3"] = ds.sum(keepdims=True)
        d2 = (ds[:, None] @ p["w3"].T) * (1 - h2**2)
        g["w2"], g["b2"] = h1.T @ d2, d2.sum(axis=0)
        d1 = (d2 @ p["w2"].T) * (1 - h1**2)
        g["w1"], g["b1"] = f.T @ d1, d1.sum(axis=0)
        return loss, g
    # ANCHOR_END: nll


# ANCHOR: train
def train(net, f, e, epochs=300, batch=256, lr=3e-3, seed=0):
    """Adam on minibatches of the negative log-likelihood. Returns the loss of
    each epoch on the whole set."""
    rng = np.random.default_rng(seed)
    m = {k: np.zeros_like(v) for k, v in net.params.items()}
    v = {k: np.zeros_like(x) for k, x in net.params.items()}
    b1, b2, step, history = 0.9, 0.999, 0, []
    for _ in range(epochs):
        order = rng.permutation(len(e))
        for i in range(0, len(e), batch):
            idx = order[i : i + batch]
            _, g = net.loss_and_grad(f[idx], e[idx])
            step += 1
            for k in net.params:
                m[k] = b1 * m[k] + (1 - b1) * g[k]
                v[k] = b2 * v[k] + (1 - b2) * g[k] ** 2
                mh, vh = m[k] / (1 - b1**step), v[k] / (1 - b2**step)
                net.params[k] -= lr * mh / (np.sqrt(vh) + 1e-8)
        history.append(net.loss_and_grad(f, e)[0])
    return history
# ANCHOR_END: train
