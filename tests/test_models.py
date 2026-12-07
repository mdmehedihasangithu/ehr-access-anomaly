import numpy as np
import pandas as pd
import pytest

from ehr_access_anomaly import graph, schema
from ehr_access_anomaly.isolation import IsolationForestDetector


# Cardiology: u1, u2, u3. Oncology: u4 (no colleagues).
def _staff():
    return pd.DataFrame({
        schema.USER_ID: ["u1", "u2", "u3", "u4"],
        schema.ROLE: "nurse",
        schema.DEPARTMENT: ["cardiology", "cardiology", "cardiology", "oncology"],
        schema.TERMINATION_DATE: pd.NaT,
    })


def _log(pairs):
    return pd.DataFrame({
        schema.ACCESS_ID: range(len(pairs)),
        schema.TIME: pd.date_range("2027-03-01 09:00", periods=len(pairs), freq="10min"),
        schema.USER_ID: [u for u, _ in pairs],
        schema.PATIENT_ID: [p for _, p in pairs],
        schema.ACTION: "view",
        schema.LABEL: 0,
        schema.SCENARIO: schema.NORMAL,
        schema.INCIDENT_ID: "",
    })


REFERENCE_PAIRS = [("u1", "p1"), ("u2", "p1"), ("u3", "p2"), ("u1", "p3"), ("u4", "p1")]


# --- Isolation forest -----------------------------------------------------------
def test_isolation_forest_scores_outlier_highest():
    pytest.importorskip("sklearn")
    rng = np.random.default_rng(0)
    X = pd.DataFrame(rng.normal(size=(300, 3)), columns=["a", "b", "c"])
    X.loc[len(X)] = [8.0, 8.0, 8.0]
    model = IsolationForestDetector(random_state=0).fit(X)
    scores = np.asarray(model.score(X))
    assert scores.shape == (len(X),)
    assert scores.argmax() == len(X) - 1


def test_isolation_forest_is_reproducible():
    pytest.importorskip("sklearn")
    X = pd.DataFrame(np.random.default_rng(1).normal(size=(100, 2)), columns=["a", "b"])
    a = IsolationForestDetector(random_state=3).fit(X).score(X)
    b = IsolationForestDetector(random_state=3).fit(X).score(X)
    np.testing.assert_allclose(a, b)


# --- Graph methods ----------------------------------------------------------------
def test_build_access_graph():
    nx = pytest.importorskip("networkx")
    log = _log(REFERENCE_PAIRS + [("u1", "p1")])         # (u1, p1) twice
    g = graph.build_access_graph(log)
    assert isinstance(g, nx.Graph)
    assert g.number_of_nodes() == 4 + 3                  # 4 users, 3 patients
    assert g.number_of_edges() == 5
    assert g[("user", "u1")][("patient", "p1")]["weight"] == 2
    assert g.nodes[("user", "u4")]["bipartite"] == 0
    assert g.nodes[("patient", "p2")]["bipartite"] == 1


def test_out_of_team_rate():
    care = pd.DataFrame([("u1", "p1"), ("u2", "p1"), ("u3", "p3")],
                        columns=list(schema.CARE_TEAM_COLUMNS))
    rate = graph.out_of_team_rate(_log(REFERENCE_PAIRS), care)
    # u1: p1 in team, p3 not -> 0.5; u2: 0.0; u3: p2 not -> 1.0; u4: 1.0
    assert rate.to_dict() == pytest.approx({"u1": 0.5, "u2": 0.0, "u3": 1.0, "u4": 1.0})


def test_peer_access_score_within_log():
    # u1->p1: colleague u2 also opened p1 -> 1 - 1/2 = 0.5
    # u2->p1: colleague u1 also opened p1 -> 0.5
    # u3->p2: no colleague opened p2      -> 1.0
    # u1->p3: no colleague opened p3      -> 1.0
    # u4->p1: u4 has no colleagues        -> 1.0
    scores = graph.peer_access_score(_log(REFERENCE_PAIRS), _staff())
    assert list(scores) == pytest.approx([0.5, 0.5, 1.0, 1.0, 1.0])


def test_graph_detector_uses_reference_period():
    detector = graph.GraphDetector().fit(_log(REFERENCE_PAIRS), _staff())
    new = _log([("u3", "p1"), ("u1", "p2")])
    # u3->p1: colleagues u1 and u2 both opened p1 in the reference -> 0.0
    # u1->p2: of colleagues u2, u3, only u3 opened p2              -> 0.5
    scores = np.asarray(detector.score(new))
    assert scores.shape == (2,)
    assert scores == pytest.approx([0.0, 0.5])
