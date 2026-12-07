"""Unsupervised detector: isolation forest on per-access features.

An isolation forest needs no labels, which matters because real hospitals
have very few confirmed snooping cases. It is trained on a period assumed to
be mostly normal and then scores later accesses. Labels from the simulator
are used only for evaluation, never for training.

Milestone: weeks 5-8 (detection models).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class IsolationForestDetector:
    """Wraps ``sklearn.ensemble.IsolationForest``.

    Parameters
    ----------
    n_estimators, max_samples, contamination
        Passed to ``IsolationForest``. Keep ``contamination="auto"``; the
        alert volume is set later with
        ``evaluation.threshold_for_alert_budget``.
    random_state : int
        Seed, so results can be reproduced.
    """

    def __init__(self, n_estimators: int = 200, max_samples: str | int = "auto",
                 contamination: str | float = "auto", random_state: int = 0) -> None:
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.contamination = contamination
        self.random_state = random_state
        self.model_ = None
        self.feature_names_: list[str] | None = None

    def fit(self, X: pd.DataFrame) -> "IsolationForestDetector":
        """Fit on a feature matrix (see ``features.build_feature_matrix``).
        Import sklearn inside this method so the package can be imported
        without it. Remember the column names and reject a later ``score``
        call whose columns differ."""
        raise NotImplementedError("IsolationForestDetector.fit")

    def score(self, X: pd.DataFrame) -> np.ndarray:
        """Return a 1-D array of suspicion scores, one per row, where higher
        means more suspicious (the negative of
        ``IsolationForest.score_samples``)."""
        raise NotImplementedError("IsolationForestDetector.score")
