"""Per-access features used by the detectors.

Each function takes an access log (``schema.REQUIRED_COLUMNS``) plus the
reference tables it needs, and returns a ``pandas.Series`` aligned with the
log's index (same index, same order), so features can be placed side by side
without merging. The log may arrive in any row order.

Milestone: weeks 5-8 (detection models).
"""
from __future__ import annotations

import pandas as pd

from . import schema

# Columns returned by ``build_feature_matrix``, in this order.
FEATURE_COLUMNS = (
    "no_care_relationship",   # 1 if (user, patient) is not in the care-team table
    "department_mismatch",    # 1 if the user's department is not the patient's
    "after_hours",            # 1 if the access is outside working hours
    "distinct_patients_1h",   # distinct patients this user opened in the last hour
    "is_export",              # 1 if ACTION == "export"
    "vip_patient",            # 1 if the patient is flagged VIP
    "coworker_patient",       # 1 if the patient is a same-department coworker
)


def has_care_relationship(log: pd.DataFrame, care_teams: pd.DataFrame) -> pd.Series:
    """Boolean Series: True when the (USER_ID, PATIENT_ID) pair of the access
    appears in ``care_teams``."""
    raise NotImplementedError("has_care_relationship")


def department_mismatch(log: pd.DataFrame, staff: pd.DataFrame,
                        care_teams: pd.DataFrame) -> pd.Series:
    """Boolean Series: True when the accessing user's department is not among
    the departments of the patient's care-team members. A patient with no
    care team counts as a mismatch (True)."""
    raise NotImplementedError("department_mismatch")


def is_after_hours(times: pd.Series, day_start: int = schema.DAY_START_HOUR,
                   day_end: int = schema.DAY_END_HOUR) -> pd.Series:
    """Boolean Series: True when ``hour < day_start`` or ``hour >= day_end``.

    07:00 is inside working hours, 19:00 is after hours (with the defaults).
    """
    raise NotImplementedError("is_after_hours")


def distinct_patients_in_window(log: pd.DataFrame, window: str = "1h") -> pd.Series:
    """Integer Series: for each access, the number of distinct patients the
    same user opened in the trailing window ``(time - window, time]``,
    including the current access. Accesses by other users do not count."""
    raise NotImplementedError("distinct_patients_in_window")


def is_coworker_access(log: pd.DataFrame, staff: pd.DataFrame,
                       patients: pd.DataFrame) -> pd.Series:
    """Boolean Series: True when the patient's EMPLOYEE_USER_ID is a different
    user from the accessing user and both are in the same department."""
    raise NotImplementedError("is_coworker_access")


def build_feature_matrix(log: pd.DataFrame, staff: pd.DataFrame,
                         patients: pd.DataFrame,
                         care_teams: pd.DataFrame) -> pd.DataFrame:
    """All features in ``FEATURE_COLUMNS`` order, one row per access, same
    index as ``log``. Booleans are stored as 0/1 integers; no missing values.
    This is the input to ``isolation.IsolationForestDetector``."""
    raise NotImplementedError("build_feature_matrix")
