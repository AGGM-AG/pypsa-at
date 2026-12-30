# §4.7 Heat sector

## Requirements index

| ID | Description |
|---|---|
| [F-HT-01-REQ-01](#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition) | The scenario names the heat-demand path; the baseline uses Transition. |
| [F-HT-01-REQ-02](#f-ht-01-req-02--one-austrian-path-in-useful-heat-with-no-upstream-reduction-on-top) | One Austrian path in useful heat, with no upstream reduction on top. |
| [F-HT-02-REQ-01](#f-ht-02-req-01--upstream-heat-behaviour-is-pinned-in-the-contract-ledger) | Upstream heat behaviour is pinned in the contract ledger. |
| [F-HT-02-REQ-02](#f-ht-02-req-02--tests-check-the-intended-heat-behaviour) | Tests check the intended heat behaviour. |
| [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows) | Heat inputs have pinned versions and archive rows. |
| [F-HT-02-REQ-04](#f-ht-02-req-04--heat-features-work-for-every-horizon-set-resolution-and-clustering) | Heat features work for every horizon set, resolution and clustering. |
| [F-HT-02-REQ-05](#f-ht-02-req-05--documentation-matches-the-model-and-the-sources) | Documentation matches the model and the sources. |
| [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea) | The 2025 heat Loads are useful heat derived from the NEA. |
| [F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only) | Heat demand is space heat and hot water only. |
| [F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses) | District-heat supply covers network losses. |
| [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner) | Agriculture heat has a stated source and owner. |
| [F-HT-03-REQ-01](#f-ht-03-req-01--the-2025-district-heat-share-per-bundesland-comes-from-the-nea-and-every-region-with-a-dh-network-has-a-dh-bus) | The 2025 district-heat share per Bundesland comes from the NEA, and every region with a DH network has a DH bus. |
| [F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path) | District heat expands along an exogenous, sourced path. |
| [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) | The 2025 decentral heating stock matches Austrian statistics per carrier. |
| [F-HT-04-REQ-02](#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs) | The base year is calibrated by fixed vintages, never by costs. |
| [F-HT-04-REQ-03](#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid) | No gas heating in regions without a gas grid. |
| [F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees) | Existing Austrian heat pumps and direct electric heaters do not depend on JRC-IDEES. |
| [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) | Every existing heat technology has a sourced build-year distribution. |
| [F-HT-05-REQ-01](#f-ht-05-req-01--building-law-sets-no-bound-in-the-baseline) | The baseline has no bound on gas boilers; the EWG is documented as not represented. |
| [F-HT-08-REQ-01](#f-ht-08-req-01--each-heat-system-offers-the-relevant-technologies) | Each heat system offers the relevant technologies, with central biomass boilers, deep geothermal and large heat pumps added for Austrian district heat. |
| [F-HT-08-REQ-02](#f-ht-08-req-02--conversion-heat-and-low-temperature-heat-have-a-bus-where-no-district-heat-exists) | Conversion heat and low-temperature heat have a bus where no district heat exists. |
| [F-HT-08-REQ-03](#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion) | Heat is counted once across buildings, industry and conversion. |
| [F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs) | Central and decentral heat technologies carry their own costs. |
| [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon) | Gas used for heat is reported per horizon. |
| [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) | Existing district-heat plants without electricity output, DH heat pumps and DH storage exist in 2025. |
| [F-HT-09-REQ-02](#f-ht-09-req-02--heat-storage-has-two-classes-sourced-start-years-and-plausible-cycling) | Heat storage has two classes, sourced start years and plausible cycling. |
| [F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon) | An upper bound on annual production per heat technology, region and horizon. |
| [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics) | Base-year heat supply is checked against Austrian statistics. |
| [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) | Gas for heat is reported next to the UBA scenarios. |

## Introduction

The heat domain covers heat for buildings: space heating and hot water of households and services,
the heating technologies that supply it (decentral boilers, heat pumps, direct electric heating,
solar thermal, district heat) and the path of both to 2050. Gas for heating buildings is the
largest part of Austrian gas demand that changes between scenarios, so its decline sets the
Austrian gas path. The domain exists to answer one stakeholder question with confidence: how much
gas do Austrian buildings use, directly in boilers and indirectly through district heat, in each
planning horizon and scenario.

Terms used throughout, taken from the upstream enums and used without synonyms:

- **Heat system** (`HeatSystem`, `scripts/definitions/heat_system.py`): `urban central` (district
  heat), `urban decentral` and `rural`. Each heat system has a heat bus per region.
- **Heat sector** (`HeatSector`, `scripts/definitions/heat_sector.py`): `residential` and
  `services`. PyPSA-AT merges the two into one bus per heat system (`sector.cluster_heat_buses:
  true`).
- **Heat demand**: space heat plus hot water of households and services (NEA category
  *Raumklima und Warmwasser*). Process heat of households and services is not heat demand.

The current implementation passes the heat chain through five stages. Each stage has a contract;
the requirements state where it fails (a defect) or where it differs from a source (a
discrepancy).

1. Regional demand from the Austrian Heat Map (`build_heat_demand_at.py`): zonal sums of the
   Heat Map rasters (`WEM_2021` and `{scenario}_2030`, `{scenario}_2050`) per NUTS2 or NUTS3
   region, linearly interpolated to the planning horizons.
2. Recalibration to the NEA (`recalibrate_heat_demand_at.py`): per Bundesland and heat sector,
   the useful heat derived from the NEA of the configured base year sets a factor that scales the
   Heat Map in every horizon. Fernwärme is central heat, every other carrier decentral. Central heat is spread by
   the district-heat potential of the Heat Map (`build_district_heat_potential_at.py`) and grows
   along the national DH path; decentral heat splits into `urban decentral` and `rural` by the
   urban fraction.
3. DH share (`modify_district_heat_share_at.py`): replaces the DH share and the urban fraction on
   the AT rows of the tables that the DH buses and the heating stock read.
4. Apply to the network (`mods/demand/heat_demand.py:apply_heat_demand`, inside
   `modify_prenetwork` after the PyPSA-DE modifications): rescales every AT `urban central`,
   `urban decentral` and `rural heat` Load to the target and keeps its profile; the `urban central`
   Load includes the network losses.
5. Existing heating fleet (upstream `build_existing_heating_distribution.py`): the AT
   row of a 2012 EU study, split by population layout and the urban fraction of stage 3; no existing DH plants;
   lifetime 20 years. In Austria the calibrated stock replaces it in the base year
   (`build_heating_stock_at.py`, `mods/demand/heating_stock.py`).

Heat validation is feature [F-HT-11](../FEATURE-MAP.md#f-ht-11) of this domain: the base-year checks of heat supply
([F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics)) and the report of gas for heat next to the UBA scenarios
([F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios)). VC sets the tolerances before the results are examined and
supplies reference values and the report.

Research check: fill URL and retrieval date for the Main sources marked —, done before
implementation.

## Non-functional Requirements

### F-HT-02-REQ-01 — Upstream heat behaviour is pinned in the contract ledger

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want every upstream heat behaviour the AT layer
relies on or overrides to be listed with its status, so that an upstream merge cannot change
Austrian heat silently.

**Description.** The AT heat overwrite sits on top of upstream defaults and PyPSA-DE
modifications, several of which it neutralises without saying so. `apply_heat_demand`
neutralises upstream `reduce_space_heat_exogenously_factor` (0.09 → 0.29), the 15 %
`district_heating_loss` and PyPSA-DE `district_heating.progress` for AT demand totals;
none of this is documented. Each
behaviour becomes a ledger row; EQ owns the merge walk through the ledger ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)).

**Acceptance criteria.**
1. The ledger holds a row with status for each of the following:
   - `reduce_space_heat_exogenously` and its factor (neutralised for AT demand totals);
   - `district_heating_loss` and `district_heating.potential` / `progress` (PyPSA-DE values,
     neutralised for AT demand totals and DH shares);
   - `cluster_heat_buses`, `heat_vent`, `tes`, `oil_boilers`, `biomass_boiler`, `boilers`,
     `heat_pump_sources`, `solar_thermal`, `existing_capacities.default_heating_lifetime`,
     `energy_totals_year`;
   - `heat_pump_sink_T_individual_heating` (55 °C, kept for Austria), `time_dep_hp_cop` and the supply
     temperatures of district heating (no Austrian entry, the upstream fallback applies);
   - `build_existing_heating_distribution` and its input (raw CSV);
   - PyPSA-DE `first_technology_occurrence` (removes DH water pits before 2035 in every country),
     `fix_new_boiler_profiles` (forces new decentral boilers onto the load profile in every
     country; kept for Austria, guarded against all-zero profiles by [F-HT-02-REQ-04](#f-ht-02-req-04--heat-features-work-for-every-horizon-set-resolution-and-clustering)
     crit. 4), `force_boiler_profiles_existing_per_boiler` (solver constraint: every existing
     decentral boiler runs in proportion to the heat Load of its bus, in every country; kept for
     Austria), `scale_DE_heat_load`, `new_boiler_ban`,
     `decentral_heat_budgets` (DE only);
   - the hourly heat profile (kept for Austria): space heating follows the outdoor temperature, hot
     water is equal on every day of the year, and both follow BDEW daily patterns for households and
     services; the AT overwrite changes the annual sum and keeps the shape;
   - `modify_existing_heating` and `existing_heating.csv` in `run.shared_resources.exclude`
     (without consumer on `main`). [I]
2. `n.meta` records the heat-specific run inputs: NEA edition, Heat Map dataset and scenario,
   efficiency set of [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), DH path of [F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path) and production bounds of
   [F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon). The general run ledger is EQ's ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)). [T]
3. A synthetic-network test fails when an upstream setting the ledger marks as neutralised starts
   to change Austrian heat Loads again. [T]

**Benefit / effort.** Medium: stops an upstream merge from changing Austrian heat Loads unnoticed. Low:
about fifteen ledger rows, the run metadata and one test.

### F-HT-02-REQ-02 — Tests check the intended heat behaviour

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an AGGM modeller, I want the heat tests to fail when the intended behaviour
breaks, so that green CI means the heat demand and fleet are still right.

**Description.** The integration test compares the solved Loads with a table embedded in the
test itself, and the unit fixtures contain only *Raumklima und Warmwasser*; neither can detect
a wrong calibration. Tests state the intended contract, not replicate the code. The
naming of the requirement in each AT integration test is EQ's ([F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--at-integration-tests-name-their-requirement)).

**Acceptance criteria.**
1. A unit test fails when process-heat rows of the NEA enter the heat demand, with fixtures that
   contain them ([F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only)). [T]

**Benefit / effort.** Medium: lets CI detect the scope and energy-basis defects that went
unnoticed. Low: fixtures with process-heat rows and one unit test.

### F-HT-02-REQ-03 — Heat inputs have pinned versions and archive rows

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an external researcher, I want a heat result to be reproducible from pinned
inputs, so that the yearly NEA overwrite or a changed raster cannot shift the results.

**Description.** `nea-at` is configured `latest`, and `NEAAustriaDaten.ods` is overwritten every
December. `heat_demand_at` has a primary source only. Pinning and archiving are DA's; HT names
the datasets. The data-versions test that fails for a dataset configured as `latest` is DA's
([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).

**Acceptance criteria.**
1. `nea-at`, `heat_demand_at`, the stock datasets of [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) (Mikrozensus,
   Marktstatistik), the build-year series of [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) and the DH plant data of
   [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) have a fixed version and an archive row in the dataset registry
   ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). A source marked not archivable
   ([F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)),
   today `heat_demand_at` and `district-heat-at`, is exempt and is read from its `primary` row with the version `unknown`. [I]

**Benefit / effort.** Low: reproducibility; results do not change. Low: registry rows for five
datasets.

### F-HT-02-REQ-04 — Heat features work for every horizon set, resolution and clustering

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-WF-02](../FEATURE-MAP.md#f-wf-02) |

**User story.** As an AGGM modeller, I want the heat chain to run for any planning-horizon list,
temporal resolution and Austrian clustering, so that 2035, 2045 or a standalone 2045 study does
not crash or silently fall back.

**Description.** The base year of the recalibration is a setting of its own, so any horizon can be
the first one.
The Heat Map has rasters for 2021, 2030 and 2050 only, so 2035, 2040 and 2045 are interpolated.
Where upstream has no district heat, for example in Kärnten, the upstream profile is zero and the
AT layer falls back to a flat one, which hides the winter peak. New district heat Loads get their
hourly profile by the same calculation as regions with an existing network: space heating by
outdoor temperature, hot water by its daily pattern, weighted by the region's demand.

**Acceptance criteria.**
1. Runs with horizons 2025–2050 in five-year steps and with 2045 as the first horizon build the
   heat Loads without error; the base year of the recalibration is configured, not inferred from
   the first horizon. [T]
2. Heat paths, DH shares ([F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path)) and production bounds ([F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon)) are interpolated
   for horizons between configured years with the default rule of [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps) (linear; a
   missing value fails). [T] [I]
3. The chain runs for AT10 and AT35 clusterings and for 365H, 3H and 1H. [T]
4. No AT heat Load or new boiler profile contains NaN, also where the upstream profile is all
   zero. [T]
5. All settings of the Austrian heat demand are in the block `mods.demand.update_heat_nea` in
   `config.at.yaml`, with an `enable` key ([F-WF-02](../FEATURE-MAP.md#f-wf-02)); no configuration file in `config/` sets a
   retired key; switching the block off restores the upstream behaviour, with graph and code switched together as
   [F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together) requires. [T]
6. No AT heat Load of households, services or agriculture has a flat profile. The profile of a district heat Load in a region without
   upstream district heat equals the result of the calculation used for regions with an existing
   network, applied to that region's temperature and demand; a test covers Kärnten. [T]

**Benefit / effort.** Medium: runs with 2035, 2045 or another first horizon crash or fall back
today. Medium: configured base year, interpolation, NaN guards, toggles and a test matrix over
clusterings and resolutions.

### F-HT-02-REQ-05 — Documentation matches the model and the sources

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-04](../FEATURE-MAP.md#f-ht-04) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the heat documentation to state the energy
basis, the scope and the sources correctly, so that I can compare model heat with Austrian
statistics without reading code.

**Description.** The heat documentation calls the NEA a useful-energy analysis, claims process
heat is included and names a phase that no longer exists.

**Acceptance criteria.**
1. The heat documentation states: the energy basis (useful heat, [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)), the scope
   (space heat and hot water, [F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only)), the phase (`compose_network`), and every upstream
   behaviour the AT layer overrides ([F-HT-02-REQ-01](#f-ht-02-req-01--upstream-heat-behaviour-is-pinned-in-the-contract-ledger)). [I]
2. The documentation states the source of Austrian agriculture heat (NEA, [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner)) and
   that on-site heat of biogas CHPs counts against it. [I]
3. Each number in the heat documentation cites its source and edition. [I]

**Benefit / effort.** Low: documentation; results do not change. Low: one documentation page.

## Functional Requirements

### F-HT-01-REQ-01 — The scenario names the heat-demand path; the baseline uses Transition

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want the heat-demand path to fit the
scenario story, so that a climate-neutral scenario does not carry a with-existing-measures demand.

**Description.** The Austrian Heat Map stays the regional source and the source of the path until
a better path source exists. Which path (WEM or Transition) applies is part of the scenario
definition, not of the code. `AT_KN2040` uses the Transition path; WEM is a sensitivity. ÖNIP 2024 has households' final energy fall from 89 to
61 TWh between 2021 and 2040. UBA serves as a plausibility
check, not as a fitting target; ÖNIP is an optional comparison, and where it differs from the
Heat Map the Heat Map applies.

**Acceptance criteria.**
1. The heat-demand path is a scenario setting; the baseline uses Heat Map Transition, and WEM runs
   as a sensitivity. [T]
2. The regional split of Austrian heat demand comes from the Heat Map rasters in every horizon.
   [T]
3. Austrian heat demand per horizon is compared with UBA REP-0995 (WEM, WAM), with the
   energy-basis difference stated, as a plausibility band that is reported and never fails
   ([F-HT-11](../FEATURE-MAP.md#f-ht-11); plausibility-band format of [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)).
   ÖNIP 2024 (households and services) may be shown as an optional comparison; a difference to
   ÖNIP is a discrepancy, not a finding. [V]
4. The population path behind the Heat Map is compared with the Statistik Austria
   Bevölkerungsprognose (Hauptszenario); a deviation is documented, not corrected by a separate
   factor. [I]

**Benefit / effort.** High: the path drives gas demand for heat in every horizon. Low: the
Transition rasters exist; a scenario setting and two comparisons.

### F-HT-01-REQ-02 — One Austrian path in useful heat, with no upstream reduction on top

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-HT-02](../FEATURE-MAP.md#f-ht-02) |

**User story.** As an AGGM modeller, I want exactly one source to reduce Austrian heat demand over
time, so that renovation is neither counted twice nor lost.

**Description.** The Heat Map delivers useful heat. After 2025 the Austrian heat Loads follow the
Heat Map path, applied to the 2025 useful-heat level of [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), so the energy basis is
the same in every horizon. Upstream `reduce_space_heat_exogenously_factor` and PyPSA-DE
`reduce_space_heat_DE_factor` do not change Austrian Loads.

**Acceptance criteria.**
1. For every horizon after the base year, the AT heat Load per region equals the 2025 useful-heat
   Load × the Heat Map ratio of that horizon to the base year. [T]

**Benefit / effort.** High: one mismatch here shifts heat demand in every later horizon. Low: one
scaling rule and its test.

### F-HT-02-REQ-06 — The 2025 heat Loads are useful heat derived from the NEA

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-SN-03-REQ-01](scenarios.md#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input) |

**User story.** As an AGGM modeller, I want the heat Loads to be the heat the buildings need, not
the fuel they burn, so that boilers and heat pumps convert it to fuel exactly once.

**Description.** The NEA reports final energy per carrier and publishes no useful energy. The 2025
useful heat per region and heat system is the NEA final energy per carrier times a conversion
efficiency per carrier:

| NEA carrier | Useful heat |
|---|---|
| Electricity (without cooling), ambient heat, solar, district heat | 1:1 |
| Gas, oil incl. LPG, biomass | × efficiency of the existing Austrian boiler of that carrier (JRC-IDEES space-heating efficiency, the value the existing boilers have in the model) |
| Coal | as oil |

A heat pump delivers its electricity plus its ambient heat, so both count 1:1 and no split between
heat pumps and direct heaters is needed. The cooling electricity of
[F-ED-05-REQ-01](electricity-demand.md#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) is deducted from the electricity of the NEA category first, because it is no heat
demand. The Heat Map reports 72.0 TWh of useful heat for 2021
(residential 55.6, services 16.4); it serves as a check, not as the source.

The NEA describes the weather of its source year, the run may use another one. The space-heating
part is therefore multiplied by the Austrian heating degree days of the run's weather year divided
by those of the source year (Eurostat `nrg_chdd_a`; 2013: 3,706, 2025: 3,339, so +11 % for a 2013
run on 2025 data). Both values are configuration, because the upstream degree days (`country_hdd`)
end in 2023; the two sources define degree days differently and are never combined in one ratio.
Hot water stays unchanged. The NEA reports both as one category; they are split
with the upstream shares of the hourly profile. The 2025 fuel use per
carrier that results from these Loads and the calibrated stock is checked by
[F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics).

**Acceptance criteria.**
1. The 2025 heat Load per Bundesland and heat system, for district heat net of the network losses
   ([F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses)), equals the NEA source-year final energy per
   carrier × the factor of the table, summed over carriers, after deduction of the cooling
   electricity, with the space-heating part multiplied by the degree-day ratio. [T]
2. Each boiler efficiency is that of the model's existing-stock technology and cites its source. [I]
3. The 2025 Austrian useful heat of households and services is compared with the Heat Map 2021
   useful heat (72.0 TWh), with the year difference stated. [V]
4. The degree-day ratio uses the NEA source year and the scenario's weather year ([F-SN-03-REQ-01](scenarios.md#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input)); it
   is 1 when both are the same, and a missing degree-day value stops the workflow. [T]

**Benefit / effort.** High: it sets the heat demand that every downstream fuel number follows.
Medium: one sourced efficiency set and a recalibration of the heat chain.

### F-HT-02-REQ-07 — Heat demand is space heat and hot water only

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-05](../FEATURE-MAP.md#f-ed-05) |

**User story.** As an AGGM modeller, I want the heat demand to cover exactly space heat and hot
water, so that process heat and cooling are neither double counted nor lost.

**Description.** Process heat of households and services (NEA 2024: services 5.57 TWh, of which
4.78 TWh electricity; households none) is not heat demand, regardless of temperature. Its
electricity stays in the ED base load. Cooling is ED's Load ([F-ED-05](../FEATURE-MAP.md#f-ed-05)).

**Acceptance criteria.**
1. The AT heat Loads contain only the NEA category *Raumklima und Warmwasser* of households and
   services; the selection is by an explicit, tested list, not by string accident. [T]
2. The electricity of the NEA process heat of households and services stays in the ED base
   load; its non-electric remainder (about 0.8 TWh in 2024) is in no Load. [T] [I]
3. Cooling energy is not part of the heat Loads ([F-ED-05-REQ-01](electricity-demand.md#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load)). [I]

**Benefit / effort.** Medium: keeps about 5.6 TWh of services process heat out of the heat Loads
by rule, not by a label mismatch. Low: an explicit category list and its test.

### F-HT-02-REQ-08 — District-heat supply covers network losses

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-HT-11](../FEATURE-MAP.md#f-ht-11) |

**User story.** As an AGGM stakeholder (management), I want district heat production to include
what the networks lose, so that gas and biomass use in DH plants is not underestimated.

**Description.** As upstream, the DH Loads carry the network losses: each Load is the delivered heat
divided by one minus the loss rate. The Austrian loss rate replaces the upstream 15 %. It is the
Eurostat `nrg_bal_c` distribution loss of the source year as a share of DH supply (13.9 % in 2025)
and stays constant over all horizons. A comparison with a statistic of delivered heat multiplies
the Load by one minus the loss rate, which the run records. The Heat Map assessment gives about
20 % on average over 2005–2022. The loss adds fuel to every DH plant in every horizon. Storage
losses are researched with the pits ([F-HT-09-REQ-02](#f-ht-09-req-02--heat-storage-has-two-classes-sourced-start-years-and-plausible-cycling)). The 2025 loss is checked by
[F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics).

**Acceptance criteria.**
1. The Austrian DH Loads (buildings, and low-temperature heat for industry on a DH bus) times one
   minus the loss rate equal the delivered heat in every horizon; the loss rate is the share of DH supply lost
   in the network (Eurostat `nrg_bal_c`, source year).
   [T]
2. The loss rate and its source year are configuration and recorded in `n.meta`. [I]

**Benefit / effort.** High: about 2.6 TWh of DH production and its fuel are missing in 2025. Low:
one loss rate from Eurostat.

### F-HT-02-REQ-09 — Agriculture heat has a stated source and owner

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [I] | [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM modeller, I want agriculture heat to come from a stated Austrian source,
so that rural heat demand and rural biogas heat match.

**Description.** HT owns Austrian agriculture heat; there is no separate agriculture epic.
The
Austrian `agriculture heat` Load on `rural heat` is useful heat, derived from the NEA final energy
(3.11 TWh in 2024: 2.66 TWh *Raumklima und Warmwasser*, 0.45 TWh process heat) by the rule of
[F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), incl. the degree-day ratio for the space-heating part of *Raumklima und
Warmwasser*. It follows the hourly profile of the rural heat Load on its bus. Its electricity is not in the ED base load
([F-ED-02-REQ-04](electricity-demand.md#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland)). After 2025 the Load changes in proportion to the UBA scenario, as
the machinery energy of [F-ED-10-REQ-01](electricity-demand.md#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths) does. Rural biogas CHPs use heat on
site without reporting it (about 400 GWh per year, Kompost & Biogas Verband, secondary); that heat
counts against this Load through [F-BM-04-REQ-02](biomass.md#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used).

**Acceptance criteria.**
1. The 2025 Austrian `agriculture heat` Load equals the useful heat of the NEA
   source-year agriculture heat (*Raumklima und Warmwasser* plus process heat). [T]
2. On-site biogas CHP heat counts against agriculture or rural heat demand once, through the heat
   share of [F-BM-04-REQ-02](biomass.md#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used), never as an extra demand. [I]
3. After 2025 the Austrian `agriculture heat` Load is the 2025 Load times the ratio of the
   agriculture energy demand of that horizon to 2025 in the UBA scenario that CA uses for
   agriculture emissions ([F-CA-01-REQ-12](carbon-accounting.md#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector)).
   [T]

**Rationale and sources.** UBA REP-0995 Tab. 16 (agriculture without offroad), scenario WAM:
13 PJ in 2023, then 11 / 12 / 13 PJ in 2030 / 2040 / 2050. The 2025 value is interpolated linearly
between 2023 and 2030. UBA publishes whole PJ only, so the ratio is uncertain by about ±4 %.

**Benefit / effort.** Low: about 3 TWh of Austrian heat, below the threshold of a High rating.
Low: one Load and one path.

### F-HT-03-REQ-01 — The 2025 district-heat share per Bundesland comes from the NEA, and every region with a DH network has a DH bus

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-SP-06](../FEATURE-MAP.md#f-sp-06) |

**User story.** As an AGGM modeller, I want district heat to exist in the base year wherever it
exists in Austria, so that DH plants and their gas use sit in the right regions.

**Description.** The NEA gives DH per Bundesland. Inside a Bundesland, district heat is distributed
in proportion to the economic district-heat potential of the Austrian Heat Map (2050 areas of the
scenario of the heat demand, 90 % connection rate, distribution cost up to 55 EUR/MWh). The network
list of the Heat Map decides which regions have district heat today. One table of DH share and
urban fraction per region and horizon sets the DH buses, the Loads and the heating stock.

**Acceptance criteria.**
1. The 2025 DH Load per Bundesland, net of network losses, equals the NEA source-year Fernwärme of households and
   services (as useful heat per [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)). [T]
2. An Austrian region has an `urban central heat` bus exactly if the network list
   (`FW-Netze.csv`, 1,879 networks, retrieved 2026-10-28) has a network in it and its Heat Map
   potential is above 0, independent of its upstream urban fraction. [T] [I]
3. The DH share used for the Loads is the same share used for the existing heating stock
   ([F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier)).
   The urban and rural split of the decentral heat follows the upstream definition: rural is one
   minus the urban fraction, urban decentral is the urban fraction minus the DH share, and the
   urban fraction is at least the DH share. [T]
4. The resulting share of dwellings on district heat is compared with FGW (29 % in 2024). [V]

**Benefit / effort.** High: wrong DH regions move gas boilers and CHPs. Medium: DH buses from the
network list and one share for Loads and stock.

### F-HT-03-REQ-02 — District heat expands along an exogenous, sourced path

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM stakeholder (management), I want district-heat growth to follow a
sourced Austrian path per scenario, so that the shift from gas boilers to district heat is
transparent and comparable.

**Description.** The national DH share of useful heat starts at the NEA value of the source year and
follows the economic potential of the Austrian Heat Map for the scenario of the heat demand (90 %
connection rate, distribution cost up to 55 EUR/MWh): for Transition 26.8 % in 2030 and 40.1 % in
2050, for WEM 27.6 % and 43.0 %. Horizons in between are interpolated linearly. Every region moves
from its 2025 share towards its potential at one common rate. The FGW network plan to 2034 is
shown next to it. Endogenous expansion is a candidate.

**Acceptance criteria.**
1. The national DH share per horizon is a config value that cites its source; the regional shares
   follow the Heat Map potential and add up to it. [T] [I]
2. Moving demand into district heat reduces the decentral Loads of the same region by the same
   useful heat; the total heat demand of the region is unchanged. [T]
3. The DH share of a region never falls from one horizon to the next. Its DH Load may fall with
   the heat demand. [T]
4. PyPSA-DE `district_heating.progress` and `potential` do not change Austrian DH shares. [T]

**Rationale and sources.** The potential is the sum of `dh_potGW` of the published Heat Map areas,
divided by the heat demand of the raster of the same year and scenario (retrieved 2026-12-29). The
90 % connection rate needs strong spatial planning; with 60 % the 2050 share would be 22 %, below
today's. Heat Roadmap Europe also gives about 40 % by 2050. UBA REP-0995 (WAM) gives 81 / 85 /
80 PJ of district heat for buildings in 2030 / 2040 / 2050.

**Benefit / effort.** High: DH growth is a main lever between gas boilers and heat pumps. Medium:
source research for the coefficients per region and horizon.

### F-HT-04-REQ-01 — The 2025 decentral heating stock matches Austrian statistics per carrier

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-03](../FEATURE-MAP.md#f-ht-03), [F-HT-11](../FEATURE-MAP.md#f-ht-11), [F-SF-10](../FEATURE-MAP.md#f-sf-10), [F-CA-01](../FEATURE-MAP.md#f-ca-01) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want the 2025 boilers, heat pumps and
electric heaters to be the ones Austria has, so that 2025 gas, oil and biomass use for buildings
and their CO2 are historical.

**Description.** The upstream fleet is the AT row of a 2012 EU study, split by the population
layout. The NEA 2025 gives the fuel that households, services and agriculture burn for heat per
Bundesland; Mikrozensus *Energieeinsatz der Haushalte* gives the dwellings per main heating system,
and the Marktstatistik the installed solar collectors. The statistics count dwellings or energy, not
capacity. The capacities of this stock are contributions to the peak heat Load, not nameplate
capacities. Existing boilers follow the heat Load profile, so their share of the capacity equals
their share of the annual useful heat. Heat pumps and direct electric heaters have other full-load
hours, so dwellings and not energy split the rest of the peak between them; their full-load hours are
a result. The build years of this stock are [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution). The 2025 fuel, heat-pump and solar thermal results of this stock
are checked by [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics).

**Acceptance criteria.**
1. Per heat system and Bundesland, gas, oil and biomass boilers take their share of the annual useful
   heat from the NEA (households, services, agriculture). Heat pumps and direct electric heaters share
   the rest by the number of dwellings per main heating system in the Mikrozensus. Installed solar
   collectors come from the Marktstatistik. The derivation is documented. [I]
2. 2025 CO2 of Austrian decentral oil and gas boilers is reported and compared with the UBA
   inventory for buildings ([F-CA-04](../FEATURE-MAP.md#f-ca-04)). [V]
3. The regional split inside a Bundesland uses the Austrian heat-demand key and DH share
   ([F-HT-03-REQ-01](#f-ht-03-req-01--the-2025-district-heat-share-per-bundesland-comes-from-the-nea-and-every-region-with-a-dh-network-has-a-dh-bus)), not the upstream population raster. [T]
4. Per region and heat system, the technologies have the shares of criterion 1 in the peak heat Load,
   and their capacities together equal it. Solar thermal is left out of both; its size is the
   installed collector area. [T]

**Benefit / effort.** High: it corrects the 2025 fuel use of buildings and sets the starting point of the gas
decline. High: stock data preparation per carrier, heat system and Bundesland from three sources.

### F-HT-04-REQ-02 — The base year is calibrated by fixed vintages, never by costs

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime), [F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune) |

**User story.** As an external researcher, I want the 2025 heat mix to come from the existing
stock, not from tuned costs, so that technology costs stay comparable with other studies.

**Description.** The calibration fixes 2025 vintages. No technology cost is adjusted to reproduce
the base-year mix; the rule that calibration never retunes costs is VC's ([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)).
Existing vintages retire by the lifetime in technology-data ([F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)), which
combines technical and economic lifetime. The sourced 2025
additions are a named exception to the base-year rule of [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous).

**Acceptance criteria.**
1. In 2025 the optimiser builds no new decentral heating and no new decentral heat storage in
   Austria. Additions of 2025 that have a source are part of the existing stock. This is a named
   exception to [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous). [T] [V]
2. In 2025 every existing Austrian gas and oil boiler vintage supplies heat. [T]

**Benefit / effort.** High: new 2025 builds would replace the calibrated base-year heat mix. Low:
one base-year exception once [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) exists.

### F-HT-04-REQ-03 — No gas heating in regions without a gas grid

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-GG-17](../FEATURE-MAP.md#f-gg-17), [F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) |

**User story.** As an AGGM modeller, I want regions without a public gas grid to have no gas
boilers, so that the model does not supply gas where no pipe exists.

**Description.** Lungau (AT321) and Osttirol (AT333) have no public gas grid ([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid)). GG owns the list of gas-free regions and the rule that they have no gas consumers
([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid)). HT owns where their heating stock goes: their gas stock moves to the other
regions of the same Bundesland, so that the Bundesland total of [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) holds. In exchange they receive
solid biomass boilers of the same capacity from those regions, so that the heat capacity of every region
and the total per technology stay unchanged.

**Acceptance criteria.**
1. The existing gas heating stock of regions on the GG list of gas-free regions is added to the
   other regions of the same Bundesland, and the same capacity of solid biomass boilers moves the
   other way; the Bundesland total per technology and the heat capacity per region are unchanged. [T]

**Benefit / effort.** Medium: puts about 0.16 TWh of 2025 gas heating into regions with a gas
grid. Low: one reallocation within the Bundesland.

### F-HT-04-REQ-04 — Existing Austrian heat pumps and direct electric heaters do not depend on JRC-IDEES

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-ED-07](../FEATURE-MAP.md#f-ed-07), [F-ED-07-REQ-01](electricity-demand.md#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load) |

**User story.** As an AGGM modeller, I want the existing Austrian heat pumps and direct electric
heaters to come from the NEA, Mikrozensus and Marktstatistik, so that a JRC data jump does not
change Austrian heat.

**Description.** [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) sizes the whole Austrian stock, every carrier, from Austrian
statistics. This requirement exists only for the boundary with ED: electric heating is the one
carrier that upstream also reads from JRC-IDEES, through the electric-heating deduction from the
base load. JRC-IDEES 2023 shows a jump in Austrian electric residential space heating ([F-ED-07-REQ-01](electricity-demand.md#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)). In Austria the base load excludes the NEA *Raumklima und Warmwasser*
electricity and HT serves the whole heat demand. Outside Austria the deduction stays with ED ([F-ED-07-REQ-01](electricity-demand.md#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)).

**Acceptance criteria.**
1. Austrian existing direct electric heaters and heat pumps do not depend on
   `energy_totals_year`. [T]
2. 2025 electricity for heat of Austrian households and services (heat pumps plus direct electric)
   matches the NEA
   *Raumklima und Warmwasser* electricity of households and services (11.86 TWh in 2024) minus
   the cooling electricity of [F-ED-05-REQ-01](electricity-demand.md#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) within the VC tolerance. That none of it is in the ED base load is checked by [F-ED-07-REQ-01](electricity-demand.md#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)
   crit 1. [V]

**Benefit / effort.** Medium: removes the 2022–2023 jump from Austrian electric heating. Low: the
Austrian stock already exists through [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier).

### F-HT-04-REQ-05 — Every existing heat technology has a sourced build-year distribution

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [V] | [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want each existing boiler, heat pump,
solar collector and district-heat plant to retire when it really reaches its end of life, so that
the decline of gas heating in 2030 and 2040 follows the age of the real fleet.

**Description.** The existing stock is a time distribution of build years, not one vintage: the
year a unit leaves the model decides when the optimiser must replace it. The rule covers every
existing heat technology, decentral ([F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier)) and district heat ([F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025)); CHPs
take their build years from PP and BM. The data differ by technology (Main sources): heat pumps,
biomass boilers and solar collectors have yearly sales series since 1975–1980; oil and gas
boilers have only stock counts every two years since 2003 and VÖK press figures. The build
years of oil and gas boilers come from the VÖK sales chart; earlier years are derived from the
Mikrozensus stock.

**Acceptance criteria.**
1. For each existing heat technology, heat system and Bundesland, the stock carries a distribution
   of build years with its source and its lifetime in technology-data ([F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)), the same lifetime that
   retires the existing vintages; the derivation is documented. [I]
2. Where the distribution comes from a sales series, the units still in operation in the source
   year (sales within one lifetime) reproduce the stock statistic of [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) within the VC
   tolerance (heat pumps: Marktstatistik Tab. 51). Biomass boilers are left out: many are old or
   supplementary, so their number does not show the heat they deliver. [V]
3. Oil and gas boilers take their build years from the shares of the VÖK sales chart. Years it does
   not cover are derived from the Mikrozensus and marked as derived. [I]
4. The capacity leaving the Austrian stock per horizon is reported per technology. [I]

**Depends on.** Research check: availability of the VÖK sales series for oil and gas boilers, and
build years of heat-only DH plants, done before implementation.

**External dependencies and stakeholders.** VÖK (Vereinigung Österreichischer Kessellieferanten),
Statistik Austria.

**Benefit / effort.** High: retirements drive the replacement of gas boilers before any policy
acts. High: build-year research and derivation per technology, heat system and Bundesland.

### F-HT-05-REQ-01 — Building law sets no bound in the baseline

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [I] [T] | [F-HT-05](../FEATURE-MAP.md#f-ht-05), [F-HT-10](../FEATURE-MAP.md#f-ht-10) |

**User story.** As an AGGM stakeholder (management), I want to know which building laws the model leaves
out and why, so that I do not read a baseline result as the effect of a law.

**Description.** The baseline has no bound on gas boilers and no constraint for a building law. The EWG
(BGBl. I 8/2024) is the building law in force: § 3 (1) bans fossil heating and
non-quality-assured DH connections in new buildings only. A bound on the heat production of a
technology ([F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon)) covers old and new buildings alike and cannot represent it; the
effect on gas demand is small. Existing district-heat networks have no duty under the EWG: the 80 % share
of renewable heat, waste heat or high-efficiency CHP decides only whether a new building may connect. The
60 % and 80 % shares of the UFG are a condition for subsidies. Strategies (Wärmestrategie, heat-pump
roadmap, ÖNIP) are no law and enter only as bounds of a scenario. RG registers the laws
([F-RG-07-REQ-01](regulatory-constraints.md#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source)); the geothermal target of the EABG and the EED targets are RG
candidates. A *Fernwärmeausbaugesetz* does not exist.

**Acceptance criteria.**
1. The documentation lists the building laws in force and names the EWG as not represented, with the
   reason. [I]
2. The scenario `baseline` has no bound on the heat production of gas boilers. [T]

**Benefit / effort.** Low: the EWG affects new buildings only. Low: documentation and one test.

### F-HT-08-REQ-01 — Each heat system offers the relevant technologies

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-RE-01-REQ-02](renewables.md#f-re-01-req-02--austrian-solar-thermal-expansion-limits), [F-RE-01-REQ-03](renewables.md#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits), [F-RE-01-REQ-04](renewables.md#f-re-01-req-04--austrian-deep-geothermal-expansion-limits), [F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As an AGGM modeller, I want every relevant heat technology to exist and to connect
to the matching heat bus, so that the optimiser can choose among the real options.

**Description.** The set on `main`: heat pumps (air in every heat system, ground in `rural`),
resistive heaters, gas boilers and solar thermal in every heat system; biomass boilers in
decentral systems; existing oil boilers only (`oil_boilers: false`); gas CHP, solid biomass CHP,
waste CHP, conversion waste heat (Fischer-Tropsch, Sabatier, methanolisation,
electrolysis, fuel cells) on `urban central`. Deep geothermal, river and sewage heat pumps and
waste-heat recovery need their sources from RE ([F-RE-01-REQ-03](renewables.md#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits)…[F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)). For Austrian
district heat three technologies are added to the upstream set: central biomass boilers, deep
geothermal and large heat pumps (river, sewage, waste heat). They exist as brownfield
([F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025)) and can be built new; their costs come from TC.

**Acceptance criteria.**
1. The documentation lists every heat technology per heat system, with its input carrier and its
   status (new, existing only, off). [I]
2. Each heat technology outputs to the heat bus of its heat system and region. [T]
3. Every heat-pump source that RE makes available ([F-RE-01-REQ-03](renewables.md#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits)…[F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)) connects to a heat system
   here. [T]
4. In Austria, central biomass boilers, deep geothermal and large heat pumps are extendable on
   `urban central heat` from the first horizon after the base year, within the limits of RE and the
   biomass supply. [T]

**Benefit / effort.** Medium: every RE heat source reaches the optimiser as an option. Medium: three
technologies on the district-heat bus, connections and tests.

### F-HT-08-REQ-02 — Conversion heat and low-temperature heat have a bus where no district heat exists

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-IN-01](../FEATURE-MAP.md#f-in-01), SF §4.13 |

**User story.** As an AGGM modeller, I want heat from conversion plants and heat for industry to
have a valid bus in every region, so that no heat demand disappears where no district heat exists.

**Description.** An `urban central heat` bus exists only where the DH share is above 0 (2025: not
in AL, ES, ME; IT 2.5 %, GR 0.6 %). Without it, CHP and conversion heat have no output and
existing biomass CHPs get an empty heat bus, while low-temperature heat for industry and DAC move
to `urban decentral heat`.

**Acceptance criteria.**
1. At every node without `urban central heat`, low-temperature heat for industry and DAC heat sit
   on `urban decentral heat`; no heat Load is dropped. [T]
2. At such nodes, the heat output of CHPs and conversion plants that feeds district heat elsewhere is
   not connected to a heat bus and is reported as unused; biogas CHPs keep their own heat bus
   ([F-BM-04-REQ-02](biomass.md#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used)). [T]

**Benefit / effort.** Medium: keeps heat Loads and CHP heat in countries without district heat.
Low: one bus rule.

### F-HT-08-REQ-03 — Heat is counted once across buildings, industry and conversion

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-BM-04-REQ-02](biomass.md#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used), [F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits) |

**User story.** As an AGGM modeller, I want each MWh of heat to be counted once, so that building
demand, industrial heat and conversion waste heat cannot cover each other twice.

**Description.** IN owns the demand of low-temperature heat for industry (NEA district heat
of *Produzierender Bereich*, 2.43 TWh in 2024); HT owns the bus it sits on and this rule. The same DH bus
receives heat from CHPs, industrial waste heat and conversion waste heat.

**Acceptance criteria.**
1. Low-temperature heat for industry is one Load on the heat bus of its region and is not part of
   the building heat Loads. [T]
2. Austrian DH supply per horizon balances the building DH Load and the low-temperature heat for
   industry on the DH bus, both incl. network losses ([F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses)), storage losses and vented heat,
   without remainder. [M]
3. Industrial waste heat that RE accounts as a source ([F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)) and heat sold by
   industrial autoproducer CHPs ([F-IN-13-REQ-01](industry.md#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) enter the DH bus once. [T]

**Benefit / effort.** High: double counting would hide gas demand. Low: one balance check and
two connection tests.

### F-HT-08-REQ-04 — Central and decentral heat technologies carry their own costs

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-GG-09-REQ-02](gasgrid.md#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) |

**User story.** As an AGGM stakeholder (management), I want gas heating to pay the gas
distribution grid exactly once, and central plants to have central costs, so that gas boilers,
heat pumps and district heat compete fairly.

**Description.** Central and decentral variants of a technology are separate technologies with
separate cost rows (values are TC's).

Why the gas boiler carries an electricity grid cost today: a decentral heat pump or electric heater
needs the electricity distribution grid, and the model charges that grid. A decentral gas boiler
needs the low-pressure gas distribution grid, but the model has no cost for that grid. Without a
correction, gas boilers would get their grid for free and win against heat pumps. Upstream
PyPSA-Eur therefore adds the cost of the *electricity* distribution grid to every decentral gas
boiler as a stand-in for the gas grid (`sector.gas_distribution_grid: true`, factor
`gas_distribution_grid_cost_factor: 1.0`, `insert_gas_distribution_costs` in
`scripts/prepare_sector_network.py`). Once GG carries the real Austrian low-pressure gas grid cost
([F-GG-09-REQ-02](gasgrid.md#f-gg-09-req-02--distribution-grid-costs-and-their-allocation)), the stand-in goes, or gas heating pays its grid twice. GG owns that rule and
its check ([F-GG-09-REQ-02](gasgrid.md#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) crit 1).

Heat-pump costs depend on the unit size: per kW, a small single-family unit costs more than a
multi-family unit. The model keeps one decentral heat pump per heat source ([F-HT-08-REQ-01](#f-ht-08-req-01--each-heat-system-offers-the-relevant-technologies)); its
cost is a mix of size classes weighted by the Austrian stock. The cost values go to TC; separate
size classes are a candidate.

**Acceptance criteria.**
1. Each heat technology exists as a central and a decentral variant where both are used, with its
   own cost row; values cite TC. [I]
2. The Austrian decentral heat-pump cost is the stock-weighted mix of size classes; the weights and
   their source are documented. [I]

**Depends on.** Research check: heat-pump costs per size class (air and ground source; DEA,
Austrian installer data), Austrian stock weights, and a re-check of central heat-pump costs,
done before implementation; the values go to TC ([F-TC-03](../FEATURE-MAP.md#f-tc-03)).

**Benefit / effort.** High: grid and unit costs decide gas boiler versus heat pump. Medium:
heat-pump cost research per size class and Austrian stock weights.

### F-HT-08-REQ-05 — Gas used for heat is reported per horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-HT-11](../FEATURE-MAP.md#f-ht-11), GG §4.10 |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want Austrian gas use for heat per
horizon split into decentral boilers, DH boilers and the heat share of gas CHPs, so that I can
answer how much gas buildings need.

**Description.** This is the stakeholder question of the domain. The statistics store carries it ([F-WF-16](../FEATURE-MAP.md#f-wf-16)); HT defines the quantity.
CHP fuel is allocated by energy output: the heat share of the fuel is the heat output divided by
the sum of heat and electricity output, per CHP and horizon; `evals.utils.calculate_input_share` with
`apply_scaling=False` implements it. The comparison with Austrian references is
[F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios).

**Acceptance criteria.**
1. Every run reports, for Austria and per horizon, gas for decentral boilers, gas for DH boilers
   and the heat share of the gas of gas CHPs, allocated by energy output. [M]
2. A test on a CHP with known heat and electricity output shows that the heat share and the
   electricity share add up to the gas input. [T]

**Benefit / effort.** Medium: reports gas for heat, the headline quantity of the domain, and makes the gas-for-heat checks of [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) possible. Low:
one reported quantity and the CHP fuel allocation rule.

### F-HT-09-REQ-01 — Existing district-heat plants without electricity output, DH heat pumps and DH storage exist in 2025

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-HT-11](../FEATURE-MAP.md#f-ht-11) |

**User story.** As an AGGM modeller, I want the Austrian heat-only DH plants, DH heat pumps and DH
storage to exist in 2025, so that the optimiser does not build new air heat pumps in
the base year.

**Description.** Brownfield applies to every heat technology; this requirement only names which
district-heat assets HT owns. The decentral stock is [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), the build years of all
existing technologies are [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), and DH plants that produce electricity (CHPs) are
specified by PP (gas, waste) and BM (bioenergy, [F-BM-04](../FEATURE-MAP.md#f-bm-04)). HT specifies heat-only biomass and gas
DH boilers, large DH heat pumps, geothermal DH plants and DH storage. Today no existing heat-only
DH capacity exists (`build_existing_heating_distribution` sets central heat to 0). Candidate
sources: the Austrian Heat Map network list (`FW-Netze.csv`: 1,879 networks, 12,168 MW connected
load, 2,926 MW biomass boilers, 5,913 MW other generators, no build years) and the Marktstatistik
sales of biomass boilers above 100 kW since 1980. Projects (e.g. Aspern deep geothermal) come from
the SC register. Austria's existing DH fleet is a calibration target in VC's table; existing DH
storage is checked by [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics).

**Acceptance criteria.**
1. Existing Austrian heat-only DH plants per fuel, DH heat pumps, geothermal DH plants and DH
   storage are brownfield per region with a documented source. [I]
2. In 2025 no new DH capacity is built in Austria beyond sourced 2025 projects; this is a named
   exception to [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous). [T]

**Depends on.** Research check: plant-level or Bundesland-level heat-only DH capacity per fuel
(starting from `FW-Netze.csv` and Marktstatistik Tab. 17), done before implementation.

**Benefit / effort.** High: existing plants replace new air heat pumps in the 2025 district heat.
Medium: data research on heat-only plants per fuel and region.

### F-HT-09-REQ-02 — Heat storage has two classes, sourced start years and plausible cycling

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] [M] [I] | [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-SC-06](../FEATURE-MAP.md#f-sc-06) |

**User story.** As an AGGM modeller, I want thermal storage to exist where and when it is
realistic, so that storage does not replace gas peak plants that would really run.

**Description.** Water tanks (all heat systems) and water pits (district heat) stay the two
classes until 2050; others (ATES, high-temperature storage) are candidates. PyPSA-DE allows new
pits only from 2035, in every country incl. Austria (`first_technology_occurrence` in
`config/config.de.yaml`); it does not remove existing pits. New DH water pits are allowed from 2035 in every country, earlier only where a
project in the SC register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) has an earlier commissioning year.

**Acceptance criteria.**
1. No new DH water pit is built in any country before 2035, except a project of the SC register
   in its commissioning year. [T]
2. Storage capacity and cycles per class and horizon are reported for Austria at 3H. [M]
3. Storage costs, standing losses and brownfield come from TC and [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) with sources;
   pit and tank costs are stated on the same basis (per MWh of capacity at the same temperature
   difference). [I]

**Depends on.** Research check: why PyPSA-DE chose 2035, pit and tank costs on a comparable
basis, whether the DH potential should limit pits and tanks, and the standing losses and
seasonal use of pits and tanks, done before implementation.

**Benefit / effort.** Medium: storage shapes winter gas use. Medium: research on pit start year,
comparable costs and standing losses.

### F-HT-10-REQ-01 — An upper bound on annual production per heat technology, region and horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-HT-10](../FEATURE-MAP.md#f-ht-10), [F-HT-05](../FEATURE-MAP.md#f-ht-05), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM stakeholder (management), I want to set how much heat a technology may
produce per region and horizon, so that a scenario can phase a technology out without
new code.

**Description.** Every heat technology carries an optional exogenous upper bound on its annual
heat production per region and planning horizon from the config. Regions are matched by prefix
(`startswith`), so one key can address a NUTS3 region, a Bundesland or a country. This is the
general policy lever of the domain; strategies and ÖNIP findings enter as such bounds in scenario
files. One such bound ships with the model and is off by default:
Vienna's planned gas exit, with no heat from gas boilers in AT130 from 2040. It is not in the baseline because
today's boiler stock and replacement rates make it very hard to reach. The mechanism is the corridor register of [F-SC-02](../FEATURE-MAP.md#f-sc-02): each bound is a `supply` row at
horizon scope with the heat carrier as `bus_carrier`, the technology as `carrier` and the region
as location prefix ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 1).

**Acceptance criteria.**
1. For any heat technology, heat system, region prefix and horizon the config can set an upper
   bound on annual heat production in MWh; an empty entry leaves the technology unbounded. [T]
2. A prefix bound applies to the sum over all matching regions. [T]
3. A bound of 0 removes the technology's production in that scope, which phases it out. [T]
4. The bound for Vienna's gas exit can be switched on per scenario and is off by default. [T]

**Benefit / effort.** Low: a scenario lever to phase heat technologies in or out; the baseline is
unchanged. Low: reuses [F-SC-02](../FEATURE-MAP.md#f-sc-02).

### F-HT-11-REQ-01 — Base-year heat supply is checked against Austrian statistics

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-HT-11](../FEATURE-MAP.md#f-ht-11), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want the 2025 heat supply of every
3H run checked against Austrian statistics, so that I know the starting point of the gas
decline is historical.

**Description.** The checks compare the 2025 horizon with the latest source year of each
reference. A statistic of a year with other weather is corrected in its space-heating part
with the same degree-day ratio as the Loads ([F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)) before the comparison. District heat is checked across all DH plants incl. CHPs; a deviation is assigned to
the domain whose assets cause it (HT for heat-only plants, PP for gas and waste CHPs, BM for
bioenergy CHPs). The fuel of industrial autoproducer CHPs is behind the gate, so their heat is
compared as industrial waste heat ([F-IN-13-REQ-01](industry.md#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) and deducted from the reference per
fuel. Parts are checked before totals ([F-VC-05-REQ-03](validation-calibration.md#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information)). VC sets every tolerance
before the results are examined and supplies the reference-value module and the report.

**Acceptance criteria.**
1. 2025 Austrian DH production per fuel across all DH plants incl. CHPs matches Eurostat
   `nrg_bal_peh` of the source year (2024: 81,499 TJ; bioenergy 55.5 %, gas 30.6 %,
   non-renewable waste 7.7 %, oil 3.3 %, geothermal, heat pumps and solar thermal) within the
   tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). [V]
2. The CHP share of 2025 Austrian DH production matches FGW (58.5 %) within the tolerance VC
   sets. [V]
3. 2025 decentral fuel use per carrier of households and services, without the agriculture stock,
   matches NEA 2024 *Raumklima
   und Warmwasser* (heating oil incl. LPG 7.34, natural gas 16.17, biomass 23.65 TWh) within the
   tolerance VC sets; electricity for heat is [F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees) crit. 2. [V]
4. 2025 heat-pump heat and electricity in Austria match Marktstatistik 2024 Tab. 59 (10.79 TWh
   heat, 3.50 TWh electricity, incl. industrial heat pumps) within the tolerance VC sets. [V]
5. 2025 solar thermal heat matches Marktstatistik 2024 (1.95 TWh) within the tolerance VC sets.
   [V]
6. The 2025 DH network loss matches Eurostat `nrg_bal_c` distribution losses of the source year
   (2024: 11,141 TJ, 13.7 %) within the tolerance VC sets. [V]
7. 2025 existing DH storage matches the AEE INTEC inventory (about 8.4 GWh in 2024) within the
   tolerance VC sets. [V]

**Rationale and sources.** Eurostat `nrg_bal_peh` and `nrg_bal_c`, FGW Zahlenspiegel 2025, NEA,
Marktstatistik 2024, AEE INTEC (Main sources). The stock, losses and storage come from
[F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses) and [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025).

**Depends on.** [F-VC-05-REQ-01](validation-calibration.md#f-vc-05-req-01--reference-values-live-in-one-shared-test-module-with-their-sources), [F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined).

**Benefit / effort.** Medium: makes the base-year validation of heat supply possible. Low: the
reference values are collected.

### F-HT-11-REQ-02 — Gas for heat is reported next to the UBA scenarios

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-HT-11](../FEATURE-MAP.md#f-ht-11), [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-VC-09](../FEATURE-MAP.md#f-vc-09) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want gas for heat shown next to
Austrian references in every horizon, so that I can place the result.

**Description.** The report uses the gas-for-heat quantity of [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon). UBA counts
gas in buildings and lists district heat separately, so only the gas of decentral boilers is set against
the UBA building gas. Where ÖNIP and
the Heat Map differ, the Heat Map applies. Whether the model builds gas-fired heat capacity
depends on the configuration; it is a result for the user to judge and has no check. A scenario
can bound it ([F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon)).

**Acceptance criteria.**
1. Austrian gas for decentral boilers in every later horizon is reported against the UBA REP-0995 WEM and WAM
   values as a plausibility band, with the gas for district heat next to it; ÖNIP may be shown as an optional comparison. [V]

**Rationale and sources.** UBA REP-0995, ÖNIP (Main sources).

**Depends on.** [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-WF-16](../FEATURE-MAP.md#f-wf-16).

**Benefit / effort.** Medium: places gas for heat of later horizons next to the national
projections. Low: reporting against collected UBA values.

## Relevant related domains and requirements

| Item | Owner | HT role |
|---|---|---|
| CHPs producing electricity (gas, waste) and their dispatch, incl. build years | PP §4.5 ([F-PP-12-REQ-01](powerplants.md#f-pp-12-req-01--chp-plants-deliver-heat-where-they-do-in-reality), [F-PP-10](../FEATURE-MAP.md#f-pp-10)) | build-year rule ([F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution)) |
| Bioenergy CHPs, their heat-use share, biomass supply for boilers and DH | BM §4.12 ([F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-BM-03](../FEATURE-MAP.md#f-bm-03)) | demand |
| Green gas or hydrogen in DH CHP | BM §4.12, H2 §4.11 | demand |
| List of gas-free regions and no gas consumers there; low-pressure grid; distribution costs and the removal of the electricity-grid stand-in | GG §4.10 ([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid), [F-GG-09-REQ-02](gasgrid.md#f-gg-09-req-02--distribution-grid-costs-and-their-allocation)) | heating stock move and target region ([F-HT-04-REQ-03](#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid)); [F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs) |
| Heat-pump sources, solar thermal, geothermal, waste-heat potentials | RE §4.3 ([F-RE-01-REQ-02](renewables.md#f-re-01-req-02--austrian-solar-thermal-expansion-limits), [F-RE-01-REQ-03](renewables.md#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits), [F-RE-01-REQ-04](renewables.md#f-re-01-req-04--austrian-deep-geothermal-expansion-limits), [F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)) | technology connection ([F-HT-08-REQ-01](#f-ht-08-req-01--each-heat-system-offers-the-relevant-technologies)) |
| Low-temperature heat for industry (demand: district heat delivered to sites, [F-IN-12-REQ-02](industry.md#f-in-12-req-02--low-temperature-heat-for-industry-is-district-heat-delivered-to-sites); waste heat, [F-IN-13-REQ-01](industry.md#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) | IN §4.8 | bus and count-once ([F-HT-08-REQ-03](#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion)) |
| Electric-heating deduction outside Austria, cooling Load | ED §4.6 ([F-ED-07-REQ-01](electricity-demand.md#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load), [F-ED-05-REQ-01](electricity-demand.md#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load)) | Austrian electric stock ([F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees)) |
| Building CO2 in budgets and effort sharing | CA §4.14 ([F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04)) | fuel per carrier |
| Register of heat laws; heat-pump electricity in the renewable electricity balance; geothermal and EED candidates | RG §4.15 ([F-RG-07-REQ-01](regulatory-constraints.md#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source), [F-RG-01-REQ-01](regulatory-constraints.md#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030)) | points to them ([F-HT-05-REQ-01](#f-ht-05-req-01--building-law-sets-no-bound-in-the-baseline)); supplies the heat-pump electricity |
| Projects register (geothermal, DH storage) | SC §4.18 ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) | consumer ([F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025)) |
| Corridor register for production bounds | SC §4.18 ([F-SC-02](../FEATURE-MAP.md#f-sc-02)) | [F-HT-10-REQ-01](#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon) |
| Weather year, population layout; interpolation of year-dependent inputs | SP §4.1 ([F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps)) | consumer |
| Default tolerances, reference-value module, calibration target table and validation report | VC §9 ([F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05)) | heat validation checks with tolerances set by VC before looking ([F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics), [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios)) |
| Heat-demand scenario per run; weather year per scenario | SN §6.4 ([F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-SN-03-REQ-01](scenarios.md#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input)) | path per scenario; weather normalisation ([F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)) |
| AGGM estimates for future Austrian demand | IN §4.8 ([F-IN-14](../FEATURE-MAP.md#f-in-14)) | representation |
| Cost values, incl. heat-pump costs per size class and the heat-pump markup | TC §4.16 ([F-TC-03](../FEATURE-MAP.md#f-tc-03)) | cites; stock weights ([F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs)) |
| Sourced lifetime per technology | TC §4.16 ([F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)) | applies it to existing vintages ([F-HT-04-REQ-02](#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs), [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution)) |
| Base-year rule: nothing expands in Austria; its check | TC §4.16 ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)), VC §9 ([F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year)) | named exceptions [F-HT-04-REQ-02](#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs) crit 1 and [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) crit 2 |
| Calibration never by cost tuning | VC §9 ([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)) | applies it ([F-HT-04-REQ-02](#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs)) |
| Store tables for the coldest-week DH supply per technology, heat-pump electricity peak and heat-Load peak per horizon at 3H, the vented heat per heat system and horizon, and the gas for heat | WF §7.5 ([F-WF-16-REQ-02](workflow.md#f-wf-16-req-02--vented-heat-is-reported), [F-WF-16-REQ-03](workflow.md#f-wf-16-req-03--heat-reporting-tables-per-horizon-at-3h)) | defines the quantities: gas for heat and the CHP fuel allocation ([F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon)); venting is an intended slack for must-run heat |
| Dataset pinning; the test that no dataset resolves to `latest` | DA §5 ([F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | names datasets ([F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows)) |
| Naming of the requirement in each AT integration test | EQ §11 ([F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--at-integration-tests-name-their-requirement)) | applies to the AT integration tests of this file |
| Merge walk through the contract ledger | EQ §11 ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) | supplies the heat rows ([F-HT-02-REQ-01](#f-ht-02-req-01--upstream-heat-behaviour-is-pinned-in-the-contract-ledger)) |

## Non-goals

- **Heat technologies beyond the upstream set and the three Austrian additions.** Reason: they
  cover the relevant options ([F-HT-08-REQ-01](#f-ht-08-req-01--each-heat-system-offers-the-relevant-technologies)).
- **Heat transport between regions.** Reason: DH networks are local.
- **Process heat of households and services.** Reason: it is not heat demand at any temperature;
  its electricity stays in the ED base load ([F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only)).
- **Endogenous building retrofitting in the MVP.** Reason: renovation is carried by the Heat Map
  path ([F-HT-01-REQ-02](#f-ht-01-req-02--one-austrian-path-in-useful-heat-with-no-upstream-reduction-on-top)); `retrofitting.retro_endogen` stays off for Austria.
- **LPG supply to gas-free regions.** Reason: LPG is not modelled; regions without a gas grid get
  no gas consumers (GG, [F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid)).
- **Coal in buildings.** Reason: too small for the gas question (NEA 2024: 0.05 TWh).
- **CHP fleets, biomass supply, potentials, costs, policy mechanisms, budgets, validation
  thresholds.** Reason: owned by PP, BM, RE, TC, RG, CA and VC (see Relevant related domains and
  requirements).

## Known shortcomings

- **Constant DH loss rate.** The Austrian DH loss stays at the source-year Eurostat rate in every
  horizon ([F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses)); if losses grow as networks reach less dense areas, DH fuel
  in later horizons is understated. A sourced loss rate per network density would remove
  it.
- **DH water pits from 2035 without an Austrian source.** The inherited PyPSA-DE start year and
  the missing link between DH potential and storage size ([F-HT-09-REQ-02](#f-ht-09-req-02--heat-storage-has-two-classes-sourced-start-years-and-plausible-cycling)) may shift seasonal
  storage and winter gas use. The research check of that requirement would remove it.
- **One decentral heat pump per heat source.** Its cost is a stock-weighted mix of size classes
  ([F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs)), so single-family and multi-family buildings cannot choose
  differently. The heat-pump size-class candidate would remove it.
- **Hot water shrinks with renovation.** The Heat Map ratio scales each heat Load as a whole
  ([F-HT-01-REQ-02](#f-ht-01-req-02--one-austrian-path-in-useful-heat-with-no-upstream-reduction-on-top)), so renovation lowers hot water as much as space heating and winter
  peaks may be too high in later horizons. The candidate for Austrian hourly heat profiles would
  remove it.
- **Non-electric process heat of services not modelled.** About 0.8 TWh (2024) of fuel for process
  heat of services is in no Load ([F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only) crit. 2). A process-heat Load for services would
  remove it.

- **Cooling electricity in no Load.** Cooling is deducted from the heat demand
  ([F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)), but is in no other Load until ED adds it: 0.26 TWh (JRC-IDEES 2023, services
  0.255 and households 0.007 TWh). [F-ED-05](../FEATURE-MAP.md#f-ed-05) removes it.
- **Coarse agriculture path.** UBA gives the agriculture energy demand in whole PJ
  ([F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner)), so the Load after 2025 is uncertain by about ±4 % (0.1 TWh).

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Separate residential and services heat buses (policies or validation per heat sector) | HT domain analysis | HT |
| District cooling networks in urban regions from 2040 (Wien Energie 250 MW today) | HT domain analysis | HT / ED |
| More than one DH temperature level (heat-pump COP, geothermal and waste-heat usability) | HT domain analysis | HT |
| Cost markup for heat pumps in old urban multi-apartment buildings (Zinshäuser, owner–tenant dilemma); no Austrian source found | HT domain analysis | TC |
| Endogenous district-heat expansion within a potential per region | — | HT |
| Remoteness factor: share of a region's population near DH sources | HT domain analysis | HT |
| Austrian hourly heat profiles per building type and DH operation | `CHANGELOG.AT.md` *Planned* | HT |
| Fewer heating degree days from climate change as a sensitivity | HT domain analysis | HT / SN |
| Storage classes beyond pits and tanks (ATES, high-temperature) | HT domain analysis | HT |
| Population path from the Bevölkerungsprognose as a separate demand driver | HT domain analysis | HT |
| Endogenous building retrofitting, far future | — | HT |
| Building-stock parameters from Austrian sources (OIB-Richtlinie 6, Statistik Austria EADB, LTRS 2020) as a precondition for retrofitting | — | HT |
| Heat-pump size classes as separate technologies (single-family, multi-family) | [F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs) research check | HT / TC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria, Nutzenergieanalyse (NEA), `NEAAustriaDaten.ods`, sheet NEA_2024, https://www.statistik.at/statistiken/energie-und-umwelt/energie/nutzenergieanalyse. 2024, households and services, *Raumklima und Warmwasser*, final energy (TWh): heating gas oil 7.06, LPG 0.28, natural gas 16.17, biomass 23.65, district heat 16.93, electricity 11.86, ambient heat and solar 8.82, coal 0.05; total 84.81 (households 68.34, services 16.47). Agriculture: *Raumklima und Warmwasser* 2.66 TWh, process heat 0.45 TWh. Services process heat: 0.62 TWh below 200 °C, 4.94 TWh above 200 °C; households report none. No useful energy per carrier. The file is overwritten every year (no versioned URL); the next release is due in December 2026. | [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), [F-HT-02-REQ-07](#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only), [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner), [F-HT-03-REQ-01](#f-ht-03-req-01--the-2025-district-heat-share-per-bundesland-comes-from-the-nea-and-every-region-with-a-dh-network-has-a-dh-bus), [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees), [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics), [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) | 2026-10-27 |
| Statistik Austria, Mikrozensus *Energieeinsatz der Haushalte* 2023/24 (Tab. 08; survey July 2023 – June 2024). Primary heating systems in main residences: 4,135,500, of which district heat 1,329,799, natural gas 843,691, wood, pellets and chips 668,908, solar and heat pumps 591,874, oil and LPG 443,142, electric 258,086. No split of biomass or of heat pumps and solar. Time series every two years from 2003/04, per Bundesland; gas peaked at 945,258 dwellings in 2019/20; Wien has 416,422 gas-heated dwellings in 2023/24. No installation year surveyed. | [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) | 2026-10-27 (time series 2026-10-28) |
| Statistik Austria, Energiebilanz (preliminary 2025: households 309,735 TJ, of which district heat 42,439 and gas 49,008 TJ) | domain context | 2026-10-27 |
| Statistik Austria, Bevölkerungsprognose 2025, Hauptszenario: 9.21 / 9.33 / 9.41 / 9.38 million in 2025 / 2030 / 2040 / 2050; a new forecast is due on 2026-11-25 | [F-HT-01-REQ-01](#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition) | 2026-10-27 |
| Austrian Heat Map, https://www.austrian-heatmap.gv.at/ergebnisse/ (dataset `heat_demand_at`). Rasters for 2021, WEM 2030/2050 and Transition 2030/2050; no 2040 raster. 2024 assessment report (e-think / TU Wien, Table 3, p. 35): useful heat residential 55.6 TWh (2021) → 54.2 (WEM 2050) or 40.3 (Transition 2050); services 16.4 → 14.4 or 8.6; economic DH potential in 2050 20–45 %; DH loss about 20 % on average over 2005–2022. | [F-HT-01-REQ-01](#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition), [F-HT-01-REQ-02](#f-ht-01-req-02--one-austrian-path-in-useful-heat-with-no-upstream-reduction-on-top), [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), [F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses), [F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path) | 2026-10-27 |
| Austrian Heat Map network list `FW-Netze.csv` (dataset `district-heat-at`, with the potential areas of the WFS server `mapserv`): 1,879 networks, 12,168 MW connected load, 2,926 MW biomass boilers, 5,913 MW other generators, no build years | [F-HT-03-REQ-01](#f-ht-03-req-01--the-2025-district-heat-share-per-bundesland-comes-from-the-nea-and-every-region-with-a-dh-network-has-a-dh-bus), [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) | 2026-10-28 |
| Eurostat `nrg_bal_c` and `nrg_bal_peh`, Austria 2024 (dataset updated 2026-08-27). District heat output 81,499 TJ: bioenergy 55.5 %, gas 30.6 %, non-renewable waste 7.7 %, oil 3.3 %, geothermal 667 TJ, heat pumps 387 TJ, solar 138 TJ. Distribution losses 11,141 TJ (13.7 %). 2025 (dataset updated 2026-12-17, retrieved 2026-12-28): losses 3,325.8 GWh, final use 20,576.1 GWh, so 13.9 % of supply. Final use of district heat: households 38,202, services 22,935, industry 8,686, agriculture 533 TJ. | [F-HT-02-REQ-08](#f-ht-02-req-08--district-heat-supply-covers-network-losses), [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics), [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) | 2026-10-27 |
| FGW, *Gas und Fernwärme in Österreich – Zahlenspiegel 2025* (August 2025). 29 % of dwellings (1.205 million) on district heat; sales households 45 %, services 40.9 %, industry 14 %; CHP share 58.5 %; network about 6,200 km (2024), planned about 7,400 km by 2034. Not found: number of networks, connected load, temperatures. | [F-HT-03-REQ-01](#f-ht-03-req-01--the-2025-district-heat-share-per-bundesland-comes-from-the-nea-and-every-region-with-a-dh-network-has-a-dh-bus), [F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path), [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics) | 2026-10-27 |
| BMIMI, *Innovative Energietechnologien in Österreich – Marktentwicklung 2024* (Schriftenreihe 23/2025). Heat pumps in operation 536,963 (407,637 for space heating); Tab. 59: 10,791 GWh heat, 3,497 GWh electricity, 7,294 GWh ambient heat (caption says 2023, text 2024). Solar thermal 4.35 million m², 3,048 MW_th, 1,950 GWh. Biomass boilers about 735,900 in operation. | [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-04-REQ-02](#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs), [F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees), [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics) | 2026-10-27 |
| BMIMI Marktstatistik build-year series: heat-pump sales per year and type 2000–2024 with the stock at a 20-year lifetime (Tab. 50, 51; 1975–1999 in the 2022 edition); biomass boilers up to 100 kW per type 2012–2024 (Tab. 16; LK NÖ series back to 1980 for wood chips, 1997 for pellets, 2001 for logs; an older stock of about 350,000 boilers is estimated); biomass boilers above 100 kW 2013–2024 and cumulative since 1980 (Tab. 17: 14,844 units / 4,086 MW at 101–1000 kW, 1,397 units / 3,888 MW above 1 MW); solar collectors per year since 2000 (earlier editions from 1975), at a 25-year lifetime | [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) | 2026-10-28 |
| Gas and oil boilers, no build-year source: VÖK collects boiler sales but publishes only press figures (15,600 gas boilers and about 500 oil boilers installed in Austria in the first half of 2026, gas about the 2025 level; ORF Wien, 2026-09-20). Stadt Wien, *Raus aus Gas – Wiener Wärme und Kälte 2040*: about 600,000 gas heating units in Wien, 474,000 of them per flat, plus 260,000 gas stoves; building age only as before or after 2001. | [F-HT-04-REQ-05](#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) | 2026-10-28 |
| energie.gv.at, *Wie wichtig ist der Gebäudesektor für unser Energiesystem* (sources UBA, Statistik Austria): main-residence shares 2023/24 district heat 32 %, gas 20 %, biomass 15 %, solar and heat pumps 14 %, oil 11 %; changes of final energy per carrier 2013–2018 and 2018–2023. No counts and no build years. | [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier) | 2026-10-28 |
| AEE INTEC, *Großwärmespeicher* (Schriftenreihe 2024-17h). 776 networks with storage, 206,820 m³, about 8.4 GWh; largest tanks Theiß 50,000 m³, Linz 34,500 m³, Salzburg 30,000 m³, Timelkam 20,000 m³, Wien Simmering 2 × 5,500 m³. | [F-HT-02-REQ-03](#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025), [F-HT-09-REQ-02](#f-ht-09-req-02--heat-storage-has-two-classes-sourced-start-years-and-plausible-cycling), [F-HT-11-REQ-01](#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics) | 2026-10-27 |
| BMK, *Integrierter österreichischer Netzinfrastrukturplan* (ÖNIP), April 2024. Final energy households 89 → 73 → 61 TWh and services 30 → 26 → 23 TWh (2021 / 2030 / 2040); gas in buildings 0 by 2040; no DH path. Optional comparison only: where ÖNIP and the Heat Map differ, the Heat Map applies. | [F-HT-01-REQ-01](#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition), [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) | 2026-10-27 |
| Umweltbundesamt REP-0995 (2025), WEM / WAM. Building final energy 374 PJ (2023) → 361 PJ (WEM 2050) or 337 PJ (WAM 2050); building gas 63 PJ → 25 PJ (WEM) or 0 (WAM); district heat to buildings 58 → 76 / 80 PJ. Agriculture without offroad (Tab. 16): 13 PJ (2023), WAM 11 / 12 / 13 and WEM 12 / 12 / 12 PJ (2030 / 2040 / 2050). | [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner), [F-HT-01-REQ-01](#f-ht-01-req-01--the-scenario-names-the-heat-demand-path-the-baseline-uses-transition), [F-HT-04-REQ-01](#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-08-REQ-05](#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-HT-11-REQ-02](#f-ht-11-req-02--gas-for-heat-is-reported-next-to-the-uba-scenarios) | 2026-10-27 |
| Erneuerbare-Wärme-Gesetz (EWG), BGBl. I Nr. 8/2024, RIS Gesetzesnummer 20012541. § 3 (1) bans heating systems for fossil fuels and connections to non-quality-assured district heat in new buildings from 2024; no duties for existing systems; § 6 (1) repealed the 2019 Ölkesseleinbauverbotsgesetz. No *Fernwärmeausbaugesetz* exists. The Klimagesetz went into consultation on 2026-09-18. | [F-HT-05-REQ-01](#f-ht-05-req-01--building-law-sets-no-bound-in-the-baseline) | 2026-10-27 |
| Heat Roadmap Europe 4, Country Roadmap Austria (Aalborg University, 2018): about 40 % district heat by 2050, against 24 % in 2015 | [F-HT-03-REQ-02](#f-ht-03-req-02--district-heat-expands-along-an-exogenous-sourced-path) | 2026-10-27 |
| Wien Energie / Stadt Wien [secondary]: deep geothermal Aspern about 20 MW_th, commissioning early 2029, programme up to 200 MW; district cooling 250 MW (2026), 370 MW planned by 2030 | [F-HT-09-REQ-01](#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025); candidate district cooling | 2026-10-27 |
| Kompost & Biogas Verband (2023 presentation) [secondary]: about 260 plants, about 80 MW_el, about 400 GWh of heat used per year | [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner) | 2026-10-27 |
| JRC-IDEES 2023 via `energy_totals` (agriculture heat 3.75 TWh; Austrian electric residential space heating 7.21 TWh); space-heating efficiencies of existing Austrian residential boilers: gas 0.766, oil 0.659, biomass 0.772; space cooling electricity: services 0.255, households 0.007 TWh | [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea), [F-HT-02-REQ-05](#f-ht-02-req-05--documentation-matches-the-model-and-the-sources), [F-HT-02-REQ-09](#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner), [F-HT-04-REQ-04](#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees) | — |
| Danish Energy Agency technology data (individual heating, generation of electricity and district heating, energy storage) and PyPSA `technology-data`: cited only; values are TC's | [F-HT-08-REQ-04](#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs), [F-HT-09-REQ-02](#f-ht-09-req-02--heat-storage-has-two-classes-sourced-start-years-and-plausible-cycling) | 2026-10-27 |
| Eurostat, *Cooling and heating degree days by country – annual data* (`nrg_chdd_a`, updated 2026-05-08), https://ec.europa.eu/eurostat/databrowser/view/nrg_chdd_a/default/table. Heating degree days, Austria: 3,705.82 (2013), 3,087.92 (2024), 3,339.18 (2025) | [F-HT-02-REQ-06](#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea) | 2026-12-28 |
