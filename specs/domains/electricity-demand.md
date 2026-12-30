# §4.6 Electricity demand

## Requirements index

| ID | Description |
|---|---|
| [F-ED-01-REQ-01](#f-ed-01-req-01--upstream-base-load-behaviour-is-pinned-by-a-marked-contract-test) | A marked test pins the upstream base-load behaviour the AT layer relies on, and `n.meta` records the demand-specific run inputs. |
| [F-ED-01-REQ-02](#f-ed-01-req-02--tests-check-the-intended-base-load-behaviour) | Tests check the intended base-load behaviour. |
| [F-ED-01-REQ-03](#f-ed-01-req-03--the-base-load-splits-into-sectoral-loads-without-a-remainder-at-every-node) | The base load splits into sectoral Loads without a remainder at every node. |
| [F-ED-01-REQ-04](#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem) | No road electricity in the base load next to the EV subsystem. |
| [F-ED-02-REQ-01](#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows) | Base-load inputs have pinned versions and archive rows. |
| [F-ED-02-REQ-02](#f-ed-02-req-02--base-load-features-are-toggleable-and-work-at-every-resolution-and-clustering) | Base-load features are toggleable and work at every resolution and clustering. |
| [F-ED-02-REQ-03](#f-ed-02-req-03--documentation-and-config-comments-match-the-model-and-the-sources) | The documentation and config comments match the model and the sources. |
| [F-ED-02-REQ-04](#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland) | The 2025 Austrian base load equals the NEA per carrier and Bundesland. |
| [F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total) | One factor per horizon calibrates the Austrian base load to the ÖNIP total. |
| [F-ED-03-REQ-01](#f-ed-03-req-01--the-sub-nuts2-split-uses-austrian-sector-data-never-fixed-ratio-heuristics) | The sub-NUTS2 split uses Austrian sector data, never fixed-ratio heuristics. |
| [F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies) | A licence-clean key is selectable per run and mandatory for paid studies. |
| [F-ED-03-REQ-03](#f-ed-03-req-03--the-energiemosaik-licence-is-recorded) | The Energiemosaik licence is recorded, and results produced with it are marked non-commercial. |
| [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) | Cooling electricity enters as a temperature-driven Load. |
| [F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria) | ED sectoral profiles replace the residual ENTSO-E shape; railway profiles are TR's. |
| [F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load) | The electric-heating deduction equals what HT supplies and never exceeds the node's load. |
| [F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip) | The Austrian system demand is guarded against ÖNIP by its gross definition. |
| [F-ED-09-REQ-01](#f-ed-09-req-01--european-base-load-stays-measured-with-an-optional-austrian-factor) | European base load stays measured, with an optional Austrian factor. |
| [F-ED-10-REQ-01](#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths) | Austrian agriculture machinery energy starts at the NEA base year and follows sourced paths. |
| [F-ED-11-REQ-01](#f-ed-11-req-01--new-large-loads-enter-as-exogenous-regional-loads-behind-a-switch) | New large loads enter as exogenous regional Loads behind a switch. |

## Introduction

The exogenous electricity demand of this domain, called the *base load*, covers households,
services and agriculture. ED covers annual totals per planning horizon, the regional split
and the hourly profiles, in Austria and, by the base load the AT layer leaves untouched, in
Europe. It also covers the contract with the upstream deductions (electric heating, today's
industry, distribution losses) and the Austrian system demand that ÖNIP and the EAG compare
against. Railway annual demand, regional allocation, profiles and growth belong to TR §4.9.
ED keeps the electricity/base-load interface and the duplicate-removal contract.

The implementation passes the base load through four stages. Each stage has a contract.

1. **Upstream base load.** The measured ENTSO-E/OPSD country series of the snapshot year
   (2013, `load.fixed_year: false`) goes to the nodes with the JRC energy atlas raster
   (total electricity 2019). The `load.distribution_key` 60/40 GDP/population serves only
   regions the raster does not cover (`build_electricity_demand_base.upsample_load`); it
   does not reach Austria. Until 2015 the Austrian series includes pumping. APG excludes
   pumping only from 1 January 2015, so the series drops from 69.5 TWh (2013) to 59.2 TWh
   (2025).
2. **Upstream deductions.** In order: electric space and water heating is deducted with
   population-weighted `energy_totals` of 2023 (`build_heat_demand`). Today's industry
   electricity is deducted as one factor per country (AT factor 0.60), so the industry shape stays inside the base-load shape. The base load is
   multiplied by 0.97 for distribution losses, and the Loads move to `low voltage`.
3. **Sectoral split** (`base_load_load_splitting`, every node). JRC-IDEES weights carve
   residential, services, road, rail and agriculture out of each node's base load without a
   remainder. A negative sectoral energy stops the build. For a load year after 2018, the road
   electricity is deducted instead of split off. The flat upstream agriculture Loads
   are replaced, which removes a double count. Contract: every sector keeps the
   node's shape ([F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria)).
4. **Austrian rebuild** (`apply_electricity_base_load`, modify phase). Per carrier, the
   Austrian shape (the sum of the Austrian Loads after stages 1–3) × the NEA source-year
   value per Bundesland × the Energiemosaik share inside the Bundesland × the horizon factor
   × `nyears`. Rail and the `population` fallback use the `population` column of
   `industrial_distribution_key.csv`, which is the upstream raster layout. Non-AT
   nodes are untouched. With `demand.transport.use_nea_demand` on, the Austrian
   `electricity for road` Loads are removed, with or without the rebuild. `clip_negative_loads_for_edge_cases` skips
   Austria when the rebuild is on.

## Non-functional Requirements

### F-ED-01-REQ-01 — Upstream base-load behaviour is pinned by a marked contract test

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-07](../FEATURE-MAP.md#f-ed-07), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want every upstream behaviour the base load
depends on to be listed with its status, so that an upstream merge cannot change the
Austrian demand silently.

**Description.** The AT base load inherits the shape and the deductions from upstream, and
they can change with a merge. One test marked as an upstream contract covers them together: it
recomputes the base load per country from its inputs. Upstream settings, such as the `load`
block, have no test of their own; the configuration diff of two runs shows them
([F-VC-12](../FEATURE-MAP.md#f-vc-12)). The merge procedure is EQ's
([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)).

**Acceptance criteria.**
1. A test marked as an upstream contract fails when, for a country outside Austria, the base load
   no longer equals the measured load of the snapshot year minus the electric heating of
   `energy.energy_totals_year` minus today's industry, times the distribution-grid efficiency. A
   changed deduction or order fails it; the split between the nodes of a country is not
   covered. [T]
2. The marker of the test records that the 2013 Austrian load includes pumping. [I]
3. `n.meta` records the demand-specific run inputs: the NEA version, the distribution key
   and the base-load factor per horizon. [I]

**Benefit / effort.** Medium: an upstream merge can no longer change the Austrian base load
unnoticed. Low: one test.

### F-ED-01-REQ-02 — Tests check the intended base-load behaviour

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-ED-08](../FEATURE-MAP.md#f-ed-08), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an AGGM modeller, I want the base-load tests to fail when the intended
behaviour breaks, so that green CI means the demand is still right.

**Description.** Tests must prove the sectoral split conserves each node's energy, removes
generic `electricity` Loads, replaces static agriculture `p_set`, and uses non-negative
weights on synthetic and composed networks. The ÖNIP test, with its gross components and
the VC tolerance, is [F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip).

**Acceptance criteria.**
1. A synthetic unit test of the sectoral split checks four things: the node sum is
   conserved, no `electricity` Loads remain, agriculture's static `p_set` is 0, and the
   weights are non-negative. [T]
2. An integration test checks the sectoral split on a composed network. [T]

**Depends on.** [F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip) (the ÖNIP test); [F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--at-integration-tests-name-their-requirement) (AT integration tests
name their requirement).

**Benefit / effort.** Medium: the split that feeds every node becomes checkable. Low: tests
on synthetic and composed networks.

### F-ED-02-REQ-01 — Base-load inputs have pinned versions and archive rows

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an external researcher, I want each base-load input to be pinned to a
dated version, so that I can reproduce a run after Statistik Austria publishes the next NEA.

**Description.** Statistik Austria overwrites the NEA file every December, so `nea-at
latest` changes the model without any config change. The rule that no dataset resolves to
`latest` is DA's ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).

**Acceptance criteria.**
1. `nea-at` is pinned to a data year (2024 today), and the registry holds an archive row. [T]
2. `energiemosaik-at` and `statistik-at-regions` have registry rows with their licence and, in
   the `note`, their edition (2022-03 and 2025 today); the version of a `primary` row is `unknown`
   ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).
   Energiemosaik is read from its Zenodo mirror under its original licence
   ([F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)). [I]
3. A new NEA edition, the next one due 11.12.2026, enters by a registry row and a change of
   `demand.source_years`, not by a silent download. [I]

**Depends on.** [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned).

**Benefit / effort.** Medium: pinning guards against a silent change of results at the next NEA
release. Low: one pin and one archive row.

### F-ED-02-REQ-02 — Base-load features are toggleable and work at every resolution and clustering

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-SC-05](../FEATURE-MAP.md#f-sc-05), [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-SP-04](../FEATURE-MAP.md#f-sp-04) |

**User story.** As an AGGM modeller, I want the base-load rebuild and its guards to work at
AT10 and AT35 and at any temporal resolution, so that sensitivity and test runs neither
crash nor skip silently.

**Description.** Today the clipping guard lists regions, resolutions and a run prefix by
hand. It skips other resolutions without a message and raises once its expected negatives
disappear. The AT126 clip goes once its root causes ([F-SP-06](../FEATURE-MAP.md#f-sp-06)) are fixed
([F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads)).

**Acceptance criteria.**
1. The rebuild works the same at AT10 and AT35, at 365H, 3H, 1H and segmented
   resolutions, and on partial-year snapshots. [T]
2. No guard of the rebuild depends on a region code, a resolution value or a run prefix.
   The negative-load check itself is [F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads). [T]
3. Switching off `mods.electricity_base_load` gives the upstream base load without error,
   and every other AT feature still runs. [T]

**Benefit / effort.** Medium: sensitivity runs at other resolutions and clusterings no longer
skip the guard silently. Low: removing hard-coded guards and tests per resolution.

### F-ED-02-REQ-03 — Documentation and config comments match the model and the sources

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-ED-08](../FEATURE-MAP.md#f-ed-08) |

**User story.** As an AGGM stakeholder (ÖNIP, APG), I want the documentation to name the
sources of every base-load number, so that I can cite the model in a planning process.

**Description.** The config comment says "UBA Transition value of 121 ±10 % TWh". ÖNIP
gives 121 TWh in the NIP scenario, UBA Transition gives 125 TWh, and the ±10 % is the
repository's own test tolerance.

**Acceptance criteria.**
1. Config and docs cite ÖNIP Table 4 (NIP scenario, built on UBA REP-0882 Transition) as
   the calibration target of the base-load factor and name the reference run the factor
   was tuned on ([F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total)). The "UBA Transition 121 ±10 %" wording is gone. [I]
2. The data-flow documentation names the remaining measured-shape inheritance, the
   cooling gap and the licence of each key. [I]

**Benefit / effort.** Low: correct citations without effect on results. Low: rewording of
config comments and one documentation page.

## Functional Requirements

### F-ED-01-REQ-03 — The base load splits into sectoral Loads without a remainder at every node

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-09](../FEATURE-MAP.md#f-ed-09) |

**User story.** As an AGGM modeller, I want the base load of every node split into
residential, services, rail, agriculture (and road outside Austria), so that demand can be
read and calibrated per sector.

**Description.** The split distributes the measured base load and keeps its energy. It
replaces the flat upstream agriculture Loads, so agriculture is no longer counted twice.

**Acceptance criteria.**
1. At every node, the sectoral Loads sum to the base load after the upstream deductions
   in every snapshot. [T]
2. Outside Austria, the total electricity Load of a country equals upstream minus the
   replaced flat agriculture Loads and minus the road electricity that
   [F-ED-01-REQ-04](#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem) criterion 3 removes. [M]
3. No Load with carrier `electricity` remains after the split. [T]
4. A negative sectoral energy stops the build with a message that names the node, the sector and the
   amount. [T]

**Benefit / effort.** High: it removes the agriculture double count at every node, and every
sector calibration rests on it. Low: implemented; the stop on negative energies remains.

### F-ED-01-REQ-04 — No road electricity in the base load next to the EV subsystem

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-TR-02](../FEATURE-MAP.md#f-tr-02) |

**User story.** As an AGGM modeller, I want Austrian road electricity to sit only in the
EV subsystem, so that it is not counted twice.

**Description.** The Austrian `electricity for road` Loads are removed when the NEA transport
demand supplies the Austrian EV Loads, whether or not the Austrian base load is rebuilt. Without
the NEA transport demand they stay: the NEA counts 2.5 TWh of road electricity in 2025, trams and
metro included, while the upstream EV Loads and the road Loads hold 2.0 TWh together, so nothing
is counted twice against the statistic. In every country, the road share is a label inside the
measured load of years up to 2018. Later load years contain relevant EV charging, which the EV
Loads carry already. The EV subsystem is TR's.

**Acceptance criteria.**
1. With the NEA transport demand, no Austrian `electricity for road` Load remains in any
   horizon, including when the Austrian base-load rebuild is disabled; the road/urban-rail
   boundary follows [F-TR-02-REQ-04](transport.md#f-tr-02-req-04--base-year-road-calibration) and [F-TR-06-REQ-01](transport.md#f-tr-06-req-01--separate-rail-and-urban-rail-coverage). [T]
2. Without the NEA transport demand, the Austrian road Loads stay for load years up to 2018, as
   part of the measured load. [T]
3. For a load year after 2018, the road electricity of the JRC-IDEES energy totals is deducted
   from the base load of every node, and no road Load is added. The value is that of the load year;
   a country without data for it uses the reference year of the energy totals. The road share of
   the split is not used, because it is scaled up to the measured load. [T]

**Benefit / effort.** Medium: avoids up to 0.8 TWh/a of double counting at Austria's
neighbours with a later load year. Low: a switch-independent deduction and a load-year guard.

### F-ED-02-REQ-04 — The 2025 Austrian base load equals the NEA per carrier and Bundesland

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an AGGM stakeholder (management), I want the 2025 Austrian base load to
equal the official final-energy statistics by use, so that the model's starting point is the one
everyone in Austria uses.

**Description.** Each carrier takes the NEA electricity of the source year per Bundesland.
For households and services, Raumklima und Warmwasser is excluded, because heat pumps and
resistive heaters supply that demand inside the model. For agriculture, the electricity for heat
(*Raumklima und Warmwasser* 0.43 TWh in 2024, and process heat) is excluded, because HT serves it
([F-HT-02-REQ-09](heat.md#f-ht-02-req-09--agriculture-heat-has-a-stated-source-and-owner)). Railway annual demand is defined by
[F-TR-06-REQ-01](transport.md#f-tr-06-req-01--separate-rail-and-urban-rail-coverage)/02 and is not calibrated independently to a competing ED rail total. Rail
is counted once under TR's rule ([F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)).

**Acceptance criteria.**
1. In the first horizon, each Austrian base-load carrier and Bundesland equals the NEA
   value of the source year (`demand.source_years`) times `nyears`, within numerical
   precision. Residential is Private Haushalte minus Raumklima und Warmwasser, services is
   Öffentliche und Private Dienstleistungen minus the same category, agriculture is
   Landwirtschaft minus its electricity for heat. Railway energy is supplied through the TR boundary, [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand). [T]
2. The guessed `mods.demand.electricity` block stays removed. [I]
3. No industry electricity is inside the Austrian base load: the carriers are residential,
   services and agriculture, and IN supplies industry electricity through the shared
   electricity interface, so nothing is counted twice. [T]

**Benefit / effort.** High: the Austrian base-year demand sets every later horizon. Low:
the rebuild exists.

### F-ED-02-REQ-05 — One factor per horizon on the Austrian base load brings the system demand to the ÖNIP total

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-ED-08](../FEATURE-MAP.md#f-ed-08), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the Austrian electricity demand of
each horizon to reach the projected total of the scenario ÖNIP builds on, so that the
model's demand path can be compared with ÖNIP.

**Description.** The ED base load is one exogenous part of Austrian electricity demand.
Heat pumps and electrolysis contribute demand through the optimiser; industrial electricity is
an exogenous path of IN;
road and railway demand paths belong to TR. One factor per horizon multiplies the
NEA-calibrated residential, services and agriculture base load of every Bundesland alike,
excluding rail, and leaves the hourly shape and regional split untouched. Agriculture
machinery ([F-ED-10-REQ-01](#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths)) and new large loads ([F-ED-11-REQ-01](#f-ed-11-req-01--new-large-loads-enter-as-exogenous-regional-loads-behind-a-switch)) keep their own paths, and
the switch of [F-ED-09-REQ-01](#f-ed-09-req-01--european-base-load-stays-measured-with-an-optional-austrian-factor) uses the same factor. The factor is the calibration knob that
brings the total Austrian electricity demand, in the ÖNIP gross definition of
[F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip), to the ÖNIP NIP projection (90 / 121 TWh in 2030 / 2040, built on UBA
Transition 2023) minus the demand the model leaves out. Because that total contains endogenous demand, the factor is tuned
against a solved reference run and recorded with it, and the ÖNIP test guards that the
tuning still holds. Today's factors 1.05 / 1.10 / 1.10 do this without any record.

**Acceptance criteria.**
1. One factor per horizon, relative to the NEA source year, scales Austrian residential,
   services and agriculture demand in every Bundesland alike. It does not scale TR's railway
   demand; [F-TR-06-REQ-06](transport.md#f-tr-06-req-06--rails-own-activity-path) supplies that path. ED hourly shapes and regional shares stay unchanged. [T]
2. Each factor is recorded with the solved reference run it was tuned on (run, resolution,
   pypsa-at commit) and the target it met. A retuning is a documented change. [I]
3. A scenario (SN) may set its own target or its own factors; each cites a source. The
   default is the ÖNIP NIP target. [T] [I]
4. ÖNIP gives no 2050 figure. The 2050 factor equals the 2040 factor until a sourced 2050
   target on the ÖNIP definition exists. [I]

**Depends on.** Research check: a 2050 Austrian electricity demand target on the ÖNIP
definition (UBA Transition 2050 gives 116 TWh on its own definition), done before
implementation.

**Benefit / effort.** High: the factor carries the Austrian base load of 2030–2050. Low:
recording the reference run and retuning once per reference run.

### F-ED-03-REQ-01 — The sub-NUTS2 split uses Austrian sector data, never fixed-ratio heuristics

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-SP-06](../FEATURE-MAP.md#f-sp-06) |

**User story.** As an AGGM modeller, I want each NUTS3 region to carry the base load that
Austrian data puts there, so that grid loading and regional balances are meaningful.

**Description.** ED's NEA Bundesland totals are split inside the Bundesland: residential,
services and agriculture by their Austrian sector keys. Railway regional allocation belongs
to [F-TR-06-REQ-05](transport.md#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities) (converter stations and urban-rail cities); ED sets no separate rail key.
The split is implemented but defective: today AT130 Vienna holds 20.5 % of the base load in
every horizon.

**Acceptance criteria.**
1. Neither the GDP/population 60/40 key nor the energy-atlas key reaches Austrian energies
   or Austrian shapes. [T]
2. An ED carrier without a sector key uses NUTS3 population from the Statistik Austria
   register, not the clustered raster layout. Railway allocation follows TR's key,
   [F-TR-06-REQ-05](transport.md#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities). [T]
3. Each carrier's NUTS3 values sum to its NEA Bundesland total. [T]
4. The share of each region per carrier is the same in every horizon, unless a scenario sets a change
   with its source. [T]

**Benefit / effort.** Medium: regional demand at AT35, the default resolution, follows
Austrian data. Low: the register population is already an input of the rule.

### F-ED-03-REQ-02 — A licence-clean key is selectable per run and mandatory for paid studies

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want to run the model with
licence-clean inputs only, so that results can be used in a paid study.

**Description.** At least two distribution keys are available below NUTS2. The Energiemosaik
key is the default, but its CC BY-NC-SA 3.0 AT licence prevents its use in paid studies. The
licence-clean key uses Statistik Austria population for residential and services, and
livestock units for agriculture. Railway source/key licensing follows DA and TR
[F-TR-06-REQ-05](transport.md#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities), not an independent ED population requirement. Paid studies must use
licence-clean inputs.

**Acceptance criteria.**
1. The Energiemosaik and licence-clean keys are separately selectable per run. The
   licence-clean key needs no Energiemosaik download and gives the same NUTS2 totals. [T]
2. In the licence-clean key, agriculture is split by livestock units per municipality from
   the Agrarstrukturerhebung 2020 (CC BY 4.0). INVEKOS farmsteads serve as a cross-check.
   [T]
3. The run records the key it used in its metadata, and the statistics store shows it.
   [T]
4. A run marked as paid study ([F-DA-09-REQ-04](data.md#f-da-09-req-04--the-tests-fail-for-a-paid-study-with-non-commercial-data)) fails the tests on
   its results with the Energiemosaik key. [T]
5. A run whose results are uploaded to the IIASA Scenario Explorer uses the licence-clean key
   ([F-MC-01-REQ-06](model-coupling.md#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer)). [I]

**Benefit / effort.** High: results used in paid studies are legally correct only with
licence-clean inputs. Low: the switch exists; the livestock key is new.

### F-ED-03-REQ-03 — The Energiemosaik licence is recorded

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want to know which inputs restrict
the commercial use of the results, so that no result with a non-commercial input goes into
a paid study.

**Description.** Energiemosaik is CC BY-NC-SA 3.0 AT. It stays the default key for the AT35
split; the licence-clean key of [F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies) is selectable. Results produced with
Energiemosaik are a derivative under a non-commercial share-alike licence and may only be used
non-commercially until a commercial licence exists. No commercial option and no newer release
were found (retrieved 2026-10-15).

**Acceptance criteria.**
1. The AT registry records the licence, the data year 2019, the release 2022-03 and the
   consequence for paid studies. [I]
2. A run that uses the Energiemosaik key records the non-commercial licence in its
   metadata ([F-DA-09-REQ-03](data.md#f-da-09-req-03--every-result-states-its-licence)). [T]

**Benefit / effort.** High: results with a non-commercial input stay out of paid studies, which keeps their use legally correct. Low: a registry entry and a metadata field.

### F-ED-05-REQ-01 — Cooling electricity enters as a temperature-driven Load

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [M] [I] | [F-ED-05](../FEATURE-MAP.md#f-ed-05), [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-SN-03](../FEATURE-MAP.md#f-sn-03) |

**User story.** As an AGGM modeller, I want cooling demand to rise in hot hours and hot
years, so that summer peaks and climate scenarios are depicted.

**Description.** The NEA combines heating, cooling and hot water in one category, and the
Austrian base load excludes the whole category, so cooling is missing today. HT deducts the cooling electricity from the same category before it builds the
heat Loads ([F-HT-02-REQ-06](heat.md#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)), so nothing is counted twice. Upstream has no cooling
Load; JRC-IDEES carries space-cooling electricity per country. Outside Austria the measured
ENTSO-E load already contains cooling, so a European cooling Load first needs a deduction
(candidate).

**Acceptance criteria.**
1. The Austrian base-year cooling energy is the JRC-IDEES space-cooling electricity for
   Austria in the latest year of the dataset (2023), with the dataset version pinned in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). [T]
2. It is split into residential and services by an exogenous share and distributed below
   NUTS2 with the key of that sector ([F-ED-03](../FEATURE-MAP.md#f-ed-03)), not with a separate key.
   [T]
3. Its hourly profile follows the cooling-degree hours of the weather-year cutout
   temperature above a threshold. [T]
4. Its horizon path is a separate exogenous factor per horizon and scenario, not the
   base-load factor of [F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total). [T] [I]
5. It is reported as its own carrier, and neither the base load nor HT counts it again.
   [M]

**Depends on.** Research check: the residential/services share of Austrian cooling
electricity, the cooling-degree threshold temperature and the cooling path per horizon and
scenario, done before implementation.

**Benefit / effort.** Medium: summer peaks in Vienna and the services sector. Medium:
three sourced inputs and one profile rule.

### F-ED-06-REQ-01 — Sectoral profiles replace the residual ENTSO-E shape in Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-ED-06](../FEATURE-MAP.md#f-ed-06), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-IN-02](../FEATURE-MAP.md#f-in-02) |

**User story.** As an AGGM modeller, I want Austrian ED sectors to have
appropriate hourly profiles, so that peaks, flexibility needs and residual load are right.

**Description.** Sectoral profiles replace the measured ENTSO-E shape for Austrian AC Loads
wherever a profile is available. Where the measured shape is still used, its pumping may stay
inside it; the industry energy is not in the base load
([F-ED-02-REQ-04](#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland)). No fixed-ratio heuristics shape Austrian profiles. The APCS
synthetic profiles are normalised, calendar-aligned sector profiles; each sector uses one
general profile (households H0, services G0, agriculture L0), so no weighting of the
business-type profiles is needed. APCS reserves all rights, so AGGM asks for permission. Until it is given, the
workflow downloads the profiles from apcs.at directly, pinned per calendar year with a checksum, and they
are not archived. Railway annual demand, regional allocation, profiles and
growth are TR's, including the urban-rail mapping and matching supply boundary
([F-TR-06-REQ-01](transport.md#f-tr-06-req-01--separate-rail-and-urban-rail-coverage)…06). Railway profiles follow TR's timetable and capacity-model hierarchy,
[F-TR-06-REQ-04](transport.md#f-tr-06-req-04--railway-temporal-source-hierarchy).

**Acceptance criteria.**
1. Residential, services and agriculture use the APCS synthetic load profiles H0, G0 and L0
   respectively, for the calendar year of the weather year, converted to the model time
   zone. [T]
2. ED's electricity interface uses TR's railway profile and energy definitions,
   [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)/04, without an independently generated or calibrated rail profile. [T]
3. Where no ED sector profile exists, the Load keeps the measured ENTSO-E shape of the load
   year, pumping included. [I]
4. In the base year, the sum of the Austrian sector profiles plus the other modelled loads is
   reported at 3H next to the APG load of the weather year and per month next to the E-Control Endverbrauch, with a
   plot and without pass or fail ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
5. Annual ED carrier energies stay at [F-ED-02-REQ-04](#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland) and [F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total). Railway demand
   and its own path follow [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)/06, with no duplicate energy or ED scaling. [T] [I]
6. Rail flexibility and its exclusion from the BEV subsystem follow [F-TR-06-REQ-01](transport.md#f-tr-06-req-01--separate-rail-and-urban-rail-coverage);
   ED does not add independent railway flexibility. [T]

**Depends on.** Research check: permission of APCS to use and archive the load profiles
(https://www.apcs.at/impressum-rechtshinweise, retrieved 2026-12-16: no licence is granted).

**Benefit / effort.** High: household and commercial peaks differ, and that difference drives
Austrian flexibility and peak capacity. Medium: the APCS
profiles are public; retrieval per year and validation against APG and E-Control.

### F-ED-07-REQ-01 — The electric-heating deduction equals what HT supplies and never exceeds the node's load

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-ED-07](../FEATURE-MAP.md#f-ed-07), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-SC-05](../FEATURE-MAP.md#f-sc-05) |

**User story.** As an AGGM modeller, I want heating electricity to be counted exactly once,
in the base load or in the heat sector, so that total electricity demand is neither inflated
nor short.

**Description.** In Austria the base load excludes the NEA Raumklima und Warmwasser
electricity (11.86 TWh in 2024), and HT serves the whole heat demand endogenously. Outside
Austria, upstream deducts the JRC electric heating of `energy_totals_year` 2023. The
AT value jumps from 2.99 to 7.21 TWh between 2022 and 2023; Austria no longer uses it. The no-negative-Load
invariant and the removal of the clip are [F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads). What ED owns is the demand-side
cause: outside Austria the heat deduction uses the population key while the measured load
uses the energy-atlas key, so the deduction can exceed the node's load. In Austria the rebuild removed the
negative hours.

**Acceptance criteria.**
1. In Austria, the heat demand HT serves includes the useful heat behind the NEA
   electricity that the base load excludes. No part is in both, and no part is in neither,
   except cooling until [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load). [M]
2. At every non-AT node, the deducted electric heating equals the upstream electric heat
   supply of the same `energy_totals_year`, except for energy that criterion 3 cuts off, which is
   reported per node. [T]
3. At every node the deducted electric heating never exceeds the node's base load in any
   snapshot: the load and the deduction use consistent keys, or the deduction is bounded
   by the node's load. [T]

**Depends on.** [F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads) (a remaining negative Load fails the run; listed edge cases
are not a solution).

**Benefit / effort.** High: heating is the largest electricity component outside the base
load. Medium: consistent keys for load and deduction.

### F-ED-08-REQ-01 — The Austrian system demand follows the ÖNIP definition and is tested against ÖNIP

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-ED-08](../FEATURE-MAP.md#f-ed-08), [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-RG-01](../FEATURE-MAP.md#f-rg-01), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the model's Austrian electricity
demand defined like ÖNIP's, so that a deviation means a real difference, not a different
definition.

**Description.** ÖNIP Table 4 counts:
- the demand of the sectors;
- the energy sector's own use: power plants, PHS and battery losses, large heat pumps, DRI;
- grid losses (*Transportverluste*), transmission and distribution together;
- electrolysis.

| ÖNIP line | Model components |
|---|---|
| Transport | road and rail electricity |
| Buildings | residential and services base load, cooling, decentral heat pumps and resistive heaters |
| Agriculture | agriculture base load, machinery electricity, electricity for agriculture heat |
| Industry | industrial electricity, incl. DRI where NEFI books it there |
| Energy sector | own use of power plants, PHS and battery losses, large heat pumps, pipeline compression, carbon capture |
| Transport losses | losses of AC lines, DC links and the distribution grid |
| Conversion input | electrolysis and other conversion to fuels |

It excludes gross pumping.

The model leaves out demand that ÖNIP contains. These amounts are deducted from the ÖNIP total
(90 / 121 TWh in 2030 / 2040, NIP scenario), so that both sides count the same
([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)): industrial autoproduction behind the gate, about 7 TWh
([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)); railway electricity from ÖBB's own plants, about 1 TWh; and the own use of
power plants as far as the modelled fleet is net ([F-PP-09-REQ-06](powerplants.md#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way)).

The test exists, but its definition is defective: it counts Loads plus Links without distribution
losses, transmission losses, plant own use or storage losses. ED delivers the components; RG and VC own the
definition used in law and validation. The test is the guard of the calibration in
[F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total): a failure means the factor is retuned and the new reference run recorded,
or the deviation is explained. In the scenario `baseline` the guard is a test that can fail; in
every other scenario the ÖNIP comparison is the plausibility band of [F-VC-09-REQ-01](validation-calibration.md#f-vc-09-req-01--future-austrian-electricity-demand-is-shown-against-projected-values).

**Acceptance criteria.**
1. The model reports Austrian system demand per horizon in the ÖNIP Table 4 lines with the
   components of the table; every Austrian electricity use is in exactly one line. [M] [T]
2. A test fails when the Austrian total in 2030 or 2040 deviates from the reduced ÖNIP total by more
   than the tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). The reduction is listed per item, horizon and source. It is the guard of the
   base-load calibration ([F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total)). [T]
3. The deviation per ÖNIP line is reported, so that a pass caused by offsetting errors is
   visible. [M]

**Depends on.** Research check: what ÖNIP counts as *Transportverluste* and where it books DRI and
large heat pumps, and the amounts to deduct per horizon, done before implementation.

**Benefit / effort.** High: the defective definition steers the base-load factor and with it
Austrian demand. Low: the components exist.

### F-ED-09-REQ-01 — European base load stays measured, with an optional Austrian factor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] | [F-ED-09](../FEATURE-MAP.md#f-ed-09), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-PF-02](../FEATURE-MAP.md#f-pf-02) |

**User story.** As an AGGM modeller, I want to see whether a static Europe next to a
growing Austria changes Austrian results, so that I can trust imports and prices.

**Description.** Outside Austria, the base load is the load of the scenario's weather year minus the
deductions, measured where ENTSO-E data exist and the upstream synthetic series otherwise, and is identical in every horizon. Heat pumps and electrolysis grow
endogenously; transport and industry follow the paths of TR and IN. The static default is implemented; the switch is not.

**Acceptance criteria.**
1. By default, the non-AT base load is the load of the weather year after the deductions,
   static across horizons; it builds for every weather year with a registered cutout. [T]
2. A switch scales the non-AT base load with the Austrian horizon factor; it is off by
   default. [T]
3. A run pair with and without the switch reports the effect on Austrian net imports,
   prices and capacities. [M]
4. The annual base load of each country before the deductions is reported next to the electricity
   consumption of the same year in Eurostat `nrg_bal_c`, with the deviation; it never fails a run. [M]

**Benefit / effort.** Medium: it bounds the effect of the static European base load on Austrian imports and prices. Medium: the switch, a run pair and the per-country report.

### F-ED-10-REQ-01 — Austrian agriculture machinery energy starts at the NEA base year and follows sourced paths

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-ED-10](../FEATURE-MAP.md#f-ed-10), [F-CA-01-REQ-12](carbon-accounting.md#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector) |

**User story.** As an AGGM modeller, I want Austrian farm machinery to use the energy and the
split between diesel and electricity that the statistics show, so that the agriculture energy
balance matches in 2025 and follows a sourced path afterwards.

**Description.** ED owns the Austrian agriculture machinery energy, oil and electricity
together. In 2025 the total and its split equal the agriculture traction energy of the NEA
source year. After 2025 the total
is the NEA value times the ratio of the agriculture energy demand of that horizon to 2025 in the
UBA scenario that CA uses for agriculture emissions
([F-CA-01-REQ-12](carbon-accounting.md#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector)). Only the trend is taken from UBA, because its agriculture
total covers more than machinery. The electric share follows TR's exogenous shares of the truck
class (≥3.5 t), because farm machinery works at high load away from chargers, as trucks do
([F-TR-04-REQ-02](transport.md#f-tr-04-req-02--exogenous-kilometre-shares)). Outside Austria the machinery Loads are not changed.

**Acceptance criteria.**
1. In 2025 the Austrian machinery energy (oil plus electricity) equals the NEA source-year
   traction energy of agriculture (2.41 TWh for 2024), with the NEA electric share (none in
   NEA 2024). [T]
2. After 2025 the Austrian machinery total per horizon equals the 2025 value times the ratio of
   the configured UBA scenario (baseline WAM). [T]
3. The electric share per horizon is read from TR's truck shares and is no setting of its own; the
   electrified work uses electricity at TR's consumption ratio of electric to combustion
   trucks, the rest uses oil. [T]
4. Inside a Bundesland the machinery Loads are split by the agricultural area without alpine pastures
   (Agrarstrukturerhebung 2020), whichever key the run uses for the base load. [T]

**Depends on.** Research check: the agriculture energy demand per horizon of the UBA scenarios
(REP-0995), done before implementation.

**Benefit / effort.** High: sets about 2.4 TWh of Austrian diesel and the electrification of
farm machinery. Medium: the NEA base year, the UBA path and the electric share per horizon.

### F-ED-11-REQ-01 — New large loads enter as exogenous regional Loads behind a switch

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [I] | [F-ED-11](../FEATURE-MAP.md#f-ed-11), [F-IN-14](../FEATURE-MAP.md#f-in-14), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM stakeholder (APG), I want announced large consumers such as data
centres to be added where they connect, so that the model reflects connection requests.

**Description.** APG's grid development plan lists about 2.5 GW of data-centre connection
requests. One site in Upper Austria plans up to 1.31 TWh/a, rising to 4.4 TWh/a (Netz OÖ
via ORF, secondary source). Large loads are off by default for two reasons: a request is not a project,
and the base load is already scaled to the ÖNIP total ([F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total)), which
implicitly contains part of such growth. A scenario that switches them on adds them on top of that total.

**Acceptance criteria.**
1. AGGM delivers the list of large loads for a scenario that switches them on: per region, horizon and annual
   energy, each with a source; the profile is
   constant unless the source names another. [I]
2. A switch per scenario controls them; it is off by default. [T]
3. They are reported as their own carrier, separate from the base load. [T]

**Benefit / effort.** Medium: data centres may exceed the growth of the whole base load when
switched on. Low: sourced regional Loads behind a switch.

## Relevant related domains and requirements

| Item | Owner | ED role |
|---|---|---|
| TYNDP prosumer / behind-the-meter data (TYNDP 2026 BTM package: AT, CH, DE, HU) | OT §4.17 ([F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) | input of the BTM prosumer candidate |
| Electric heating, heat pumps; Austrian electric-heating stock; process heat of households and services stays in the base load | HT §4.7 ([F-HT-02-REQ-07](heat.md#f-ht-02-req-07--heat-demand-is-space-heat-and-hot-water-only), [F-HT-04-REQ-04](heat.md#f-ht-04-req-04--existing-austrian-heat-pumps-and-direct-electric-heaters-do-not-depend-on-jrc-idees)) | deduction contract ([F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)) |
| Industry electricity and profiles, weekday shift | IN §4.8 ([F-IN-02-REQ-01](industry.md#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node); net of autoproduction, [F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) | — |
| Road, rail and urban-rail demand definitions; railway allocation, profiles and path; ÖBB supply boundary and rail key | TR §4.9 ([F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-TR-05](../FEATURE-MAP.md#f-tr-05), [F-TR-06](../FEATURE-MAP.md#f-tr-06); [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model), [F-TR-06-REQ-05](transport.md#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities)) | ED retains the electricity/base-load interface and no-double-counting contract |
| Rail counted once | TR §4.9 ([F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)) | the ED carriers exclude rail ([F-ED-02-REQ-04](#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland)) |
| Measured ÖBB traction profile as a reference for TR's timetable/capacity proxy | TR §4.9 ([F-TR-06-REQ-04](transport.md#f-tr-06-req-04--railway-temporal-source-hierarchy)) | none |
| National consumption in EAG §4(2) | RG §4.15 ([F-RG-01](../FEATURE-MAP.md#f-rg-01)) | components ([F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip)) |
| Pipeline compression (NEA 0.22 TWh) | GG ([F-GG-07-REQ-01](gasgrid.md#f-gg-07-req-01--compression-energy)) | — |
| Electrolysis | H2 §4.11 | — |
| Distribution and transmission losses, the low-voltage bus | EG §4.2 | — |
| PHS pumping | HY §4.4 | — |
| Power-plant own use; own use of refineries and gas facilities | PP §4.5 (power plants; the fleet is net, and a check against a gross statistic subtracts own use per technology); refineries and gas facilities are not modelled and subtracted from the reference ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)) | balance mapping with VC |
| Rooftop PV including self-consumption | RE §4.3 | self-consumed PV on both sides of the balance or on neither (VC) |
| Population layout | SP §4.1 ([F-SP-06](../FEATURE-MAP.md#f-sp-06)) | consumer ([F-ED-03-REQ-01](#f-ed-03-req-01--the-sub-nuts2-split-uses-austrian-sector-data-never-fixed-ratio-heuristics)) |
| Load year = weather year | SP §4.1 ([F-SP-05](../FEATURE-MAP.md#f-sp-05)) | the measured shape stays wherever no sector profile replaces it ([F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria)) |
| Licence and data classes | DA §5 ([F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)) | fact and fallback ([F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies), [F-ED-03-REQ-03](#f-ed-03-req-03--the-energiemosaik-licence-is-recorded)) |
| No dataset resolves to `latest` | DA §5 ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | ED inputs follow it ([F-ED-02-REQ-01](#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows)) |
| Default tolerances, reference-value module and validation report (the regional validation, the 2025 E-Control bridge, PEMMDB against ENTSO-E and the base-year hourly check stay in ED) | VC §9 ([F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05)) | the checks, components and definitions |
| No negative Loads, removal of the clip | SC §4.18 ([F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads)) | demand-side cause ([F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)) |
| Run ledger in `n.meta` | EQ §11 ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)) | demand-specific entries ([F-ED-01-REQ-01](#f-ed-01-req-01--upstream-base-load-behaviour-is-pinned-by-a-marked-contract-test)) |
| Contract-ledger merge walk | EQ §11 ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) | ED supplies its marked test ([F-ED-01-REQ-01](#f-ed-01-req-01--upstream-base-load-behaviour-is-pinned-by-a-marked-contract-test)) |
| AT integration tests name their requirement | EQ §11 ([F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--at-integration-tests-name-their-requirement)) | ED tests follow it ([F-ED-01-REQ-02](#f-ed-01-req-02--tests-check-the-intended-base-load-behaviour)) |
| AGGM estimates for future Austrian demand | IN §4.8 ([F-IN-14](../FEATURE-MAP.md#f-in-14)) | representation; comparison report for VC |

## Non-goals

- **Industry electricity demand and profiles.** Reason: IN §4.8 owns them ([F-IN-02](../FEATURE-MAP.md#f-in-02)).
- **BEV and road electricity.** Reason: TR §4.9 owns them, including the BEV battery bus,
  DSM and charger Loads ([F-TR-02](../FEATURE-MAP.md#f-tr-02)).
- **Railway annual demand, regional allocation, profile and growth.** Reason: TR §4.9 owns
  them ([F-TR-06-REQ-01](transport.md#f-tr-06-req-01--separate-rail-and-urban-rail-coverage)…07). ED retains the electricity/base-load interface, not a competing
  NEA total, regional key, fallback profile or uniform rail scaling factor.
- **Heat pumps and direct electric heating demand.** Reason: HT §4.7 owns them. ED
  keeps only the deduction contract.
- **The national-consumption definition for EAG §4(2).** Reason: RG §4.15 owns it ([F-RG-01](../FEATURE-MAP.md#f-rg-01)).
- **Electrolysis, pipeline compression, distribution losses and PHS pumping.** Reason: H2,
  GG, EG and HY own them respectively.
- **Energy-sector own use** (refineries, gas facilities, power plants, district-heat plants).
  Reason: it is not ED demand. PP owns power-plant own use; the own use of refineries and gas
  facilities is not modelled ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)); district-heat plants go to PP or HT. See the related-domains table.
- **Demand-side flexibility of the base load** (smart appliances, tariffs). Reason: EVs,
  heat and batteries already carry flexibility.
- **Default tolerances of the base-load validation.** Reason: VC §9 sets them
  ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)); the checks themselves stay in ED.
- **The no-negative-Load invariant and the clip.** Reason: SC §4.18 owns them
  ([F-SC-05-REQ-01](solve-constraints.md#f-sc-05-req-01--no-negative-loads)). ED keeps the demand-side cause ([F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load)).
- **Licence and data-class rules.** Reason: DA §5 owns them. ED states the fact and the
  fallback.
- **Visualisations and residual-load evaluation.** Reason: out of scope of this
  specification (§8).
- **Calibrating non-AT countries beyond the measured ENTSO-E load.** Reason: §9 non-goal;
  European base load stays as reported by ENTSO-E, and a sourced per-country path is a
  candidate.

## Known shortcomings

- **Energiemosaik results are non-commercial.** Results produced with the default
  Energiemosaik key (CC BY-NC-SA 3.0 AT) may only be used non-commercially
  ([F-ED-03-REQ-03](#f-ed-03-req-03--the-energiemosaik-licence-is-recorded)). A commercial licence, or a run with the licence-clean key
  ([F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies)), removes it.
- **No Austrian cooling electricity.** The base load excludes the NEA category that holds
  cooling, so summer peaks and climate effects on cooling are missing. [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) removes
  it.
- **2050 base load held at the 2040 factor.** ÖNIP gives no 2050 figure, so the 2050 Austrian
  base load is not calibrated to a projection ([F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total)). A sourced 2050 target on the
  ÖNIP definition removes it.
- **Static European base load.** Outside Austria the base load is the load of the weather year in
  every horizon, so European demand growth outside the endogenous sectors is missing
  ([F-ED-09-REQ-01](#f-ed-09-req-01--european-base-load-stays-measured-with-an-optional-austrian-factor)). The sourced per-country path candidate removes it.
- **Electric share of farm machinery taken from trucks.** No sourced path of the electric
  share of Austrian agricultural machinery exists, so TR's truck shares stand in
  ([F-ED-10-REQ-01](#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths)). A sourced machinery path removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Sourced per-country base-load path for Europe (TYNDP 2024 or ERAA, endogenous parts removed) | §3 item 11 | ED / OT |
| Measured hourly Austrian load profiles from DSOs or AGGM data | IN §4.8 analogue (AGGM measured profiles for industry) | ED |
| Behind-the-meter prosumer generation and demand reduction from TYNDP prosumer / BTM data (TYNDP 2026 BTM package: AT, CH, DE, HU); OT delivers the data ([F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) | TYNDP 2026 BTM package | ED |
| European cooling Load from JRC-IDEES per country, with the cooling share first deducted from the measured ENTSO-E load, and its own cooling factor per horizon | [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) | ED / OT |
| Regional validation of the base load: households and services per Bundesland against the E-Control *Abgabe an Endverbraucher nach Netzgebieten* with the definition differences stated; NUTS3 values against the AGGM estimates ([F-IN-14-REQ-05](industry.md#f-in-14-req-05--a-report-compares-the-estimates-with-every-run-that-uses-them)). No DSO publishes consumption per municipality. | E-Control *Abgabe an Endverbraucher nach Netzgebieten* | ED |
| 2025 bridge to the E-Control *Bilanz elektrischer Energie*: each line (Endverbrauch 66.56, Netzverluste 3.12, Eigenbedarf 1.84, Pumpspeicher 5.73 TWh) mapped to model components and owners (losses EG, pumping HY, own use PP and GG, Endverbrauch ED, IN, TR, HT, GG), compared component by component, self-consumed PV on both sides or on neither | E-Control *Bilanz elektrischer Energie* | ED |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria, Nutzenergieanalyse (`NEAAustriaDaten.ods`): electricity per Bundesland, sector and useful-energy category, 2005–2024; release 11.12.2025, next release (data year 2025) due 11.12.2026; the file is overwritten every year and has no versioned URL. Categories: Raumklima und Warmwasser (heating, cooling and hot water combined), Prozesswärme < 200 °C and > 200 °C, Standmotoren, Verkehr, Beleuchtung und EDV, Elektrochemie. 2024 electricity (TWh): households 21.30, of which 9.69 Raumklima und Warmwasser; services 11.30, of which 2.16; agriculture 1.41, of which traction 0.00; Eisenbahn 1.50; Rohrfernleitungen 0.22; total 62.70 | [F-ED-02-REQ-01](#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows), [F-ED-02-REQ-04](#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland), [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load), [F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load), [F-ED-10-REQ-01](#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths) | 2026-10-15 |
| E-Control, Betriebsstatistik *Bilanz elektrischer Energie* (`BStGes-JR1_Bilanz.xlsx`, data status May 2026). 2025: Endverbrauch 66 556 GWh, Netzverluste 3 119 GWh, Eigenbedarf 1 841 GWh, Pumpspeicher 5 725 GWh. Endverbrauch includes the non-electric energy sector and self-consumed PV, which E-Control estimates with pvlib (method note, March 2024). *Abgabe an Endverbraucher nach Netzgebieten* gives the public-grid delivery per Bundesland grid area, households versus others, for 2023–2025 | [F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria); candidates (regional validation, 2025 bridge) | 2026-10-15 |
| APG / ENTSO-E actual total load; APG annual analysis 2025. Includes losses; excludes pumping since 1.1.2015 and self-consumed PV. Rail at 16.7 Hz and own use are not documented | [F-ED-01-REQ-01](#f-ed-01-req-01--upstream-base-load-behaviour-is-pinned-by-a-marked-contract-test), [F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria) | 2026-10-15 |
| ÖNIP (BMK, final version April 2024, https://www.bmwet.gv.at/Services/Publikationen/publikationen-energie/netzinfrastrukturplan.html), Table 4, p. 39, "NIP Szenario": 90 TWh (2030) and 121 TWh (2040). Gross definition: sectors plus energy-sector consumption (DRI, power-plant own use, storage losses of PHS and batteries, large heat pumps), transport losses and conversion input (electrolysis, 16 TWh in 2040); gross pumping is not included. Builds on UBA Transition 2023. "121 ±10 %" appears in no ÖNIP document | [F-ED-02-REQ-03](#f-ed-02-req-03--documentation-and-config-comments-match-the-model-and-the-sources), [F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total), [F-ED-08-REQ-01](#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip) | 2026-10-15 |
| Umweltbundesamt REP-0882 (2023): Transition reaches 93 / 125 / 116 TWh in 2030 / 2040 / 2050; rows Verkehr, Gebäude, Landwirtschaft, Industrie, Sektor Energie, Transportverluste and Umwandlungseinsatz; households/services and rail/road are not split. REP-0995 (2025): WEM and WAM only | [F-ED-02-REQ-03](#f-ed-02-req-03--documentation-and-config-comments-match-the-model-and-the-sources), [F-ED-02-REQ-05](#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total) | 2026-10-15 |
| APCS synthetic load profiles: H0, G0–G7, L0–L2 and others, 15 min, one zip per calendar year from 2004 to 2029; each profile normalised to 1 000 kWh/a and aligned to the weekdays and holidays of its year; no licence stated | [F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria) | 2026-10-15 |
| ÖBB-Infrastruktur, *Zahlen Daten Fakten* 2023: traction energy at the overhead line 1 642 GWh/a; supply 36 % own plants, 25 % partner plants, 39 % via converters from the 50 Hz grid; no public hourly profile | rail interface with TR ([F-ED-06-REQ-01](#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria)) | 2026-10-15 |
| Energiemosaik Austria (BOKU): data package March 2022, data year 2019; the current download is byte-identical to `2022-03`; licence CC BY-NC-SA 3.0 AT, no commercial option or update plan found; no electricity carrier, *Motoren / Elektrogeräte* per sector is the proxy | [F-ED-02-REQ-01](#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows), [F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies), [F-ED-03-REQ-03](#f-ed-03-req-03--the-energiemosaik-licence-is-recorded) | 2026-10-15 |
| Statistik Austria, Agrarstrukturerhebung 2020 (full census): livestock and agricultural area per municipality via STATcube, CC BY 4.0. AMA INVEKOS farmsteads (`2026-1`, CC BY 4.0): locations without livestock | [F-ED-10-REQ-01](#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths), [F-ED-03-REQ-02](#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies) | 2026-10-15 |
| Statistik Austria register `statistik-at-regions` 2025: municipality population and NUTS3 codes | [F-ED-02-REQ-01](#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows), [F-ED-03-REQ-01](#f-ed-03-req-01--the-sub-nuts2-split-uses-austrian-sector-data-never-fixed-ratio-heuristics) | 2026-10-15 |
| APG Netzentwicklungsplan 2025: connection requests include about 2.5 GW of data centres (BMWET/APG press slides, 2026-04-07) | [F-ED-11-REQ-01](#f-ed-11-req-01--new-large-loads-enter-as-exogenous-regional-loads-behind-a-switch) | 2026-10-15 |
| Netz OÖ via ORF (secondary source): data-centre site in Upper Austria, 1.31 TWh/a rising to 4.4 TWh/a | [F-ED-11-REQ-01](#f-ed-11-req-01--new-large-loads-enter-as-exogenous-regional-loads-behind-a-switch) | — |
| Eurostat `nrg_bal_c`: EU-27 final electricity 2 460.5 TWh in 2013, 2 394.0 TWh in 2024 (DE −10 %, FR −12 %, IE +32 %) | [F-ED-09-REQ-01](#f-ed-09-req-01--european-base-load-stays-measured-with-an-optional-austrian-factor); candidate European path | 2026-10-15 |
| ENTSO-E/ENTSOG TYNDP 2024 scenarios (CC BY 4.0) | candidate European path | 2026-10-15 |
| ENTSO-E ERAA 2025 demand data up to 2035 and PEMMDB, licence not stated | candidate European path | 2026-10-15 |
| JRC-IDEES (sector weights, space-cooling electricity per country) | [F-ED-01-REQ-03](#f-ed-01-req-03--the-base-load-splits-into-sectoral-loads-without-a-remainder-at-every-node), [F-ED-05-REQ-01](#f-ed-05-req-01--cooling-electricity-enters-as-a-temperature-driven-load) | — |
| JRC energy atlas raster (total electricity 2019) | [F-ED-01-REQ-01](#f-ed-01-req-01--upstream-base-load-behaviour-is-pinned-by-a-marked-contract-test), [F-ED-03-REQ-01](#f-ed-03-req-01--the-sub-nuts2-split-uses-austrian-sector-data-never-fixed-ratio-heuristics), [F-ED-07-REQ-01](#f-ed-07-req-01--the-electric-heating-deduction-equals-what-ht-supplies-and-never-exceeds-the-nodes-load) | — |
| ENTSO-E TYNDP 2026 behind-the-meter package (AT, CH, DE, HU) | candidate BTM prosumer | — |
