import ehr_access_anomaly
from ehr_access_anomaly import features, schema


def test_version_is_set():
    assert ehr_access_anomaly.__version__


def test_schema_has_required_columns():
    assert set(schema.REQUIRED_COLUMNS) == {
        schema.ACCESS_ID, schema.TIME, schema.USER_ID, schema.PATIENT_ID,
        schema.ACTION, schema.LABEL, schema.SCENARIO, schema.INCIDENT_ID,
    }


def test_scenarios_are_distinct_and_exclude_normal():
    assert len(set(schema.SCENARIOS)) == len(schema.SCENARIOS) == 5
    assert schema.NORMAL not in schema.SCENARIOS


def test_feature_columns_are_unique():
    assert len(set(features.FEATURE_COLUMNS)) == len(features.FEATURE_COLUMNS)


def test_working_hours_are_sensible():
    assert 0 <= schema.DAY_START_HOUR < schema.DAY_END_HOUR <= 24
