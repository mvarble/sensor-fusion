import numpy as np

from fusion.association import assign, cost_matrix, innovations, jpda_weights

H = lambda s: s[:2]


def tracks_at(*points):
    return [(np.r_[p, 0.0, 0.0], np.diag([0.25, 0.25, 1.0, 1.0])) for p in points]


def test_gnn_pairs_each_track_with_its_own_detection():
    tracks = tracks_at([0.0, 0.0], [10.0, 0.0])
    z = np.array([[10.2, 0.1], [-0.1, 0.2]])
    innov = innovations(tracks, z, H, 0.25 * np.eye(2))
    assert assign(cost_matrix(innov, 13.8), miss_cost=30.0) == {0: 1, 1: 0}


def test_gnn_leaves_a_track_unassigned_when_nothing_is_in_its_gate():
    tracks = tracks_at([0.0, 0.0], [10.0, 0.0])
    z = np.array([[10.2, 0.1]])
    innov = innovations(tracks, z, H, 0.25 * np.eye(2))
    assert assign(cost_matrix(innov, 13.8), miss_cost=30.0) == {1: 0}


def test_jpda_splits_a_detection_between_two_tracks_that_claim_it_equally():
    tracks = tracks_at([-0.5, 0.0], [0.5, 0.0])
    z = np.array([[0.0, 0.0]])
    innov = innovations(tracks, z, H, 0.25 * np.eye(2))
    beta = jpda_weights(innov, 1, pd=0.9, clutter_density=1e-3, gate=13.8)
    assert np.allclose(beta[0], beta[1]) and np.allclose(beta.sum(axis=1), 1.0)
    assert 0.4 < beta[0, 0] < 0.6  # about half the time each, when only one was detected
