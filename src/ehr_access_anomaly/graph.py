"""Graph-based detectors on the bipartite user-patient access graph.

Users and patients are the two node sets; an edge means the user opened the
patient's record. Appropriate access tends to follow the structure of care:
colleagues in the same department open the same patients' records. An access
that no department colleague shares, or that falls outside the user's care
team, is unusual.

Milestone: weeks 5-8 (detection models).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def build_access_graph(log: pd.DataFrame):
    """Return a ``networkx.Graph`` with one node per user and per patient.

    - User nodes are the tuples ``("user", user_id)`` with attribute
      ``bipartite=0``; patient nodes are ``("patient", patient_id)`` with
      ``bipartite=1``. The tuple form prevents a user and a patient that
      share an id string from colliding.
    - One edge per distinct (user, patient) pair, with attribute ``weight``
      equal to the number of accesses for that pair.

    Import networkx inside this function.
    """
    raise NotImplementedError("build_access_graph")


def out_of_team_rate(log: pd.DataFrame, care_teams: pd.DataFrame) -> pd.Series:
    """Per user, the fraction of that user's accesses whose (user, patient)
    pair is not in ``care_teams``. Return a float Series indexed by user_id,
    covering every user in the log."""
    raise NotImplementedError("out_of_team_rate")


def peer_access_score(log: pd.DataFrame, staff: pd.DataFrame,
                      reference: pd.DataFrame | None = None) -> pd.Series:
    """Suspicion score in [0, 1] for each access, aligned with ``log.index``.

    For an access by user ``u`` to patient ``p``, let ``C`` be the other
    users in ``u``'s department. The score is
    ``1 - (number of users in C who opened p) / len(C)``, where "opened" is
    counted in ``reference`` if given, otherwise in ``log`` itself. If ``u``
    has no department colleagues (``len(C) == 0``), the score is 1.0.
    """
    raise NotImplementedError("peer_access_score")


class GraphDetector:
    """Scores accesses against the access graph of a reference period.

    ``fit`` stores the reference log (assumed mostly normal) and the staff
    table; ``score`` returns ``peer_access_score(log, staff, reference)``.
    Extensions worth comparing and documenting in docs/methods.md: weighting
    by the out-of-team rate, or a random-walk / personalized PageRank
    proximity between the user and the patient.
    """

    def __init__(self) -> None:
        self.reference_: pd.DataFrame | None = None
        self.staff_: pd.DataFrame | None = None

    def fit(self, reference: pd.DataFrame, staff: pd.DataFrame) -> "GraphDetector":
        """Store the reference period's log and the staff table."""
        raise NotImplementedError("GraphDetector.fit")

    def score(self, log: pd.DataFrame) -> np.ndarray:
        """1-D array of suspicion scores in [0, 1], one per access, higher is
        more suspicious."""
        raise NotImplementedError("GraphDetector.score")
