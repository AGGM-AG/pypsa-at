# §4.16 Technology costs

## Requirements index

| ID | Description |
|---|---|
| [F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology) | One chain of cost files, with the AT file on top, covers every technology. |
| [F-TC-01-REQ-02](#f-tc-01-req-02--grid-infrastructure-costs-are-given-per-km) | Grid infrastructure costs are given per km. |
| [F-TC-01-REQ-03](#f-tc-01-req-03--projects-carry-their-own-cost-the-cost-file-is-the-flagged-fallback) | Projects carry their own cost; the cost file is the flagged fallback. |
| [F-TC-01-REQ-04](#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario) | A scenario cost overlay file varies costs per scenario. |
| [F-TC-02-REQ-01](#f-tc-02-req-01--central-and-decentral-heat-technologies-have-separate-cost-records) | Central and decentral heat technologies have separate cost records. |
| [F-TC-02-REQ-02](#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source) | Methane pyrolysis costs come from a current source. |
| [F-TC-02-REQ-03](#f-tc-02-req-03--electrobiofuel-investment-costs-are-reviewed) | Electrobiofuel investment costs are reviewed. |
| [F-TC-02-REQ-04](#f-tc-02-req-04--retrofit-costs-of-pipelines-and-storages-are-sourced-cost-records) | Retrofit costs of pipelines and storages are sourced cost records. |
| [F-TC-02-REQ-05](#f-tc-02-req-05--biomass-supply-costs-are-sourced-cost-records) | Biomass supply costs are sourced cost records. |
| [F-TC-02-REQ-06](#f-tc-02-req-06--co2-chain-costs-are-sourced-cost-records) | CO2 chain costs are sourced cost records. |
| [F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate) | Every cost change passes the cost-update gate. |
| [F-TC-03-REQ-02](#f-tc-03-req-02--before-mvp-humans-review-the-costs-of-every-sector-and-technology) | Before MVP, humans review the costs of every sector and technology. |
| [F-TC-05-REQ-01](#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity) | Distribution-grid costs match a ground truth for gas and electricity. |
| [F-TC-06-REQ-01](#f-tc-06-req-01--the-base-cost-dataset-is-pinned-to-an-exact-version) | The base cost dataset is pinned to an exact version. |
| [F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-) | All cost records are on 2025 €. |
| [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) | Technology costs are global. |
| [F-TC-08-REQ-01](#f-tc-08-req-01--every-cost-value-is-traceable-to-a-named-source) | Every cost value is traceable to a named source. |
| [F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately) | Fuel prices per horizon are sourced, with domestic production and imports priced separately. |
| [F-TC-09-REQ-02](#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values) | Green import prices follow common rules; the commodity domains set the values. |
| [F-TC-09-REQ-03](#f-tc-09-req-03--no-supply-or-import-enters-without-a-price) | No supply or import enters without a price. |
| [F-TC-10-REQ-01](#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) | In the base year Austrian capacity is exogenous; elsewhere it is bounded. |
| [F-TC-10-REQ-02](#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) | One cost convention for existing and new assets. |
| [F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime) | Annuities use sourced discount rates and one lifetime. |
| [F-TC-10-REQ-04](#f-tc-10-req-04--every-asset-keeps-the-cost-attributes-of-its-build-year) | Every asset keeps the efficiency, lifetime and costs of its build year. |
| [F-TC-11-REQ-01](#f-tc-11-req-01--marginal-cost-noise-is-applied-once-per-asset) | Marginal-cost noise is applied once per asset. |
| [F-TC-12-REQ-01](#f-tc-12-req-01--a-per-sector-cost-comparison-explains-the-investment-decisions) | A per-sector cost comparison explains the investment decisions. |
| [F-TC-13-REQ-01](#f-tc-13-req-01--first-appearance-years-per-technology-with-source) | First-appearance years per technology with source. |
| [F-TC-14-REQ-01](#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters) | Austrian plants with limited flexibility are committable with sourced parameters. |

## Introduction

Costs steer every endogenous investment decision of PyPSA-AT. The technology-costs domain answers
one stakeholder question: are the cost assumptions behind the model's investment decisions
sourced, consistent across Austria and the EU, and safe to update without unexpected side effects?

Terms used throughout (cost file, cost record, fuel price, green import price and first-appearance
list: see GLOSSARY.md):

- **Cost-update gate**: the verification every cost change passes before it is merged
  ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)).

Research checks before implementation:

- Fair-Heat figures and their price year.
- DEA price years and terms of use.
- Research check: fill URL and retrieval date for the Main sources marked —, done before
  implementation.

## Non-functional Requirements

### F-TC-03-REQ-01 — Every cost change passes the cost-update gate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [M] [T] | [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-06](../FEATURE-MAP.md#f-tc-06), EQ, VC |

**User story.** As an AGGM modeller, I want every cost change to show its effect before it is
merged, so that a cost update never brings unexpected changes to the results.

**Description.** A cost change is any change of a cost record, of the pinned base dataset, of the
overlay order, or of a fuel or green import price. The gate has three steps:

1. An automatic diff of the processed cost table per technology, parameter and horizon (old,
   new, change in %).
2. A human review against a fixed checklist of questions.
3. A comparison of a reference run before and after the change, with every large change in key
   results explained.

Updated PyPSA-DE values (for example heat pumps) enter only through the gate. EQ owns the tooling,
VC the thresholds of the reference comparison. The checklist:

1. Which records change (technology, parameter, horizons), from which value to which, by how
   many %?
2. Source and its rank; reason when a lower rank wins.
3. Currency year and unit; conversion to 2025 € applied?
4. The change is global: is its effect on the EU optimisation intended?
5. Related values: central and decentral variants, retrofit and new build, derived technologies
   (for example electrobiofuels from BtL and Fischer-Tropsch), fuel and green import prices.
6. Does the merit order within the sector change?
7. Reference run: changes of Austrian capacities per technology, gas demand and system cost,
   each large change explained.
8. Does it override technology-data or a PyPSA-DE record, and is the overlay order still right?
9. Does it change existing (brownfield) assets or new capacity only?
10. Documentation and changelog updated; reviewer and date.

**Acceptance criteria.**
1. Every merged cost change has its cost-table diff, the answered checklist and the reference-run
   comparison attached to the pull request. [I]
2. The diff tool reports every changed value per technology, parameter and horizon. [T]
3. The reference comparison reports Austrian capacities per technology, Austrian gas demand and
   system cost per horizon, before and after. [M]

**Rationale and sources.** Open reviews: ACER against DEA costs, PEMMDB
efficiencies and VOM, biogas. Ramping is covered by
[F-TC-14-REQ-01](#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters).

**Benefit / effort.** High: an unchecked cost update can move every Austrian headline result.
Medium: diff tool, checklist and reference comparison.

### F-TC-03-REQ-02 — Before MVP, humans review the costs of every sector and technology

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [V] | [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-TC-08](../FEATURE-MAP.md#f-tc-08), [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-SF-06](../FEATURE-MAP.md#f-sf-06), [F-BM-03](../FEATURE-MAP.md#f-bm-03) |

**User story.** As an AGGM stakeholder (management), I want each sector's costs checked against
real-world data before the MVP, so that the results can be defended in front of partners.

**Description.** Before MVP, a person reviews the cost records of every sector and technology for
plausibility against real-world data. The review starts with the costs most important for AGGM:
pipelines (new build and hydrogen retrofit), gas storage and hydrogen storage, and gaseous energy
carrier technologies (methane pyrolysis, electrolysis, methanation, biomethane). Austrian sources
serve as checks where they exist (for example Fair-Heat for heating, KNEP and LFiP for gas
projects, giga_TES for heat storage).

**Acceptance criteria.**
1. A review record per sector names the technologies checked, the reference used, the reviewer
   and the date; no sector is missing. [I]
2. Each value found implausible is changed through the gate or recorded as a known
   shortcoming. [I]
3. Pipeline, storage and gaseous energy carrier costs are compared with at least one external
   reference each; a deviation beyond the VC tolerance
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) is explained in the review record. [V]

**Rationale and sources.** The costs most important for AGGM need the highest accuracy.

**Benefit / effort.** High: implausible costs move Austrian investment results. High: one
review round for each of more than eight sectors against existing references.

### F-TC-07-REQ-01 — Technology costs are global

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-TC-07](../FEATURE-MAP.md#f-tc-07), [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route), [F-CC-05-REQ-02](co2-infrastructure.md#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor) |

**User story.** As an AGGM stakeholder (management), I want Austria to face the same technology
costs as the rest of Europe, so that Austrian results are not an artefact of cheaper or dearer
assumptions than in the European optimisation around it.

**Description.** A technology costs the same in every region and country. Technology investment
costs are global market prices that differ little within the EU, and regional cost values would
complicate every evaluation. When a cost value changes because of Austrian evidence, the same
change applies to the EU. Costs differ by place in these cases only:

| Case | What differs | Owner |
|---|---|---|
| Named transmission project | the cost its plan publishes | EG, GG, H2, CC |
| Austrian electricity distribution grid | its loss rate ([F-EG-06-REQ-03](electricitygrid.md#f-eg-06-req-03--transmission-losses-are-part-of-every-run)) | EG |
| New hydrogen pipeline | terrain and land-use factor of its route ([F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)) and country price level | H2, TC |
| New CO2 pipeline | terrain factor per slope or elevation class ([F-CC-05-REQ-02](co2-infrastructure.md#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)) and country price level | TC |

The country price level is the Eurostat price level index of civil engineering works (EU27 = 1)
of the latest published year, the same in every horizon; a pipeline between two countries takes
the mean of both. It reflects that building a pipeline costs less in some countries: 0.69 in
Spain, 0.85 in Italy, 1.10 in Austria and 1.28 in Germany (2024). It compares prices in euros, as
the objective does, not prices relative to income. A country without a value takes 1. A project
with a published cost carries neither factor. The discount rate never differs by country
([F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)). Lengths and other geometry still scale per-km costs per asset.

**Acceptance criteria.**
1. For every technology outside the table, capital cost per unit, marginal cost, efficiency and
   lifetime of the new capacity are equal on Austrian and non-Austrian nodes; only per-km costs
   scale with the asset's length. [T]
2. A cost value that differs by place belongs to a case of the table, and its record names the
   project, terrain or price-level source. [T] [I]
3. The CO2 pipeline terrain rule gives one factor per region and terrain class, names its source
   and regional resolution, and applies to CO2 project rows without a published cost and to
   free-expansion candidates in every country alike. [T] [I]
4. The capital cost per km of a new hydrogen or CO2 pipeline without a published cost contains the
   mean price level of its two countries; countries without a value are listed in the log. [T]

**Rationale and sources.** ACER UIC 2026 reports terrain as typically doubling unit investment
cost; Weißenburger et al. give a cost factor for terrain and land use per route ([F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)). CO2Netz has no terrain factor; terrain enters its costs only through routing, so the
CO2 rule needs its own source. Today `co2_network_cost_factor: 1`.
Weißenburger et al. vary only the interest rate by country and state that they leave out lower
labour costs, so the country price level comes from Eurostat `prc_ppp_ind` (category A050203,
retrieved 2026-12-15).

**Depends on.** Research check: a terrain source (slope or elevation class per region) and the
cost factor per class for CO2 pipelines, done before implementation.

**Benefit / effort.** High: regional cost differences would bias Austrian investment against the
European optimisation. Medium: a test of today's behaviour plus the researched CO2 terrain rule and one Eurostat table.

### F-TC-08-REQ-01 — Every cost value is traceable to a named source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-TC-08](../FEATURE-MAP.md#f-tc-08), [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-SF-06-REQ-02](synthetic-fuels.md#f-sf-06-req-02--provenance-of-cost-and-efficiency-data), [F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost) |

**User story.** As an AGGM stakeholder (management), I want to trace each cost value to the
source it came from, so that I can explain to partners why the model builds one technology rather
than another.

**Description.** Unsourced values are not allowed: a record with an empty source fails the
build. Whether the source supports the value is checked by human review ([F-TC-03](../FEATURE-MAP.md#f-tc-03)). When sources disagree, the higher rank wins:

1. Official and regulatory sources: ministries, E-Control, ACER, TYNDP, network development
   plans (NEP, KNEP).
2. Peer-reviewed or institutional catalogues and studies: DEA, technology-data, JRC, Fraunhofer,
   WIFO/AIT, AEE INTEC.
3. Statistics of associations.
4. Manufacturer information.
5. A named expert estimate.

A lower-ranked source may win when the reason is written next to the value. Between an Austrian
and a European source the ranking decides. Every cost value, including retrofit estimates and
research results, is a record of the AT cost file with its source and date; an expert estimate
names its organisation and date, never a person, and is marked as an estimate.

A solver value is the one exception: a very small operating cost, or zero, that only makes the optimiser
choose between equal solutions, for example which plant is curtailed first. It is marked as solver
value instead of citing a source, and it never replaces a sourced operating cost. Onshore wind therefore has
the variable operating cost of its source (about 1.4 €/MWh), not the 0.015 €/MWh inherited from PyPSA-Eur
and PyPSA-DE. Solar and offshore wind keep solver values, because the cost dataset has no real one.

**Acceptance criteria.**
1. A cost record with an empty source that is not marked as solver value stops the workflow with an
   error naming the record; the
   review of [F-TC-03](../FEATURE-MAP.md#f-tc-03) confirms the source. [T] [I]
2. Where a lower-ranked source was chosen over a higher-ranked one, the record states the reason. [I]
3. Every expert estimate names organisation and date and is marked as an estimate. [I]
4. No solver value replaces a sourced variable operating cost, and each is at most 0.05 €/MWh; the
   marginal cost of onshore wind equals its sourced variable operating cost. [T]

**Rationale and sources.** Twelve inherited records carry "Default value" instead of a citation; they are
solver values. Variable operating cost of onshore wind: Danish Energy Agency, sheet 20 *Onshore turbines*, through
technology-data v0.14.0 (1.51 / 1.43 / 1.29 €/MWh in 2025 / 2030 / 2050). It stands for the part of service and
repair that grows with output. The catalogue names service agreement, insurance, land rent and repairs as the
cost components and gives 11–12 €/MWh for all of them over the lifetime (2015 prices; version 0013, p. 216), and Fraunhofer ISE 2024 uses 39 €/kW a year plus 8 €/MWh.

**Benefit / effort.** Medium: replacing unsourced records improves the accuracy of the affected
technologies. Medium: review of every record.

### F-TC-11-REQ-01 — Marginal-cost noise is applied once per asset

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-11](../FEATURE-MAP.md#f-tc-11) |

**User story.** As an AGGM modeller, I want the small random cost added against solver
degeneracy to stay the same size in every horizon, so that old assets do not become more
expensive just by being carried over.

**Description.** Upstream adds a small random amount to marginal costs and to the capital cost of
lines and links before each solve, to break ties between equal solutions. In a myopic run the
noised values are carried into the next horizon and noised again. The target: each asset
receives its noise once; carried-over assets keep their noise and get no further increment. The
size of the noise is documented.

**Acceptance criteria.**
1. On a test network solved over three horizons, the marginal cost and the capital cost of a
   carried-over asset equal those of its build horizon. [T]
2. A newly built asset carries exactly one noise draw. [T]

**Rationale and sources.** Mechanism: upstream `solve_network.py` noise and `add_brownfield.py`
copying the noised attributes (code on `main` @ `d6f3fbd9e`).

**Benefit / effort.** Medium: the noise is small, but it accumulates and shifts the dispatch of
carried-over assets. Low: one change to the brownfield copy and a test.

## Functional Requirements

### F-TC-01-REQ-01 — One chain of cost files, with the AT file on top, covers every technology

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-SC-02](../FEATURE-MAP.md#f-sc-02) |

**User story.** As an AGGM modeller, I want one place where technology costs are defined, so that
I know which value the model uses and why.

**Description.** The custom cost files are the central resource for investment and operating
costs. They define cost and efficiency per technology and year (cost paths over time) for every
technology the model can build: generators (for example solar, wind, biomass feedstock, gas
extraction), links (for example gas CHP, pipelines, turbines) and storage (for example batteries,
gas, hydrogen, hot-water tanks). A record applies to all regions and years unless it states
otherwise ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)). The overlay order is fixed: technology-data at the bottom, the
PyPSA-DE custom costs above it, the AT custom costs on top; on conflict the AT record wins. The
PyPSA-DE records stay as they are; a PyPSA-DE import that changes them enters through the gate
([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)). Cost files hold costs; the corridor register holds bounds only.

A missing decisive value fails the build instead of being filled with zero: investment and
lifetime of every technology the model can build, and fuel price and CO2 intensity of every
fuel. A real zero is an explicit record with its source. FOM, VOM, efficiency and discount rate
keep the PyPSA-Eur defaults (0, 0, 1 and 7 %), and every default used is logged. Costs change
only through the cost files and the scenario overlay
([F-TC-01-REQ-04](#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario)); the configuration keys that overwrite a cost
value without a source stay empty.

Today the first-occurrence rule keys on the planning horizon, so a year record and an `all`
record of the same technology and parameter can both survive (code on `main` @ `d6f3fbd9e`).

**Acceptance criteria.**
1. Where the AT file and the PyPSA-DE file both define a technology and parameter for a year, the
   run uses the AT value; this holds also when one file gives a year and the other `all`. [T]
2. Every technology the model can build has a cost record in one of the files. [T]
3. The corridor register has no cost column, and no cost override passes through it. [T]
4. A missing investment or lifetime of a technology the model can build, or a missing fuel price
   or CO2 intensity of a fuel, stops the workflow with an error naming technology and parameter;
   an explicit zero with a source passes. [T]
5. Every default value used for FOM, VOM, efficiency or discount rate is written to the log. [T]
6. A run with a non-empty `costs.overwrites`, `costs.capital_cost` or `costs.marginal_cost` fails. [T]

**Benefit / effort.** High: every investment decision depends on which cost record wins. Low:
mostly implemented; the first-occurrence rule needs a fix.

### F-TC-01-REQ-02 — Grid infrastructure costs are given per km

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-01](../FEATURE-MAP.md#f-tc-01), EG, [F-GG-11-REQ-01](gasgrid.md#f-gg-11-req-01--pipeline-build-years-and-costs), [F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route) |

**User story.** As an AGGM modeller, I want lines and pipelines to cost in proportion to their
length, so that long and short connections are weighed correctly.

**Description.** The investment cost of lines, cables and pipelines (methane, hydrogen new build
and hydrogen retrofit, CO2) is a cost per MW and km; the asset's cost is that value times its
length. Terminal equipment (converter stations, grid connections) and the distribution grid are
costed per MW. A connection without a length never receives a zero cost.

**Acceptance criteria.**
1. The capital cost of every line, cable and pipeline equals the cost per MW and km times its
   length (times the factors of [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) where applicable). [T]
2. No line, cable or pipeline between two different locations has zero length. [T]

**Rationale and sources.** Technology-data gives HVAC and HVDC overhead, submarine cables and CH4,
H2 and repurposed H2 pipelines per MW and km. GG owns the corridor lengths.

**Benefit / effort.** High: grid costs decide routes and retrofits. Low: mostly implemented; tests.

### F-TC-01-REQ-03 — Projects carry their own cost; the cost file is the flagged fallback

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), PP |

**User story.** As an AGGM stakeholder (ÖNIP), I want fixed energy projects to cost what their
plans say, so that a project's cost is not replaced by a generic value.

**Description.** Fixed energy projects (power plants, grid and pipeline projects) take their cost
from the project records of the owning domain (PP powerplants file, SC project register). Where
a project has no cost, the technology cost of the cost file applies and the project is flagged.
A location factor applies only where [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) allows it. Today the powerplants file and the
register have no cost column (code on `main` @ `d6f3fbd9e`).

**Acceptance criteria.**
1. A project with a cost in its project record carries that cost in the network. [T]
2. A project without a cost carries the cost-file value and appears in a run report of projects
   on the fallback. [T]
3. The cost of a project is never counted twice (project cost plus technology cost). [T]

**Rationale and sources.** Nuclear new build pays the full technology cost today (owned by
PP and SC).

**Depends on.** Research check: costs per project for APG NEP 2025 and an unredacted LFiP 2024, done before implementation.

**Benefit / effort.** Medium: corrects the system cost of projects with known costs. Medium: cost
column, fallback flag and project cost research.

### F-TC-01-REQ-04 — A scenario cost overlay file varies costs per scenario

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-SN-07-REQ-01](scenarios.md#f-sn-07-req-01--several-scenarios-in-one-run) |

**User story.** As an AGGM modeller, I want a scenario to name its own cost overlay file, so
that cost sensitivities run as scenarios of one run and every changed value stays visible.

**Description.** A scenario may name one cost overlay file in the format of the cost files.
Its records have the highest precedence in the overlay order
([F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology)), apply to all regions
([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)) and are logged. The baseline names none. TC owns the
mechanism; the values of overlay files belong to scenario building and are a candidate.

**Acceptance criteria.**
1. A scenario with an overlay file uses the overlay value for every technology, parameter and
   year the file defines, and the value of the cost files for every other record. [T]
2. Two scenarios of one run with different overlay files get different cost resources. [T]
3. Every overlay record applied is written to the log with the value it replaces. [T]
4. The baseline entry names no overlay file. [T]

**Depends on.** [F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology); [F-SN-07-REQ-01](scenarios.md#f-sn-07-req-01--several-scenarios-in-one-run).

**Benefit / effort.** Medium: cost sensitivities of capture, pipelines, storage or electrolysis run as scenarios of one run. Low: one more file at the top of the overlay order.

### F-TC-02-REQ-01 — Central and decentral heat technologies have separate cost records

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-HT-08-REQ-04](heat.md#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs) |

**User story.** As an AGGM stakeholder (management), I want large DH units and small building
units to carry their own costs, so that heat pumps, boilers and district heat compete at
realistic prices.

**Description.** Decentral units are much smaller than central ones and cost more per MW. Every
heat technology used both centrally and decentrally has a separate cost record for each variant.
The decentral heat-pump cost is the stock-weighted mix of size classes (air and ground
source) with Austrian stock weights. DH pit and tank storage costs are on a comparable basis.
HT owns the technology set; TC holds the values, including any heat-pump cost markup.

**Acceptance criteria.**
1. Every heat technology used as central and decentral variant has a separate cost record per
   variant. [T]
2. The decentral heat-pump record names the size classes and weights behind it. [I]

**Rationale and sources.** Fair-Heat and giga_TES serve as Austrian checks.

**Depends on.** Research check: heat-pump costs per size class (air and ground source; DEA,
Austrian installer data), Austrian stock weights, and a re-check of central heat-pump costs,
done before implementation. Research check: DH pit and tank storage costs on a comparable basis,
done before implementation.

**Benefit / effort.** High: decides gas boiler versus heat pump in Austria. Medium: research of
size-class costs and stock weights, then new records.

### F-TC-02-REQ-02 — Methane pyrolysis costs come from a current source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-SF-06-REQ-02](synthetic-fuels.md#f-sf-06-req-02--provenance-of-cost-and-efficiency-data) |

**User story.** As an AGGM stakeholder (management), I want methane pyrolysis to carry costs from
a current, citable source, so that its role in hydrogen supply can be defended.

**Description.** The pyrolysis records come from a chapter of the DEA renewable fuels catalogue
that DEA has since removed. A current source is researched and adopted through the gate before
MVP; until then the existing records stay, with their currency year stated. SF owns the process
and the carbon-black handling.

**Acceptance criteria.**
1. Before MVP, the methane pyrolysis records cite a source that is currently published, with
   currency year. [I]
2. The replacement passed the gate ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)). [I]

**Rationale and sources.** DEA renewable fuels catalogue page (retrieved 2026-10-30). Carbon-black
disposal and revenue stay with SF.

**Depends on.** Research check: a current source for methane pyrolysis costs, done before
implementation.

**Benefit / effort.** Medium: improves the accuracy of hydrogen supply from pyrolysis. Medium:
research of a current source and a gate pass.

### F-TC-02-REQ-03 — Electrobiofuel investment costs are reviewed

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [I] [V] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-SF-06-REQ-02](synthetic-fuels.md#f-sf-06-req-02--provenance-of-cost-and-efficiency-data), [F-TC-03](../FEATURE-MAP.md#f-tc-03) |

**User story.** As an external researcher, I want the electrobiofuel cost checked against a
study, so that synthetic fuel results do not rest on an untested derivation.

**Description.** Technology-data has no investment record for electrobiofuels; upstream derives
it from the BtL and Fischer-Tropsch records. The derived value is compared with a sourced study;
if it differs, a sourced record replaces it through the gate.

**Acceptance criteria.**
1. The derived electrobiofuel capital cost per horizon is compared with at least one sourced study
   (research check below), and the result is documented. [V]
2. A replacement, if needed, passed the gate. [I]

**Rationale and sources.** The derived value has no source of its own.

**Depends on.** Research check: a source for the electrobiofuel investment cost, done before
implementation.

**Benefit / effort.** Medium: improves the accuracy of the synthetic fuel sector. Low: one
comparison with a study and at most one new record.

### F-TC-02-REQ-04 — Retrofit costs of pipelines and storages are sourced cost records

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-GG-08-REQ-02](gasgrid.md#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity), [F-H2-08-REQ-02](h2.md#f-h2-08-req-02--repurposing-gas-storage-for-hydrogen) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the cost of converting gas pipelines and
storage to hydrogen to come from named sources, so that the timing of repurposing is credible.

**Description.** Hydrogen retrofit of methane pipelines has a per-km cost record
([F-TC-01-REQ-02](#f-tc-01-req-02--grid-infrastructure-costs-are-given-per-km)). Hydrogen retrofit of gas storage has a cost per MWh of hydrogen volume, an AGGM
estimate of the above-ground share. Both are records of the AT cost file; non-cost parameters of
the retrofit (the 0.33 volume ratio, the site list) stay in the H2 configuration
([F-H2-08-REQ-02](h2.md#f-h2-08-req-02--repurposing-gas-storage-for-hydrogen)). Today the cost files have pipeline retrofit records but no storage retrofit record.

**Acceptance criteria.**
1. Pipeline and storage retrofit costs are records of the AT cost file with source and date; an
   estimate names its organisation and is marked as an estimate. [I]
2. A retrofit is never cheaper per MW than zero: no retrofit enters at zero cost. [T]

**Depends on.** Research check: hydrogen storage retrofit costs (HyUSPRe, salt caverns), done
before implementation.

**Benefit / effort.** High: retrofit costs set the timing of Austrian hydrogen repurposing.
Medium: research of storage retrofit costs, then two records.

### F-TC-02-REQ-05 — Biomass supply costs are sourced cost records

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-TC-08](../FEATURE-MAP.md#f-tc-08), [F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost), [F-BM-01-REQ-01](biomass.md#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs) |

**User story.** As an AGGM stakeholder (management), I want each component of the biomass
supply cost to carry a sourced value, so that I can judge how cheap domestic biomass is in the
model.

**Description.** BM defines which cost components each biomass Generator carrier carries
(feedstock and, for biogas, the fermentation term) and where each component ends
([F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost)). TC holds the value of every component as a cost record with source and
currency year. Today the components are not separable: biogas costs 62.68 €/MWh, cited as "JRC
and Zappa", and solid biomass 13.78 €/MWh (technology-data v0.14.0, 2030).

**Acceptance criteria.**
1. Every cost component BM lists for solid biomass, unsustainable solid biomass, biogas,
   unsustainable biogas and bioliquids feedstock is a cost record with source and currency
   year ([F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-)). [I]
2. The marginal cost of each biomass Generator equals the sum of its component records. [T]
3. A cost difference between sustainable and unsustainable supply of the same carrier names its
   reason next to the record. [I]

**Rationale and sources.** Component values in one place make the biomass price explainable and
let the gate ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)) catch a component counted twice.

**Depends on.** [F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost) (component definitions).

**Benefit / effort.** Medium: improves the accuracy of the biomass supply price. Low: cost records
in the AT file.

### F-TC-02-REQ-06 — CO2 chain costs are sourced cost records

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-CC-05](../FEATURE-MAP.md#f-cc-05), [F-CC-05-REQ-03](co2-infrastructure.md#f-cc-05-req-03--storage-cost-is-exogenous-and-differs-only-between-onshore-and-offshore) |

**User story.** As an AGGM stakeholder (management), I want every cost of the CO2 chain to carry
a sourced value, so that I can judge what capture and storage cost in the model.

**Description.** CC defines which components the CO2 chain has. TC holds the cost of each as a
cost record with source and currency year: capture per option, conditioning, the buffer, and
storage onshore and offshore. The records are the technology-data records as they are: cement
capture as the one cost set for capture of fossil and process CO2, biomass CHP capture for
biogenic CO2, CO2 liquefaction for conditioning and the CO2 storage tank for the buffer.
technology-data has no storage cost; its record carries the PyPSA-Eur default of 30 €/t for
onshore and offshore alike. A scenario varies a value through the cost overlay file
([F-TC-01-REQ-04](#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario)).

**Acceptance criteria.**
1. Capture per option, conditioning, buffer, onshore storage and offshore storage each have a
   cost record with source and currency year ([F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-)). [I]
2. The cost of every CO2 chain component in the network equals its record. [T]
3. No configuration key outside the cost files sets a storage cost. [T]

**Benefit / effort.** High: the storage and capture costs decide how much CO2 is captured. Low:
existing technology-data records and one storage record in the AT file.

### F-TC-05-REQ-01 — Distribution-grid costs match a ground truth for gas and electricity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] [V] | [F-TC-05](../FEATURE-MAP.md#f-tc-05), [F-GG-09-REQ-02](gasgrid.md#f-gg-09-req-02--distribution-grid-costs-and-their-allocation), EG, [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want the costs of the gas and electricity
distribution grids at their real level and in an evidence-based ratio, so that gas heating and
electric heating carry fair grid costs.

**Description.** [F-TC-05](../FEATURE-MAP.md#f-tc-05) supplies the ground truth for the level of Austrian distribution-grid
costs: for gas the AGGM ONE100 study, once its data-use rights are cleared; for electricity a sourced Austrian reference. Three ratios serve as checks:
low-pressure gas versus low-voltage electricity (per km or per MW, per NUTS3 where possible),
electricity distribution versus transmission, and gas distribution versus transmission. GG and EG
own the network representation and the cost allocation; electricity distribution investment
costs are not differentiated per NUTS3 region ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)).

**Acceptance criteria.**
1. The Austrian gas distribution-grid cost level in the base year is compared with ONE100 within
   the VC tolerance ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
2. The Austrian electricity distribution-grid cost level is compared with the sourced reference
   of the research check below. [V]
3. The ratios low pressure / low voltage and distribution / transmission (electricity and gas) are
   reported and compared with the source of the research check below. [V]
4. Every run reports the capacity, expansion and annual cost of the Austrian electricity
   distribution grid per horizon, without pass or fail. [M]

**Rationale and sources.** ONE100 is the gas ground truth; the ratios serve as checks for gas and
electricity. No public source for the ratios was found (retrieved 2026-10-30).

**Depends on.** Research check: AGGM ONE100 low-pressure grid data and its data-use rights, done
before implementation. Research check: any source for the ratios low pressure / low voltage and
distribution / transmission, done before implementation. Research check: the E-Control cost base
per grid level (regulated asset base, distribution vs transmission), done before implementation.

**Benefit / effort.** High: grid cost decides gas boiler versus heat pump in Austria. High: ONE100
data work and research of the electricity reference and the ratios.

### F-TC-06-REQ-01 — The base cost dataset is pinned to an exact version

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08) |

**User story.** As an external researcher, I want to know which version of the cost data a run
used, so that I can reproduce its results.

**Description.** The technology-data version is pinned to an exact release (v0.15.0 or later,
[F-TC-06](../FEATURE-MAP.md#f-tc-06)), not to "latest". A version bump is a cost change and passes the gate with the diff of
all changed values ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)). The solved network records the resolved version and the
cost files used.

**Acceptance criteria.**
1. The dataset registry names one exact technology-data version, v0.15.0 or later. [T]
2. The metadata of every solved network names the technology-data version and every custom cost
   file used, in overlay order. [T]

**Rationale and sources.** technology-data v0.15.0 release notes (retrieved 2026-10-30).

**Benefit / effort.** Medium: pinning guards against a silent change of the base cost values. Low: one registry entry and
metadata fields.

### F-TC-06-REQ-02 — All cost records are on 2025 €

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-SF-06-REQ-02](synthetic-fuels.md#f-sf-06-req-02--provenance-of-cost-and-efficiency-data), [F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost), [F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route) |

**User story.** As an external researcher, I want every cost value in one currency year, so that
technologies from different sources compete on equal terms.

**Description.** All cost records (technology-data, the PyPSA-DE and AT custom costs, fuel and
green import prices) and the exogenous CO2 price are in 2025 €. A record kept in another currency year is converted in the
workflow:

- EUR of a past year (up to the latest year Eurostat has published, 2026 included once it is
  out): compounded with the annual rates of Eurostat HICP `prc_hicp_aind`, row European Economic
  Area, the method of technology-data.
- A currency year after the latest published HICP year: taken as 2025 €.
- USD: converted at the exchange rate of the record's currency year, then compounded with HICP
  EEA.

Every cost file declares its currency year in the configuration, and a record may state its own;
the record wins. A monetary record with neither fails the build.

The documentation tells users to convert future cost entries to 2025 €.

**Acceptance criteria.**
1. A test record in EUR of a past year is converted with the HICP EEA rates; a record in USD is
   converted at its year's exchange rate and then with HICP EEA. [T]
2. No cost record enters the network in a currency year other than 2025. [T]
3. A monetary record without its own currency year takes the year declared for its file; without
   either the workflow stops with an error naming the record. [T]

**Rationale and sources.** Eurostat HICP `prc_hicp_aind` and technology-data
`adjust_for_inflation` (retrieved 2026-10-30). The PyPSA-DE records use several methods today (a
flat 25 % deflation, "CPI=1.2"), and several state EUR2020 in the unit; read as 2025 € they would be about
20 % too low.

**Depends on.** Research check: the currency year of each PyPSA-DE and AT custom cost file and of
the records that deviate from it, done before implementation.

**Benefit / effort.** High: mixed currency years bias every comparison. Medium: a currency-year
field and one conversion step.

### F-TC-09-REQ-01 — Fuel prices per horizon are sourced, with domestic production and imports priced separately

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [I] [T] | [F-TC-09](../FEATURE-MAP.md#f-tc-09), [F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route) |

**User story.** As an AGGM stakeholder (management), I want fossil fuel prices to come from a
named outlook, so that gas demand in each horizon rests on a defensible price.

**Description.** The fuel prices of gas, oil, coal, lignite and uranium per horizon come from named
outlooks in 2025 €. They are records of the cost files, and a scenario varies
them through the cost overlay file ([F-TC-01-REQ-04](#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario)). There is no separate import price
for fossil fuels. The gas price stays split by source: domestic production, pipeline imports and
LNG carry the one gas fuel price times a factor each, which GG owns ([F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route)). The outlook is the
EC 2025 recommended parameters for GHG projections (€2024, converted to 2025 € by
[F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-)), also used in the TYNDP 2026 draft scenarios and the Umweltbundesamt WEM 2025 projection:
gas 33.1 / 37.4 / 35.3 €/MWh in 2030 / 2040 / 2050. The EC parameters hold no lignite and uranium
prices; these two come from the TYNDP 2026 scenarios. The price of fossil methanol
([F-SF-02-REQ-03](synthetic-fuels.md#f-sf-02-req-03--fossil-methanol-is-an-eu-wide-supply)) has its own source, which SF names. The 2025 value is the realised 2025 annual
mean of the World Bank Commodity Markets data (Pink Sheet). The PyPSA-DE (Ariadne) records stay
until this is implemented; they are not a target.

**Acceptance criteria.**
1. Every gas, oil and coal price from 2030 on comes from the EC 2025 recommended parameters, and the
   2025 price from the realised 2025 annual mean; lignite and uranium prices come from TYNDP 2026; each names its source and
   currency year. [I]
2. Domestic gas production and gas imports carry separate prices in every horizon. [T]
3. Every gas supply price equals the gas fuel price of the horizon times the factor of its
   source; no configuration key outside the cost files sets a fossil fuel price. [T]

**Rationale and sources.** The EC parameters are the common basis of the TYNDP 2026 scenarios and
the Austrian WEM 2025 projection; a realised mean is the best estimate for the base year (see
*Main sources*).

**Depends on.** Research check: the primary EC file of recommended parameters for GHG projections
2025, done before implementation.

**Benefit / effort.** High: the fuel price sets Austrian fossil gas demand, mostly in 2025 and
2030. Low: enter the chosen outlook per carrier and horizon.

### F-TC-09-REQ-02 — Green import prices follow common rules; the commodity domains set the values

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [I] [T] | [F-TC-09](../FEATURE-MAP.md#f-tc-09), [F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices), [F-SF-08-REQ-02](synthetic-fuels.md#f-sf-08-req-02--sourced-import-prices-and-the-effective-price) |

**User story.** As an external researcher, I want all green import prices handled the same way, so
that imports of different carriers compete on comparable terms.

**Description.** Green import prices are those of hydrogen, which H2 owns, and of synthetic oil,
methanol and synthetic methane, which SF owns; volumes and corridors stay with those domains.
Fossil fuels are not part of them ([F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately)). TC owns the rules every green import
price follows: the prices sit in one dedicated
configuration section; each value names its source and currency year; values are in 2025 €
([F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-)); changes pass the gate ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)). Today the upstream import prices (H2 74,
NH3 97, methanol 121, gas 122, oil 125 €/MWh) have no documented source.

**Acceptance criteria.**
1. All green import prices are set in one configuration section. [T]
2. Every green import price per carrier and horizon names its source and currency year. [I]
3. Each commodity domain file states which green import prices it owns. [I]

**Rationale and sources.** Commodity domains own the values, TC owns the rules.

**Benefit / effort.** Low: the rules make green import prices traceable; the values belong to the
commodity domains. Low: one configuration section and source notes.

### F-TC-09-REQ-03 — No supply or import enters without a price

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-TC-09](../FEATURE-MAP.md#f-tc-09), [F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices) |

**User story.** As an AGGM stakeholder (management), I want no energy to enter the model for
free by accident, so that import dependence and prices are not distorted by missing data.

**Description.** A supply or import without a price fails the run. A price of zero is allowed
only as an explicit, sourced value. Named exception: H2 allows no zero price for its import
bands ([F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices)). This covers the TYNDP hydrogen import data, the fuel supply
generators and every other generator or import link that brings energy from outside the model.
Today missing TYNDP prices are filled with 0 €/MWh (`clean_tyndp_h2_imports.py`).

**Acceptance criteria.**
1. A supply or import record with a missing price stops the workflow with an error naming the
   record. [T]
2. Every supply or import with a zero price names the source of that zero. [I]

**Rationale and sources.** The upstream 74 €/MWh backstop is closed by H2
([F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices)).

**Benefit / effort.** High: free supply distorts imports and every price. Low: one check that fails the run.

### F-TC-10-REQ-01 — In the base year Austrian capacity is exogenous

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-10](../FEATURE-MAP.md#f-tc-10), [F-TC-13-REQ-01](#f-tc-13-req-01--first-appearance-years-per-technology-with-source), [F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective), [F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year), [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays), [F-SF-05-REQ-01](synthetic-fuels.md#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones), [F-CC-07-REQ-01](co2-infrastructure.md#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input), [F-HT-04-REQ-02](heat.md#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs), [F-HT-09-REQ-01](heat.md#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) |

**User story.** As an AGGM modeller, I want the base year to show the real system and nothing
the optimiser invented, so that later horizons start from reality.

**Description.** In the base year (2025) no Austrian asset is extendable. Every Austrian
base-year capacity comes from statistics, registers or projects and covers demand without slack; a
gap is a calibration error ([F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year)). Outside Austria and Germany the base
year may expand from the existing fleet up to the upper TYNDP corridor of the first TYNDP year; where
the existing fleet is already larger, it stays and does not expand
([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)); Germany keeps the PyPSA-DE limits of the base year. Every base-year expansion
is reported. In no country does a technology get new capacity before its first year in the
first-appearance list ([F-TC-13-REQ-01](#f-tc-13-req-01--first-appearance-years-per-technology-with-source)). Bookkeeping links that only carry demand to its load
(fuel-to-demand links, heat vents) are not assets and stay free. Costs steer
endogenous buildout from the second horizon on. SC applies the base-year ceiling. VC owns the check of
the Austrian rule ([F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year)) and runs the counterfactual comparison that reviews the rule
outside Austria ([F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays)).

Named exceptions to this rule:

- Electricity distribution grid: no statistic of its capacity is used, so the base-year
  optimisation sizes it at its normal cost, in every country. The result counts as existing grid: reports show it as
  existing capacity without investment cost, and from 2030 on only additions pay their annuity.
  The Austrian gas distribution grid is fixed in the base year
  ([F-GG-09-REQ-03](gasgrid.md#f-gg-09-req-03--distribution-grid-vintages-and-decommissioning)).
- Synthetic fuels: technologies of [F-SF-05-REQ-01](synthetic-fuels.md#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) get no new base-year capacity in any country,
  also outside Austria ([F-SF-05-REQ-01](synthetic-fuels.md#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) crit 1).
- Carbon capture: every capture option stays at its sourced existing capacity in the base year in
  every country, also outside Austria ([F-CC-07-REQ-01](co2-infrastructure.md#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input) crit 1).
- Heat: Austrian decentral heating may add the sourced 2025 additions ([F-HT-04-REQ-02](heat.md#f-ht-04-req-02--the-base-year-is-calibrated-by-fixed-vintages-never-by-costs) crit 1),
  and Austrian DH may add sourced 2025 projects ([F-HT-09-REQ-01](heat.md#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025) crit 2).

**Acceptance criteria.**
1. Outside Austria and Germany, base-year capacity per country and technology stays at or above
   the existing fleet and at or below the larger of the existing fleet and the upper corridor of the
   first TYNDP year. [T]
2. No technology gets new base-year capacity before its first year in the first-appearance list
   ([F-TC-13-REQ-01](#f-tc-13-req-01--first-appearance-years-per-technology-with-source) crit 2). [T]
3. The electricity distribution grid built in the base year appears in the reports as existing
   capacity without investment cost, and from 2030 on only capacity above it adds capital cost to the
   objective. [T]

**Rationale and sources.** The existing fleet outside Austria comes from generic pipelines with
gaps (technologies without any existing-capacity source), and the team calibrates only Austria.
The rule is reviewed after the counterfactual run of [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays).

**Benefit / effort.** High: base-year investment distorts every later horizon. Medium: bounds per
country and the distribution-grid exception.

### F-TC-10-REQ-02 — One cost convention for existing and new assets

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-TC-10](../FEATURE-MAP.md#f-tc-10), [F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective), [F-HY-01-REQ-03](hydropower.md#f-hy-01-req-03--electric-side-sizing-convention), [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM stakeholder (management), I want reported system costs to separate
what was already built from what a scenario adds, so that scenario cost comparisons are credible.

**Description.** SC ensures that existing capacity pays no new-build annuity in the objective
([F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective)). TC fixes the cost convention behind the reported costs. In the objective only
additions pay their annuity, in their build horizon. The reported cost of a horizon holds the
annuities of all assets alive in that horizon, split into sunk (existing or built in an earlier
horizon) and new, plus the FOM of existing assets. An FID project counts as new in its commissioning
horizon, for grids and all other technologies alike, although the optimiser has no choice about it. Its cost is the published
project cost, or else the cost file value of its commissioning year. Austrian system cost is
the sum of three parts per horizon, each also reported on its own:
- the cost of Austrian assets: the PyPSA statistic `system_cost` (capital cost, fixed and variable
  operating cost) of every asset in Austria; cross-border transmission of every carrier counts at 50 %;
- fuels taken from buses that all countries share (oil, coal and others), at the hourly price of
  that bus; PyPSA books the purchase at the shared bus, not at the plant that burns the fuel;
- net imports of every energy carrier traded between regions (electricity, methane, hydrogen and
  others), hour by hour at the average of the prices on both sides of the border, so that Austria
  bears half of a price difference, as it bears half of the cross-border assets.

Sectoral cost comparisons ([F-TC-12-REQ-01](#f-tc-12-req-01--a-per-sector-cost-comparison-explains-the-investment-decisions)) use the same
convention. The electricity distribution grid of the base year is the one existing asset without a
reported investment cost ([F-TC-10-REQ-01](#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)).

**Acceptance criteria.**
1. Reported system cost per horizon holds the annuities of every asset alive in the horizon except
   the base-year electricity distribution grid, split into sunk and new. [M]
2. Fixed operation and maintenance cost of existing assets is reported per horizon. [M]
3. Austrian system cost and its three parts are in the statistics store per horizon. On a small
   test network with two regions, a shared fuel bus and one border line, each part equals the value
   calculated by hand. [T]
4. The annuity of every FID project is in the reported new cost of its commissioning horizon and not in the
   objective. [T]

**Rationale and sources.** SC owns the objective mechanism ([F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective)). Annuities of all
assets alive keep the reported cost of a horizon comparable between scenarios; the split shows
what a scenario adds.

**Benefit / effort.** High: Austrian system cost per horizon depends on it. Medium: the split
into sunk and new and the valuation of fuels and net imports.

### F-TC-10-REQ-03 — Annuities use sourced discount rates and one lifetime

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-TC-10](../FEATURE-MAP.md#f-tc-10) |

**User story.** As an external researcher, I want to know how investment costs become annual
costs, so that I can compare PyPSA-AT costs with other studies.

**Description.** All technologies use one discount rate of 7 %. Cost files may set a different rate
only with a named source and reason. One technical
lifetime per technology sets the annuity period and, unless a domain states another rule, the
retirement of the asset. The other retirement rules are: a sourced retirement date ([F-PP-10-REQ-03](powerplants.md#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies)),
the end of support of bioenergy CHPs ([F-BM-04-REQ-04](biomass.md#f-bm-04-req-04--existing-plants-retire-when-their-support-ends)), the PEMMDB fleet
outside Austria and Germany ([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)), transmission pipelines that are never
decommissioned ([F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year)) and Austrian hydro plants that do not retire ([F-HY-08-REQ-01](hydropower.md#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor)
criterion 6). TC also
supplies the lifetime per technology for the years before the base year and any lifetime
extension, which PP applies to existing vintages and the fleet ([F-PP-10-REQ-05](powerplants.md#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year)).

**Acceptance criteria.**
1. Each technology's discount rate and lifetime are documented with their source. [I]
2. A test shows that the capital cost equals the annuity of the investment over the technical
   lifetime at the technology's rate, plus FOM. [T]

**Rationale and sources.** The social discount rate acts only in perfect foresight, which
PyPSA-AT does not support (*Non-goals*). The model minimises total system cost; a lower rate for
some technologies would favour them over their competitors like a hidden subsidy. 7 % is the
PyPSA-Eur default. The PyPSA-DE and AT cost files repeat it for the technologies that
technology-data lists at 4 % (old PyPSA cost assumptions).

**Benefit / effort.** Medium: the test guards today's annuity calculation, and the sources make it traceable. Low: source notes and
one test.

### F-TC-10-REQ-04 — Every asset keeps the cost attributes of its build year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-TC-10](../FEATURE-MAP.md#f-tc-10), [F-PP-10-REQ-05](powerplants.md#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year) |

**User story.** As an AGGM modeller, I want an asset to keep the efficiency and costs of the year it was
built, so that an existing gas plant does not run with the efficiency of a plant built in 2050.

**Description.** Efficiency, lifetime, investment, fixed and variable operating cost of an asset come from
the cost data of its build year and stay the same in every later horizon. Assets built before the first
cost year (2025) take the values of that year; measured plant data and the lifetimes of
[F-PP-10-REQ-05](powerplants.md#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year) take precedence. Steps that run once for all horizons follow the same rule.
Fuel and CO2 prices are not attributes of the asset and follow the horizon. One cost year for all
horizons (`costs.year`) is allowed only in a named sensitivity.

**Acceptance criteria.**
1. An asset built in an earlier horizon has the same efficiency and operating cost in every later
   horizon. [T]
2. An asset built before the first cost year has that year's values unless plant data give others. [T]
3. No step applies the costs of the last planning horizon to existing assets. [T]
4. A run with a fixed cost year fails unless its scenario is a named sensitivity. [T]

**Rationale and sources.** Today the AT steps without a horizon read the costs of the last planning horizon
(`at_cost_year`, `rules/pypsa-at/build_electricity.smk:457`). A gas CCGT has 57 % efficiency in 2025 and 60 % in
2050 (technology-data v0.14.0).

**Benefit / effort.** Medium: correct fuel use of the existing fleet. Low: the cost year of three rules and
one test.

### F-TC-12-REQ-01 — A per-sector cost comparison explains the investment decisions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [D] | [F-TC-12](../FEATURE-MAP.md#f-tc-12), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-TC-10-REQ-02](#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) |

**User story.** As an AGGM stakeholder (management), I want a merit-order-like comparison of the
technologies of each sector, so that I understand why the model builds one technology rather than
another.

**Description.** Per sector (electricity generation, electricity storage, central heat,
decentral heat, methane, hydrogen, synthetic fuels, CO2) and horizon, the comparison shows for
every technology the model can build: annualised capital cost per unit of output, marginal cost,
efficiency, lifetime, a levelised cost at a stated utilisation, and the capacity the model built.
It uses the cost convention of [F-TC-10-REQ-02](#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets). TC defines the content; the statistics store of WF
(§7.5) carries it ([F-WF-16](../FEATURE-MAP.md#f-wf-16)).

**Acceptance criteria.**
1. For a solved run, the statistics store holds per sector and horizon the quantities listed
   above for every buildable technology. [D]

**Benefit / effort.** Medium: reports the per-sector costs that explain Austrian investment decisions, without changing them.
Medium: new store tables.

### F-TC-13-REQ-01 — First-appearance years per technology with source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-TC-13](../FEATURE-MAP.md#f-tc-13), [F-SF-06-REQ-01](synthetic-fuels.md#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity), [F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year), [F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria), [F-TR-05](../FEATURE-MAP.md#f-tr-05), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-H2-07-REQ-03](h2.md#f-h2-07-req-03--new-hydrogen-connections-only-after-the-last-restricted-year), [F-H2-08-REQ-01](h2.md#f-h2-08-req-01--underground-storage-sites-and-potentials), [F-H2-09-REQ-01](h2.md#f-h2-09-req-01--endogenous-hydrogen-power-plants), [F-CC-02](../FEATURE-MAP.md#f-cc-02) |

**User story.** As an AGGM stakeholder (management), I want no technology to appear before a
justified year, so that early horizons do not rely on plants that cannot exist yet.

**Description.** One list (`first_technology_occurrence`) holds, per technology, its first year
for new capacity, the source and the owning domain. A scenario may override a year. The list
applies to new capacity only; existing (brownfield) capacity of any country is never removed by
it. The years come from the owning domains; TC owns the list and its rules as a per-technology
parameter. Every technology without a real 2025 fleet in Europe has a first year after 2025,
set by its owning domain: hydrogen pipelines, hydrogen storage and fuel cells by H2, CO2
pipelines by CC, methanation by SF. A technology that is switched off needs no entry.

**Acceptance criteria.**
1. Every entry names technology, year, source and owning domain. [I]
2. Before its first year a listed technology has no new capacity in any country. [T]
3. Existing capacity of a listed technology before its first year is unchanged. [T]
4. A scenario override of one year changes only that technology. [T]

**Rationale and sources.** Years already given: SF technologies ([F-SF-06-REQ-01](synthetic-fuels.md#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity); 2030 where
no source says otherwise), direct air capture ([F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria)), BioSNG and biomass-to-hydrogen
([F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)), hydrogen pipelines, storage and fuel cells (2030, H2); DH water pits 2035 in
every country unless a project in the SC register says earlier ([F-HT-09](../FEATURE-MAP.md#f-ht-09)); vehicle-to-grid
needs no year while it is off.

**Benefit / effort.** Medium: technologies built before they can exist distort Austrian 2025 and
2030 results; the size is not quantified. Low: the list exists; the brownfield rule is new.

### F-TC-14-REQ-01 — Austrian plants with limited flexibility are committable with sourced parameters

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-TC-14](../FEATURE-MAP.md#f-tc-14), [F-TC-08-REQ-01](#f-tc-08-req-01--every-cost-value-is-traceable-to-a-named-source), [F-CC-07-REQ-02](co2-infrastructure.md#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported), [F-OT-03-REQ-01](opentyndp.md#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) |

**User story.** As an AGGM modeller, I want Austrian electrolysers, synthesis plants, thermal
power plants, CHPs and capture routes to respect their minimum stable load, start-up cost and
ramp rates, so that their dispatch, and the flexibility the rest of the system has to provide,
are realistic.

**Description.** TC holds one unit-commitment table. Per technology it gives the minimum stable
load (share of capacity), the start-up cost (€ per MW started) and the ramp limits up and down
(share of capacity per hour), each with its source. The table covers electrolysis,
methanation, methanolisation, Fischer-Tropsch, thermal power plants (nuclear, coal, lignite,
CCGT, OCGT, oil), CHPs (gas, biomass, biogas, waste) and capture routes, whose limits are no
faster than those of the same route without capture. In Austria, every unit of a listed
technology with fixed capacity (the existing fleet and all capacity carried over from earlier
horizons) is committable under PyPSA's linearised unit commitment: it can switch off fully or
in part, runs the committed share at least at its minimum stable load, pays its start-up cost and ramps within its
limits. Hourly ramp limits are converted to the snapshot length. Capacity built in the current
horizon is extendable and has no unit-commitment limits; new synthesis plants keep the upstream
must-run minimum load in their build horizon. Outside Austria nothing changes;
European thermal plants keep the TYNDP must-run of
[F-OT-03-REQ-01](opentyndp.md#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet).
A feature toggle switches the requirement off.

**Acceptance criteria.**
1. Every row of the unit-commitment table names technology, minimum stable load, start-up cost,
   ramp limits and the source of each value. [I]
2. Every Austrian unit of a listed technology with fixed capacity is committable, except the constant
   share of biogas CHPs ([F-BM-04-REQ-03](biomass.md#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum)); no extendable
   unit and no unit outside Austria is. New Austrian methanation, methanolisation and
   Fischer-Tropsch capacity keeps the upstream must-run minimum load in its build horizon. [T]
3. In every snapshot the output of a committable unit lies between its minimum stable load and its
   available capacity, each times the share of the unit that is committed (0 to 1). [T]
4. Between two snapshots a running committable unit changes its output by at most its hourly
   ramp limit times the snapshot length in hours, capped at 100 % of its capacity. [T]
5. With the toggle off, no Austrian unit is committable. [T]
6. At 3H the solve time per horizon with the toggle on is at most 10 % above the same run with
   the toggle off; the benchmark record reports both. [M]

**Rationale and sources.** Electrolysers cannot shut down and restart, or ramp up from cold,
at no cost; synthesis plants need stable operation; thermal plants have minimum loads and
start-up costs. At 3H the hourly ramp rates of electrolysers and gas turbines rarely bind;
minimum stable load and start-up cost are what limit cycling. Upstream represents minimum load
only as a plain `p_min_pu` (`min_part_load_electrolysis` 0, methanation and methanolisation 0.3,
Fischer-Tropsch 0.5, PyPSA-DE 0), which is a must-run once built, and its
`data/unit_commitment.csv` (OCGT, CCGT, coal, lignite, nuclear) is switched off
(`conventional.unit_commitment: false`). PyPSA 1.4 linearised unit commitment is effective only
for units with fixed capacity: for extendable units it uses a big-M formulation whose continuous
status barely constrains the output (`pypsa/optimization/constraints.py`). Values: Danish Energy
Agency technology catalogues; upstream `unit_commitment.csv` for the thermal technologies it
covers; IEAGHG 2012/06 for capture.

**Benefit / effort.** Medium: realistic cycling of the Austrian electrolysis, synthesis and
thermal fleet and the flexibility it leaves to the rest of the system; the size is not
quantified. High: sourced table for many technologies, committable assignment in Austria,
tests and solve-time measurements at 3H, likely with tuning to stay within the cap.

## Relevant related domains and requirements

| Item | Owner | TC role |
|---|---|---|
| Cost components of biomass carriers | BM §4.12 ([F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost)) | holds the values and source records ([F-TC-02-REQ-05](#f-tc-02-req-05--biomass-supply-costs-are-sourced-cost-records)) |
| Biogas feedstock and fermenter operating cost as separate records, each counted once along the pathway | BM §4.12 ([F-BM-03-REQ-04](biomass.md#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost), [F-BM-01-REQ-01](biomass.md#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs)) | holds the values |
| Powerplant project costs; nuclear new build and life extension | PP §4.5, SC §4.18 ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) | fallback rule ([F-TC-01-REQ-03](#f-tc-01-req-03--projects-carry-their-own-cost-the-cost-file-is-the-flagged-fallback)) |
| Grid project costs, terrain and route factors | EG §4.2, GG §4.10 ([F-GG-11-REQ-01](gasgrid.md#f-gg-11-req-01--pipeline-build-years-and-costs)), H2 §4.11 ([F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)); CO2 and H2 terrain factors for free expansion are required by CC ([F-CC-05-REQ-02](co2-infrastructure.md#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)) and H2 ([F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)); the CO2 terrain rule is TC's ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) criterion 3); a common terrain model for all carriers is a TC candidate | global-cost rule ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)), per-km rule ([F-TC-01-REQ-02](#f-tc-01-req-02--grid-infrastructure-costs-are-given-per-km)) |
| Gas distribution grid representation (one low-pressure link per region with brownfield vintages) and allocation; the compressor link back to the regional gas bus | GG §4.10 ([F-GG-09](../FEATURE-MAP.md#f-gg-09)) | ground truth ([F-TC-05-REQ-01](#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity)) |
| Supply factors per gas source on the gas fuel price | GG §4.10 ([F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route)) | gas fuel price ([F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately)) |
| Green import prices of hydrogen and bands | H2 §4.11 ([F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices)) | price rules ([F-TC-09-REQ-02](#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values), [F-TC-09-REQ-03](#f-tc-09-req-03--no-supply-or-import-enters-without-a-price)) |
| Green import prices of synthetic fuels and their volumes | SF §4.13 ([F-SF-08](../FEATURE-MAP.md#f-sf-08)) | price rules ([F-TC-09-REQ-02](#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values)) |
| Hydrogen storage retrofit mechanism, 0.33 volume ratio and site list | H2 §4.11 ([F-H2-08-REQ-02](h2.md#f-h2-08-req-02--repurposing-gas-storage-for-hydrogen)) | holds the retrofit cost in the AT cost file ([F-TC-02-REQ-04](#f-tc-02-req-04--retrofit-costs-of-pipelines-and-storages-are-sourced-cost-records)) |
| Process and cost rows of synthetic fuels, pyrolysis carbon handling | SF §4.13 ([F-SF-06](../FEATURE-MAP.md#f-sf-06), [F-SF-01](../FEATURE-MAP.md#f-sf-01)) | values ([F-TC-02-REQ-02](#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source), [F-TC-02-REQ-03](#f-tc-02-req-03--electrobiofuel-investment-costs-are-reviewed)) |
| Heat technology set, heat-pump sizes, DH storage | HT §4.7 ([F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-HT-09](../FEATURE-MAP.md#f-ht-09)) | values ([F-TC-02-REQ-01](#f-tc-02-req-01--central-and-decentral-heat-technologies-have-separate-cost-records)) |
| CO2 prices per horizon and scope | CA §4.14 ([F-CA-03-REQ-01](carbon-accounting.md#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)) | common rules only |
| Policy incentives per technology, region and period, reported apart from technology cost | RG §4.15 (candidate) | none |
| Brownfield objective mechanism; base-year ceiling; diagnostic slack | SC §4.18 ([F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective), [F-SC-09-REQ-01](solve-constraints.md#f-sc-09-req-01--a-diagnostic-slack-is-available-and-off-by-default)) | convention and rule ([F-TC-10-REQ-01](#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-10-REQ-02](#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets)) |
| Check of the Austrian base-year rule; counterfactual run outside Austria | VC §9 ([F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year), [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays)) | rule and named exceptions ([F-TC-10-REQ-01](#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)) |
| Cost scenarios (high/low fuel prices) | SN §6 | values per scenario |
| First years of SF, BM, CA, HT and TR technologies | SF, BM, CA, HT, TR | list and rules ([F-TC-13-REQ-01](#f-tc-13-req-01--first-appearance-years-per-technology-with-source)) |
| Minimum stable load, start-up cost and ramp limits of electrolysis (H2 §4.11), synthesis plants (SF §4.13), thermal plants and CHPs (PP §4.5, BM §4.12) and capture routes (CC §4.20, [F-CC-07-REQ-02](co2-infrastructure.md#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported)); solve time PF §10.4 | TC | table and mechanism in Austria ([F-TC-14-REQ-01](#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters)) |
| Merit-order table in the statistics store | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | content ([F-TC-12-REQ-01](#f-tc-12-req-01--a-per-sector-cost-comparison-explains-the-investment-decisions)) |
| Gate tooling and reference-run thresholds | EQ §11, VC §9 | process ([F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate)) |
| Cost dataset pinning and archiving (technology-data, DEA 2024 pyrolysis file, ONE100) | DA §5 ([F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)) | names datasets |
| Solved-network provenance | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | names cost inputs ([F-TC-06-REQ-01](#f-tc-06-req-01--the-base-cost-dataset-is-pinned-to-an-exact-version)) |
| Recording whether cost noise was active and its seed in the benchmark record; no separate degeneracy check | PF §10.4 ([F-PF-01-REQ-02](performance.md#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration)) | owns the noise ([F-TC-11-REQ-01](#f-tc-11-req-01--marginal-cost-noise-is-applied-once-per-asset)) |

## Non-goals

- **Technology costs that differ by country or region, including electricity distribution grid
  investment costs per Austrian NUTS3 region and cost changes for Austria alone**, except
  the cases in the table of [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global). Reason: technology costs are global market
  prices that differ little within the EU; regional values would complicate evaluations, and a
  change for Austria applies to the EU ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)).
- **Cost values in the corridor register.** Reason: the register holds bounds only;
  costs come from the cost files ([F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology)).
- **Progressive (piecewise-linear) costs in the MVP ([F-TC-04](../FEATURE-MAP.md#f-tc-04)).** Reason: [F-TC-04](../FEATURE-MAP.md#f-tc-04) is a candidate
  after the MVP, starting with methane LNG and pipeline imports.
- **Endogenous learning curves in the MVP.** Reason: cost paths are exogenous per horizon; PyPSA
  has no released implementation.
- **The social discount rate.** Reason: it acts only in perfect foresight, which PyPSA-AT does not
  support ([F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)).
- **Separate economic and technical lifetimes.** Reason: one technical lifetime sets annuity and
  retirement ([F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)).
- **Policy incentives in TC.** Reason: they are a regulatory candidate (RG).
- **Minimum up and down times, and unit commitment outside Austria.** Reason: at 3H minimum
  stable load and start-up cost limit cycling; outside Austria the TYNDP must-run applies
  ([F-TC-14-REQ-01](#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters)).
- **CO2 price values.** Reason: CA owns them ([F-CA-03-REQ-01](carbon-accounting.md#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)).

## Known shortcomings

- **CO2 pipelines carry no terrain factor yet.** Until the terrain source of
  [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) criterion 3 exists, Alpine CO2 pipelines cost as much per km as lowland ones
  (`co2_network_cost_factor: 1`), so CO2 corridors through the Alps are too cheap. A sourced
  terrain rule removes it.

- **The country price level covers the whole pipeline cost.** Steel pipes and compressors trade at
  similar prices in every country, so applying the price level of civil engineering works to the
  full cost per km overstates the differences between countries
  ([F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global)). A sourced split into works and equipment removes it.

- **The base-year size of the electricity distribution grid is a model result.** No statistic of
  the existing grid capacity is used: the 2025 optimisation sizes the grid to its peak load, and
  that size counts as existing grid, reported without investment cost. Only additions from 2030 on
  are new investment cost. The reserve of the real grid is missing, so additions from 2030 on may
  come out too high ([F-TC-10-REQ-01](#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-05-REQ-01](#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity)). Calibration against
  existing distribution capacity removes it.

- **New capacity has no unit-commitment limits.** Capacity built in the current horizon is
  extendable and runs free ([F-TC-14-REQ-01](#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters)); its limits apply from
  the next horizon. Electrolysers built in a horizon therefore cycle more in that horizon than
  real plants can, and new synthesis plants run as must-run instead of switching off. A linear committed-capacity formulation would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Progressive (piecewise-linear) costs for methane LNG and pipeline imports, capacity basis, sourced steps ([F-TC-04](../FEATURE-MAP.md#f-tc-04)) | TC domain | TC / GG |
| Endogenous learning curves, once PyPSA releases them | TC domain | TC |
| Values of scenario cost overlay files for what-if studies (mechanism: [F-TC-01-REQ-04](#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario)) | TC domain | SN |
| Austrian or capture-specific CO2 chain costs: capture cost per source type, separate onshore and offshore storage costs (CO2Netz, CaCTUS) | TC domain | TC / CC |
| A common terrain model for all carriers (electricity included) for the cost of free grid expansion after the last restricted year | SC domain | TC / EG / SC |
| Distribution-grid assets from Open Infrastructure Map / OpenStreetMap (ODbL) | TC domain | EG / GG |
| Maintenance cost of the electricity distribution grid by vintage and lifetime; existing distribution capacity per NUTS3 | TC domain | EG / TC |
| Renewal and retrofit cost tied to the age of existing infrastructure | TC domain | TC |
| Heat-pump size classes as separate technologies; cost markup for old urban multi-apartment buildings | HT domain | HT (size classes) / TC (markup) |
| Unit-commitment limits for new (extendable) capacity through a linear committed-capacity formulation | TC domain | TC / SC |
| Endogenous lifetime extension at a cost below new build (costs found only for nuclear) | PP domain | TC (PP applies it to the fleet) |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| PyPSA technology-data v0.15.0 (9 Jun 2026), release notes, https://technology-data.readthedocs.io/en/latest/release_notes.html. Currency year 2025 (`eur_year: 2025`); converts with the annual rates of Eurostat HICP `prc_hicp_aind`, row European Economic Area, compounded from the source currency year (`adjust_for_inflation`). Based mainly on the DEA catalogues, plus NREL ATB, ICCT, JRC, the European Hydrogen Backbone (2021), DIW (hydro) and others. No methane pyrolysis | [F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology), [F-TC-01-REQ-02](#f-tc-01-req-02--grid-infrastructure-costs-are-given-per-km), [F-TC-06-REQ-01](#f-tc-06-req-01--the-base-cost-dataset-is-pinned-to-an-exact-version), [F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-), [F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime) | 2026-10-30 |
| Danish Energy Agency technology catalogues, https://ens.dk/en/analyses-and-statistics: generation and district heating (updated Aug 2026), individual heating plants (Apr 2026), renewable fuels (the methane pyrolysis chapter was removed in Feb 2026), energy storage, transport of energy. The pages state neither price year nor terms of use | [F-TC-02-REQ-02](#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source), [F-TC-03-REQ-01](#f-tc-03-req-01--every-cost-change-passes-the-cost-update-gate), [F-TC-08-REQ-01](#f-tc-08-req-01--every-cost-value-is-traceable-to-a-named-source) | 2026-10-30 |
| PyPSA-DE custom cost files, `data/pypsa-de/custom_costs_de.csv` (EUR2025, PyPSA-DE `dfd0a3c25`), https://github.com/PyPSA/pypsa-de: NEP 2023 grid costs, Ariadne fuel prices, KWW Halle *Technikkatalog Wärmeplanung* 08-2026 v1.1 (decentral heating), Fraunhofer ISE (renewables), decentral discount rates of 7 % (heat, biomass boilers, rooftop PV, home batteries) | [F-TC-01-REQ-01](#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology), [F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-), [F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately), [F-TC-10-REQ-03](#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime) | 2026-10-30 |
| PyPSA v1.3.0 release notes (19 Aug 2026), https://docs.pypsa.org/latest/release-notes/: piecewise-linear capital and marginal costs. Endogenous learning is on the roadmap (https://pypsa.org/roadmap) without a version; PyPSA issue #1599 is open | *Non-goals* (progressive costs, learning curves) | 2026-10-30 |
| Eurostat HICP `prc_hicp_aind`, https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_aind/default/table?lang=en | [F-TC-06-REQ-02](#f-tc-06-req-02--all-cost-records-are-on-2025-) | 2026-10-30 |
| ACER Unit Investment Cost Indicators 2026, https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Unit-Investment-Cost-Indicators.pdf: electricity lines and substations, repurposed hydrogen pipelines; terrain type typically increases unit investment costs by a factor of 2 | [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) | 2026-10-30 |
| AGGM KNEP 2024, https://www.aggm.at/fileadmin/AGGM/Bilder-Dokumente/Gasnetz/Netzplanung/KNEP/2024/KNEP24_A1_241028.pdf: investment per project category in M€; hydrogen projects carry no costs. AGGM LFiP 2024 (redacted): project list with operator cost estimates. AGGM H2 Roadmap 2025: no cost figures | [F-TC-01-REQ-03](#f-tc-01-req-03--projects-carry-their-own-cost-the-cost-file-is-the-flagged-fallback), [F-TC-03-REQ-02](#f-tc-03-req-02--before-mvp-humans-review-the-costs-of-every-sector-and-technology) | 2026-10-30 |
| APG Netzentwicklungsplan 2025, https://pb1-medien.apg.at/im/dl/apg-1810222188/PA_NEP_070426_final.pdf: total investment to 2034/35; no costs per project | [F-TC-01-REQ-03](#f-tc-01-req-03--projects-carry-their-own-cost-the-cost-file-is-the-flagged-fallback) | 2026-10-30 |
| AEE INTEC giga_TES final report 2023, https://energieforschung.at/wp-content/uploads/sites/11/2023/02/860949_publishable-report-GigaTes-EN.pdf: pit and tank storage costs and the C3T cost tool | [F-TC-02-REQ-01](#f-tc-02-req-01--central-and-decentral-heat-technologies-have-separate-cost-records), [F-TC-03-REQ-02](#f-tc-03-req-02--before-mvp-humans-review-the-costs-of-every-sector-and-technology) | 2026-10-30 |
| Fair-Heat (WIFO, AIT, e-think; 2 Dec 2025), https://fair-heat.wifo.ac.at/: acquisition, operating and life-cycle costs of heating and cooling technologies | [F-TC-02-REQ-01](#f-tc-02-req-01--central-and-decentral-heat-technologies-have-separate-cost-records), [F-TC-03-REQ-02](#f-tc-03-req-02--before-mvp-humans-review-the-costs-of-every-sector-and-technology) | 2026-10-30 |
| Fuel price outlook: EC recommended parameters for GHG projections 2025 (€2024; gas 33.1 / 37.4 / 35.3 €/MWh in 2030 / 2040 / 2050) as used in the TYNDP 2026 scenarios methodology report (June 2026, https://www.entsog.eu/sites/default/files/2026-06/ENTSOs_TYNDP2026_Scenarios_Methodology_Report_260611.pdf, Table 6) and in Umweltbundesamt REP-0995 (https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0995.pdf) | [F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately) | 2026-10-30 |
| Weißenburger et al., regional hydrogen transport costs (arXiv 2505.01124; Zenodo 15308871), route cost factors for terrain and land use, used by H2 for new pipelines | [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) | 2026-10-30 |
| Eurostat `prc_ppp_ind`, price level indices (EU27_2020 = 100), category A050203 civil engineering works, 2024, https://ec.europa.eu/eurostat/databrowser/view/prc_ppp_ind: country price level of new pipelines | [F-TC-07-REQ-01](#f-tc-07-req-01--technology-costs-are-global) | 2026-12-15 |
| World Bank, Commodity Markets (Pink Sheet), annual prices (`CMO-Historical-Data-Annual.xlsx`), https://www.worldbank.org/en/research/commodity-markets: realised 2025 annual mean fuel prices | [F-TC-09-REQ-01](#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately) | 2026-12-10 |
| AGGM ONE100 study (low-pressure grid data; not public, use subject to its data licences) | [F-TC-05-REQ-01](#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity) | — |
