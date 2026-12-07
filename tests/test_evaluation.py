import math

import pandas as pd
import pytest

from ehr_access_anomaly import evaluation, schema


def _labeled_log():
    # (scenario, incident, flagged)
    rows = [
        (schema.NORMAL, "", 0), (schema.NORMAL, "", 1),
        (schema.NORMAL, "", 0), (schema.NORMAL, "", 0),
        (schema.NO_CARE_RELATIONSHIP, "i1", 1),
        (schema.NO_CARE_RELATIONSHIP, "i2", 0),
        (schema.VIP_SNOOPING, "i3", 1), (schema.VIP_SNOOPING, "i3", 0),
        (schema.AFTER_HOURS_BULK, "i4", 0), (schema.AFTER_HOURS_BULK, "i4", 0),
        (schema.AFTER_HOURS_BULK, "i4", 0), (schema.AFTER_HOURS_BULK, "i4", 1),
        (schema.AFTER_HOURS_BULK, "i5", 0), (schema.AFTER_HOURS_BULK, "i5", 0),
    ]
    n = len(rows)
    log = pd.DataFrame({
        schema.ACCESS_ID: range(n),
        schema.TIME: pd.date_range("2027-03-01 08:00", periods=n, freq="1h"),
        schema.USER_ID: "u1",
        schema.PATIENT_ID: [f"p{i}" for i in range(n)],
        schema.ACTION: "view",
        schema.LABEL: [0 if r[0] == schema.NORMAL else 1 for r in rows],
        schema.SCENARIO: [r[0] for r in rows],
        schema.INCIDENT_ID: [r[1] for r in rows],
    })
    flagged = [r[2] for r in rows]
    return log, flagged


def test_detection_rate_per_access():
    log, flagged = _labeled_log()
    rates = evaluation.detection_rate_by_scenario(log, flagged, level="access")
    assert rates == pytest.approx({
        schema.NO_CARE_RELATIONSHIP: 0.5,     # 1 of 2 accesses
        schema.VIP_SNOOPING: 0.5,             # 1 of 2 accesses
        schema.AFTER_HOURS_BULK: 1 / 6,       # 1 of 6 accesses
    })


def test_detection_rate_per_incident():
    log, flagged = _labeled_log()
    rates = evaluation.detection_rate_by_scenario(log, flagged, level="incident")
    assert rates == pytest.approx({
        schema.NO_CARE_RELATIONSHIP: 0.5,     # i1 caught, i2 missed
        schema.VIP_SNOOPING: 1.0,             # i3 caught
        schema.AFTER_HOURS_BULK: 0.5,         # i4 caught, i5 missed
    })


def test_detection_rate_rejects_unknown_level():
    log, flagged = _labeled_log()
    with pytest.raises(ValueError):
        evaluation.detection_rate_by_scenario(log, flagged, level="user")


def test_false_alerts_per_1000():
    log, flagged = _labeled_log()
    # one flagged normal access out of 14 accesses
    assert evaluation.false_alerts_per_1000(log[schema.LABEL], flagged) == pytest.approx(1000 / 14)
    labels = [0] * 2000
    flags = [1, 1, 1] + [0] * 1997
    assert evaluation.false_alerts_per_1000(labels, flags) == pytest.approx(1.5)


def test_threshold_for_alert_budget():
    scores = [0.5, 0.9, 0.1, 0.7, 0.3, 0.2, 0.8, 0.4, 0.6, 0.05]
    # 10 accesses at 200 alerts per 1,000 -> k = 2 -> second-highest score
    assert evaluation.threshold_for_alert_budget(scores, 200) == pytest.approx(0.8)
    # 10 accesses at 50 per 1,000 -> k = floor(0.5) = 0 -> flag nothing
    assert math.isinf(evaluation.threshold_for_alert_budget(scores, 50))


def test_group_alerts_one_case_per_user_per_day():
    log = pd.DataFrame({
        schema.USER_ID: ["u1", "u1", "u1", "u2", "u1", "u2"],
        schema.PATIENT_ID: ["p1", "p2", "p2", "p1", "p3", "p4"],
        schema.TIME: pd.to_datetime([
            "2027-03-01 09:00", "2027-03-01 22:00", "2027-03-01 22:05",
            "2027-03-01 10:00", "2027-03-02 01:00", "2027-03-02 11:00"]),
    })
    flagged = [1, 1, 1, 0, 1, 1]
    alerts = evaluation.group_alerts(log, flagged)
    summary = [(r.user_id, str(r.date), r.n_accesses, r.n_patients)
               for r in alerts.itertuples(index=False)]
    assert summary == [
        ("u1", "2027-03-01", 3, 2),
        ("u1", "2027-03-02", 1, 1),
        ("u2", "2027-03-02", 1, 1),
    ]
    first = alerts.iloc[0]
    assert first["first_time"] == pd.Timestamp("2027-03-01 09:00")
    assert first["last_time"] == pd.Timestamp("2027-03-01 22:05")


def test_review_time_summary():
    summary = evaluation.review_time_summary([4, 6, 10, 20])
    assert summary["n_alerts"] == 4
    assert summary["total"] == pytest.approx(40.0)
    assert summary["mean"] == pytest.approx(10.0)
    assert summary["median"] == pytest.approx(8.0)
    assert summary["p90"] == pytest.approx(17.0)     # 10 + 0.7 * (20 - 10)


def test_alert_review_report_names_every_scenario():
    log, flagged = _labeled_log()
    report = evaluation.alert_review_report(log, flagged, review_minutes=[5, 7])
    assert isinstance(report, str)
    for name in (schema.NO_CARE_RELATIONSHIP, schema.VIP_SNOOPING, schema.AFTER_HOURS_BULK):
        assert name in report
    assert "per 1,000" in report


def test_mismatched_lengths_raise():
    with pytest.raises(ValueError):
        evaluation._as_arrays([1, 2], [1, 2, 3])
