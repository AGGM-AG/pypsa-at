# §4.17 Open-TYNDP integration

## Requirements index

| ID | Description |
|---|---|
| [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon) | Every non-AT/DE country stays within a TYNDP capacity corridor per technology and horizon, built from its own TYNDP value on one capacity basis, for any horizon, as a named constraint with a dual. |
| [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor) | Every listed technology that PEMMDB reports gets a corridor; nuclear, hydro and the items of the separate TYNDP files follow their own paths. |
| [F-OT-01-REQ-03](#f-ot-01-req-03--tests-and-documentation-of-the-corridors) | Tests and documentation state the corridor contract that the code fulfils. |
| [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table) | One zone table maps TYNDP market nodes to model regions for every consumer. |
| [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain) | One pinned TYNDP edition and scenario per run, recorded in the metadata and handed to every consuming domain. |
| [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo) | A dedicated rule extracts the used TYNDP data; the AT Zenodo archive is the default input. |
| [F-OT-02-REQ-04](#f-ot-02-req-04--vendored-open-tyndp-code-documented) | Vendored Open-TYNDP code is used, names its source and serves retrieval and processing only. |
| [F-OT-02-REQ-05](#f-ot-02-req-05--country-scope-of-tyndp-data) | TYNDP data applies to every modelled country that has it, except Austria and Germany. |
| [F-OT-02-REQ-06](#f-ot-02-req-06--every-ot-feature-can-be-switched-off-with-a-documented-upstream-fallback) | Every OT feature can be switched off; off means the documented upstream behaviour. |
| [F-OT-03-REQ-01](#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) | The European thermal fleet runs with TYNDP must-run and availability values. |
| [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year) | From the first TYNDP year on, PEMMDB sets the fleet per country and technology outside AT/DE. |
| [F-OT-05-REQ-01](#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany) | TYNDP storage and transmission projects outside Austria and Germany enter the project register with their status. |
| [F-OT-05-REQ-02](#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) | Projects carry a realisation category; a scenario setting chooses which categories enter as fixed components. |

## Introduction

Austria's prices and flows depend on its neighbours, so the European context around Austria
must be as credible as the Austrian model itself. This domain covers the European context
around Austria: every modelled country except Austria and Germany, as far as TYNDP and PEMMDB
data set it. It answers one question: does every modelled country other than Austria and
Germany follow the TSO-reported TYNDP / PEMMDB capacity corridors, fleet, operating data,
storage and transmission projects, delivered through a lean, reproducible and traceable data
pipeline?

The base-year fleet outside Austria and Germany is PP's ([F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics)); the validation of
the European fleet (PEMMDB against powerplantmatching, a VC candidate) is VC's; the corridors
are checked after every solve by SC ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 6). This domain starts at the
first TYNDP year; in the base year it supplies only the upper corridor of the first TYNDP
year, which the base-year rule of TC ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)) uses as the ceiling of base-year
expansion.

## Non-functional Requirements

### F-OT-01-REQ-03 — Tests and documentation of the corridors

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-OT-01](../FEATURE-MAP.md#f-ot-01), EQ |

**User story.** As an external researcher, I want the corridor documentation and tests to
state what the code does, so that I can trust and reproduce the European context.

**Description.** Each corridor type has an automated test that checks both the lower and the
upper bound for every country, including jointly reported ones. The documentation names the
edition, the scenario, the technologies, the ports and the treatment of countries without
TYNDP values, and matches the code. No test is skipped or marked as expected failure because
of a toggle the code does not read.

**Acceptance criteria.**
1. For every corridor type of [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor) a test checks the lower and the upper bound for
   every country of the run, including jointly reported countries. [T]
2. The joint utility-solar constraint has its own test. [T]
3. No OT test is skipped or marked as expected failure because a configuration key is not
   read. [T]
4. The OT documentation pages name the edition, scenario, technologies, ports, countries
   without TYNDP values and the base-year treatment, and a review finds no statement that
   contradicts the code. [I]

**Depends on.** [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor).

**Benefit / effort.** Medium: tests that check both bounds for every country catch wrong or
dropped corridors. Low: tests and pages exist and need correction.

### F-OT-02-REQ-01 — TYNDP market nodes as one zone table

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-EQ-12](../FEATURE-MAP.md#f-eq-12) |

**User story.** As an AGGM modeller, I want the mapping from TYNDP market nodes to model
regions in one table, so that every TYNDP input lands on the right regions, an NTC between a
multi-node country and its neighbour applies to the right set of lines, and a border without
an NTC is impossible to overlook.

**Description.** A table maps every TYNDP market node to the set of model regions it covers.
The mapping may be created by hand. Austria (AT10 or AT35) maps to the market node AT00 and
Germany (DE5 macro-regions or DE16 NUTS1) to DE00; both are mapped only for the TYNDP data
that crosses their borders (NTCs, H2 import corridors, border projects), never for capacity
or operating data ([F-OT-02-REQ-05](#f-ot-02-req-05--country-scope-of-tyndp-data)). Italy's northern and central market nodes map to the
Italian mainland node of the run, and the other countries with several market nodes likewise. Every consumer of TYNDP data reads this table and
no other mapping: the NTC flow limits ([F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)), the interconnector projects
([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)), the PEMMDB capacity corridors ([F-OT-01](../FEATURE-MAP.md#f-ot-01)), the hydro inflows (HY) and the
hydrogen import corridors ([F-H2-01](../FEATURE-MAP.md#f-h2-01)). For the NTC, a pair of market nodes that is physically
connected in the model but has no NTC row is a build error; how the limit applies to the flows
between two region sets is EG's ([F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)). A market node of the table that no region of
the run belongs to is ignored with a log entry. That the table serves every clustering
([F-SP-01](../FEATURE-MAP.md#f-sp-01)) and island split ([F-SP-03](../FEATURE-MAP.md#f-sp-03)) without code changes is SP's rule.

**Acceptance criteria.**
1. The zone table names, for every market node of the pinned TYNDP edition that touches a
   country of the run, the model regions it covers. [I]
2. Every TYNDP consumer resolves nodes through the table; no second node-to-region mapping
   exists in code. [T]
3. Every physically connected pair of market nodes of the run has an NTC row for every
   horizon, or the build fails naming the pair. [T]

**Rationale and sources.** The zone table is data, and errors fail loudly. OT owns the table
because hydrogen imports, the European hydro fleet and the NTCs need the same mapping. The
table is a non-functional requirement, needs no source and may be created by hand; the
clustering and island support belongs to SP ([F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03)). The TYNDP market nodes are
those of the node list of the pinned edition (dataset `tyndp`); TYNDP 2026 has 113
market-node files per target year against 77 in TYNDP 2024, with new offshore and Norwegian
splits (PEMMDB 2.X, retrieved 2026-11-02); the table grows with the edition.

**Depends on.** [F-OT-02](../FEATURE-MAP.md#f-ot-02); [F-SP-01](../FEATURE-MAP.md#f-sp-01) (regions); [F-SP-03](../FEATURE-MAP.md#f-sp-03) (island splits).

**External dependencies and stakeholders.** ENTSO-E (node list); Open Energy Transition
(open-tyndp data store).

**Benefit / effort.** High: a wrong zone mapping moves Austrian flows with Italy; multi-node NTCs and every
other TYNDP mapping are correct by construction, and a border without an NTC fails. Low: a
table and a check that exist in code today move to data.

### F-OT-02-REQ-02 — One TYNDP dataset and scenario per model run, shared by every consuming domain

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] [V] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-H2-02](../FEATURE-MAP.md#f-h2-02), [F-SF-08](../FEATURE-MAP.md#f-sf-08), [F-TC-03](../FEATURE-MAP.md#f-tc-03) |

**User story.** As an AGGM stakeholder (management), I want every run to use exactly one TYNDP
edition with one set scenario, recorded in the result and shared by grid, hydro, hydrogen and
costs, so that the European storyline is consistent and results from different editions are
never compared unknowingly.

**Description.** A model run uses one TYNDP dataset: TYNDP 2026, scenario NT+, in the version of the
Open-TYNDP data store of 2026-11-11, pinned in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)), with one configured scenario for every dataset that differs by
scenario. A dataset without a scenario split is named as such and recorded with the others. A new edition replaces the
old one through
a dataset bump that passes a [V] re-check of the corridors, the NTCs and the hydro data, never
silently through `latest`. ENTSO-E corrects the files without version numbers and still calls the
scenarios a draft, so the registry names the retrieval date, and the final release enters as such a bump. The specification names "the pinned TYNDP edition" instead of a year, so a bump
needs no specification change.

OT retrieves, extracts and maps the TYNDP data other domains consume, and hands it over with
edition, scenario, market-node mapping and attribution. The consuming domain owns how the data
enters the model: NTCs and grid projects (EG); the PEMMDB hydro fleet, inflow energy, class
shares and corridors (HY); hydrogen import corridors and hydrogen projects (H2); derivative
data for ammonia and e-fuel imports if SF chooses TYNDP (SF); efficiencies and variable
operating and maintenance costs (VOM) per market node and thermal technology, whose use TC
decides ([F-TC-03](../FEATURE-MAP.md#f-tc-03)). The edition and the scenario of every TYNDP dataset the run reads are
recorded in the network metadata.

**Acceptance criteria.**
1. All TYNDP datasets of one run come from the pinned edition, from the extract of [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo),
   mapped through the zone table of [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table). [T]
2. The solved network metadata records the TYNDP edition and, per TYNDP dataset read, its
   scenario. [T]
3. A scenario override per run reaches every TYNDP resource of that run. [T]
4. An edition bump is merged only with a [V] comparison of corridors, NTCs and hydro data
   between the old and the new edition, documented in the pull request. [I] [V]
5. The registry names edition, retrieval date and status (draft or final) of the pinned data; only a
   version with a retrieval date is pinned. [T]
6. The extract contains efficiencies and VOM per market node and thermal technology with
   edition and unit. [I]

**Rationale and sources.** Open-TYNDP uses TYNDP 2026 since release v0.10 (2026-12-07,
https://github.com/open-energy-transition/open-tyndp/releases). TYNDP 2026 status: draft of 2026-06-10, ACER
Opinion 13/2026 of 2026-07-09, no final release found (retrieved 2026-12-16). EG uses TYNDP for NTCs, HY for
non-AT inflows and H2 for imports. HY takes the non-AT inflow energy from PEMMDB; ammonia
imports stay with SF; OT delivers efficiencies and VOM, and TC decides their use.
Scenario overrides per run reach shared resources since `shared_resources.policy` is `false`.

**Depends on.** [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo), [F-DA-01](../FEATURE-MAP.md#f-da-01) (registry), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) (pinned
datasets).

**External dependencies and stakeholders.** ENTSO-E, ENTSOG.

**Benefit / effort.** Medium: grid, hydro, hydrogen and costs outside Austria rest on one
consistent TYNDP edition and scenario. Low: pinning, metadata and one extract.

### F-OT-02-REQ-03 — Reproducible TYNDP extract archived on Zenodo

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an AGGM modeller, I want the TYNDP data PyPSA-AT uses as one small,
archived and reproducible file, so that CI and new users do not download gigabytes of unused
Excel files and a new TYNDP release changes only one rule.

**Description.** A dedicated rule builds an extract from the raw ENTSO-E / ENTSOG downloads
that contains only the TYNDP data PyPSA-AT uses: PEMMDB capacities or corridors, NTCs and grid
projects, hydro data, H2 import data and operating data, each with edition,
scenario, market node, technology, year, value and unit. The extract is published in the AT
Zenodo family and is the default input; building it from the raw files is an option of the
dataset entry. No TYNDP or PEMMDB Excel file is stored in the PyPSA-AT repository, and a
default run and CI download only the extract. The ENTSO-E project list is the exception: no
open licence was found for it, so AGGM asks ENTSO-E for permission. Until it is given, the workflow downloads
the list of the pinned edition from the Open-TYNDP data store and the extract does not contain it. A new TYNDP release means updating this rule and
uploading a new archive; downstream rules stay unchanged. The file format is chosen in the
implementation.

**Acceptance criteria.**
1. No TYNDP or PEMMDB Excel file is tracked in the PyPSA-AT repository. [T]
2. A default run and CI read the TYNDP data from the Zenodo extract and download no raw
   TYNDP file except the project list. [T]
3. The extract rule rebuilds the archived extract from the raw downloads of the pinned
   edition with identical content. [T]
4. The Zenodo record names the TYNDP edition. [I]

**Rationale and sources.** The extract is archived in the AT Zenodo family; the file format is
left to the implementation. TYNDP scenario data is CC BY 4.0, which allows redistribution of
extracts with attribution (https://2026.entsos-tyndp-scenarios.eu/download/, retrieved
2026-11-02). The general terms of ENTSO-E's
website reserve all rights and allow downloads for non-commercial, personal use only
(https://www.entsoe.eu/about/legal-and-regulatory/disclaimer, retrieved 2026-12-16); no separate terms were found for the project list.

**Depends on.** Research check: permission of ENTSO-E to use and archive the project
list. [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02) (archives). The generic archive, build-path, registry and
attribution duties are DA's ([F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-02-REQ-02](data.md#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source), [F-DA-07-REQ-01](data.md#f-da-07-req-01--every-archive-has-a-build-path)), including the
archive row and the build row of the extract in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)); this
requirement keeps
the extract content, the Excel ban and the identical rebuild.

**External dependencies and stakeholders.** ENTSO-E, ENTSOG (licence), Zenodo.

**Benefit / effort.** Low: CI and onboarding no longer carry several GB and edition bumps
stay local; results do not change. Medium: one extract rule and a Zenodo record.

### F-OT-02-REQ-04 — Vendored Open-TYNDP code documented

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [I] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an upstream contributor, I want to know which Open-TYNDP code PyPSA-AT
carries and from which commit, so that fixes can be traced and exchanged.

**Description.** Open-TYNDP scripts and rules are vendored only where PyPSA-AT uses them, and
serve data retrieval and processing only. They are not synchronised with upstream regularly.
Every vendored file names its Open-TYNDP source commit. Vendored code without a consumer in the
workflow is removed. PyPSA-AT supports only the TYNDP edition pinned in the registry.

**Acceptance criteria.**
1. Every vendored Open-TYNDP file names its source repository and commit. [I]
2. Every vendored rule and script is used by the workflow, at least on the build path of the
   TYNDP extract (`source: build`); no unused vendored file is in the repository. [I]
3. No vendored code adds network components or constraints; it only retrieves or processes
   data. [I]

**Depends on.** [F-EQ-08](../FEATURE-MAP.md#f-eq-08) (marked upstream blocks).

**External dependencies and stakeholders.** Open Energy Transition.

**Benefit / effort.** Low: traceable vendored code without effect on results. Low:
documentation only.

### F-OT-02-REQ-06 — Every OT feature can be switched off with a documented upstream fallback

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-H2-01](../FEATURE-MAP.md#f-h2-01) |

**User story.** As an AGGM modeller, I want to switch any OT feature off and know exactly what
the model does instead, so that sensitivity runs do what their configuration says.

**Description.** Every OT feature block in the configuration carries an `enable` key as its
first entry. The Python orchestrator reads it and returns early when it is `false`; inputs
that depend on it are selected with `branch()` on the same key, so the workflow graph and the
code follow the toggle together ([F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together)). This covers the corridors, the fleet rule of
[F-OT-04](../FEATURE-MAP.md#f-ot-04), the operating data, the NTC flow limits, the TYNDP projects and the TYNDP H2 imports.
With a block switched off, the model falls back to the upstream PyPSA-Eur / PyPSA-DE behaviour
of that quantity, for example no corridors for the European fleet, no NTC flow limit on the
borders, or no hydrogen import, because the upstream import options are off ([F-H2-01](../FEATURE-MAP.md#f-h2-01)). The documentation states the
fallback per block.

**Acceptance criteria.**
1. Setting `enable: false` on any OT block removes its components and constraints from the
   solved network and leaves the upstream behaviour of that quantity in place. [T]
2. The documentation names, per OT block, the upstream behaviour that applies when it is
   switched off. [I]

**Rationale and sources.** pypsa-at `CLAUDE.md` feature-toggle rule. Every block is
switchable, with the upstream behaviour as fallback.

**Depends on.** [F-WF-02](../FEATURE-MAP.md#f-wf-02) (feature toggles in the configuration).

**Benefit / effort.** Medium: sensitivity runs do what their configuration says and their
fallback is known. Low: a guard and a `branch()` per block.

## Functional Requirements

### F-OT-01-REQ-01 — Capacity corridor per country, technology and horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] [I] | [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-OT-04](../FEATURE-MAP.md#f-ot-04), [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-VC-08](../FEATURE-MAP.md#f-vc-08) |

**User story.** As an AGGM stakeholder (management), I want the capacity of every country
outside Austria and Germany to stay within what its TSO reports to ENTSO-E, compared like with
like and visible where it binds, so that Austria's import prices and flows rest on a credible
European fleet.

**Description.** For every modelled country except Austria and Germany, and for every
technology of [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor), the installed capacity per horizon stays within a corridor
derived from the pinned TYNDP edition. Corridors reach the solve through the generic
corridor register ([F-SC-02](../FEATURE-MAP.md#f-sc-02)).

*Bounds.* The lower bound is the existing fleet in every edition: nothing is forced to be
built, and the optimiser may stay below the TSO value. The upper bound is the published maximum
of the configured scenario, or the NT+ value for an edition that publishes no corridors (TYNDP
2026: NT+ point values only). Each corridor is a
hard bound by default; a per-technology switch in the configuration turns it off. A relaxed
variant is a scenario sensitivity of SN. The technical potential of PyPSA-Eur and the TYNDP
corridor answer different questions: the potential is what the land allows, the corridor what
the TSOs expect to realise. Where the technical potential of a technology at a location is
below its upper corridor, the potential is raised to the corridor, keeping its split across
nodes and resource classes; the corridor still bounds the growth.

*Capacity basis.* Each corridor states its unit and the port it bounds, following the PEMMDB
definition of the technology: electric output for generators, fuel cells and thermal plants,
electric input for electrolysers, discharge power for batteries, with storage energy as a
separate quantity where PEMMDB reports it. Every vintage of a technology in a country counts
against the corridor, the existing fleet included, and existing capacity is deducted exactly
once.

*Only the country's own TYNDP value.* A corridor is built only from the TYNDP value of the
country it bounds; a value is never copied from another country. Where TYNDP reports two or
more model countries together (Serbia and Kosovo), one joint constraint covers their sum.
Where a technology has no TYNDP value for a country, it gets no corridor; land potentials and
the other constraints still apply.

*Horizons.* In a TYNDP year the corridor uses the published value. Between TYNDP years the
generic interface interpolates linearly, and beyond the last TYNDP year the nearest value
applies ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register)). In the base year OT supplies the upper corridor of the first TYNDP
year; the base-year rule (existing fleet of PP as floor, the larger of that fleet and this corridor
as ceiling, counting existing and new capacity) is TC's ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)). A published zero stays zero and is not
replaced by extrapolation. A source value that means "no limit" becomes no bound. No code path
depends on a run prefix or a hard-coded year.

*Named constraints.* Every corridor is a row of the generic corridor register and becomes a
named constraint whose constant and dual are stored in the solved network, for lower and
upper bounds alike, so that every run can list each corridor with capacity, bounds and
binding status. Today only the utility-solar corridors are global constraints; the other
bands are component bounds without duals; the hydro corridors have the same gap.

**Acceptance criteria.**

*Bounds*
1. For every non-AT/DE country, technology of [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor) and horizon, the solved capacity
   lies within the corridor of the pinned edition, or the corridor is switched off in the
   configuration. [T] [M]
2. In every edition no lower bound exceeds the existing fleet of the country and technology.
   With an edition without published corridors the upper bound equals the NT+ value of the
   country, technology and TYNDP year. [T]
3. No Austrian or German component carries a TYNDP corridor. [T]

*Capacity basis*
4. The technology map names, per technology, the PEMMDB quantity, the unit and the bounded
   port. [I]
5. The capacity compared with a corridor is measured at the named port of the technology map;
   every vintage counts once, per [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor). [T]

*Only the country's own TYNDP value*
6. No country's corridor is derived from another country's TYNDP value. [T]
7. Serbia and Kosovo share one constraint per technology and horizon over their summed
   capacity, so the Serbian value counts once. [T]
8. A country and technology without a TYNDP value has no corridor. [T]

*Horizons*
9. For a TYNDP year the corridor equals the published value; a horizon between two TYNDP
   years gets the linear interpolation of both. [T]
10. A published zero in a TYNDP year appears as zero in the corridor of that year, and source
    values that encode "no limit" produce no bound. [T]
11. The corridor builder contains no branch on the run prefix and no hard-coded planning year.
    [T] [I]

*Named constraints*
12. Every corridor is a named constraint per [F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) criterion 2; its name identifies
    country (or joint set), technology, horizon and sense. [T]

*Technical potential*
13. Outside AT and DE, the technical potential of a technology with an upper corridor is not
    below the corridor of the horizon, and a raised potential keeps the shares of its nodes and
    resource classes. [T]

**Rationale and sources.** Corridors apply to the available technologies. The ceiling is NT+ and the floor the existing fleet. No band is
copied from another country, and jointly reported countries get a joint band. TYNDP 2026
publishes no investment datasets, and the economic variants change only demand, H2 imports,
EV and fuel prices (data README §6, retrieved 2026-11-02). [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register) criteria 2 and 3
(interpolation, base year).

**Depends on.** [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain), [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) (accessors),
[F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) (base-year rule).

**External dependencies and stakeholders.** ENTSO-E (PEMMDB and its definitions), national
TSOs.

**Benefit / effort.** High: the European fleet follows TSO planning without forced over-build
or copied bands, and binding corridors are visible. High: the TYNDP 2026 corridor builder
and the named constraints for every technology are new.

### F-OT-01-REQ-02 — Technologies with a corridor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-H2-05](../FEATURE-MAP.md#f-h2-05), [F-SF-08](../FEATURE-MAP.md#f-sf-08) |

**User story.** As an AGGM modeller, I want to know which European technologies are bounded by
TYNDP and which follow another rule, so that no technology escapes the European context by
omission.

**Description.** Every technology of the following list that PEMMDB reports per market node
gets a corridor: solar PV utility and rooftop, onshore and offshore wind, conventional thermal
power plants (gas, oil, hard coal, lignite, including CCS variants), hydrogen thermal power
plants, fuel cells, waste, geothermal, small biomass, batteries and electrolysers. Several model
carriers of one PEMMDB technology share its corridor: fixed-tilt and tracking utility solar are bounded
together. Nuclear, including small
modular reactors, gets no corridor: it grows only from the project register ([F-PP-07](../FEATURE-MAP.md#f-pp-07),
[F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)), and TYNDP nuclear values serve as evidence for the desk research and as a
[V] check. Hydro gets its corridors from HY ([F-HY-03-REQ-01](hydropower.md#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon)). Items that PEMMDB does not report but the
separate TYNDP Hydrogen, P2G and SRES files report per country get their corridors through the
owning domain: steam methane reforming and H2 storage through H2, e-fuels and synthetic
methane through SF. E-kerosene and e-diesel get no corridor, because TYNDP does not report
them. DSR, marine and other non-defined RES get no corridor. A technology without a corridor
is listed in the documentation with its reason.

**Acceptance criteria.**
1. Every technology of the list above that PEMMDB reports for a country, small biomass
   included, carries a corridor in that country, mapped through one technology map. [T]
2. No TYNDP corridor and no synthetic link sets nuclear capacity; nuclear additions exist only
   where the project register names a project. [T]
3. The documentation lists every PEMMDB technology with its treatment: corridor, another
   domain's rule, or no corridor with reason. [I]

**Rationale and sources.** Every technology of the list that PEMMDB includes gets a corridor;
items of the separate TYNDP files go to the domain that owns the technology. Nuclear stays out of the bands and follows the project
register ([F-PP-07](../FEATURE-MAP.md#f-pp-07)). PEMMDB sheets per market node: Thermal, Other Non-RES, DSR, Battery,
Electrolyser, Wind, Solar, Hydro, Other RES; steam methane reforming, synthetic fuels and H2
storage are in the separate Hydrogen, P2G and SRES files; no e-kerosene or e-diesel category
was found (TYNDP 2024 PEMMDB 2.5 and TYNDP 2026 PEMMDB 2.X, AT00 files, retrieved
2026-11-02).

**Depends on.** [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors).

**External dependencies and stakeholders.** ENTSO-E (PEMMDB).

**Benefit / effort.** High: offshore wind and the thermal fleet no longer escape the European
context. Medium: new technology mappings and ports.

### F-OT-02-REQ-05 — Country scope of TYNDP data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [I] | [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-EG-06](../FEATURE-MAP.md#f-eg-06) |

**User story.** As an AGGM stakeholder (ÖNIP, APG), I want Austria to follow Austrian planning,
Germany to follow PyPSA-DE and every other country to follow TYNDP, so that each part of the
model rests on the best available source.

**Description.** TYNDP data applies to every modelled country that has it, except Austria and
Germany. Austria follows Austrian planning sources (ÖNIP, KLIEN, APG NEP, LFiP); TYNDP values
for the market node AT00 are neither used nor compared, unless a domain names a TYNDP value
explicitly as the fallback for an Austrian quantity without a better source. Germany follows
the PyPSA-DE logic, including its national capacity limits, with the German electricity import
constraints lifted (EG). The one exception is the German hydro inflow, which comes from PEMMDB
([F-HY-02-REQ-03](hydropower.md#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor)). TYNDP data that crosses a border (NTCs, H2 import corridors, projects
at Austrian borders) applies to Austria and Germany as EG and H2 specify.

**Acceptance criteria.**
1. No Austrian or German capacity, fleet or operating value comes from PEMMDB, except the German
   hydro inflow and values that a requirement of another domain names as fallback. [T] [I]
2. Every non-AT/DE country that TYNDP covers gets the TYNDP data of [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-OT-03](../FEATURE-MAP.md#f-ot-03), [F-OT-04](../FEATURE-MAP.md#f-ot-04)
   and [F-OT-05](../FEATURE-MAP.md#f-ot-05). [T]
3. A modelled country without any TYNDP market node is listed in the documentation with the
   source that replaces TYNDP for it. [I]

**Rationale and sources.** There is no consistency check of AT00 against Austrian planning:
Austria uses Austrian planning sources only. For Germany, the PyPSA-DE capacity and production
limits stay, while the AC cross-border factor and the German electricity import volume and power
caps are lifted; EG
owns that requirement ([F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)), and the German H2 import limit is H2's
([F-H2-01-REQ-04](h2.md#f-h2-01-req-04--no-upstream-hydrogen-import-and-no-national-import-limit)).

**Depends on.** [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border).

**External dependencies and stakeholders.** BMWET (ÖNIP), APG, AGGM (LFiP).

**Benefit / effort.** High: one clear source per country. Low: the scope exists as
`skip_countries` today.

### F-OT-03-REQ-01 — Must-run and availability of the European thermal fleet

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [T] [V] | [F-OT-03](../FEATURE-MAP.md#f-ot-03), [F-OT-04](../FEATURE-MAP.md#f-ot-04) |

**User story.** As an AGGM stakeholder (management), I want European thermal plants to run with
the availability and must-run their TSOs report, so that winter imports to Austria do not rest
on plants that are always available.

**Description.** For every non-AT/DE country, the thermal fleet (gas, oil, hard coal, lignite,
hydrogen plants, waste) gets the availability (planned and forced outages) and the must-run
obligations that the pinned TYNDP edition reports per market node and technology. Nuclear
availability follows the project register and PP.

**Acceptance criteria.**
1. Every non-AT/DE thermal technology with a TYNDP availability value has a time-dependent
   maximum output that reproduces the TYNDP annual availability within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [T]
2. Every non-AT/DE technology with a TYNDP must-run value has a minimum output that reproduces
   it. [T]
3. Annual full-load hours per country and thermal technology are compared with ERAA or Eurostat
   within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]

**Rationale and sources.** Must-run and availability of the European thermal fleet are
requirements; efficiencies and VOM are handed to TC through [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain).

**Depends on.** [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year), [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo). Research check: edition, URL and
retrieval date of the ERAA and Eurostat full-load-hour references.

**External dependencies and stakeholders.** ENTSO-E (PEMMDB, ERAA).

**Benefit / effort.** High: plausible European winter supply. Medium: time series per
technology.

### F-OT-04-REQ-01 — EU fleet follows PEMMDB from the first TYNDP year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] | [F-OT-04](../FEATURE-MAP.md#f-ot-04), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-HY-01](../FEATURE-MAP.md#f-hy-01), PP |

**User story.** As an AGGM stakeholder (management), I want the European fleet from the first
TYNDP year on to follow the TSO-reported PEMMDB values, so that decommissioning and new build
in every country outside Austria and Germany follow their plans.

**Description.** PEMMDB has no base year; the base-year fleet outside AT/DE is PP's
(powerplantmatching and IRENA, calibrated to statistics). From the first TYNDP year on, the
PEMMDB capacity per non-AT/DE country and technology of [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor) sets the fleet:
existing capacity above the PEMMDB value retires, oldest plants first, and the capacity up to
the PEMMDB value is the room for additions within the corridor of [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon). Horizons
between TYNDP years interpolate. In a country with island nodes the rule applies per node with
its own TYNDP market node, so the fleet of Corsica follows the value of Corsica and not that of France. Hydro follows HY ([F-HY-01-REQ-05](hydropower.md#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)): the
base-year hydro fleet comes from powerplantmatching and `hydro_capacities.csv` like every
other technology, PEMMDB from the first TYNDP year.

**Acceptance criteria.**
1. From the first TYNDP year on, the existing capacity per technology and non-AT/DE country,
   or per island node with its own TYNDP market node, does not exceed the PEMMDB value of the
   horizon. [T]
2. Capacity retired to meet criterion 1 is retired oldest first. [T]
3. The exception for a fleet above its corridor in [F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) criterion 4 is removed:
   an upper `capacity` row below the existing capacity fails the run again. [T]

**Rationale and sources.** PEMMDB provides the European fleet outside AT and DE from the first
TYNDP year on. PEMMDB years: TYNDP 2024 2030/2040/2050, TYNDP 2026 2030/2035/2040/2050
(retrieved 2026-11-02). The base-year fleet is PP's and the PEMMDB cross-check is VC's; this
rule stays in OT as its own feature.

**Depends on.** [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) (base-year fleet).

**External dependencies and stakeholders.** ENTSO-E (PEMMDB).

**Benefit / effort.** High: European decommissioning follows TSO plans and shapes Austrian
imports. Medium: retirement rule and interpolation per country and technology.

### F-OT-05-REQ-01 — TYNDP storage and transmission projects outside Austria and Germany

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] | [F-OT-05](../FEATURE-MAP.md#f-ot-05), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-H2-02](../FEATURE-MAP.md#f-h2-02) |

**User story.** As an AGGM stakeholder (APG), I want the storage and transmission projects of
every country outside Austria and Germany to come from the TYNDP project lists, so that the
European grid around Austria grows as its TSOs plan it.

**Description.** Electricity transmission and storage projects between or inside countries
outside Austria and Germany come from the TYNDP project list of the pinned edition and enter
the project register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) with commissioning year, capacity, source status and PCI / PMI
flag. Transmission projects are grid projects and enter as components; storage projects are
non-grid projects and enter as FID vintages and corridor rows ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)), inside the
capacity corridor of [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon). Battery projects do not enter: the corridor alone bounds
batteries. Projects touching Austria stay with EG; projects inside Germany and at German borders stay
with PyPSA-DE (NEP); hydrogen and methane projects stay with H2 and GG. A project without a
commissioning year or status fails the build before the solve, naming the project; a sourced
override row in the AT project data fixes it.

**Acceptance criteria.**
1. Every TYNDP electricity transmission and storage project of a non-AT/DE corridor or country,
   batteries excepted, is a register row with commissioning year, capacity, source status, PCI / PMI flag and
   edition. [T]
2. A project enters the model in the horizon of its commissioning year, not earlier. [T]
3. A project without commissioning year or status fails the build before the solve with a
   message naming it, unless a sourced override row in the AT project data sets the value. [T]
4. No storage project is a separate project component; its capacity counts once in the corridor of
   its technology. [T]

**Rationale and sources.** Status categories: ENTSO-E Guidance for Applicants (consultation
draft 2025-02-06); PCI / PMI flag: Delegated Regulation (EU) 2026/764 (retrieved 2026-11-02).
[F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 5 points here: these projects replace the upstream
PyPSA-Eur lists (`tyndp2020`) for corridors outside Austria and Germany. Germany is out of scope like Austria: PyPSA-DE adds the German projects from
NEP (`scripts/pypsa-de/modify_prenetwork.py:1507`), so taking TYNDP projects for Germany would
count them twice.

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table).

**External dependencies and stakeholders.** ENTSO-E, national TSOs.

**Benefit / effort.** High: the grid and storage of non-AT/DE countries grow as their TSOs
plan, which shapes Austrian imports. Medium: register rows per project.

### F-OT-05-REQ-02 — Realisation categories and a strictness switch

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] | [F-OT-05](../FEATURE-MAP.md#f-ot-05), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-H2-02](../FEATURE-MAP.md#f-h2-02) |

**User story.** As an AGGM stakeholder (management), I want to choose how strictly European
TYNDP projects are enforced, so that I can test Austria's position under a delayed or a
complete European build-out.

**Description.** Each TYNDP project gets a realisation category from its source status and PCI /
PMI flag: category 0 (PCI / PMI, FID or under construction), category 1 (planned, permitting),
category 2 (under consideration). The categories map to
the normalised register status of [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), and transmission projects enter the model as project
components ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)). A scenario setting (SN) chooses which categories enter as fixed
components from their commissioning year: by default category 0, in the strict setting
categories 0 and 1. Projects of the other categories are extendable components up to their
capacity.

**Acceptance criteria.**
1. Every TYNDP project in the register carries exactly one realisation category, derived from
   its source status and PCI / PMI flag by one documented table. [T]
2. With the default setting only category 0 projects are fixed components; with the strict
   setting categories 0 and 1. [T]
3. Projects of the other categories are extendable components between zero and their capacity
   ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)); category 2 projects enter only where the sector includes
   `under_discussion` projects. [T]

**Rationale and sources.** Source statuses: ENTSO-E Guidance for Applicants (2025-02-06);
ENTSOG Guidelines for Project Inclusion TYNDP 2026 (2025-09); Delegated Regulation (EU)
2026/764; retrieved 2026-11-02.

**Depends on.** [F-OT-05-REQ-01](#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register).

**External dependencies and stakeholders.** ENTSO-E, ENTSOG, European Commission (Union list).

**Benefit / effort.** Medium: the default category sets which European projects are fixed;
the switch makes their timing a sensitivity. Low: one category table and one setting.

## Relevant related domains and requirements

| Item | Owner | OT role |
|---|---|---|
| NTCs per border and interconnector projects at Austrian borders, applied through the SC generic constraints interface; the NTC limit over all lines and links between two zones, one constraint per direction and snapshot; the PyPSA-DE AC cross-border factor goes ([F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border) criterion 2) and the German electricity import volume and power caps are lifted ([F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border) criterion 3) | EG §4.2 ([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot), [F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)) | retrieval, zone table ([F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)) and licence; TYNDP projects of non-AT/DE corridors ([F-OT-05-REQ-01](#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany)), to which [F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 5 points |
| Non-AT hydro: base-year fleet from powerplantmatching and `hydro_capacities.csv`, PEMMDB from the first TYNDP year; run-of-river energy as PEMMDB yield per MW × powerplantmatching capacity; PEMMDB data of each horizon, interpolated between TYNDP years; class shares and corridors | HY §4.4 ([F-HY-01-REQ-05](hydropower.md#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year), [F-HY-02-REQ-03](hydropower.md#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor), [F-HY-03-REQ-01](hydropower.md#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon)) | delivers the PEMMDB hydro data |
| Hydrogen import corridors, TYNDP hydrogen projects and the European electrolysis corridors | H2 §4.11 ([F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-H2-02](../FEATURE-MAP.md#f-h2-02), [F-H2-05](../FEATURE-MAP.md#f-h2-05)) | delivers the TYNDP data; [F-H2-05](../FEATURE-MAP.md#f-h2-05) reads [F-OT-01](../FEATURE-MAP.md#f-ot-01) |
| E-fuel and synthetic methane imports and limits: carbon-neutral imports are off by default and need sourced EU-wide annual caps in a scenario, and no ammonia import exists; corridors for e-fuels and synthetic methane from the TYNDP P2G file | SF §4.13 ([F-SF-08](../FEATURE-MAP.md#f-sf-08)) | delivers TYNDP data (derivatives, P2G) if SF's research check selects it |
| Base-year fleet outside AT/DE from powerplantmatching and IRENA, calibrated to Eurostat `nrg_inf_epc`; nuclear only from the project register; powerplantmatching processing | PP §4.5 ([F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics), [F-PP-07](../FEATURE-MAP.md#f-pp-07)) | sets the fleet from the first TYNDP year ([F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)) |
| Austrian corridors from KLIEN | RE §4.3 | corridors outside AT/DE ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) |
| Corridor register and accessors; project register | SC §4.18 ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)) | supplies the corridor and project rows |
| Base-year rule outside AT/DE: existing fleet as floor, the larger of that fleet and the upper corridor of the first TYNDP year as ceiling | TC §4.16 ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)) | supplies the upper corridor of the first TYNDP year ([F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)) |
| TYNDP scenario per run, strictness setting of the project categories, corridor switches per technology | SN §6 (a relaxed corridor variant is an SN sensitivity) | [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain), [F-OT-05-REQ-02](#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) |
| Candidate: TYNDP 2026 High / Low Economy variants as sensitivities; they change only demand, H2 imports, EV and fuel prices | SN §6 | delivers the data |
| The zone table serves every clustering and island split without code changes; reduced country scope and boundary conditions | SP §4.1 ([F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-SP-08](../FEATURE-MAP.md#f-sp-08)) | zone table ([F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)) |
| Zenodo archive, build path and dataset-registry rows of the extract; licence attribution; pinning; pinning of `tyndp` to the `2026` edition | DA §5 ([F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-02-REQ-02](data.md#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-DA-07-REQ-01](data.md#f-da-07-req-01--every-archive-has-a-build-path)) | extract content ([F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo)) |
| Vendored code, CI size, feature toggles | WF §7 ([F-WF-02](../FEATURE-MAP.md#f-wf-02)), EQ §11 ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)) | [F-OT-02-REQ-04](#f-ot-02-req-04--vendored-open-tyndp-code-documented), [F-OT-02-REQ-06](#f-ot-02-req-06--every-ot-feature-can-be-switched-off-with-a-documented-upstream-fallback) |
| Candidate: behind-the-meter prosumer generation and demand reduction from the TYNDP prosumer / BTM data (the TYNDP 2026 BTM package covers AT, CH, DE, HU only) | ED §4.6 | delivers the data |
| PEMMDB against powerplantmatching cross-check (candidate); checks of the foreign countries that change Austrian results, applied once the counterfactual run exists; counterfactual run of base-year expansion; default tolerances for [F-OT-03-REQ-01](#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet); neighbour demand candidate; Open-TYNDP data are never a pass-or-fail reference | VC §9 ([F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays), [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) | model input only |
| Costs; the TYNDP investment datasets are not used for costs; use of efficiencies and VOM | TC §4.16 ([F-TC-03](../FEATURE-MAP.md#f-tc-03)) | delivers efficiencies and VOM ([F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) |
| TYNDP CO2 price per horizon | CA §4.14 ([F-CA-03](../FEATURE-MAP.md#f-ca-03)) | — |

## Non-goals

- **TYNDP investment datasets for technology costs.** Reason: TC specifications apply.
- **Regular synchronisation with Open-TYNDP upstream code.** Reason: vendored once for
  retrieval and processing only.
- **The Open-TYNDP cost-benefit analysis.** Reason: PyPSA-AT optimises investment directly;
  project effects are visible through the project register.
- **The TYNDP 2024 scenarios DE and GA.** Reason: TYNDP 2026 has
  no such scenarios (data README, retrieved 2026-11-02).
- **Extra-EU context (Ukraine, Moldova, Türkiye, North Africa) beyond import corridors.**
  Reason: these countries enter only through import corridors, never as modelled countries
  with TYNDP corridors. For electricity, the EG non-goal on exchange with
  countries outside the model applies ([F-EG-11-REQ-01](electricitygrid.md#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)).
- **Resolution-specific corridor criteria.** Reason: corridors bound annual capacity, so no
  criterion depends on the temporal resolution.

## Known shortcomings

- **No TYNDP corridor for e-kerosene, e-diesel, DSR, marine and other non-defined RES.** Their
  capacity outside Austria and Germany is bounded only by potentials, costs and the other
  constraints ([F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor)). A per-country TYNDP or national source for them would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Neighbour gas and H2 demand from the TYNDP scenario of the corridors, for validation only; neighbour demand stays endogenous | — | VC / GG / H2 / ED |
| PECD wind and solar profiles instead of ERA5, after a [V] comparison | [F-OT-03](../FEATURE-MAP.md#f-ot-03) | OT |
| Plausibility of the European fleet against national plans (NECPs) | OT completeness check | VC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| ENTSO-E / ENTSOG, TYNDP 2024 scenario data (previous edition, used by the current code): PEMMDB 2.5 (2030, 2040, 2050), the investment datasets (`TRAJECTORY.xlsx` with min/max per scenario, `GRID.xlsx`), the reference grid, hydro inflows and H2 import generators; scenarios NT, DE, GA; licence CC BY 4.0, attribution "TYNDP 2024 Scenarios", https://2024.entsos-tyndp-scenarios.eu/download/ | [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor), [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain), [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo), [F-OT-03-REQ-01](#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet), [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year) | 2026-11-02 |
| ENTSO-E / ENTSOG, TYNDP 2026 scenario data (pinned edition; draft released 2026-06-10, ACER Opinion 13/2026 of 2026-07-09, no final release found): one central scenario NT+ with the economic variants High and Low Economy, which change only demand, H2 imports, EV and fuel prices; PEMMDB 2.X for 2030, 2035, 2040, 2050; no investment datasets and no min/max bands; a separate behind-the-meter package for AT, CH, DE, HU; licence CC BY 4.0, attribution "TYNDP 2026 Scenarios", https://2026.entsos-tyndp-scenarios.eu/download/ (data README §6) | [F-OT-01-REQ-01](#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-OT-01-REQ-02](#f-ot-01-req-02--technologies-with-a-corridor), [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-02](#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain), [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo), [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year); non-goal TYNDP 2024 scenarios DE and GA | 2026-12-16 |
| Open Energy Transition, Open-TYNDP: release v0.10 (2026-12-07) is the first for TYNDP 2026 and has no capacity expansion for that edition (PR #1051); data store version 2026-11-11; code MIT, data CC BY 4.0, https://github.com/open-energy-transition/open-tyndp/releases | [F-OT-02-REQ-01](#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-04](#f-ot-02-req-04--vendored-open-tyndp-code-documented) | 2026-12-16 |
| ENTSO-E, Guidance for Applicants (consultation draft 2025-02-06): transmission and storage project status categories "under consideration", "planned, but not yet in permitting", "permitting", "under construction"; TYNDP 2026 project list, https://tyndp2026.entsoe.eu/projects-map (no open licence found) | [F-OT-02-REQ-03](#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo), [F-OT-05-REQ-01](#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany), [F-OT-05-REQ-02](#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) | 2026-11-02 |
| ENTSOG, Guidelines for Project Inclusion TYNDP 2026 (2025-09): hydrogen and methane project status FID / Advanced / Less-Advanced | [F-OT-05-REQ-02](#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) | 2026-11-02 |
| Delegated Regulation (EU) 2026/764, second Union list of PCI / PMI under Regulation (EU) 2022/869 (OJ 2026-04-09), replacing Delegated Regulation (EU) 2024/1041, https://eur-lex.europa.eu/eli/reg/2026/764/oj (metadata only; annex not verified) | [F-OT-05-REQ-01](#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany), [F-OT-05-REQ-02](#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) | 2026-11-02 |
| powerplantmatching, release v0.9.1 (2026-10-07), `powerplants.csv` CC BY 4.0, https://github.com/PyPSA/powerplantmatching/releases; PyPSA-AT pins data 0.8.1 and package 0.8.0 ([F-DA-01](../FEATURE-MAP.md#f-da-01)); source of the existing fleet that [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year) retires | [F-OT-04-REQ-01](#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year) | 2026-11-02 |
| ENTSO-E, European Resource Adequacy Assessment (ERAA) | [F-OT-03-REQ-01](#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) | — |
| Eurostat (annual full-load hours per country and thermal technology) | [F-OT-03-REQ-01](#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) | — |
