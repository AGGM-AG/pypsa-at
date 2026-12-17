# §6.4, §6.5 Scenarios

## Requirements index

| ID | Description |
|---|---|
| [F-SN-01-REQ-01](#f-sn-01-req-01--the-baseline-is-the-at-configuration-without-overrides) | The baseline follows no narrative; its entry has no overrides, so it is exactly `config.at.yaml` on its stack. |
| [F-SN-01-REQ-02](#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios) | All scenarios share the calibrated 2025 fleet; the 2025 horizon runs with any weather year that has a cutout. |
| [F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input) | One weather year per scenario sets every weather-dependent input of every horizon, including Austrian annual demand. |
| [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve) | Weather years 2010, 2013, 2019 and 2025 build and solve; a missing input fails before the solve and names the dataset. |
| [F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run) | Every scenario listed in `run.name` runs end to end in one workflow run, with overrides of weather year, costs, toggles, countries and clustering. |
| [F-SN-07-REQ-02](#f-sn-07-req-02--scenario-names-follow-one-structure) | Scenario names follow `{narrative}_wy{weather_year}_{clustering}`; omitted parts mean the default of the baseline or narrative. |
| [F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden) | Temporal resolution, solver, foresight and planning horizons are shared by all scenarios of one run; a violation fails before any job starts. |
| [F-SN-08-REQ-01](#f-sn-08-req-01--mvp-sweep-of-four-weather-years-and-three-clusterings) | The scenario file holds the 12 MVP entries (4 weather years × AT10DE5, AT35DE5, AT35DE16), written by hand, each running end to end. |
| [F-SN-09-REQ-01](#f-sn-09-req-01--every-result-records-its-scenario) | Every solved network and the statistics store record scenario name, narrative, weather year, clustering, temporal resolution, countries, horizons and the overrides applied. |

## Introduction

Scenarios let the stakeholder explore narratives and their sensitivities, such as weather
years and spatial layouts; a comparison with the baseline is optional. The domain answers one
question: which results for the Austrian energy system hold across narratives and weather
years, and which depend on them?

Four terms carry the domain: narrative, baseline, sensitivity and scenario (see GLOSSARY.md).

`run.name` selects entries of `config/scenarios.manual.yaml`, and each scenario gets its own
resource and result folder (`run.shared_resources.policy: false`). The weather year sits in
eleven keys inherited from PyPSA-DE.

Research check: fill URL and retrieval date for the Main sources marked —, done before
implementation.

## Non-functional Requirements

### F-SN-09-REQ-01 — Every result records its scenario

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SN-09](../FEATURE-MAP.md#f-sn-09), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration), [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want every result to state
which narrative, weather year, clustering and changes it stems from, so that I can compare
scenarios without asking the modeller how each was set up.

**Description.** Each solved network and each statistics store carry the scenario name, the
narrative, the weather year, the clustering label and levels, the temporal resolution, the
countries, the planning horizons and the overrides the scenario applied relative to the
baseline. The weather year and the clustering are explicit fields, not only implicit in the
full configuration. Code version and input provenance belong to the solved network's
provenance ([F-SC-08](../FEATURE-MAP.md#f-sc-08)).

**Acceptance criteria.**
1. Every solved network records scenario name, narrative, weather year, clustering label and
   levels, temporal resolution, countries and planning horizons as explicit fields. [T]
2. Every solved network records the overrides of its scenario entry, separately from the
   merged configuration; the baseline records an empty set. [T]
3. The statistics store manifest of each scenario lists the same fields. [T]

**Depends on.** [F-SN-07-REQ-02](#f-sn-07-req-02--scenario-names-follow-one-structure).

**External dependencies and stakeholders.** SC (code version, [F-SC-08](../FEATURE-MAP.md#f-sc-08)); WF (store manifest,
[F-WF-16](../FEATURE-MAP.md#f-wf-16)).

**Benefit / effort.** Low: traceability of results, no effect on them. Low: one metadata block.

## Functional Requirements

### F-SN-01-REQ-01 — The baseline is the AT configuration without overrides

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-WF-01-REQ-01](workflow.md#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last), [F-WF-01-REQ-03](workflow.md#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name) |

**User story.** As an AGGM modeller, I want one baseline that is exactly the AT configuration
in `config.at.yaml` on `main`, so that every scenario can be read as a set of changes to it.

**Description.** The baseline scenario is called `baseline`. It follows no narrative: it is the
calibration baseline with permissive assumptions, default technology costs, the full project
list and AGGM's reference assumption per sector. Its entry in the scenario file holds a
description and no overrides, so it equals `config.at.yaml` on the configuration stack,
including the KN2045_Mix settings inherited from PyPSA-DE for all countries. It runs with the
clustering AT35DE5 and the weather year 2013. Austrian or
European overrides of these settings belong to the owning sector domain, which decides per
factor whether Austria and the other countries keep it. Every other scenario holds only the
keys it changes.

The exogenous Austrian paths of the baseline come from different source scenarios. Scenarios
of input datasets may be combined: they are not PyPSA-AT narratives, and no PyPSA-AT scenario
uses one source family throughout. The owning requirement sets each path:

| Path | Baseline source | Requirement |
|---|---|---|
| Building heat demand | Austrian Heat Map, Transition | [F-HT-01-REQ-01](heat.md#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition) |
| Electricity base load | ÖNIP total | [F-ED-02-REQ-05](electricity-demand.md#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total) |
| Industry final energy per sector and carrier | NEFI, POI | [F-IN-05-REQ-01](industry.md#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration) |
| Agriculture machinery energy | UBA scenario of the budget | [F-ED-10-REQ-01](electricity-demand.md#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths) |
| Effort-sharing budget and agriculture emissions | UBA WAM 2025 | [F-CA-01-REQ-08](carbon-accounting.md#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) |
| Road propulsion shares | PyPSA-DE | [F-TR-04-REQ-02](transport.md#f-tr-04-req-02--exogenous-kilometre-shares) |
| Road activity | constant at 2025 | [F-TR-02-REQ-05](transport.md#f-tr-02-req-05--independent-road-activity-paths) |

**Acceptance criteria.**
1. The scenario entry `baseline` contains no configuration key other than its description. [T]
2. `run.name` defaults to `baseline`. [T]
3. Every other scenario entry overrides only keys whose value differs from the baseline. [I]

**Depends on.** [F-WF-01-REQ-03](workflow.md#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name). Research check: list every KN2045_Mix factor that
acts outside Germany ([F-WF-01-REQ-01](workflow.md#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last)), done before implementation.

**External dependencies and stakeholders.** WF (stack and selection).

**Benefit / effort.** Low: one clean reference for comparisons, no effect on results. Low:
rename of the existing entry.

### F-SN-01-REQ-02 — One calibrated 2025 base year for all scenarios

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-CA-04](../FEATURE-MAP.md#f-ca-04), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-PP-11](../FEATURE-MAP.md#f-pp-11) |

**User story.** As an AGGM stakeholder (management), I want every scenario to start from the
same calibrated 2025 fleet, so that differences between scenarios come from their assumptions
and weather, not from the starting point.

**Description.** The first planning horizon of every scenario is 2025 ([F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)). Its
capacities and statistics inputs (the calibrated 2025 fleet) are identical in all scenarios of
a run. The 2025 horizon dispatches with the scenario's weather year, which may be any year with
an available cutout. Which base-year checks apply for a weather year, and with which
tolerances, is set by validation and calibration ([F-VC-03-REQ-03](validation-calibration.md#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)).

**Acceptance criteria.**
1. All scenarios of one run have identical 2025 capacities before the solve, compared per technology
   and country, in Austria per Bundesland, so that different clusterings can be compared. [T]
2. A 2025 horizon with a weather year that has no cutout fails before any job starts. [T]

**Rationale and sources.** The 2025 fleet calibration is valid with any weather year;
validation compares full-load hours with tolerances; weather year 2025 allows stricter checks.
Not every check is a full-load-hour check: trade, final energy and emissions depend on the
weather year in absolute terms. Statistik Austria Energiebilanz 2025, published
2026-10-30.

**Depends on.** [F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input); [F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden).

**External dependencies and stakeholders.** VC (tolerances, [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-VC-05](../FEATURE-MAP.md#f-vc-05)); HT (heat
validation, [F-HT-11](../FEATURE-MAP.md#f-ht-11)); PP (gas fleet calibration, [F-PP-11](../FEATURE-MAP.md#f-pp-11)); E-Control (Betriebsstatistik).

**Benefit / effort.** High: a shared calibrated base year keeps the Austrian results of all
scenarios comparable and valid. Low: the calibration exists; the identity test and the cutout
check are new.

### F-SN-03-REQ-01 — One weather year per scenario sets every weather-dependent input

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-HY-02](../FEATURE-MAP.md#f-hy-02) |

**User story.** As an AGGM modeller, I want to choose one weather year per scenario and have
every weather-dependent input follow it, so that a cold or dry year is cold or dry everywhere
in the model.

**Description.** A scenario selects one weather year for all its horizons. Renewable profiles,
hydro inflows, temperatures, heat demand profiles, load profiles and annual demands that
depend on weather follow that year, in Austria and in the rest of Europe. Austrian annual space
heating follows the heating degree days of the weather year ([F-HT-02-REQ-06](heat.md#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)).
Austrian electricity demand follows the weather through electric heating and cooling only; the
base load is not corrected, because the NEA base load contains no heating. Preferably the weather year is entered once per scenario and every
weather-year key derives from that entry, where the framework allows; the mechanism is a
candidate. Until then, scenario entries write the weather-year keys by hand. A weather year per
horizon is a candidate.

**Acceptance criteria.**
1. All weather-year keys of a scenario name the same calendar year; a scenario with
   inconsistent keys fails before any job starts. [T]
2. Two scenarios that differ only in weather year differ in every weather-dependent input
   of every horizon, and in no other input. [T]
3. Austrian annual space-heating demand of a scenario changes with the heating degree days of
   its weather year. [T]

**Rationale and sources.** Capability for any weather year from 2010 on: [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout).
Eurostat `nrg_chdd_a`.

**Depends on.** [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout).

**External dependencies and stakeholders.** SP (capability); HT (degree-day correction), ED
(cooling); HY (inflows).

**Benefit / effort.** High: inconsistent weather inputs distort Austrian generation and demand.
Medium: consistency check and the weather-year link of Austrian demand.

### F-SN-03-REQ-02 — The MVP weather years 2010, 2013, 2019 and 2025 build and solve

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout), [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-DA-01](../FEATURE-MAP.md#f-da-01) |

**User story.** As an AGGM stakeholder (management), I want the model to run with a cold, a
wet, a mild and a mild-and-dry year, so that I see which results depend on the weather.

**Description.** Weather years 2010, 2013, 2019 and 2025 each build and solve for the
baseline. Inputs that do not cover a year today are extended by their owning domains. A
weather-year input that does not cover the selected year stops the workflow before the solve
and names the dataset.

**Acceptance criteria.**
1. For each of 2010, 2013, 2019 and 2025 the baseline builds and solves at 365H. [D]
2. A weather year outside the coverage of any weather-dependent dataset fails before the solve
   with a message that names the dataset and its covered years. [T]

**Rationale and sources.** All four cutouts are in the PyPSA cutout archive v1.0. The four
years cover a cold, a wet, a mild and a mild-and-dry year:

| Weather year | Character | Heating degree days, Austria (Eurostat; 1991–2020 mean 3 646) | Hydro (E-Control run-of-river coefficient; Oesterreichs Energie) |
|---|---|---|---|
| 2010 | cold | 3 974 (coldest year since 2000) | 0.99 |
| 2013 | wet | 3 706 | 1.07 |
| 2019 | mild | 3 335 | 1.02 |
| 2025 | mild and dry | 3 339 | hydro generation −24.9 % |

**Depends on.** [F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input).

**External dependencies and stakeholders.** HY (non-Austrian inflow energy for every weather year with
a hydro statistic, [F-HY-02-REQ-03](hydropower.md#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor)); ED (synthetic load beyond 2023); HT (heating degree days beyond
2023); DA (one cutout per weather year, [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)).

**Benefit / effort.** High: the weather years move Austrian generation, demand and imports.
Medium: closing three data gaps and the coverage check.

### F-SN-07-REQ-01 — Several scenarios in one run

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-SN-07](../FEATURE-MAP.md#f-sn-07), [F-WF-01-REQ-03](workflow.md#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name), [F-WF-08-REQ-03](workflow.md#f-wf-08-req-03--one-key-sets-the-regional-resolution), [F-SP-01-REQ-01](spatial-temporal-resolution.md#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-PF-02](../FEATURE-MAP.md#f-pf-02) |

**User story.** As an AGGM modeller, I want to list several scenarios in one run and get all
their results, so that a sensitivity sweep is one command.

**Description.** Every scenario listed in `run.name` points to a top-level entry of the
scenario file and runs end to end, from the build to the evaluation. A scenario may override
the weather year, costs, feature toggles, the list of countries and the clustering.

**Acceptance criteria.**
1. A run with several scenarios in `run.name` produces, for every scenario and horizon, the
   solved networks and the artefacts its configuration enables. [D]
2. A scenario that overrides the countries list builds a network with exactly those
   countries. [T]

**Rationale and sources.** Countries and clustering may vary per scenario. Clustering per
scenario: [F-WF-05-REQ-01](workflow.md#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe) criterion 3; consistent clustering keys: [F-WF-08-REQ-03](workflow.md#f-wf-08-req-03--one-key-sets-the-regional-resolution). PyPSA-Eur
documentation, `run.name`.

**Depends on.** [F-WF-01-REQ-03](workflow.md#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name); [F-WF-05-REQ-01](workflow.md#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe).

**External dependencies and stakeholders.** WF (selection); SP (clustering labels); TC (cost
overrides).

**Benefit / effort.** Low: convenience of sweeps in one run. Low: largely exists.

### F-SN-07-REQ-02 — Scenario names follow one structure

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SN-07](../FEATURE-MAP.md#f-sn-07) |

**User story.** As an AGGM stakeholder (management), I want to read a scenario's narrative,
weather year and clustering from its name, so that result folders and charts are
self-explanatory.

**Description.** A scenario name is `{narrative}_wy{weather_year}_{clustering}`: the baseline
or narrative, then one part per sensitivity in a fixed order. An omitted part means the default
of the baseline or narrative. The MVP sweep names are `baseline_wy2010_AT10DE5` and so on.
Parts of further sensitivities are appended after the clustering.

**Acceptance criteria.**
1. Every scenario name in the scenario file matches the structure. [T]
2. The weather year and clustering label in a name equal the scenario's configured weather year
   and clustering. [T]

**External dependencies and stakeholders.** SP (labels AT10/AT35 × DE5/DE16, names of the four
configurations derived from `clustering.administrative`).

**Benefit / effort.** Low: readable result names. Low: one naming test.

### F-SN-07-REQ-03 — Shared settings of one run fail early when overridden

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SN-07](../FEATURE-MAP.md#f-sn-07), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves) |

**User story.** As an AGGM modeller, I want a run to refuse scenarios that differ in temporal
resolution, solver, foresight or planning horizons, so that the scenarios of one run stay
comparable and share one solver setup.

**Description.** All scenarios of one run share the temporal resolution, the solver and its
options, the foresight and the planning horizons, which start with 2025. A scenario entry that
changes one of them stops the run before any job starts. Scenarios that need other horizons run
as a separate run. The run folder `run.prefix` names the temporal resolution
([F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)), so scenario names stay free of it and the same scenario can be compared
across resolutions. SN defines these rules; WF validates them at parse time.

**Acceptance criteria.**
1. A scenario that sets a temporal resolution, solver, solver options, foresight or planning
   horizons different from the run fails before any job starts, naming the key. [T]
2. A run whose planning horizons do not start with 2025 fails before any job starts. [T]

**Rationale and sources.** Resolution roles: [F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles).

**External dependencies and stakeholders.** WF (validation at parse time); SP (horizon
capability, [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps)); PF (solver and licences, [F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)).

**Benefit / effort.** Low: prevents invalid comparisons, no effect on single results. Low:
extends the existing parse-time check.

### F-SN-08-REQ-01 — MVP sweep of four weather years and three clusterings

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-SN-08](../FEATURE-MAP.md#f-sn-08), [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-PF-01](../FEATURE-MAP.md#f-pf-01) |

**User story.** As an AGGM stakeholder (management), I want the baseline solved with
four weather years and three spatial layouts, so that I see how robust its results are before
narratives are defined.

**Description.** The scenario file holds 12 sweep entries next to `baseline`, written by hand: the baseline with
weather years 2010, 2013, 2019 and 2025 and clusterings AT10DE5, AT35DE5 and
AT35DE16. The entry whose
weather year and clustering equal those of `baseline` has no overrides and stays, so that the sweep is
complete. They run together in one run at `1460seg`; 3H stays the resolution of the baseline validation run. A
generator for parameter grids is a candidate.

**Acceptance criteria.**
1. The scenario file contains exactly one entry per combination of the four weather years and
   the three clusterings, named by [F-SN-07-REQ-02](#f-sn-07-req-02--scenario-names-follow-one-structure). [T]
2. All 12 entries build and solve every horizon in one run at `1460seg`. [D]

**Rationale and sources.** Countries and clustering may vary per scenario ([F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run)).
Resolution for sensitivity runs: [F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles).

**Depends on.** [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve); [F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run); [F-SN-07-REQ-02](#f-sn-07-req-02--scenario-names-follow-one-structure).

**External dependencies and stakeholders.** PF (runtime of the sweep, solver licences,
[F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)).

**Benefit / effort.** Medium: shows how robust the baseline is to weather and spatial layout.
Medium: twelve hand-written entries, plus debugging until every combination solves.

## Relevant related domains and requirements

| Item | Owner | SN role |
|---|---|---|
| Default road propulsion shares per class and horizon | TR §4.9 ([F-TR-04-REQ-02](transport.md#f-tr-04-req-02--exogenous-kilometre-shares)) | may cross-check them against the configured UBA scenario |
| Smart-charging and vehicle-to-grid start years | TR §4.9 ([F-TR-05-REQ-03](transport.md#f-tr-05-req-03--charging-flexibility-preserves-mobility)) | sets sourced years per scenario once the TR candidate is adopted |
| TYNDP corridors as hard bounds with a per-technology switch | OT §4.17 ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)) | runs the relaxed variant as a sensitivity |
| Configuration stack, selection by `run.name`, sharing of resources and the licence resource | WF §6.1–6.3, §7 ([F-WF-01-REQ-01](workflow.md#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last), [F-WF-01-REQ-03](workflow.md#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name), [F-WF-05-REQ-01](workflow.md#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe), [F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)) | SN owns which keys a scenario may override and which it must share ([F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run), [F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)) |
| No resource shared between scenarios of one run; clustering outputs built from each scenario's own clustering and countries | WF §6.1–6.3, §7 ([F-WF-05-REQ-01](workflow.md#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe)) | SN states which keys a scenario may override ([F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run)) |
| Parse-time validation of the scenario rules, including the weather-year consistency check, and the resolution token in `run.prefix` | WF §6.1–6.3, §7 ([F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)) | SN defines the rules ([F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden), [F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input) criterion 1) |
| Statistics store and its manifest | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | SN owns the metadata fields ([F-SN-09-REQ-01](#f-sn-09-req-01--every-result-records-its-scenario)) |
| Clustering labels, resolutions, the weather-year capability and the planning-horizon capability | SP §4.1 ([F-SP-01-REQ-01](spatial-temporal-resolution.md#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-05-REQ-01](spatial-temporal-resolution.md#f-sp-05-req-01--any-weather-year-with-a-cutout), [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps)) | SN chooses which weather years and clusterings a scenario runs |
| The 2025 base-year checks and their tolerances | VC §9 ([F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-VC-07](../FEATURE-MAP.md#f-vc-07)) | SN owns that the base year is shared and runs with any weather year that has a cutout ([F-SN-01-REQ-02](#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios)) |
| Sweep runtime, benchmarks and sensitivity screening; parallel solves are limited by memory and cores with HiGHS and by the number of licences with Gurobi | PF §10.4 ([F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-02](../FEATURE-MAP.md#f-pf-02)); WF ([F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)) | PF measures each run; a sweep has no time limit (PF, Known shortcomings); the MVP sweep ([F-SN-08-REQ-01](#f-sn-08-req-01--mvp-sweep-of-four-weather-years-and-three-clusterings)) runs within these limits |
| Cost values and cost overlays per scenario, and the first-appearance years of technologies | TC §4.16 ([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)) | SN owns only that costs and first years may be overridden per scenario |
| Code version and input provenance in results | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | SN records the scenario fields next to them ([F-SN-09-REQ-01](#f-sn-09-req-01--every-result-records-its-scenario)) |
| Documentation: the PyPSA-AT documentation on readthedocs defines scenario, narrative, weather year and sensitivity as in the spec glossary, so users and developers use the terms the same way | EQ §11 ([F-EQ-03](../FEATURE-MAP.md#f-eq-03), [F-EQ-10](../FEATURE-MAP.md#f-eq-10)) | none |
| Weather-year coverage of inflows, synthetic load and heating degree days; weather normalisation of Austrian demand | HY §4.4, ED §4.6, HT §4.7 | SN states the criteria ([F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input), [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve)) |
| Pinning one cutout per weather year and the year coverage of weather-dependent datasets | DA §5 ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)) | SN names the weather years ([F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve)) |
| LFiP scenarios as narratives | IN §4.8 ([F-IN-14](../FEATURE-MAP.md#f-in-14)) | narratives are a candidate |
| The sensitivity parameters and levels each feature domain names (GG, H2, HY, CA, BM, IN, OT, RG, RE, HT, ED, SF) | every feature domain | each becomes a scenario override; its values stay with the domain |

## Non-goals

- **Comparing scenarios with different clusterings, countries or horizons.** Reason: the results
  record what each scenario contains ([F-SN-09-REQ-01](#f-sn-09-req-01--every-result-records-its-scenario)); `pypsa-at-views` makes the comparison.
- **Defining the narratives themselves.** Reason: a follow-up project after the MVP; AGGM
  defines the catalogue with ÖNIP, LFiP, the H2 Roadmap and other projects. SN prepares only
  the configuration overlay that parametrises narratives and sensitivities.
- **Different temporal resolutions, solvers or planning horizons within one run in the MVP.** Reason: all
  scenarios of one run share these settings ([F-SN-07-REQ-03](#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)); a separate run is needed.
- **A base year other than 2025.** Reason: all scenarios share the calibrated 2025 base year
  ([F-SN-01-REQ-02](#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios)).
- **`config/config.sysgf.yaml`, `config/scenarios.sysgf.yaml` and
  `config/scenarios.report.2026.yaml` as AT configuration.** Reason: upstream PyPSA-DE files,
  not used by the AT stack; they are deleted, since the PyPSA-DE import no longer brings them
  back. Settings the AT layer needs from them go into the baseline.

## Known shortcomings

- **German KN2045_Mix factors outside Germany.** Until every KN2045_Mix factor that acts
  outside Germany is listed and decided by its sector domain, German assumptions shape Austrian
  and European results of the baseline and every scenario ([F-SN-01-REQ-01](#f-sn-01-req-01--the-baseline-is-the-at-configuration-without-overrides)). The research
  check of [F-WF-01-REQ-01](workflow.md#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last) and the per-factor decisions remove it.
- **Weather-year keys written by hand.** Each scenario entry sets every weather-year key itself;
  a forgotten key is caught only by the consistency check ([F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input) criterion 1). One
  weather-year entry from which every key derives (candidate generator of the scenario file)
  removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Two-stage stochastic optimisation over scenarios (e.g. cost or weather uncertainty), https://docs.pypsa.org/latest/user-guide/optimization/stochastic/. Concerns: problem size grows almost linearly with the number of scenarios; capacity expansion is a first-stage decision shared by all scenarios. Not in the MVP. | SN domain analysis | SN / PF |
| Modelling to generate alternatives for selected narratives, https://docs.pypsa.org/latest/user-guide/optimization/modelling-to-generate-alternatives/. Not in the MVP. | SN domain analysis | SN |
| `AT_KN2040`: a carefully sourced climate-neutrality-2040 narrative (UBA Transition 2040 REP-0880; UBA WEM/WAM 2025 REP-0995 as policy references; Klimaschutzgesetz and the draft Klimagesetz; EAG § 4; NEKP 2024) | SN domain analysis | SN (follow-up project) |
| Narrative definitions and their catalogue, aligned with ÖNIP (NIP scenario), LFiP 2026 (Baseline, Methan+, Wasserstoff+, Wasserstoff+ÖNIP), AGGM H2 Roadmap 3.0, Wasserstoffstrategie, ÖFEIM (source not found); first narratives: South-H2 corridor, lasting gas-turbine shortage with price spikes, retrofit needs aligned with the H2 Roadmap and the AGGM demand survey; further examples: business as usual, delayed build-out, no H2 | SN domain analysis | AGGM / SN |
| Catalogue fields per scenario entry (description, narrative, owner, status, sources of the overrides) checked by a test | — | SN |
| Counterfactual entries (one feature toggle off) as a named scenario type | [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature) | SN / WF |
| One list of the sensitivity dimensions and levels the domains name (gas fuel price and routes, CO2 budget and price, CCS ban, green import price of hydrogen, green-gas target, KLIEN storyline, heat-demand path, NEFI path, TYNDP scenario and project categories, TYNDP corridors relaxed per technology, grid expansion) | domain files | SN |
| Weather year per planning horizon | — | SN / SP |
| Generator of the scenario file, adapted from PyPSA-DE `build_scenarios` (`scripts/pypsa-de/build_scenarios.py` writes `config/scenarios.automated.yaml`); the AT version uses its own file path and contents. It writes sensitivity entries from a parameter grid with the naming structure and sets every weather-year key from one weather year per scenario | — | SN / WF |
| Planning horizons per scenario within one run (rejected today at configuration validation; needs per-scenario collection targets) | SN domain analysis | SN / WF |
| Fictional or modified worst-case weather years and stress periods crossing the turn of the year (1996/97, Nov–Dec 1987, Jan 2010, Jan 2017, Nov–Dec 2024; TYNDP 2026 synthetic years); the MVP covers stress through real years (2010 cold) | Kittel & Schill 2026 | SN / SP |
| Sharing resources between scenarios, only if the build phase becomes a computational bottleneck | SN domain analysis | WF / SN |
| TYNDP 2026 High / Low Economy variants as sensitivities | `domains/opentyndp.md` | SN / OT |
| Dispatch of a solved system in other weather years with fixed capacities, to show in how many hours demand is not met | security of supply is a non-goal of the MVP (domains/powerplants.md) | SN / PP |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria, *Energiebilanzen* (final balances 1970–2025 published 2026-10-30), https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen | [F-SN-01-REQ-02](#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios) | 2026-11-17 |
| E-Control, *Betriebsstatistik* (reference for the full-load-hour check) | [F-SN-01-REQ-02](#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios) | — |
| PyPSA cutout archive v1.0 (`europe-<year>-sarah3-era5.nc` for 1995, 1996, 2008–2010, 2012, 2013, 2019–2025), https://data.pypsa.org/workflows/cutout/v1.0/ | [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve) | 2026-11-17 |
| Copernicus, ERA5 hourly data on single levels, 1940 to present, https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels | [F-SN-03](../FEATURE-MAP.md#f-sn-03) | 2026-11-17 |
| CM SAF, SARAH-3 surface radiation, https://doi.org/10.5676/EUM_SAF_CM/SARAH/V003 | [F-SN-03](../FEATURE-MAP.md#f-sn-03) | 2026-11-17 |
| Open-TYNDP documentation, *TYNDP 2026* (PECD 4.2 hydro inflows in numbered weather scenarios), https://github.com/open-energy-transition/open-tyndp/blob/master/doc/tyndp_2026.md | [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve) | 2026-12-16 |
| Eurostat, *Cooling and heating degree days by country – annual data* (`nrg_chdd_a`, updated 2026-05-08), https://ec.europa.eu/eurostat/databrowser/view/nrg_chdd_a/default/table | [F-SN-03-REQ-01](#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input), [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve), [F-SN-08](../FEATURE-MAP.md#f-sn-08) | 2026-11-17 |
| E-Control, Statistikbroschüre 2012, 2015, 2021, 2023, 2025 (run-of-river generation coefficient per year), https://www.e-control.at/publikationen/statistik-bericht | [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve), [F-SN-08](../FEATURE-MAP.md#f-sn-08) | 2026-11-17 |
| ENTSO-E / ENTSOG, *TYNDP 2026 Scenarios Methodology Report* (PECD 4.2; three representative weather years per target year), https://www.entsog.eu/sites/default/files/2026-06/ENTSOs_TYNDP2026_Scenarios_Methodology_Report_260611.pdf | [F-SN-03](../FEATURE-MAP.md#f-sn-03), Candidates | 2026-11-17 |
| PyPSA-Eur documentation, *Configuration*, section `run` (`name`, `scenarios`, `shared_resources`), https://pypsa-eur.readthedocs.io/en/latest/configuration/ | [F-SN-07-REQ-01](#f-sn-07-req-01--several-scenarios-in-one-run) | 2026-11-17 |
| Oesterreichs Energie, *Stromstatistik 2026* (2025 hydro generation −24.9 %), https://oesterreichsenergie.at/fileadmin/user_upload/Oesterreichs_Energie/Grafik/Stromstatistik/Stromstatistik_2026.pdf | [F-SN-03-REQ-02](#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve), [F-SN-08](../FEATURE-MAP.md#f-sn-08) | 2026-11-17 |
| PyPSA documentation, *Stochastic Optimization* (two-stage problem; capacities `p_nom`, `s_nom`, `e_nom` are first-stage decisions shared by all scenarios; "constraint matrix size grows almost linearly with the number of scenarios"), https://docs.pypsa.org/latest/user-guide/optimization/stochastic/ | Candidates | 2026-11-17 |
| PyPSA documentation, *Modelling-to-Generate-Alternatives (MGA)* (cost slack c ≤ (1+ε)·c\*; `optimize_mga`, `optimize_mga_in_direction`, `optimize_mga_in_multiple_directions`), https://docs.pypsa.org/latest/user-guide/optimization/modelling-to-generate-alternatives/ | Candidates | 2026-11-17 |
| Kittel & Schill, *Communications Earth & Environment* 7 (2026) 242, arXiv:2410.00244 (worst pan-European renewable drought winter 1996/97, crossing the turn of the year) | Candidates | 2026-11-17 |
| Ruhnau & Qvist, *Environ. Res. Lett.* 17 (2022) 044018, https://doi.org/10.1088/1748-9326/ac4dc8 (35 weather years; worst year needs more than twice the storage of an average year) | Candidates | 2026-11-17 |
| Mockert et al., *Meteorological Applications* 30 (2023) e2141, https://doi.org/10.1002/met.2141 (Dunkelflauten in Germany, blocking situations) | Candidates | 2026-11-17 |
| Umweltbundesamt, *Energie- und Treibhausgasszenarien 2025*, REP-0995 (WEM 2025, WAM 2025), https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0995.pdf | Candidates | 2026-11-17 |
| Umweltbundesamt, *Energie- und Treibhausgasszenario Transition 2040*, REP-0880 (2023), https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0880.pdf | Candidates | 2026-11-17 |
| Klimaschutzgesetz, RIS 20007500 (BGBl. I 106/2011 as amended by BGBl. I 58/2017; sector caps 2013–2020), https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20007500; draft Klimagesetz, BMLUK *Eckpunkte* (consultation until 2026-10-30, not adopted), https://www.bmluk.gv.at/themen/klima-und-umwelt/klima/eckpunkte-neues-klimagesetz.html | Candidates | 2026-11-17 |
| Erneuerbaren-Ausbau-Gesetz, RIS 20011619, § 4, https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20011619 | Candidates | 2026-11-17 |
| BMLUK, *Nationaler Energie- und Klimaplan* final 2024 (based on WAM), https://www.bmluk.gv.at/themen/klima-und-umwelt/klima/nationale-klimapolitik/energie_klimaplan.html | Candidates | 2026-11-17 |
| BMK, *Integrierter österreichischer Netzinfrastrukturplan* (ÖNIP, April 2024; NIP scenario derived from UBA Transition), https://www.bmwet.gv.at/Services/Publikationen/publikationen-energie/netzinfrastrukturplan.html | Candidates | 2026-11-17 |
| AGGM, *Langfristige und integrierte Planung 2026* (LFiP, consultation edition, 2026-11-02; scenarios Baseline, Methan+, Wasserstoff+, Wasserstoff+ÖNIP; final edition after E-Control approval), https://www.aggm.at/en/gasnetz/netzentwicklungsplaene/lfip/ | Candidates | 2026-11-26 |
| AGGM, *H2 Roadmap 3.0* (third edition; current presentation `H2Roadmap_2025.pdf`), https://www.aggm.at/energiewende/h2-roadmap/ | Candidates | 2026-11-19 |
| BMK / BMAW, *Wasserstoffstrategie für Österreich* (2022), https://www.bmwet.gv.at/Themen/Wirtschaftsstandort-Oesterreich/Forschung-und-Produktion/Wasserstoffstrategie.html | Candidates | 2026-11-17 |
