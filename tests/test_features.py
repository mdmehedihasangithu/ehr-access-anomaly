import pandas as pd

from ehr_access_anomaly import features, schema


# Cardiology: u1, u2, u3. Oncology: u4.
# Care teams: (u1, p1), (u2, p1), (u3, p3). p2 has no care team.
# p2 is a VIP patient; p3 is employee u2 (cardiology).
def _staff():
    return pd.DataFrame({
        schema.USER_ID: ["u1", "u2", "u3", "u4"],
        schema.ROLE: ["physician", "nurse", "clerk", "physician"],
        schema.DEPARTMENT: ["cardiology", "cardiology", "cardiology", "oncology"],
        schema.TERMINATION_DATE: pd.NaT,
    })


def _patients():
    return pd.DataFrame({
        schema.PATIENT_ID: ["p1", "p2", "p3"],
        schema.IS_VIP: [False, True, False],
        schema.EMPLOYEE_USER_ID: [None, None, "u2"],
    })


def _care_teams():
    return pd.DataFrame([("u1", "p1"), ("u2", "p1"), ("u3", "p3")],
                        columns=list(schema.CARE_TEAM_COLUMNS))


def _log():
    rows = [
        ("u1", "p1", "2027-03-01 09:00", "view"),    # in team
        ("u2", "p1", "2027-03-01 09:30", "view"),    # in team
        ("u3", "p2", "2027-03-01 20:00", "view"),    # VIP, no team, after hours
        ("u1", "p3", "2027-03-02 06:30", "export"),  # coworker, not in team, after hours
        ("u4", "p1", "2027-03-02 12:00", "view"),    # other department
    ]
    return pd.DataFrame({
        schema.ACCESS_ID: range(len(rows)),
        schema.TIME: pd.to_datetime([r[2] for r in rows]),
        schema.USER_ID: [r[0] for r in rows],
        schema.PATIENT_ID: [r[1] for r in rows],
        schema.ACTION: [r[3] for r in rows],
        schema.LABEL: 0,
        schema.SCENARIO: schema.NORMAL,
        schema.INCIDENT_ID: "",
    }, index=[10, 11, 12, 13, 14])


def test_has_care_relationship_is_aligned_with_log_index():
    log = _log().loc[[13, 10, 14, 12, 11]]          # shuffled rows
    result = features.has_care_relationship(log, _care_teams())
    assert list(result.index) == [13, 10, 14, 12, 11]
    assert result.to_dict() == {10: True, 11: True, 12: False, 13: False, 14: False}


def test_department_mismatch():
    result = features.department_mismatch(_log(), _staff(), _care_teams())
    assert list(result) == [False, False, True, False, True]


def test_is_after_hours_boundaries():
    times = pd.Series(pd.to_datetime([
        "2027-03-01 06:59", "2027-03-01 07:00", "2027-03-01 18:59",
        "2027-03-01 19:00", "2027-03-01 23:30", "2027-03-02 02:00",
        "2027-03-02 12:00"]))
    assert list(features.is_after_hours(times)) == [True, False, False, True, True, True, False]


def test_distinct_patients_in_trailing_window():
    rows = [
        ("u1", "p1", "2027-03-01 10:00"),   # {p1}            -> 1
        ("u1", "p2", "2027-03-01 10:20"),   # {p1, p2}        -> 2
        ("u2", "p9", "2027-03-01 10:30"),   # other user      -> 1
        ("u1", "p1", "2027-03-01 10:40"),   # {p1, p2}        -> 2
        ("u1", "p3", "2027-03-01 11:10"),   # (10:10, 11:10]: {p2, p1, p3} -> 3
        ("u1", "p1", "2027-03-01 12:30"),   # (11:30, 12:30]: {p1} -> 1
    ]
    log = pd.DataFrame({
        schema.USER_ID: [r[0] for r in rows],
        schema.PATIENT_ID: [r[1] for r in rows],
        schema.TIME: pd.to_datetime([r[2] for r in rows]),
    })
    result = features.distinct_patients_in_window(log, window="1h")
    assert list(result) == [1, 2, 1, 2, 3, 1]


def test_is_coworker_access():
    result = features.is_coworker_access(_log(), _staff(), _patients())
    assert list(result) == [False, False, False, True, False]


def test_build_feature_matrix():
    X = features.build_feature_matrix(_log(), _staff(), _patients(), _care_teams())
    assert list(X.columns) == list(features.FEATURE_COLUMNS)
    assert list(X.index) == [10, 11, 12, 13, 14]
    assert not X.isna().any().any()
    expected = {
        "no_care_relationship": [0, 0, 1, 1, 1],
        "department_mismatch": [0, 0, 1, 0, 1],
        "after_hours": [0, 0, 1, 1, 0],
        "distinct_patients_1h": [1, 1, 1, 1, 1],
        "is_export": [0, 0, 0, 1, 0],
        "vip_patient": [0, 0, 1, 0, 0],
        "coworker_patient": [0, 0, 0, 1, 0],
    }
    for column, values in expected.items():
        assert list(X[column].astype(int)) == values, column
