import numpy as np

from fusion.tracking import (
    POSITION_CV,
    POSITION_CTRV,
    Mode,
    constant_velocity,
    ctrv,
    ctrv_noise,
    imm_step,
    manoeuvre,
    predict,
    update,
)


def test_van_loan_reproduces_the_constant_velocity_model():
    dt, q = 0.3, 2.0
    phi, qd = constant_velocity(dt, q)
    one = q * np.array([[dt**3 / 3, dt**2 / 2], [dt**2 / 2, dt]])
    assert np.allclose(phi[[0, 2]][:, [0, 2]], [[1, dt], [0, 1]])
    assert np.allclose(qd[np.ix_([0, 2], [0, 2])], one)
    assert np.allclose(qd[np.ix_([0, 2], [1, 3])], 0)


def test_ctrv_turns_on_a_circle_and_tends_to_a_straight_line():
    s = np.array([0.0, 0.0, 0.0, 10.0, 0.5])
    t = 2 * np.pi / 0.5  # one full turn
    assert np.allclose(ctrv(s, t)[:2], 0, atol=1e-9)
    straight = ctrv(np.array([0.0, 0.0, 0.3, 10.0, 1e-9]), 1.0)
    assert np.allclose(straight[:2], 10 * np.array([np.cos(0.3), np.sin(0.3)]))


def test_ctrv_noise_is_a_covariance():
    q = ctrv_noise(np.array([0.0, 0.0, 0.7, 12.0, 0.1]), 0.1, 4.0, 0.2)
    assert np.allclose(q, q.T) and np.all(np.linalg.eigvalsh(q) > -1e-12)


def run_imm(states, z, dt=0.1):
    modes = [Mode("straight", 1.0, 0.0, straight=True), Mode("turning", 1.0, 0.5)]
    transition = np.array([[0.97, 0.03], [0.03, 0.97]])
    s0 = np.array([z[0, 0], z[0, 1], 0.0, 15.0, 0.0])
    p0 = np.diag([1.0, 1.0, 0.1, 4.0, 0.1])
    means, covs, probs = [s0, s0], [p0, p0], np.array([0.5, 0.5])
    out, turning = [], []
    for zk in z[1:]:
        means, covs, probs, m, _ = imm_step(means, covs, probs, transition, modes, zk, 0.25 * np.eye(2), dt)
        out.append(m)
        turning.append(probs[1])
    return np.array(out), np.array(turning)


def run_cv(z, q, dt=0.1):
    f, qd = constant_velocity(dt, q)
    m, p = np.array([z[0, 0], z[0, 1], 15.0, 0.0]), np.diag([1.0, 1.0, 4.0, 4.0])
    out = []
    for zk in z[1:]:
        m, p = predict(m, p, f, qd)
        m, p, _ = update(m, p, zk, POSITION_CV, 0.25 * np.eye(2))
        out.append(m)
    return np.array(out)


def test_the_imm_knows_when_the_target_turns_and_tracks_it_better():
    states, z = manoeuvre()
    imm, turning = run_imm(states, z)
    cv = run_cv(z, q=1.0)
    turn = slice(60, 85)  # inside the turn
    assert turning[turn].mean() > 0.6 and turning[20:45].mean() < 0.3
    err = lambda e: np.sqrt(np.mean(np.sum((e[turn, :2] - states[1:][turn, :2]) ** 2, axis=1)))
    assert err(imm) < 0.7 * err(cv)
