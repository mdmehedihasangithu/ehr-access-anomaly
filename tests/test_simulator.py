import pandas as pd
import pytest

from ehr_access_anomaly import schema, simulator


# ---------------------------------------------------------------------------
# Small hand-made reference tables. All identifiers are synthetic.
# Cardiology: u1, u2, u3. Oncology: u4, u5, u6. u5 leaves on 2027-03-10.
# p9 is a VIP patient. p10 is also an employee (user u2, cardiology).
# ---------------------------------------------------------------------------
def _staff():
    return pd.DataFrame({
        schema.USER_ID: ["u1", "u2", "u3", "u4", "u5", "u6"],
        schema.ROLE: ["physician", "nurse", "clerk", "physician", "nurse", "clerk"],
        schema.DEPARTMENT: ["cardiology"] * 3 + ["oncology"] * 3,
        schema.TERMINATION_DATE: pd.to_datetime(
            [None, None, None, None, "2027-03-10", None]),
    })


def _patients():
    return pd.DataFrame({
        schema.PATIENT_ID: [f"p{i}" for i in range(1, 11)],
        schema.IS_VIP: [False] * 8 + [True, False],
        schema.EMPLOYEE_USER_ID: [None] * 9 + ["u2"],
    })


def _care_teams():
    pairs = [("u1", "p1"), ("u2", "p1"), ("u1", "p2"), ("u2", "p2"),
             ("u1", "p3"), ("u3", "p3"), ("u2", "p4"), ("u1", "p5"),
             ("u4", "p6"), ("u5", "p6"), ("u4", "p7"), ("u6", "p8"),
             ("u4", "p9"), ("u4", "p10")]
    return pd.DataFrame(pairs, columns=list(schema.CARE_TEAM_COLUMNS))


def _normal_log():
    rows = [("u1", "p1", "2027-03-01 09:00"), ("u2", "p2", "2027-03-02 10:30"),
            ("u3", "p3", "2027-03-03 11:15"), ("u4", "p6", "2027-03-04 14:00"),
            ("u5", "p6", "2027-03-05 15:45"), ("u6", "p8", "2027-03-07 16:20")]
    return pd.DataFrame({
        schema.ACCESS_ID: range(len(rows)),
        schema.TIME: pd.to_datetime([r[2] for r in rows]),
        schema.USER_ID: [r[0] for r in rows],
        schema.PATIENT_ID: [r[1] for r in rows],
        schema.ACTION: "view",
        schema.LABEL: 0,
        schema.SCENARIO: schema.NORMAL,
        schema.INCIDENT_ID: "",
    })


def _pairs(frame):
    return set(zip(frame[schema.USER_ID], frame[schema.PATIENT_ID]))


def _inject(scenario, n_incidents=2, bulk_size=5, seed=0):
    log = _normal_log()
    before = log.copy()
    out = simulator.inject_scenario(log, scenario, _staff(), _patients(), _care_teams(),
                                    n_incidents=n_incidents, bulk_size=bulk_size, seed=seed)
    pd.testing.assert_frame_equal(log, before)          # input not modified
    return out, out[out[schema.LABEL] == 1]


# --- Loading Synthea tables ---------------------------------------------------
def test_load_synthea_patients(tmp_path):
    raw = pd.DataFrame({
        "Id": ["a1", "a2", "a3"],
        "BIRTHDATE": ["1980-01-01", "1975-06-15", "2001-12-31"],
        "GENDER": ["F", "M", "F"],
        "FIRST": ["Test", "Test", "Test"],
        "LAST": ["Patient", "Patient", "Patient"],
    })
    path = tmp_path / "patients.csv"
    raw.to_csv(path, index=False)
    patients = simulator.load_synthea_patients(path)
    for col in schema.PATIENT_COLUMNS:
        assert col in patients.columns
    assert list(patients[schema.PATIENT_ID]) == ["a1", "a2", "a3"]
    assert not patients[schema.IS_VIP].any()


def test_care_relationships_from_encounters():
    encounters = pd.DataFrame({
        "Id": ["e1", "e2", "e3", "e4"],
        "PATIENT": ["p1", "p1", "p2", "p1"],
        "PROVIDER": ["d1", "d2", "d1", "d1"],
    })
    teams = simulator.care_relationships_from_encounters(encounters)
    assert set(teams.columns) >= set(schema.CARE_TEAM_COLUMNS)
    assert len(teams) == 3
    assert _pairs(teams) == {("d1", "p1"), ("d2", "p1"), ("d1", "p2")}


def test_mark_special_patients_counts():
    patients = pd.DataFrame({schema.PATIENT_ID: [f"p{i}" for i in range(100)],
                             schema.IS_VIP: False, schema.EMPLOYEE_USER_ID: None})
    before = patients.copy()
    marked = simulator.mark_special_patients(patients, _staff(), vip_frac=0.05,
                                             employee_frac=0.04, seed=0)
    pd.testing.assert_frame_equal(patients, before)
    assert marked[schema.IS_VIP].sum() == 5
    employees = marked[schema.EMPLOYEE_USER_ID].dropna()
    assert len(employees) == 4
    assert employees.is_unique
    assert set(employees) <= set(_staff()[schema.USER_ID])
    assert not (marked[schema.IS_VIP] & marked[schema.EMPLOYEE_USER_ID].notna()).any()


