# ehr-access-anomaly

**Flagging suspicious access to electronic health records in simulated audit logs.**

![tests](https://github.com/mdmehedihasangithu/ehr-access-anomaly/actions/workflows/tests.yml/badge.svg)
License: Apache-2.0 · Status: in development (pre-release)

## Problem

Hospitals record every time a staff member opens a patient's electronic
health record. Most of these accesses are routine care, but some are not: a
clerk looking up a neighbor, staff browsing a celebrity's chart, a coworker
reading a colleague's record, or an employee exporting hundreds of records
before leaving. Privacy officers cannot read millions of log lines, and
simple rules produce more alerts than a small team can review.

This tool simulates realistic access logs on top of synthetic patients,
injects labeled inappropriate-access scenarios, and compares two families of
detectors: an isolation forest on per-access features, and graph methods on
the bipartite user–patient access graph (who opens records outside their
care team or department). It reports what a privacy office needs: how many
injected incidents are caught, how many false alerts arrive per 1,000
accesses, and how long each alert takes to review.

It is part of an open-source program on secure, explainable AI for real-time
risk detection in U.S. financial and healthcare information systems, and
builds on:

> Hasan, M. M., & Pinky, K. N. (2023). A systematic review of secure health
> data information systems for pandemic preparedness and economic continuity
> in the United States. *Review of Applied Science and Technology, 2*(01),
> 227–258.

## Installation

```bash
git clone https://github.com/mdmehedihasangithu/ehr-access-anomaly.git
cd ehr-access-anomaly
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
pytest
```

Requires Python 3.11 or later.

## Quick start (planned API for v0.1)

```python
from ehr_access_anomaly import evaluation, features, simulator
from ehr_access_anomaly.graph import GraphDetector
from ehr_access_anomaly.isolation import IsolationForestDetector

patients = simulator.load_synthea_patients("data/synthea/csv/patients.csv")
staff = simulator.make_staff(300, seed=0)
patients = simulator.mark_special_patients(patients, staff, seed=0)
teams = simulator.assign_care_teams(patients, staff, team_size=3, seed=0)

train = simulator.simulate_normal_access(teams, start="2027-03-01", days=28, seed=1)
test = simulator.simulate_access_log(
    patients, staff, teams,
    simulator.SimulationConfig(start="2027-03-29", days=14, seed=2))

X_train = features.build_feature_matrix(train, staff, patients, teams)
X_test = features.build_feature_matrix(test, staff, patients, teams)
scores = IsolationForestDetector(random_state=0).fit(X_train).score(X_test)
# or: scores = GraphDetector().fit(train, staff).score(test)

threshold = evaluation.threshold_for_alert_budget(scores, alerts_per_1000=5)
flagged = (scores >= threshold).astype(int)
print(evaluation.alert_review_report(test, flagged))
```

## Datasets

There are no public EHR access logs, and real audit logs contain protected
health information, so none are used. Patients come from Synthea, and access
logs are produced by the documented simulator in this repository. Nothing is
redistributed here; see [data/README.md](data/README.md) for download links
and licenses.

| Source | What it provides | Notes |
|---|---|---|
| Synthea (MITRE) | Synthetic patients, providers, encounters | Generated locally; no real people |
| `simulator.py` (this repo) | Access logs with labeled injected incidents | Scenario types below |

Injected scenario types (`schema.SCENARIOS`):

| Scenario | What it simulates |
|---|---|
| `no_care_relationship` | A user opens records of patients outside their care team |
| `after_hours_bulk` | One user opens many patients' records outside working hours |
| `vip_snooping` | A user opens a VIP patient's record without a care relationship |
| `coworker_snooping` | A user opens a same-department coworker's record |
| `departing_employee_export` | A user exports many records in the 14 days before leaving |

## Evaluation

| Metric | Why it matters |
|---|---|
| Detection rate per scenario (per incident and per access) | Which kinds of misuse the detector catches |
| False alerts per 1,000 accesses | The review load created by normal activity |
| Reviewer time per alert (minutes) | Whether the alert volume fits a privacy office's staffing |

Detectors are trained on an earlier period of normal accesses and evaluated
on a later period that contains injected incidents. Alert thresholds are set
from an alert budget (alerts per 1,000 accesses), not from the labels.

## Results

No results yet. This table will be filled from `results/` once experiments
are run, with the commit and random seed used for each row.

| Log configuration | Detector | Incident detection rate | False alerts per 1,000 | Median review time (min) |
|---|---|---|---|---|
| — | — | — | — | — |

## Limitations

- The access logs are simulated. Real access patterns (shift work, float
  nurses, teaching rounds, billing and coding staff) are more varied, and
  results may not transfer to a specific hospital.
- Injected scenarios reflect the cases the simulator was written to produce;
  a detector can look good simply because it matches the simulator's
  assumptions. Results should be reported per scenario for that reason.
- Reviewer time per alert depends on who reviews and with what tools; it is
  measured in a small exercise, not in a hospital privacy office.

## Responsible use

This is research software for decision support. An alert is a reason to
look, not evidence of misconduct: many unusual accesses are legitimate
(emergencies, coverage, consults). Alerts should be reviewed by people under
the organization's own policies, and staff should know that access is
audited. Do not run the tool on real audit logs without the approvals your
organization requires. Using it does not by itself make any organization
compliant with HIPAA or any other rule. Companion tools in this program:
`fhir-integrity-validator` (data quality of exchanged records) and
`deid-risk-scorer` (re-identification risk before data sharing).

## How to cite

Use the "Cite this repository" button on GitHub, which reads
[CITATION.cff](CITATION.cff). Each release is archived on Zenodo with a DOI.

## License

Apache License 2.0. See [LICENSE](LICENSE).
