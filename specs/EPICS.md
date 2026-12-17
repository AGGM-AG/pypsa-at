# Epics

| Code | Epic | Fed by | Spec § |
|---|---|---|---|
| WF | [Workflow and configuration](domains/workflow.md) | `Snakefile`, `rules/pypsa-at/*.smk`, `evals/stats.py` (statistics package and store) | 6, 7 |
| SP | [Spatial and temporal resolution](domains/spatial-temporal-resolution.md) | `mods/clustering/`, `clustering:` config | 3, 4.1 |
| EG | [Electricity grid](domains/electricitygrid.md) | `mods/network/osm_lines.py`, `mods/network/electricity.py` | 4.2 |
| RE | [Renewable potentials and existing RES capacities](domains/renewables.md) | `mods/network/potentials.py`, `mods/network/onwind.py` | 4.3 |
| HY | [Hydropower](domains/hydropower.md) | `mods/network/hydro.py` | 4.4 |
| PP | [Power plant fleet](domains/powerplants.md) | `scripts/pypsa-at/overwrite_powerplants.py`, Anlagenregister scripts | 4.5 |
| ED | [Electricity demand](domains/electricity-demand.md) | `mods/demand/electricity.py` | 4.6 |
| HT | [Heat sector](domains/heat.md) | `mods/demand/heat_demand.py`, heat build scripts | 4.7 |
| IN | [Industry demand](domains/industry.md) | `mods/demand/annual.py`, `mods/demand/industrial_demand.py` | 4.8 |
| TR | [Transport demand](domains/transport.md) | transport build scripts | 4.9 |
| GG | [Gas grid](domains/gasgrid.md) | `mods/network/gas.py` | 4.10 |
| H2 | [Hydrogen](domains/h2.md) | `mods/network/h2.py` | 4.11 |
| BM | [Biomass and biogas](domains/biomass.md) | — | 4.12 |
| SF | [Synthetic fuels, oil and methane pyrolysis](domains/synthetic-fuels.md) | `mods/network/h2.py` (pyrolysis) | 4.13 |
| CA | [Carbon accounting](domains/carbon-accounting.md) | `mods/constraints/co2_budget.py` | 4.14 |
| CC | [Carbon capture, transport and storage](domains/co2-infrastructure.md) | `config/config.at.yaml` (CO2 network and storage potentials), [F-CA-02](FEATURE-MAP.md#f-ca-02), [F-CA-06](FEATURE-MAP.md#f-ca-06), [F-CA-07](FEATURE-MAP.md#f-ca-07) | 4.20 |
| RG | [Regulatory constraints](domains/regulatory-constraints.md) | `mods/constraints/eag.py`, `mods/constraints/production.py` | 4.15 |
| TC | [Technology costs](domains/technology-costs.md) | `scripts/pypsa-at/build_custom_cost_at.py` | 4.16 |
| OT | [Open-TYNDP integration](domains/opentyndp.md) | `mods/network/trajectories.py`, `mods/constraints/tyndp.py` | 4.17 |
| SC | [Solve and constraints wiring](domains/solve-constraints.md) | `scripts/pypsa-at/additional_functionality.py`, `rules/pypsa-at/solve.smk`, `mods/constraints/trajectories.py` | 4.18, 7 |
| SN | [Scenarios](domains/scenarios.md) | `config/scenarios.manual.yaml` | 6 |
| VC | [Validation and calibration](domains/validation-calibration.md) | `rules/pypsa-at/collect.smk` (`validate_pypsa_at`) | 9 |
| MC | [Model coupling](domains/model-coupling.md) | milestone *BOKU: pypsa - wegdyn models linked successfully*, `maxnutz/pypsa_validation_processing` | 4.19 |
| DA | [Data registry, archiving and licensing](domains/data.md) | `data/versions.csv` | 5 |
| EQ | [Engineering quality](domains/engineering.md) | `test/`, `.github/workflows/`, `REVIEW.md` | 11 |
| PF | [Performance and solvability](domains/performance.md) | [F-WF-10](FEATURE-MAP.md#f-wf-10), [F-PF-01](FEATURE-MAP.md#f-pf-01); `config/config.at.yaml:solving.options`, `solving.solver_options` | 10.4 |