# --- Generating staff, teams, and normal accesses -----------------------------
def test_make_staff():
    staff = simulator.make_staff(40, departments=("a", "b", "c"), seed=1)
    for col in schema.STAFF_COLUMNS:
        assert col in staff.columns
    assert len(staff) == 40
    assert staff[schema.USER_ID].is_unique
    assert set(staff[schema.DEPARTMENT]) == {"a", "b", "c"}


def test_assign_care_teams_stays_within_one_department():
    staff = _staff()
    teams = simulator.assign_care_teams(_patients(), staff, team_size=2, seed=0)
    dept = dict(zip(staff[schema.USER_ID], staff[schema.DEPARTMENT]))
    assert set(teams[schema.PATIENT_ID]) == set(_patients()[schema.PATIENT_ID])
    for _, group in teams.groupby(schema.PATIENT_ID):
        assert len(group) == 2
        assert group[schema.USER_ID].is_unique
        assert len({dept[u] for u in group[schema.USER_ID]}) == 1


def test_normal_access_follows_care_teams():
    teams = _care_teams()
    log = simulator.simulate_normal_access(teams, start="2027-03-01", days=7,
                                           accesses_per_user_day=5, seed=0)
    for col in schema.REQUIRED_COLUMNS:
        assert col in log.columns
    assert len(log) > 0
    assert _pairs(log) <= _pairs(teams)
    assert (log[schema.LABEL] == 0).all()
    assert (log[schema.SCENARIO] == schema.NORMAL).all()
    assert (log[schema.ACTION] != "export").all()
    assert log[schema.ACCESS_ID].is_unique
    assert log[schema.TIME].is_monotonic_increasing
    assert log[schema.TIME].min() >= pd.Timestamp("2027-03-01")
    assert log[schema.TIME].max() < pd.Timestamp("2027-03-08")


def test_normal_access_is_reproducible():
    a = simulator.simulate_normal_access(_care_teams(), days=3, seed=7)
    b = simulator.simulate_normal_access(_care_teams(), days=3, seed=7)
    pd.testing.assert_frame_equal(a, b)


# --- Injected scenarios ---------------------------------------------------------
def test_injection_keeps_normal_rows_and_labels_new_ones():
    out, injected = _inject(schema.NO_CARE_RELATIONSHIP, n_incidents=3)
    assert (out[schema.LABEL] == 0).sum() == len(_normal_log())
    assert len(injected) >= 3
    assert (injected[schema.SCENARIO] == schema.NO_CARE_RELATIONSHIP).all()
    assert injected[schema.INCIDENT_ID].nunique() == 3
    assert out[schema.ACCESS_ID].is_unique
    assert out[schema.TIME].is_monotonic_increasing


def test_no_care_relationship_pairs_are_outside_care_teams():
    _, injected = _inject(schema.NO_CARE_RELATIONSHIP)
    assert _pairs(injected).isdisjoint(_pairs(_care_teams()))


def test_after_hours_bulk():
    _, injected = _inject(schema.AFTER_HOURS_BULK, n_incidents=2, bulk_size=5)
    hours = injected[schema.TIME].dt.hour
    assert ((hours < schema.DAY_START_HOUR) | (hours >= schema.DAY_END_HOUR)).all()
    for _, incident in injected.groupby(schema.INCIDENT_ID):
        assert incident[schema.USER_ID].nunique() == 1
        assert incident[schema.PATIENT_ID].nunique() >= 5


def test_vip_snooping():
    _, injected = _inject(schema.VIP_SNOOPING)
    assert set(injected[schema.PATIENT_ID]) == {"p9"}
    assert _pairs(injected).isdisjoint(_pairs(_care_teams()))


def test_coworker_snooping():
    # p10 is employee u2 (cardiology); snoopers must be u1 or u3.
    _, injected = _inject(schema.COWORKER_SNOOPING)
    assert set(injected[schema.PATIENT_ID]) == {"p10"}
    assert set(injected[schema.USER_ID]) <= {"u1", "u3"}


def test_departing_employee_export():
    _, injected = _inject(schema.DEPARTING_EMPLOYEE_EXPORT, n_incidents=1, bulk_size=5)
    assert set(injected[schema.USER_ID]) == {"u5"}
    assert (injected[schema.ACTION] == "export").all()
    assert injected[schema.PATIENT_ID].nunique() >= 5
    gap = pd.Timestamp("2027-03-10") - injected[schema.TIME]
    assert (gap > pd.Timedelta(0)).all()
    assert (gap <= pd.Timedelta(days=14)).all()


def test_unknown_scenario_raises():
    with pytest.raises(ValueError):
        simulator.inject_scenario(_normal_log(), "not_a_scenario", _staff(),
                                  _patients(), _care_teams())


def test_full_simulation_contains_requested_scenarios():
    config = simulator.SimulationConfig(
        start="2027-03-01", days=7, accesses_per_user_day=5, bulk_size=5,
        scenarios={schema.NO_CARE_RELATIONSHIP: 2, schema.VIP_SNOOPING: 1}, seed=3)
    log = simulator.simulate_access_log(_patients(), _staff(), _care_teams(), config)
    assert set(log[schema.SCENARIO]) == {
        schema.NORMAL, schema.NO_CARE_RELATIONSHIP, schema.VIP_SNOOPING}
    injected = log[log[schema.LABEL] == 1]
    assert injected.groupby(schema.SCENARIO)[schema.INCIDENT_ID].nunique().to_dict() == {
        schema.NO_CARE_RELATIONSHIP: 2, schema.VIP_SNOOPING: 1}
