# Roadmap to v0.1

Project C, tool C1. Work begins **December 2026**. Every function below
currently raises `NotImplementedError`, and its tests are skipped until you
implement it; once implemented, the tests run and must pass.

## Before you start
- [x] GitHub repository created and this starter kit pushed as the first
      commit.
- [ ] Add your ORCID iD to CITATION.cff.
- [ ] Create a virtual environment, install `requirements.txt`, and confirm
      `pytest` runs. If pip reports a version conflict, adjust the pins and
      note the change in CHANGELOG.md.
- [ ] Connect the repository to Zenodo (zenodo.org → GitHub → enable this
      repo) so each GitHub release gets a DOI.

## Weeks 1–4: access-log simulator
- [ ] Generate Synthea CSV data (see `data/README.md`)
- [ ] `simulator.load_synthea_patients`, `simulator.care_relationships_from_encounters`
- [ ] `simulator.make_staff`, `simulator.mark_special_patients`
- [ ] `simulator.assign_care_teams`
- [ ] `simulator.simulate_normal_access`
- [ ] `simulator.inject_scenario` (all five scenario types)
- [ ] `simulator.simulate_access_log`
- [ ] Notebook `01_simulated_logs.ipynb`: summary of a generated log
      (accesses per scenario, hour-of-day profile); table saved to `results/`

## Weeks 5–8: detection models
- [ ] `features.has_care_relationship`, `features.department_mismatch`
- [ ] `features.is_after_hours`, `features.distinct_patients_in_window`
- [ ] `features.is_coworker_access`, `features.build_feature_matrix`
- [ ] `isolation.IsolationForestDetector`
- [ ] `graph.build_access_graph`, `graph.out_of_team_rate`, `graph.peer_access_score`
- [ ] `graph.GraphDetector`
- [ ] `evaluation.detection_rate_by_scenario`, `evaluation.false_alerts_per_1000`,
      `evaluation.threshold_for_alert_budget`
- [ ] Notebook `02_detectors.ipynb`; detection table saved to `results/`

## Weeks 9–12: alert-review report, release
- [ ] `evaluation.group_alerts`, `evaluation.review_time_summary`
- [ ] `evaluation.alert_review_report`
- [ ] Small review exercise: time the review of a sample of grouped alerts;
      record the procedure in `docs/methods.md`
- [ ] Fill the Results table in README.md from `results/`
- [ ] Complete `docs/methods.md`, including what did not work
- [ ] Update CHANGELOG.md, set `version` in pyproject.toml and CITATION.cff
      to 0.1.0, and publish GitHub release `v0.1.0` (Zenodo mints the DOI)
- [ ] Add the DOI to CITATION.cff and README.md
- [ ] Short methods write-up or preprint that cites the repository and DOI

## Ground rules
- Commit your own work as you go; never backdate commits or releases.
- Synthetic data only; never commit data files, and never use real audit
  logs or real patient data.
- Report results honestly, including limitations and negative results.
