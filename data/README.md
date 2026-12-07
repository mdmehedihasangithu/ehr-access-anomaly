# Data

Datasets are **not** stored in this repository. Generate or download them
into this folder; `.gitignore` keeps everything here except this file out of
git. Do not re-upload the files anywhere.

**No real access logs and no real patient data are used.** Patients are
synthetic (Synthea), and access logs are produced by `simulator.py`.

| Dataset | Official source | File(s) to place here | License / terms |
|---|---|---|---|
| Synthea synthetic patient generator (MITRE) | https://github.com/synthetichealth/synthea | `synthea/csv/patients.csv`, `synthea/csv/providers.csv`, `synthea/csv/encounters.csv` | Apache License 2.0 (the generator) |
| Synthea pre-generated sample data (optional) | https://synthea.mitre.org/downloads | same CSV files | See the terms on the source page |

Generating the data yourself is preferred, because the seed and population
size can then be recorded and the data regenerated exactly. Record the
Synthea version (git commit), seed, population size, and generation date in
`docs/methods.md`.

## Generating Synthea CSV files

Synthea needs a Java JDK; see the Synthea README for the required version.

```bash
git clone https://github.com/synthetichealth/synthea.git
cd synthea
./run_synthea -s 12345 -p 5000 --exporter.csv.export true    # Windows: run_synthea.bat
```

Copy `output/csv/patients.csv`, `providers.csv`, and `encounters.csv` into
`data/synthea/csv/` in this repository.

## Simulated access logs

Logs are generated, not downloaded (see `simulator.SimulationConfig`). If a
generated log is saved to disk for reuse, save it under `data/simulated/`
(ignored by git) and record the configuration and seed alongside it.
