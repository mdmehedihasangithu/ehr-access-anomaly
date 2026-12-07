"""Canonical column names and scenario names shared by the whole package.

There are no public EHR access logs, so the logs used here are produced by
the simulator in ``simulator.py``. Every log, staff table, patient table, and
care-team table uses the column names below, so detectors and metrics never
need to know how a log was produced.
"""

# --- Access log: one row per record access -------------------------------
ACCESS_ID = "access_id"        # unique integer per access
TIME = "access_time"           # pandas Timestamp, timezone-naive local time
USER_ID = "user_id"            # staff member who opened the record (str)
PATIENT_ID = "patient_id"      # patient whose record was opened (str)
ACTION = "action"              # one of ACTIONS
LABEL = "is_inappropriate"     # 1 = injected inappropriate access, 0 = normal
SCENARIO = "scenario"          # NORMAL or one of SCENARIOS
INCIDENT_ID = "incident_id"    # groups the accesses of one injected incident;
                               # empty string "" for normal accesses

REQUIRED_COLUMNS = (ACCESS_ID, TIME, USER_ID, PATIENT_ID, ACTION, LABEL,
                    SCENARIO, INCIDENT_ID)

ACTIONS = ("view", "edit", "print", "export")

# --- Staff table: one row per user ------------------------------------------
ROLE = "role"                          # e.g. "physician", "nurse", "clerk"
DEPARTMENT = "department"              # e.g. "cardiology"
TERMINATION_DATE = "termination_date"  # pandas Timestamp, NaT if still employed

STAFF_COLUMNS = (USER_ID, ROLE, DEPARTMENT, TERMINATION_DATE)

# --- Patient table: one row per patient -------------------------------------
IS_VIP = "is_vip"                      # bool: public figure or flagged record
EMPLOYEE_USER_ID = "employee_user_id"  # user_id if the patient is also staff,
                                       # otherwise None

PATIENT_COLUMNS = (PATIENT_ID, IS_VIP, EMPLOYEE_USER_ID)

# --- Care-team table: one row per (user, patient) care relationship --------
CARE_TEAM_COLUMNS = (USER_ID, PATIENT_ID)

# --- Scenario names -----------------------------------------------------------
NORMAL = "normal"
NO_CARE_RELATIONSHIP = "no_care_relationship"
AFTER_HOURS_BULK = "after_hours_bulk"
VIP_SNOOPING = "vip_snooping"
COWORKER_SNOOPING = "coworker_snooping"
DEPARTING_EMPLOYEE_EXPORT = "departing_employee_export"

SCENARIOS = (
    NO_CARE_RELATIONSHIP,
    AFTER_HOURS_BULK,
    VIP_SNOOPING,
    COWORKER_SNOOPING,
    DEPARTING_EMPLOYEE_EXPORT,
)

# Working hours used by the simulator and by the after-hours feature.
# An access is "after hours" when hour < DAY_START_HOUR or hour >= DAY_END_HOUR.
DAY_START_HOUR = 7
DAY_END_HOUR = 19
