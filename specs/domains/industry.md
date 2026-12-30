# §4.8 Industry demand

## Requirements index

| ID | Description |
|---|---|
| [F-IN-01-REQ-01](#f-in-01-req-01--upstream-industry-behaviour-is-pinned-in-the-contract-ledger) | Every upstream and PyPSA-DE industry behaviour the AT layer relies on has a row in the contract ledger with its status. |
| [F-IN-01-REQ-02](#f-in-01-req-02--tests-check-the-intended-industry-behaviour) | Tests check industry Loads, profiles, keys and the `H2 for industry` bus against independent expectations, not against the inputs they were built from. |
| [F-IN-01-REQ-03](#f-in-01-req-03--industry-inputs-have-pinned-versions) | Every industry dataset is pinned with an archive row; the NEA statistic and the NEFI scenario data change only by a deliberate bump. |
| [F-IN-01-REQ-04](#f-in-01-req-04--industry-data-chains-fail-loudly) | Unmapped carriers, sectors, regions, duplicate or missing targets stop the build instead of being dropped silently. |
| [F-IN-01-REQ-05](#f-in-01-req-05--industry-features-work-for-every-configuration) | Industry features work for every horizon set, resolution, clustering and toggle state; a toggle switches graph and code together ([F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together)). |
| [F-IN-01-REQ-06](#f-in-01-req-06--documentation-matches-the-model-and-the-sources) | The industry documentation states the load boundary, the data chain, the profiles and their scope as the code does. |
| [F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary) | The 2025 Austrian industry Loads per carrier, sector and Bundesland come from the latest pinned NEA plus the Energiebilanz items of the gate boundary. |
| [F-IN-01-REQ-08](#f-in-01-req-08--every-nea-sector-maps-to-one-pypsa-at-sector) | The 13 NEA industry sectors are the PyPSA-AT industry sectors; every NEFI sector maps to one of them. |
| [F-IN-01-REQ-09](#f-in-01-req-09--nefi-2025-is-a-validation-check-of-the-base-year) | NEFI 2025 is compared with the NEA per carrier and sector; it is not a model input for the base year (currently 2025). |
| [F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node) | Industrial electricity follows aligned sector profiles; electrified demand uses the same profile with no exogenous peak shaving, and the peak effect is documented. |
| [F-IN-03-REQ-01](#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply) | `H2 for industry` is a dedicated bus per node; IN owns its demand per sector, H2 its grid supply; methane pyrolysis is off in the MVP; a negative `H2 for industry` Load is clipped to zero, any other negative Load fails the build. |
| [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration) | Austrian production and steel routes follow the configured NEFI scenario; base-year boundary and sector set remain consistent. |
| [F-IN-05-REQ-02](#f-in-05-req-02--production-outside-austria) | Production outside AT and DE stays at the JRC-IDEES reference; DE keeps the PyPSA-DE updates. |
| [F-IN-05-REQ-03](#f-in-05-req-03--association-and-company-data-validate-the-path) | Association statistics validate the Austrian base year and path; company plans enter as named sensitivities. |
| [F-IN-06-REQ-01](#f-in-06-req-01--austrian-gas-and-hydrogen-for-industry-follow-measured-hourly-profiles-per-nuts3) | Austrian gas for industry (incl. CC) and H2 for industry follow one hourly profile per NUTS3 region from aggregated AGGM data. |
| [F-IN-06-REQ-02](#f-in-06-req-02--gas-profiles-outside-austria) | Gas for industry outside Austria follows sector profiles where a source exists. |
| [F-IN-06-REQ-03](#f-in-06-req-03--profiles-of-the-other-industry-carriers) | Solid biomass, oil, coal and process emissions are flat, and oil and coal need no profile; low-temperature heat for industry follows the building profile for its space-heat share. |
| [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate) | Industry Loads are final energy delivered to the plant gate, incl. non-energy feedstock and coal for steel (coke converted to coal); nothing produced behind the gate is a Load. |
| [F-IN-07-REQ-02](#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate) | Ammonia is counted at the gate (`ammonia: false`); Austrian feedstock gas of plants with on-site reforming is gas for industry. |
| [F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate) | Industrial electricity is net of autoproduction; fuels to on-site plants are industry Loads; autoproducer plants are not in the fleet. |
| [F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year) | One configuration key scales yearly production per country and sector; for Austria only relative factors on the NEFI final energy. |
| [F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory) | Austrian process emissions per sector come from a sourced national data set and match it in the base year. |
| [F-IN-09-REQ-02](#f-in-09-req-02--austrian-process-emissions-follow-the-sectors-nefi-final-energy) | After the base year, Austrian process emissions per sector follow the sector's NEFI final energy. |
| [F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data) | Austrian industry demand is distributed to NUTS3 by plant sites, weighted by energy use; LFiP and AIT keys can be selected once implemented. |
| [F-IN-10-REQ-02](#f-in-10-req-02--the-austrian-site-distribution-stays-constant) | Every horizon uses the base-year distribution of each Austrian industry sector. |
| [F-IN-10-REQ-03](#f-in-10-req-03--industry-outside-austria-keeps-the-site-based-key) | Outside Austria, industry is distributed by the upstream site-based key, with a documented exception list of nodes with explicit shares. |
| [F-IN-11-REQ-01](#f-in-11-req-01--the-nefi-data-are-one-documented-iamc-table-in-the-repository) | The NEFI values for POI and ZEM are one IAMC table in the repository; a deterministic script converts the workbook of AIT, which is not public. |
| [F-IN-12-REQ-01](#f-in-12-req-01--a-carrier-gets-a-for-industry-bus-only-for-a-stated-reason) | A carrier gets a `for industry` bus only where a CC option, CO2 attribution or on-site supply attaches to it. |
| [F-IN-12-REQ-02](#f-in-12-req-02--low-temperature-heat-for-industry-is-district-heat-delivered-to-sites) | Low-temperature heat for industry is district heat delivered to industrial sites; ambient heat is not part of it. |
| [F-IN-12-REQ-03](#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked) | Solid biomass for industry contains no combustible waste; the fossil CO2 of waste burnt behind the gate is booked as an emission. |
| [F-IN-13-REQ-01](#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once) | Industrial waste heat and heat sold by autoproducer CHPs supply district heat at the industrial site and do not change the industry Loads. |
| [F-IN-14-REQ-01](#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition) | AGGM's scaled demand estimates are one immutable file per edition (`aggm_estimates_{yyyy}.csv`), per NUTS3, carrier, year and scenario, pinned in the dataset registry. |
| [F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads) | One switch replaces the exogenous Austrian Loads of every mapped carrier with the estimates, for future horizons only; unmapped carriers are left out. |
| [F-IN-14-REQ-03](#f-in-14-req-03--production-amounts-stay-unchanged) | The estimates split over the replaced Loads in proportion to their defaults; industrial production amounts stay unchanged. |
| [F-IN-14-REQ-04](#f-in-14-req-04--a-new-edition-cannot-change-totals-by-more-than-a-quarter) | A test fails when a national total of the estimates lies outside 75–125 % of the default demand. |
| [F-IN-14-REQ-05](#f-in-14-req-05--a-report-compares-the-estimates-with-every-run-that-uses-them) | Every run with the switch on writes a report that compares the estimates with the run per NUTS3 and nationally. |

## Introduction

The industry domain covers the final energy that Austrian and European industry takes from
the grids per carrier, region and hour, its path to 2050, and the process and combustion
emissions it causes. Industry is where methane and hydrogen demand remain in the long run,
so the domain sizes the Austrian gas and hydrogen grids and industrial carbon capture.

Terms used throughout:

- **Gate**: the boundary of a plant site. Final energy demand (FED) is the energy delivered
  per carrier to the site. Everything produced and used behind the gate (on-site power,
  steam, steelworks gases, coke, process heat above 500 °C) is not a Load.
- **Industry sector**: the NEA branches of *Produzierender Bereich* (Statistik Austria
  Standarddokumentation NEA, Table 4, ÖNACE mapping) and their PyPSA-Eur counterparts.
- **Production amount**: physical output per sector, country and year. Outside Austria,
  energy per carrier follows from the PyPSA-Eur conversion factors (sector ratios). Austrian
  Loads come from the late Load patch of [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration), not from production amounts.

Research checks before implementation:
- Research check: fill URL and retrieval date for the Main sources marked —, done before
  implementation.

## Non-functional Requirements

### F-IN-01-REQ-01 — Upstream industry behaviour is pinned in the contract ledger

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [I] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-IN-05](../FEATURE-MAP.md#f-in-05), EQ, [F-WF-04](../FEATURE-MAP.md#f-wf-04) |

**User story.** As an AGGM modeller, I want every upstream industry behaviour the AT layer
relies on to be listed with its status, so that an upstream merge cannot change industry
demand unnoticed.

**Description.** The contract ledger lists the upstream industry build chain (production per
country and its route split, sector ratios, distribution key, energy demand per node),
`add_industry`, the PyPSA-DE industry modifications (production update, annual scaling of
DE Loads) and the negative-load clip, with the configuration keys they read.

**Acceptance criteria.**
1. Each upstream rule and function of the industry chain that the AT layer consumes or
   overrides has a ledger row with its status. [I]
2. Each PyPSA-DE industry modification has a row that states the countries it applies to. [I]

**Benefit / effort.** Low: traceability of upstream behaviour; results change only when a merge
changes it. Low: ledger rows.

### F-IN-01-REQ-02 — Tests check the intended industry behaviour

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-IN-03](../FEATURE-MAP.md#f-in-03), [F-IN-06](../FEATURE-MAP.md#f-in-06), EQ |

**User story.** As an AGGM modeller, I want tests that fail when industry demand is wrong,
so that a passing test suite means the industry Loads are right.

**Description.** Tests compare industry Loads, profiles, keys and the `H2 for industry` bus
with expectations derived independently of the inputs they were built from (reference
statistics, hand-computed values, invariants).

**Acceptance criteria.**
1. No industry test derives its expected value from the same file the code under test
   produced. [T]
2. Profile tests check annual energy, calendar alignment and the node set, not only
   normalised shapes. [T]

**Benefit / effort.** Medium: tests catch wrong industry Loads before they reach results.
Medium: independent test data.

### F-IN-01-REQ-03 — Industry inputs have pinned versions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [I] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-IN-06](../FEATURE-MAP.md#f-in-06), [F-IN-11](../FEATURE-MAP.md#f-in-11), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an external researcher, I want each run to state which industry data
versions it used, so that I can reproduce it.

**Description.** Every industry dataset (NEA, Energiebilanz items, NEFI table, FfE
profiles, AGGM profile aggregates, site keys) has a pinned version with an archive row in
the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). A new NEA edition, in particular NEA 2025 after its release, and a new
NEFI table version enter only by a deliberate version bump. The base year uses the latest
published and pinned NEA. The dataset versions of a run are recorded in `n.meta["data"]`.

**Acceptance criteria.**
1. A version bump of the NEA or the NEFI table comes with a diff of the Austrian totals per
   carrier and sector. [I]

**Benefit / effort.** Low: reproducibility without effect on results. Low: registry rows and one
diff per bump.

### F-IN-01-REQ-04 — Industry data chains fail loudly

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02) |

**User story.** As an AGGM modeller, I want the build to stop on unmapped or inconsistent
industry data, so that no demand disappears unnoticed.

**Description.** The industry chain stops with a message on unmapped carriers, unmapped
sectors, regions without key, non-numeric source cells, duplicate targets, missing target
Loads and node names it cannot parse.

**Acceptance criteria.**
1. An NEA carrier or sector without mapping stops the build. [T]
2. A Bundesland or region without distribution key stops the build unless the fallback is
   configured explicitly. [T]
3. A target Load that is missing, duplicated or would be set to zero stops the build. [T]
4. The sum of Austrian industry energy per carrier is equal before and after the
   distribution to regions. [T]
5. The prepared NEA data, which HT, ED and TR read as well, reproduce the published total per Bundesland and
   sector; every excluded row is listed with its energy and the reason. [T]

**Benefit / effort.** Medium: no Austrian industry demand is lost silently. Low: guards in the data chain.

### F-IN-01-REQ-05 — Industry features work for every configuration

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-IN-06](../FEATURE-MAP.md#f-in-06), [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want the industry features to run in every supported
configuration, so that switching resolution or horizons does not break demand.

**Description.** The industry features build and solve for AT10 and AT35, every supported
temporal resolution including segmentation, every horizon set and every weather year. Each
feature has one `enable` toggle ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature)); the toggle switches the workflow inputs and
the code together ([F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together)).

**Acceptance criteria.**
1. Annual industry energy per carrier and region is the same at 365H, 3H, segmented and 1H
   resolution. [T]
2. Each industry feature works for AT10 and AT35. [T]

**Benefit / effort.** Medium: industry energy stays correct at every resolution and clustering.
Low: parametrised tests.

### F-IN-01-REQ-06 — Documentation matches the model and the sources

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [I] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-IN-03](../FEATURE-MAP.md#f-in-03), [F-IN-07](../FEATURE-MAP.md#f-in-07) |

**User story.** As an AGGM stakeholder, I want the industry documentation to say what the
model does, so that I can explain results.

**Description.** The industry documentation states the load boundary, the data chain per horizon, the workflow phase, the node scope of the profiles,
the `H2 for industry` bus and the known limitations.

**Acceptance criteria.**
1. Every statement of the page on scope, phase, resolution and units matches the code. [I]
2. The page states the gate boundary ([F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate)), listing every item inside and outside the
   gate with its statistical source, and the electrification-profile assumption with its
   expected effect on peaks ([F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node)). [I]

**Benefit / effort.** Low: explains results without changing them. Low: one page.

## Functional Requirements

### F-IN-01-REQ-07 — The Austrian base year comes from the NEA on the gate boundary

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-07](../FEATURE-MAP.md#f-in-07), [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an AGGM stakeholder, I want the 2025 industry demand per carrier and
region to match Austrian statistics, so that the base year is defensible.

**Description.** The Austrian 2025 industry Loads per carrier, industry sector and
Bundesland come from the latest pinned NEA (energetic final use, *Produzierender Bereich*)
plus the Energiebilanz items that belong to the gate boundary of [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate):
non-energy use and coal and coke delivered to the steel sites (incl. blast-furnace input).
Fuels to on-site plants enter only together with the netting of their electricity
([F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)), so that no energy is counted twice. Items produced behind the gate are removed. The model has no coke
carrier: coke enters the coal Load in coal equivalent.

**Acceptance criteria.**
1. The Austrian industry Load per carrier equals the reference on the gate boundary
   (NEA energetic final use plus the Energiebilanz items of [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate), same data year)
   within the tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). [V]
2. The sum per Bundesland and carrier equals the same reference within the same VC
   tolerance. [V]
3. Gichtgas and Kokereigas are not part of any Load. [T]
4. The coke-to-coal factor of the coke in `coal for industry` ([F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate) criterion 2) is
   the one that upstream `add_industry` applies; no other coal Load carries coke 1:1. [T]

**Rationale and sources.** The base year uses the NEA, the gate scope of [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate) and
the latest pinned NEA edition; coke enters the coal Load with the upstream coke-to-coal factor. The NEA presents energetic final consumption only (Standarddokumentation §2.1.10);
non-energy use (Eurostat FC_IND_NE 2024: 75,870 TJ) and blast-furnace input (TI_BF_E 2024:
71,132 TJ) are outside the NEA, so the gate boundary adds them from the Energiebilanz
([F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate) crit. 1 and 2).

**Depends on.** [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate), [F-IN-01-REQ-08](#f-in-01-req-08--every-nea-sector-maps-to-one-pypsa-at-sector). Research check: the Energiebilanz 2025
industry detail, done before implementation.

**External dependencies and stakeholders.** Statistik Austria.

**Benefit / effort.** High: it closes the largest Austrian base-year gap (non-energy use and
blast-furnace input, about 41 TWh in 2024). Medium: a second statistic in the data chain.

### F-IN-01-REQ-08 — Every NEA sector maps to one PyPSA-AT sector

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-IN-10](../FEATURE-MAP.md#f-in-10) |

**User story.** As an AGGM modeller, I want a complete sector mapping, so that every
Austrian industrial branch has a demand and a path.

**Description.** Each of the 13 NEA industry sectors (I1–I13: Eisen- und Stahlerzeugung,
Chemie und Petrochemie, Nicht-Eisen Metalle, Steine und Erden / Glas, Fahrzeugbau,
Maschinenbau, Bergbau, Nahrungs- und Genussmittel / Tabak, Papier und Druck,
Holzverarbeitung, Bau, Textil und Leder, Sonstiger Produzierender Bereich) is one PyPSA-AT industry sector.
NEFI reports the same 13 sectors, and each maps to its NEA counterpart. Both mappings live in one data
structure, so that base year and path meet in the same PyPSA-AT sectors. Each sector
carries its own demand and path.

**Acceptance criteria.**
1. The mapping table lists every NEA industry sector exactly once. [T]
2. The same mapping table lists every NEFI sector exactly once, with its PyPSA-AT sector.
   [T]
3. Before the conversion to the gate boundary ([F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary)), sectoral Austrian demand in the
   base year sums to the NEA total of *Produzierender Bereich*, with combustible waste counted as
   its own line. [T]

**Benefit / effort.** High: without it, Austrian sectors lose their demand or path. Low: one
mapping table.

### F-IN-01-REQ-09 — NEFI 2025 is a validation check of the base year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [V] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an AGGM modeller, I want NEFI 2025 compared with the NEA, so that I know
how far the NEFI path starts from base-year statistics.

**Description.** NEFI 2025 per carrier and sector is compared with the NEA base year on the
same boundary. NEFI is not a model input for the base year (currently 2025).

**Acceptance criteria.**
1. A report lists NEFI 2025 against the NEA per carrier and sector with the deviation. [V]
2. No Austrian base-year Load reads a NEFI value. [T]

**Benefit / effort.** Medium: it validates the start of the NEFI path. Low: one report.

### F-IN-02-REQ-01 — Industrial electricity follows aligned sector profiles at every node

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-IN-02](../FEATURE-MAP.md#f-in-02), [F-ED-06](../FEATURE-MAP.md#f-ed-06), [F-SP-05](../FEATURE-MAP.md#f-sp-05) |

**User story.** As an AGGM stakeholder, I want industrial electricity to follow real load
shapes, so that the electricity system sees industrial peaks and weekends.

**Description.** Industrial electricity at every node follows sector-weighted measured
profiles. The profile is aligned by weekday and public holiday to the weather year of the
run and preserves the annual energy, which is applied first (incl. the DE annual scaling).
The fixed per-unit profile is set per region and is the same in every myopic horizon, so
electrified demand keeps this sector profile scaled to its annual energy and the peak
industrial electricity demand of a region grows linearly with its annual energy to 2050. No
exogenous peak shaving or redistribution of the Load over time is applied.

One table assigns a profile to each industry subsector. The dataset has no profile for chemicals and
non-ferrous metals; these plants run around the clock, so all chemicals except pharmaceuticals, and all
non-ferrous metals, get a constant profile.

**Acceptance criteria.**
1. Annual industrial electricity per node equals the value before the profile is applied,
   incl. the DE annual scaling. [T]
2. Weekdays and holidays of the profile fall on the weekdays and holidays of the weather
   year. [T]
3. Every node with industrial electricity gets a profile, whatever its name. [T]
4. The per-unit profile of a region is identical in every horizon. [T]
5. The assignment table lists every industry subsector once; a subsector without a profile stops the
   build. Chemicals other than pharmaceuticals and non-ferrous metals have a constant profile. [T]

**Rationale and sources.** On-site demand-side
management will probably lower real peaks, so the linear growth overstates them. Exogenous
peak shaving is rejected anyway: the optimisation already uses the available flexibility
efficiently, and leaving the time distribution of the Load untouched counterbalances that.
Industrial DSM is to come endogenously (candidate *Endogenous industrial demand-side
management*).

**Benefit / effort.** Medium: correct timing of industrial electricity and the DE annual
scaling. Low: alignment and tests.

### F-IN-03-REQ-01 — `H2 for industry` is a dedicated bus with IN demand and H2 supply

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-IN-03](../FEATURE-MAP.md#f-in-03), [F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-H2-04](../FEATURE-MAP.md#f-h2-04), [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-SC-05](../FEATURE-MAP.md#f-sc-05), [F-WF-04-REQ-03](workflow.md#f-wf-04-req-03--pass-through-components-without-investment-cost-have-fixed-infinite-capacity) |

**User story.** As an AGGM stakeholder, I want industrial hydrogen demand on its own bus, so
that on-site options compete with grid hydrogen and the demand is reported per sector.

**Description.** Every node has an `H2 for industry` bus. IN owns its demand per sector and
region, incl. hydrogen for direct reduction of iron, and the on-site supply options. H2 owns
grid supply and imports. By-product hydrogen of chlorine electrolysis is netted into the
`H2 for industry` Load by upstream. Where it exceeds the regional demand, the Load turns
negative; a negative `H2 for industry` Load is clipped to zero in every horizon, so the surplus
by-product hydrogen is lost. Any other negative Load fails the build. Methane pyrolysis is
switched off in the MVP: it crosses the gate boundary, which stays as strict as possible until endogenous industry ([F-IN-04](../FEATURE-MAP.md#f-in-04)) lands, and
the grid supply of hydrogen by pipeline stays visible. It can be switched on for selected
runs. The bus stays although it is not strictly needed without an on-site option.

**Acceptance criteria.**
1. Industrial hydrogen demand of every node sits on its `H2 for industry` bus. [T]
2. In every horizon and country, a negative `H2 for industry` Load is set to zero, and the
   clipped energy is logged per node. [T]
3. A negative Load of any other carrier stops the build with a message that names the Load. [T]
4. With the default configuration, no methane pyrolysis link exists in any horizon; one
   configuration key switches it on. [T]
5. The `H2 → H2 for industry` Link of every node has a fixed infinite capacity
   ([F-WF-04-REQ-03](workflow.md#f-wf-04-req-03--pass-through-components-without-investment-cost-have-fixed-infinite-capacity)). [T]

**Rationale and sources.** Upstream nets chlor-alkali by-product hydrogen into the hydrogen
demand per node by heuristics: a negative hydrogen ratio for chlorine, the EU chlorine total
added back to HVC, and the netting after production × sector ratios
(`build_industry_sector_ratios.py`, `build_industrial_energy_demand_per_node.py`, pypsa-at
`main` 2026-11-13). The sum can turn negative, for example in a region whose chlorine
by-product hydrogen exceeds its demand; a clip limited to horizons up to 2030 left a negative
Load in 2040 that made the presolve infeasible, so the clip applies in every horizon. Scaling production early ([F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year)) would scale the netted sum, not the
gross demand.

**Benefit / effort.** High: a negative Load made the 2040 presolve infeasible. Low: the clip,
the guard and their tests.

### F-IN-05-REQ-01 — The Austrian path follows the NEFI scenario chosen in the configuration

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] [V] | [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-IN-07](../FEATURE-MAP.md#f-in-07), [F-IN-11](../FEATURE-MAP.md#f-in-11), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM stakeholder, I want Austrian industry demand to 2050 to follow
an Austrian scenario, so that hydrogen and gas demand reflect Austrian industry plans.

**Description.** After the base year, the final energy of each Austrian industry sector and
carrier follows the NEFI scenario named in the configuration (POI or ZEM); the baseline
uses POI. BAU is not part of the data; selecting it stops the build. The shift to
best-in-class final energy carriers comes from NEFI. The Austrian industry Loads of every
horizon are set late in the workflow from the NEFI final energy per sector and carrier,
distributed to regions by [F-IN-10](../FEATURE-MAP.md#f-in-10), as the base year is set from the NEA. NEFI gives
national values: each Bundesland keeps its 2025 share per sector and carrier, and a carrier the
sector did not use in 2025 takes the Bundesland's share of the sector's total energy. NEFI coal for
steel contains the input of coke ovens and blast furnaces, and NEFI gas for chemicals the feedstock gas,
so neither is added again. Oil feedstock follows its own NEFI row; NEFI reports it for POI only, and ZEM
uses the same row. Solar heat is produced behind the gate and is no Load. In all this the upstream
production chain is not modified for Austria, so its heuristics (sector ratios, by-product
netting) do not reach the Austrian Loads. The path is set per sector, not per region. NEFI
is the only path source for Austria: the EU-wide industry path keys of the configuration
(`St_primary_fraction`, `DRI_fraction`, `HVC_*_fraction`, `sector_ratios_fraction_future`)
drive the other countries only, and an AT override of them is documented as EU-wide.
Austrian steel route shares follow NEFI. The announced voestalpine EAFs in
Linz (about 1.6 Mt/a) and Donawitz (about 0.85 Mt/a), both starting in H1 2027, are checked
against the path and company roadmaps. Other countries keep the KN2045 route fractions. The
same load boundary and sector set apply in every horizon, so changes between the base year
and 2030 never reflect a change in data boundary.

One factor per sector scales NEFI to the base year: the energy of all carriers of the sector in the
2025 statistics divided by the same sum of the chosen NEFI scenario in 2025. The factor applies to
every carrier and every later horizon, so the relative change and the carrier mix of each sector are
those of NEFI. NEFI projected growth after 2021 that did not occur (industrial electricity 2025: NEFI
POI 33.0 TWh, Energiebilanz 25.8 TWh); without the factor this difference between the sources would
appear as rising demand from 2025 to 2030. The factor assumes that the lost output does not return.
A difference per carrier within a sector remains and is reported ([F-IN-01-REQ-09](#f-in-01-req-09--nefi-2025-is-a-validation-check-of-the-base-year)).
Until [F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate) and [F-IN-12-REQ-03](#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked) are built, every horizon counts
autoproduction and combustible waste as the base year does. The only later conversion of a NEFI value is
the one to the plant gate: where NEFI electricity includes autoproduction, the base-year autoproduction ([F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) is deducted as a constant in every
horizon.

**Acceptance criteria.**
1. One configuration key selects the NEFI scenario by its short name (POI, ZEM); the
   default is POI, and a scenario or horizon that the data do not have stops the build. [T]
2. Austrian final energy per sector and carrier in each horizon after the base year equals the
   NEFI value of the chosen scenario times the factor of the sector, apart from combustible waste ([F-IN-12-REQ-03](#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked)), the conversion to
   the plant gate and the configured scaling of
   [F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year); the values per Bundesland sum to the national value. [T]
3. The NEFI steel route shares of the chosen scenario are reported per horizon with the
   Austrian steel Loads they imply. [I]
4. A check documents that the Austrian EAF capacity and start year are represented as
   announced, and states the deviation for each horizon. [V]
5. No country has negative production on any steel route in any horizon. [T]
6. Changing an EU-wide industry path key changes no Austrian industry Load. [T]
7. Each Austrian industry carrier uses the same boundary in every horizon; the 2025–2030 change
   is reported split into the difference between scaled NEFI and the statistics in 2025 and the
   change of the scaled NEFI path, with the factor per sector. [T] [M]
8. In the base year the scaled NEFI energy of every sector equals the statistics; a sector without
   energy in one of the two sources stops the build. [T]

**Rationale and sources.** The final energy is patched late instead of scaling production
early, and NEFI is the single Austrian path. A factor per carrier instead of per sector would fail for
carriers a sector starts to use later, such as hydrogen.

**Depends on.** Research check: whether NEFI electricity includes autoproduction, and what explains
the level difference to the NEA per carrier, done before implementation.

**Benefit / effort.** High: it sets Austrian industrial gas and hydrogen demand to 2050. High: a
new data chain from NEFI to the Loads.

### F-IN-05-REQ-02 — Production outside Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-IN-05](../FEATURE-MAP.md#f-in-05) |

**User story.** As an AGGM modeller, I want the European production to be a stated,
unchanged reference, so that Austrian results do not depend on undocumented European paths.

**Description.** Production amounts outside Austria and Germany stay at the JRC-IDEES
reference year, with Eurostat as reference; route shares follow the KN2045 fractions.
Germany keeps the PyPSA-DE production updates.

**Acceptance criteria.**
1. Production per sector of each country other than AT and DE is the same in every
   horizon, apart from the configured scaling ([F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year)). [T]
2. The documentation names the source of each country group's path. [I]

**Benefit / effort.** Medium: stated industry demand outside Austria. Low: a check and a
documentation entry.

### F-IN-05-REQ-03 — Association and company data validate the path

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] [I] | [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-IN-08](../FEATURE-MAP.md#f-in-08), [F-VC-02](../FEATURE-MAP.md#f-vc-02), SN |

**User story.** As an AGGM stakeholder, I want the Austrian production checked against the
industry's own figures, so that I can trust the volumes.

**Description.** Association statistics (steel, cement, paper) check the Austrian base-year
production and the NEFI path. Company plans enter as named sensitivities through the
scaling knob.

**Acceptance criteria.**
1. A report compares base-year production per sector with the association statistics of the
   same year. [V]
2. At least one named sensitivity per energy-intensive sector is defined through the scaling
   knob. [I]

**Depends on.** Research check: the primary VÖZ report, done before implementation.

**Benefit / effort.** Medium: it validates Austrian production. Low: one report and the
sensitivity entries.

### F-IN-06-REQ-01 — Austrian gas and hydrogen for industry follow measured hourly profiles per NUTS3

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-IN-06](../FEATURE-MAP.md#f-in-06), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry), GG |

**User story.** As an AGGM stakeholder, I want industrial gas demand to vary as measured, so
that gas storage and pipeline use reflect industrial seasonality.

**Description.** In each Austrian NUTS3 region, gas for industry, its CC variant and
`H2 for industry` follow one hourly profile per region, built from AGGM measured data of one
reference year with all industry sectors aggregated, so that no single consumer is
recognisable and the profile can be published. The profile is aligned to the weather year's
calendar and preserves annual energy.

**Acceptance criteria.**
1. Every Austrian region with industrial gas demand has an hourly profile from the
   aggregated AGGM data. [T]
2. Annual energy per region and carrier is unchanged by the profile. [T]
3. The published profile data allow no single consumer to be recognised. [I]
4. `H2 for industry` uses the gas profile of its region. [T]

**Depends on.** Research check: an Austrian sub-annual industrial gas profile (AGGM data,
confidential), done before implementation.

**Benefit / effort.** High: industrial gas seasonality sizes Austrian gas storage and pipeline
use. High: querying, aggregating and anonymising confidential measured data in several
iterations.

### F-IN-06-REQ-02 — Gas profiles outside Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [T] | [F-IN-06](../FEATURE-MAP.md#f-in-06) |

**User story.** As an AGGM modeller, I want industrial gas abroad to follow sector profiles
where a source exists, so that cross-border gas flows have a realistic shape.

**Description.** Outside Austria, gas for industry follows FfE-style sector profiles where a
licensed source exists; otherwise it is flat. A flat profile understates the gas flexibility
that European industry demands; this is accepted and documented.

**Acceptance criteria.**
1. Where a sector profile source is registered, every non-Austrian node uses it with annual
   energy preserved. [T]

**Benefit / effort.** Medium: realistic gas flexibility demand outside Austria. Medium:
licensed profile sources per country.

### F-IN-06-REQ-03 — Profiles of the other industry carriers

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] [I] | [F-IN-06](../FEATURE-MAP.md#f-in-06), [F-IN-12](../FEATURE-MAP.md#f-in-12), [F-HT-02](../FEATURE-MAP.md#f-ht-02) |

**User story.** As an AGGM modeller, I want a stated profile for every industry carrier, so
that no carrier silently stays flat by accident.

**Description.** Solid biomass for industry, oil products, coal (incl. coke converted to
coal) and process emissions are flat. Oil and coal get no profile: their supply in the model
is a store without limit, so any profile would change no result. The space-heat share of low-temperature heat for industry follows the building heat profile of
its region; the rest is flat. In Austria the share is *Raumklima und Warmwasser* in the NEA
district heat of *Produzierender Bereich* (0.98 of 2.43 TWh in 2024).

**Acceptance criteria.**
1. Each industry carrier has a documented profile rule. [I]
2. The space-heat share of low-temperature heat for industry follows the heat profile of
   its region. [T]

**Benefit / effort.** Medium: low-temperature industry heat gets the seasonal shape of space
heat. Low: one profile rule.

### F-IN-07-REQ-01 — Industry Loads are final energy at the gate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-IN-07](../FEATURE-MAP.md#f-in-07), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-PP-14](../FEATURE-MAP.md#f-pp-14), GG |

**User story.** As an AGGM stakeholder, I want industry demand counted where energy crosses
the plant gate, so that grid demand is neither double-counted nor missing.

**Description.** An industry Load is the final energy delivered per carrier to a plant site.
It includes non-energy use (feedstock) and coal and coke delivered to the steel sites; coke
is no model carrier and enters the coal Load in coal equivalent ([F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary)). It
excludes everything produced behind the gate (steelworks gases, on-site power and steam,
process heat above 500 °C generated on site, ambient heat of on-site heat pumps), energy
sector own use, and pipeline transport. Own use of refineries and gas facilities is not a Load
and is subtracted from the reference ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)); PP owns the own use
of power plants.

Non-energy use covers naphtha, which shares one oil-product Load with the energy use of oil in
industry, and gas used as feedstock. Bitumen and lubricants (4.20 and 0.52 TWh in 2024) are
excluded, because they are mostly not burned.

**Acceptance criteria.**
1. Non-energy use of naphtha and gas of the Energiebilanz is part of the Austrian industry
   Loads; bitumen and lubricants are in no Load. [V]
2. Coal and coke delivered to the steel sites (incl. blast-furnace input) are part of the
   Austrian `coal for industry` Load, coke in coal equivalent. [V]
3. No Load contains steelworks gases, ambient heat, energy sector own use or pipeline
   transport. [T]

**Rationale and sources.** In the MVP the gate is the load boundary. Energy Statistics Manual pp. 66–67 (feedstock is non-energy use).

**Benefit / effort.** High: Austrian grid demand is neither double-counted nor missing.
Medium: mapping the Energiebilanz items to the gate.

### F-IN-07-REQ-02 — Ammonia and plants with on-site reforming are counted at the gate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] [V] | [F-IN-07](../FEATURE-MAP.md#f-in-07), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-SF-09](../FEATURE-MAP.md#f-sf-09), [F-H2-04](../FEATURE-MAP.md#f-h2-04), [F-SF-09-REQ-01](synthetic-fuels.md#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country) |

**User story.** As an AGGM stakeholder, I want ammonia demand counted in the carrier the
plant receives at its gate, so that the Austrian gas Load includes the largest feedstock
user and ammonia demand is counted at the plant gate in every country.

**Description.** The model has no ammonia carrier (`ammonia: false`): ammonia demand is the
energy delivered to the plant gate, not an NH3 product Load. Outside Austria it is hydrogen
for industry plus electricity per tonne of ammonia. In Austria the late Load patch of
[F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary) and [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration) sets the gate carriers: feedstock gas of plants with
on-site reforming (ammonia in Linz, methanol, refinery hydrogen) is gas for industry at the
plant's region, sourced from the Energiebilanz non-energy use in the base year and from NEFI
afterwards; the upstream ammonia Load of Austria is removed so that nothing is counted
twice. No SMR asset represents the on-site reforming in Austria. The upstream deduplication of ammonia from the HVC demand is consistent between
today's and future sector ratios.

**Acceptance criteria.**
1. No NH3 bus, Load or Haber-Bosch link exists in any country, Austria and every other
   modelled country alike, or in any horizon. [T]
2. The non-energy gas of the Energiebilanz is part of gas for industry in the region of the
   consuming Austrian plant in the base year. [V]
3. No Austrian Load carries the upstream ammonia demand in addition to the patched gate
   carriers. [T]
4. Ammonia energy removed from the HVC demand equals the ammonia energy added back, in the
   same carriers, in today's and in future sector ratios; no ammonia gas stays in HVC. [T]

**Rationale and sources.** One gate rule applies to Austria and the EU (`ammonia: false`). Upstream subtracts ammonia from HVC and adds it back
from the ammonia tonnes; today's demand subtracts hydrogen and electricity at the
electrolysis ratio, future ratios subtract SMR gas, so today's ratios keep the SMR gas in HVC
(`build_industrial_energy_demand_per_country_today.py`, `build_industry_sector_ratios.py`,
pypsa-at `main` 2026-11-13). SF applies the same gate rule and has no NH3 carrier in v1.0
([F-SF-09-REQ-01](synthetic-fuels.md#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)).

**Depends on.** Research check: an official Austrian ammonia production figure, done before
implementation. Research check: a Statistik Austria statement naming ammonia feedstock as
non-energy use, done before implementation.

**Benefit / effort.** High: about 3.3 TWh of Austrian gas demand for ammonia enters the gas
Load. Medium: the HVC deduplication fix and the Load patch.

### F-IN-07-REQ-03 — Industrial autoproduction is behind the gate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-IN-07](../FEATURE-MAP.md#f-in-07), [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-14](../FEATURE-MAP.md#f-pp-14), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM stakeholder, I want the electricity grid to carry only purchased
industrial electricity, so that grid demand and plant capacity are not overstated.

**Description.** The Austrian industrial electricity Load is final electricity minus all
electricity industrial thermal autoproducers generate, so surplus they feed to the grid is netted
by the same number. Industrial PV is in the PV fleet and is not deducted. Fuels delivered to on-site plants (gas
to paper-mill CHPs, coal derivatives at the steel sites) are industry fuel Loads. Heat of
autoproducer CHPs is behind the gate, except the heat they sell to district heat
([F-IN-13-REQ-01](#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)). Industrial autoproducer plants are not in the power plant
fleet.

**Acceptance criteria.**
1. Austrian industrial electricity equals final electricity minus the electricity of industrial
   thermal autoproducers of the Energiebilanz within the tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). [V]
2. Fuel input to autoproducer plants is part of the industry fuel Loads. [V]
3. No industrial autoproducer plant is in the Austrian fleet. [T]

**Benefit / effort.** High: Austrian grid electricity demand and plant capacity are not
overstated. Medium: autoproduction from the Energiebilanz, coordinated with PP.

### F-IN-08-REQ-01 — One knob scales production per country, sector and year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-IN-08](../FEATURE-MAP.md#f-in-08), [F-IN-05](../FEATURE-MAP.md#f-in-05), SN |

**User story.** As an AGGM modeller, I want to scale production per country, sector and
year, so that I can model plant closures, relocations and company plans.

**Description.** One configuration key scales yearly sectoral production per country and
horizon, either all by relative factors or all by absolute values. Mixed modes are not
required. For Austria the key takes relative factors only: a factor multiplies the NEFI
final energy of the named sector and year in every carrier, on top of the late Load patch of
[F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration), and the sector's process emissions with it; entries not named keep the
NEFI path.

**Acceptance criteria.**
1. A relative factor multiplies the production of the named country, sector and year; for
   Austria it multiplies the NEFI final energy of the sector in every carrier and its process
   emissions. [T]
2. An absolute value replaces the production of a country other than Austria. [T]
3. A configuration that mixes both modes, or gives an absolute value for Austria, is
   rejected. [T]

**Rationale and sources.** Configured factors act on top of NEFI; with the late Load patch an absolute production value
has no Austrian counterpart without reintroducing sector ratios.

**Depends on.** [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration).

**Benefit / effort.** Low: a scenario lever; closures, relocations and company plans become
sensitivities, the default is unchanged. Low: one key and its checks.

### F-IN-09-REQ-01 — Austrian process emissions come from the national inventory

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-IN-09](../FEATURE-MAP.md#f-in-09), [F-CA-04](../FEATURE-MAP.md#f-ca-04) |

**User story.** As an AGGM stakeholder, I want Austrian process emissions to match the
national inventory, so that capture demand and the CO2 budget start from reality.

**Description.** Austrian process emissions per sector come from the UBA inventory; the
AIT CO2 study gives the regional key only. In 2024 the UBA reports 2,442 kt CO2e for the mineral
industry and 525 kt CO2e for the chemical industry (Klimaschutzbericht 2026, Table 4). Coal and
coke for steel are a Load whose combustion emits CO2, so the inventory value for iron and steel
(2.C.1) enters net of that carbon.

**Acceptance criteria.**
1. Austrian base-year process emissions per sector match the UBA inventory of the same
   data year, iron and steel net of the carbon of its coal and coke Load, within the tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). [V]
2. Austrian steel emissions (coal and coke combustion plus process emissions) equal the
   inventory total for iron and steel in the base year; no carbon counts twice. [V]

**Depends on.** Research check: the UNFCCC CRF 2 sub-categories (2.A.1, 2.A.2, 2.C.1) of the
Austrian Inventory Report 2026, done before implementation.

**Benefit / effort.** High: Austrian process emissions drive capture demand and the CO2 budget.
Medium: inventory sub-categories mapped to sectors.

### F-IN-09-REQ-02 — Austrian process emissions follow the sector's NEFI final energy

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-IN-09](../FEATURE-MAP.md#f-in-09), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-CC-01](../FEATURE-MAP.md#f-cc-01) |

**User story.** As an AGGM stakeholder, I want Austrian process emissions after the base year
to follow the industry scenario, so that capture and the CO2 network are sized for the same
industry as the energy demand.

**Description.** After the base year, the process emissions of each Austrian sector are the
base-year value ([F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) scaled with the sector's final energy in the configured NEFI
scenario ([F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration)). They are the emissions before capture; capture is decided by the model.
NEFI reports CO2 per sector as one total of energy and process emissions, so its table is a
comparison, not an input. A sector that becomes more energy-efficient gets lower process
emissions without producing less.

**Acceptance criteria.**
1. Per sector and horizon, Austrian process emissions equal the base-year value times the
   ratio of the sector's NEFI final energy in the horizon to that of the base year, times the factor
   of [F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year) where one is set. [T]
2. Per sector and horizon, modelled Austrian energy and process CO2 before capture is compared
   with the NEFI CO2 table of the configured scenario; the result is documented. [M]

**Depends on.** [F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory); [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration).

**Benefit / effort.** High: process emissions size capture and the CO2 network in every
horizon. Low: one scaling per sector.

### F-IN-10-REQ-01 — Austrian industry is distributed by site data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-IN-10](../FEATURE-MAP.md#f-in-10), [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-IN-14](../FEATURE-MAP.md#f-in-14) |

**User story.** As an AGGM stakeholder, I want industrial demand where the plants are, so
that regional gas and hydrogen demand is right.

**Description.** Austrian industry demand is distributed from Bundesland to NUTS3 with a key per
sector. The configuration selects the key source:
- **Plant sites (default):** the upstream site keys. A sector with several kinds of sites weights them
  by their energy use: *Steine und Erden, Glas* combines cement, ceramics and glass sites by the
  JRC-IDEES energy use of the three in Austria.
- **LFiP and AIT, once implemented:** the LFiP distribution keys for large sites and the AIT
  Industrielandkarte (site, sector, employees) for small sites, or the LFiP keys alone.

Population is the last resort, for a sector without any site in a Bundesland. LFiP results enter only as
shares per sector and NUTS3 region, pre-processed outside the workflow; no absolute LFiP value enters the
model except through the AGGM estimates of [F-IN-14](../FEATURE-MAP.md#f-in-14). Once AGGM releases them, the
pre-processed keys may be checked in to `pypsa-at/data/`.

**Acceptance criteria.**
1. Every Austrian industry sector has a documented key in the SP key table. [I]
2. The LFiP input holds shares per sector and NUTS3 region only, which sum to one per sector
   and Bundesland. [T]
3. With the LFiP and AIT keys configured, large sites are placed by LFiP and the rest by the AIT map. [T]
4. Population is used only where a Bundesland has no site of the sector, and each use is
   logged. [T]
5. *Steine und Erden, Glas* is placed by its cement, ceramics and glass sites, weighted by energy use, and
   not by population in a Bundesland that has such sites. [T]

**Depends on.** Research check: a public AIT Industrielandkarte with fields and licence, done
before implementation. Research check: the LFiP distribution keys per sector and NUTS3 (release
by AGGM), done before implementation.

**Benefit / effort.** High: regional industrial gas and hydrogen demand sizes the Austrian
grids. Medium: processing the LFiP and AIT keys.

### F-IN-10-REQ-02 — The Austrian site distribution stays constant

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-10](../FEATURE-MAP.md#f-in-10), [F-IN-05](../FEATURE-MAP.md#f-in-05) |

**User story.** As an AGGM stakeholder, I want the regional split of each sector to stay as
in the base year, so that regional changes follow sector growth, not changing heuristics.

**Description.** Every horizon distributes each Austrian industry sector with its base-year
key, per Bundesland and carrier as in [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration) and within the Bundesland with the key
of [F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data); no GDP or population heuristic applies to the NEFI horizons.

**Acceptance criteria.**
1. The regional share of each Austrian industry sector and carrier is the same in every horizon; a
   carrier without use in 2025 takes the share of the sector's total energy. [T]

**Benefit / effort.** Medium: regional changes follow sector growth. Low: one key reused per
horizon.

### F-IN-10-REQ-03 — Industry outside Austria keeps the site-based key

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [I] [T] | [F-IN-10](../FEATURE-MAP.md#f-in-10), [F-SP-03](../FEATURE-MAP.md#f-sp-03) |

**User story.** As an AGGM modeller, I want a stated key outside Austria, so that European
industry is placed consistently.

**Description.** Outside Austria, industry is distributed by the upstream site-based key
(Hotmaps, plant lists, population fallback). The EEA industrial emissions data are a
candidate source. A configured exception list overrides the key for named nodes with
explicit shares, for example island nodes such as the Italian islands where the upstream
heuristic places industry that is not there; each exception states its source.

**Acceptance criteria.**
1. The documentation names the key outside Austria and its version. [I]
2. Every node in the exception list gets exactly its configured share, and the country total
   per sector is unchanged. [T]
3. Each exception has a documented source. [I]

**Benefit / effort.** Low: it moves industry between few non-Austrian nodes. Low: an exception
list.

### F-IN-11-REQ-01 — The NEFI data are one documented IAMC table in the repository

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-IN-11](../FEATURE-MAP.md#f-in-11), [F-IN-05](../FEATURE-MAP.md#f-in-05), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an external researcher, I want the NEFI data as an open table with the script that
made it, so that I can check the Austrian path.

**Description.** The NEFI values the model reads are one table in the IAMC layout,
`data/pypsa-at/nefi.csv`: final energy per sector and carrier, oil feedstock and steel production per
route for POI and ZEM. AIT provides them as an Excel workbook that is not public. One deterministic
Python script in PyPSA-AT, based on infra-ensure/ESM_scenario_preprocessing, converts the workbook; it
stops on unknown labels and on sectors whose carriers miss their total. No rule runs it: AGGM runs it by
hand for a new edition. For chemicals in POI the table takes the values of the workbook's `test` sheet,
because the sector table breaks after 2025 and does not add up with the other sectors.

AIT allowed the publication of the figures in writing and named no licence. Until AIT and
Montanuniversität Leoben answer, the registry marks the table as `permission requested` without
commercial use.

**Acceptance criteria.**
1. Converting the workbook reproduces the table in the repository; the pull request of an edition states
   the result. [I]
2. The NEFI table has a row in the dataset registry with its licence status ([F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)). [T]
3. Scenario names in the data are the short names POI and ZEM, and each covers all 13 sectors. [T]

**Benefit / effort.** Low: reproducibility of the NEFI input without effect on results. Medium:
a deterministic build script.

### F-IN-12-REQ-01 — A carrier gets a `for industry` bus only for a stated reason

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [I] [T] | [F-IN-12](../FEATURE-MAP.md#f-in-12), [F-IN-03](../FEATURE-MAP.md#f-in-03), [F-IN-09](../FEATURE-MAP.md#f-in-09) |

**User story.** As an AGGM modeller, I want to know why a carrier has an industry bus, so
that the bus topology stays minimal and explainable.

**Description.** A carrier gets a `for industry` bus only where a capture option (gas, solid
biomass), CO2 attribution (coal, naphtha, methanol) or on-site supply (hydrogen) attaches to
it. Electricity and low-temperature heat stay on the shared buses.

**Acceptance criteria.**
1. The documentation lists every `for industry` bus with its reason. [I]
2. No `for industry` bus exists without an entry in that list. [T]

**Benefit / effort.** Low: an explainable bus topology. Low: a list and a test.

### F-IN-12-REQ-02 — Low-temperature heat for industry is district heat delivered to sites

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-IN-12](../FEATURE-MAP.md#f-in-12), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-HT-08](../FEATURE-MAP.md#f-ht-08) |

**User story.** As an AGGM stakeholder, I want low-temperature heat for industry to be the
district heat that industry buys, so that district heat demand is right.

**Description.** Low-temperature heat for industry is district heat delivered to industrial
sites (NEA Fernwärme, *Produzierender Bereich*). The Load is the heat delivered to the site;
ambient heat is behind the gate and not part of it. Process heat by temperature level stays inside the fuel Loads.

**Acceptance criteria.**
1. Austrian low-temperature heat for industry equals NEA Fernwärme of *Produzierender
   Bereich* in the base year. [V]
2. No ambient heat is part of the Load. [T]

**Benefit / effort.** Medium: correct district heat demand of Austrian industry. Low: one NEA
mapping.

### F-IN-12-REQ-03 — Solid biomass for industry contains no waste; the CO2 of waste is booked

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-IN-12](../FEATURE-MAP.md#f-in-12), [F-BM-03](../FEATURE-MAP.md#f-bm-03), CA |

**User story.** As an AGGM modeller, I want solid biomass for industry to contain biomass only, so that
industry does not use up wood for energy it takes from waste, and the CO2 of that waste is counted.

**Description.** Solid biomass for industry is fuel for process heat, not feedstock. IN owns
it entirely: demand, meaning, mapping and double counting.

Black liquor, the by-product that pulp mills burn themselves (9.5 TWh in 2024, Eurostat `nrg_cb_rw`,
R5140), is part of it and counts on both sides: as solid biomass for industry in the demand and as solid
biomass in the supply ([F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits)).

Combustible waste (NEA *Brennbare Abfälle*, 2.8 TWh in 2024) is not part of it. The plants burn it behind
the gate, so it is neither a Load nor a supply in the model. Its fossil CO2 is booked as an exogenous
emission of the sector that burns it, in the same scope and with the same capture options as the sector's process
emissions, but reported separately. After the base year the waste quantity follows the configured NEFI
scenario.

**Acceptance criteria.**
1. The Austrian solid biomass for industry Loads contain no combustible waste. [T]
2. Per sector and horizon, the CO2 of combustible waste equals the waste quantity (NEA in the base year,
   NEFI afterwards) times one sourced emission factor for its fossil share. [T]
3. The comparison with the energy balance and NEFI shows combustible waste as its own line. [M]
4. The documentation states the content of solid biomass for industry, incl. black liquor. [I]

**Rationale and sources.** Eurostat `nrg_bal_c` books the whole 2,787 GWh of 2024 as non-renewable
industrial waste (W6100), 1,856 GWh of it in the non-metallic minerals industry (retrieved 2026-12-16).

**Depends on.** Research check: the CO2 factor and fossil share of industrial waste in the Austrian
Inventory Report, done before implementation.

**Benefit / effort.** Medium: frees 2.8 TWh of biomass and counts the missing fossil CO2. Low: one emission
series per sector.

### F-IN-13-REQ-01 — Industrial waste heat is tied to the site and counted once

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-IN-13](../FEATURE-MAP.md#f-in-13), [F-RE-01](../FEATURE-MAP.md#f-re-01), [F-HT-08](../FEATURE-MAP.md#f-ht-08) |

**User story.** As an AGGM stakeholder, I want industrial waste heat to supply district
heat where industry is, so that its contribution is neither missing nor double-counted.

**Description.** Industrial waste heat as a DH supply is located at the industrial site and
does not change the industry Loads. RE owns the potential per region and HT the DH bus and the
count-once rule. Today about 1.75 TWh/a of industrial waste heat are delivered as district heat
(INXS, 2024). Heat that autoproducer CHPs sell to district heat belongs to this supply: Eurostat
reports 3.27 TWh for 2024, 14 % of Austrian district heat output. The existing supply is fixed at
the base-year amount in every horizon; its fuel and emissions are in the industry Loads.

**Acceptance criteria.**
1. Waste-heat supply sits in the region of its industrial source. [T]
2. Using waste heat changes no industry Load. [T]
3. Base-year supply matches the INXS figure plus the heat sold by autoproducer CHPs (Eurostat
   `nrg_bal_peh`), without their overlap, within the tolerance VC sets ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)). [V]

**Depends on.** Research check: how much autoproducer heat the INXS figure already contains, and the
sites that sell it, done before implementation.

**Benefit / effort.** High: it carries 14–22 % of Austrian district heat, which the base-year
check of the supply mix needs.
Low: site binding and a check.

### F-IN-14-REQ-01 — The AGGM estimates are one immutable file per edition

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-14](../FEATURE-MAP.md#f-in-14), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an AGGM modeller, I want AGGM's expectation of future Austrian demand as
one pinned file, so that a run can use it and be repeated with exactly the same numbers.

**Description.** AGGM publishes its scaled demand estimates as `aggm_estimates_{yyyy}.csv`,
where `{yyyy}` is the edition year, under CC-BY-4.0. One file holds every year of its edition
(historical and future), per NUTS3 region, carrier and scenario, with value, unit and energy
basis. AGGM delivers NUTS3 values, so PyPSA-AT holds no spatial key of its own. An edition is
never changed; a new edition is a new file. The file does not use the names of the survey or
of the sales model behind it. The file is pinned in the dataset registry and
stored either on Zenodo or in `data/` of the PyPSA-AT repository.

**Acceptance criteria.**
1. The file holds NUTS3 region, carrier, year, scenario, value, unit and energy basis for every
   row. [T]
2. The file has a row in the dataset registry with edition, source and licence. [T]
3. The configuration selects the edition and one scenario; an unknown edition or scenario
   stops the run with an error that names it. [T]

**Depends on.** [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02).

**Benefit / effort.** Low: a pinned data input; results change only through
[F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads). Low: one file and its registry row.

### F-IN-14-REQ-02 — One switch replaces future exogenous Austrian Loads

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-14](../FEATURE-MAP.md#f-in-14), [F-H2-10](../FEATURE-MAP.md#f-h2-10), [F-IN-10](../FEATURE-MAP.md#f-in-10), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-WF-02](../FEATURE-MAP.md#f-wf-02) |

**User story.** As an AGGM modeller, I want one switch that makes the AGGM estimates the
Austrian demand of future horizons, so that scenarios rest on what AGGM expects and no run
mixes estimated and default demand.

**Description.** With the switch on, the selected scenario of the AGGM estimates replaces the
exogenous Austrian Loads of every carrier that has a mapping to a PyPSA-AT carrier, per NUTS3
region, for every future horizon. Carriers of the file without a mapping are left out, and
the Loads of their PyPSA-AT counterparts keep their defaults. Quantities the model decides
itself (boilers, CHP, power plants, conversion) are never replaced. Historical years with
measurements and statistics, including the base year, are never replaced, even when the file
contains them. A future horizon that the file does not name is interpolated between the
neighbouring file years by the rule of [F-SP-11](../FEATURE-MAP.md#f-sp-11). The sector domains (IN, HT, ED, H2) keep
owning how each Load is represented. The switch is off in the baseline. With the switch off, every Load keeps its default and
the industry distribution keys of [F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data) apply as before. [F-H2-10-REQ-01](h2.md#f-h2-10-req-01--austrian-hydrogen-demand-from-the-aggm-estimates) consumes
this switch for hydrogen.

**Acceptance criteria.**
1. With the switch on, each replaced Load per NUTS3 region, mapped carrier and future horizon
   equals the file value of the selected scenario, interpolated where the file names no such
   year. [T]
2. No Load of the base year or of another historical year changes when the switch is
   turned on. [T]
3. No run combines an estimated demand of one mapped carrier with the default demand of
   another mapped carrier; the switch is one key, not one per carrier. [T]
4. A file carrier without a mapping changes no Load; the mapping table lists the mapped
   carriers. [T]
5. A future horizon after the last year of the file stops the run with an error that names
   it. [T]

**Depends on.** [F-IN-14-REQ-01](#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition), [F-SP-11](../FEATURE-MAP.md#f-sp-11).

**Benefit / effort.** High: future Austrian demand follows AGGM's estimates without
inconsistent mixes. Medium: a mapping table and the replacement in each sector.

### F-IN-14-REQ-03 — Production amounts stay unchanged

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-14](../FEATURE-MAP.md#f-in-14), [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration), [F-IN-08-REQ-01](#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year) |

**User story.** As an AGGM modeller, I want the AGGM estimates to change only the energy that
industry uses, never what it produces, so that estimated demand and the NEFI path stay
consistent.

**Description.** The file gives demand per NUTS3 region and carrier, not per sector. Per
region, carrier and horizon, the file value is split over the replaced exogenous Loads of that
carrier in proportion to their default values; for industry these are the NEFI-based sector
Loads. Where a region has no default Load of the carrier, the file value goes to one general
industry Load of the region. Industrial production amounts per sector are never touched, so only the specific energy
per unit of production changes.

**Acceptance criteria.**
1. Industrial production per sector, region and horizon is identical with the switch on and
   off. [T]
2. Per region, carrier and horizon, the replaced Loads sum to the file value, and their shares
   equal the shares of the default Loads; without a default Load, the general industry Load carries
   the file value. [T]

**Depends on.** [F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads), [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration).

**Benefit / effort.** Medium: industrial production stays consistent with the NEFI path under
the estimates. Low: one split and one test.

### F-IN-14-REQ-04 — A new edition cannot change totals by more than a quarter

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-IN-14](../FEATURE-MAP.md#f-in-14) |

**User story.** As an AGGM modeller, I want a test that catches an incomplete edition of the
AGGM estimates, so that missing amounts never shrink the Austrian demand unnoticed.

**Description.** A test compares the national total of the file per mapped carrier and future
horizon with the default demand of the same carrier and horizon. The limits are fixed in the
test at 75 % and 125 %; they are no configuration keys, and the workflow itself does not run
the check. The test guards every edition added to the repository and prevents drift later.

**Acceptance criteria.**
1. For every mapped carrier and future horizon, the national file total lies between 75 % and
   125 % of the default demand, or the test fails. [T]
2. A failing test names the carrier, the horizon, both totals and their ratio, and explains
   that the edition is probably incomplete. [T]

**Depends on.** [F-IN-14-REQ-01](#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition), [F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads).

**Benefit / effort.** Medium: an incomplete edition cannot shrink Austrian demand. Low: one
test.

### F-IN-14-REQ-05 — A report compares the estimates with every run that uses them

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [I] | [F-IN-14](../FEATURE-MAP.md#f-in-14), [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an AGGM modeller, I want every run that uses the AGGM estimates to show
how its results compare with them, so that I see where the model and AGGM's demand view
differ.

**Description.** Whenever the switch of [F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads) is on, the workflow writes a report
that compares the file with the run per NUTS3 region and nationally, for the carriers and
horizons the file shares with the run. No separate configuration key exists. Every row shows
the estimate, the model quantity, their absolute and relative difference on one unit and energy
basis, and the name of the model quantity. The report may compare more than the replaced Loads,
including quantities the model decides itself. It has no pass or fail.

**Acceptance criteria.**
1. With the switch on, the workflow writes the report; with the switch off, it writes
   none. [T]
2. The report lists per NUTS3 region, for Austria, per carrier and per shared horizon the file
   value, the model quantity it is compared with and their absolute and relative difference, on
   the same unit and energy basis. [T]
3. The report contains no pass-or-fail verdict. [I]

**Depends on.** [F-IN-14-REQ-01](#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition), [F-IN-14-REQ-02](#f-in-14-req-02--one-switch-replaces-future-exogenous-austrian-loads).

**Benefit / effort.** Medium: it makes the run comparable with AGGM's demand expectations.
Low: one report.

## Relevant related domains and requirements

| Item | Owner | IN role |
|---|---|---|
| Sector-specific scaling of process-emission pathways, capture of process emissions ([F-CC-01-REQ-01](co2-infrastructure.md#f-cc-01-req-01--process-emissions-can-be-captured-on-a-parallel-capture-route)), capture parameters (one cost data set for all capture variants in the MVP), which capture option attaches to which industry carrier and sector, existing plants, transport and storage. in the MVP the capture routes keep their upstream attachment | CC §4.20 | supplies the sectoral emissions |
| ETS booking, the separate industry process and combustion emissions per sector and region, the ETS / non-ETS (ESR) distinction of industry, the 2025 capture limit, emission factors of waste | CA §4.14 ([F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year)) | delivers the Austrian process emissions per sector ([F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) |
| Grid supply to `H2 for industry`, imports, existing hydrogen production, hydrogen demand from the AGGM estimates | H2 §4.11 ([F-H2-10](../FEATURE-MAP.md#f-h2-10)) | owns demand and on-site options; owns the AGGM estimates ([F-IN-14](../FEATURE-MAP.md#f-in-14)) |
| Grid level of large consumers, gas-free regions, own use of refineries and gas facilities | GG §4.10 ([F-GG-09-REQ-01](gasgrid.md#f-gg-09-req-01--low-pressure-methane-distribution-grid), [F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid); own use: Introduction) | delivers gas demand per region |
| Autoproducer plants leave the fleet | PP §4.5 ([F-PP-14-REQ-01](powerplants.md#f-pp-14-req-01--behind-the-meter-capacity-and-its-self-consumption-are-on-the-same-side-of-the-balance)) | owns the fuel delivered to them ([F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) |
| No NH3 carrier in v1.0, the candidate EU NH3 bus, pyrolysis carbon, solid carbon for steel | SF §4.13 ([F-SF-09-REQ-01](synthetic-fuels.md#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-SF-03](../FEATURE-MAP.md#f-sf-03)) | owns industrial ammonia demand at the gate, naphtha and methanol demand |
| Biomass potentials and the use plan | BM §4.12 ([F-BM-03](../FEATURE-MAP.md#f-bm-03)) | owns solid biomass for industry ([F-IN-12-REQ-03](#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked)) |
| District-heat bus and count-once rule of industrial waste heat | HT §4.7 ([F-HT-08-REQ-03](heat.md#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion)) | owns low-temperature heat demand of industry |
| Waste-heat potentials | RE §4.3 ([F-RE-01-REQ-05](renewables.md#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)) | site binding of waste heat ([F-IN-13-REQ-01](#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) |
| Non-industry electricity and the current-industry deduction | ED §4.6 ([F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-02-REQ-04](electricity-demand.md#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland)) | owns industrial electricity |
| Population layout and fallback keys, key table | SP §4.1 ([F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-09-REQ-02](spatial-temporal-resolution.md#f-sp-09-req-02--one-table-of-regional-keys)) | documents its keys in the key table ([F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data)) |
| No negative loads | SC §4.18 ([F-SC-05](../FEATURE-MAP.md#f-sc-05)) | none |
| Feature toggles: one `enable` key per feature; a toggle switches the graph and the code together | WF §7 ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature), [F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together)) | each industry feature has one toggle ([F-IN-01-REQ-05](#f-in-01-req-05--industry-features-work-for-every-configuration)) |
| The AGGM estimates are a data input, not coupling | MC §4.19 | owns the estimates ([F-IN-14](../FEATURE-MAP.md#f-in-14)) and replaces Loads that HT, ED and H2 represent |
| NEFI scenario per run and sensitivities | SN §6 | scenario key ([F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration)), named sensitivities ([F-IN-05-REQ-03](#f-in-05-req-03--association-and-company-data-validate-the-path)) |
| On-site and capture costs | TC §4.16 | none |
| Tolerances of the base-year checks, set before the results are examined, and the content of the AGGM-estimates report | VC §9 ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)) | writes the report ([F-IN-14-REQ-05](#f-in-14-req-05--a-report-compares-the-estimates-with-every-run-that-uses-them)) |
| Pinning of NEA, FfE, NEFI, AGGM profile aggregates | DA §5 | lists the industry datasets ([F-IN-01-REQ-03](#f-in-01-req-03--industry-inputs-have-pinned-versions)) |
| Merge procedure of the contract ledger: a changed pinned behaviour is flagged in the merge review | EQ §11 ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) | keeps its ledger rows ([F-IN-01-REQ-01](#f-in-01-req-01--upstream-industry-behaviour-is-pinned-in-the-contract-ledger)) |

## Non-goals

- **On-site production behind the gate** (autoproducer power and steam, steelworks gases,
  on-site process heat above 500 °C). Reason: not depicted; the gate rule removes it.
- **Energy sector own use as industry Load.** Reason: it is not industry Load. Own
  use of refineries and gas facilities is subtracted from the reference
  ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)); PP owns the own use of power plants.
- **Technology readiness ranking and cost surcharge.** Reason: not required.
- **Build-up caps of industry technologies.** Reason: not required.
- **Origin of residues from imported roundwood.** Reason: IN counts demand at the gate, not
  its origin; documented as a limitation; RE may add an import share later.
- **Temperature dependence of industrial gas profiles.** Reason: the measured profile already
  carries it.
- **Ammonia carrier, NH3 imports and trade.** Reason: ammonia is counted at the gate
  ([F-IN-07-REQ-02](#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)).
- **Weather-year correction of industrial demand.** Reason: industrial demand does not depend
  on the weather year, so it is not weather-corrected.

## Known shortcomings

- **Surplus by-product hydrogen is lost.** A negative `H2 for industry` Load is clipped to zero
  ([F-IN-03-REQ-01](#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply)), so chlorine by-product hydrogen above the regional demand disappears
  instead of supplying other regions. By-product hydrogen as a separate supply on the bus
  (candidate) would remove it.
- **Ammonia plants abroad are booked as hydrogen.** Outside Austria, ammonia plants that reform
  gas on site are booked as hydrogen for industry, not gas, in the early horizons, and NH3
  imports, trade and storage are not modelled ([F-IN-07-REQ-02](#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)). Endogenous industry
  ([F-IN-04](../FEATURE-MAP.md#f-in-04)) with the EU NH3 bus candidate of SF would remove it.
- **Industrial electricity peaks grow linearly with annual energy.** Electrified demand keeps
  today's sector profile ([F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node)), so regional peaks are probably overstated
  where on-site demand-side management would lower them. Endogenous industrial demand-side
  management (candidate) would remove it.
- **Flat industrial gas profiles outside Austria.** Where no licensed sector profile exists,
  industrial gas abroad is flat ([F-IN-06-REQ-02](#f-in-06-req-02--gas-profiles-outside-austria)), which understates the gas flexibility
  European industry demands. Licensed sector profiles per country would remove it.
- **Origin of residues from imported roundwood is not traced.** IN counts biomass at the gate,
  not by origin (*Non-goals*), so residues from imported roundwood draw on the domestic biomass
  supply. An import share from RE would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Endogenous industry routes ([F-IN-04](../FEATURE-MAP.md#f-in-04)): after the MVP, optimise competing routes for steel first (BF-BOF, NG-DRI, H2-DRI, scrap EAF, imported DRI/HBI), followed by ammonia, HVC/methanol, cement/lime, process steam, food, chemicals, glass and ceramics | [F-IN-04](../FEATURE-MAP.md#f-in-04) | IN |
| Endogenous industrial demand-side management: load shifting, product storage, paid curtailment chosen by the optimisation; an upstream PyPSA-Eur PR implements part of it and may be used. Replaces exogenous peak shaving ([F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node)) | [F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node) | IN |
| Sector profiles per carrier for gas in Austria (beyond one profile per NUTS3) | [F-IN-06-REQ-01](#f-in-06-req-01--austrian-gas-and-hydrogen-for-industry-follow-measured-hourly-profiles-per-nuts3) | IN |
| Batch profiles of process emissions and explicit seasonal sectors (sugar campaign), once sources exist | [F-IN-06-REQ-03](#f-in-06-req-03--profiles-of-the-other-industry-carriers) | IN |
| Product lifetimes, recycling shares and material flows with endogenous industry | [F-IN-04](../FEATURE-MAP.md#f-in-04) | IN |
| By-product hydrogen as a separate supply on `H2 for industry` against a gross hydrogen Load, so that surplus by-product hydrogen can leave its region | [F-IN-03-REQ-01](#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply) | IN / H2 |
| EEA industrial emissions data as key outside Austria | [F-IN-10-REQ-03](#f-in-10-req-03--industry-outside-austria-keeps-the-site-based-key) | IN |
| Process heat by temperature level as separate carriers | [F-IN-12-REQ-02](#f-in-12-req-02--low-temperature-heat-for-industry-is-district-heat-delivered-to-sites) | IN |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria Nutzenergieanalyse (NEA), `NEA{Austria,<Bundesland>}Daten.ods`; data year 2024, cover sheet "Stand 11.12.2025"; NEA 2025 scheduled for 2026-12-11; © Statistik Austria, reuse with source | Base-year energetic final use per sector, carrier, Bundesland; process heat < 200 °C and > 200 °C ([F-IN-01-REQ-03](#f-in-01-req-03--industry-inputs-have-pinned-versions), [F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary), [F-IN-01-REQ-08](#f-in-01-req-08--every-nea-sector-maps-to-one-pypsa-at-sector), [F-IN-12-REQ-02](#f-in-12-req-02--low-temperature-heat-for-industry-is-district-heat-delivered-to-sites), [F-IN-12-REQ-03](#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked)) | 2026-11-10 |
| Statistik Austria, Standarddokumentation NEA, 13.07.2023 | §2.1.10: the NEA presents energetic final consumption only; Table 4: industry sectors I1–I13 ([F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary), [F-IN-01-REQ-08](#f-in-01-req-08--every-nea-sector-maps-to-one-pypsa-at-sector)) | 2026-11-10 |
| Statistik Austria Energiebilanz Österreich, 1970–2025, published 2026-10-30 | Non-energy use, blast-furnace and coke-oven input, autoproducer input and output per Bundesland ([F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary), [F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate), [F-IN-07-REQ-02](#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate), [F-IN-07-REQ-03](#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) | 2026-11-10 |
| Eurostat `nrg_bal_c`, dataset 2026-08-27, latest year 2024 | AT 2024: FC_IND_E 287,858 TJ; FC_IND_NE 75,870 TJ (of which gas 11,031 TJ); TI_BF_E 71,132 TJ; FC_IND_CPC_E gas 17,306 TJ ([F-IN-01-REQ-07](#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary)) | 2026-11-10 |
| IEA / OECD / Eurostat Energy Statistics Manual, 2005, ch. 3, pp. 66–67 | Methane used as feedstock for ammonia and methanol is non-energy use ([F-IN-07-REQ-01](#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate)) | 2026-11-10 |
| NEFI modelling results of AIT, updated version of 2026-08-31; Excel workbook shared with AGGM and not public, publication of the figures allowed in writing, licence not stated; supersedes *Pathway to Industrial Decarbonisation*, Nov 2022, Zenodo 10.5281/zenodo.14130568 | Scenarios POI and ZEM per sector and carrier to 2050 ([F-IN-01-REQ-09](#f-in-01-req-09--nefi-2025-is-a-validation-check-of-the-base-year), [F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration), [F-IN-11-REQ-01](#f-in-11-req-01--the-nefi-data-are-one-documented-iamc-table-in-the-repository)) | 2026-11-10 |
| infra-ensure/ESM_scenario_preprocessing (formerly inwe-boku), MIT, pull requests 28 and 29 | Base of the NEFI build step, Excel to IAMC ([F-IN-11-REQ-01](#f-in-11-req-01--the-nefi-data-are-one-documented-iamc-table-in-the-repository)) | 2026-11-10 |
| JRC-IDEES 2023, `2023-v1`, CC BY 4.0, DOI 10.2905/JRC.JPXYRT8 | Production and sector ratios outside Austria ([F-IN-05-REQ-02](#f-in-05-req-02--production-outside-austria)) | 2026-11-10 |
| Hotmaps industrial sites, `version-1.1`, CC BY 4.0, ETS/E-PRTR 2014 | Distribution key outside Austria ([F-IN-10-REQ-03](#f-in-10-req-03--industry-outside-austria-keeps-the-site-based-key)) | 2026-11-10 |
| EEA Industrial Emissions Directive and E-PRTR, ver. 16.0, 2026-02-20, CC BY 4.0 | Candidate key outside Austria ([F-IN-10-REQ-03](#f-in-10-req-03--industry-outside-austria-keeps-the-site-based-key)) | 2026-11-10 |
| FfE Open Data id 59, normed industrial electrical load profiles (Germany), 2017, hourly, CC BY 4.0 | Industrial electricity profiles ([F-IN-02-REQ-01](#f-in-02-req-01--industrial-electricity-follows-aligned-sector-profiles-at-every-node), [F-IN-06-REQ-02](#f-in-06-req-02--gas-profiles-outside-austria)) | 2026-11-10 |
| AGGM measured industrial gas data, aggregated per NUTS3 (confidential source) | Austrian gas and hydrogen profiles for industry ([F-IN-06-REQ-01](#f-in-06-req-01--austrian-gas-and-hydrogen-for-industry-follow-measured-hourly-profiles-per-nuts3)) | — |
| Umweltbundesamt, Klimaschutzbericht 2026 (REP-1042), 2024 data, Table 4 p. 76 | Process emissions: mineral industry 2,442 kt CO2e, chemical industry 525 kt CO2e (2024) ([F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) | 2026-11-10 |
| AIT CO2 study | Austrian process emissions per sector ([F-IN-09-REQ-01](#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) | — |
| voestalpine press releases, 2026-09-21 and 2026-10-12 | EAF Linz about 1.6 Mt/a and Donawitz about 0.85 Mt/a, start H1 2027 ([F-IN-05-REQ-01](#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration)) | 2026-11-10 |
| Klima- und Energiefonds, INXS *Industrial Excess Heat*, Aug 2024, licence not stated | About 1.75 TWh/a of industrial waste heat delivered as district heat today ([F-IN-13-REQ-01](#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) | 2026-11-10 |
| LFiP distribution keys per sector and NUTS3 (AGGM) | Distribution of large Austrian sites ([F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data)) | — |
| AIT Industrielandkarte (site, sector, employees) | Distribution of small Austrian sites ([F-IN-10-REQ-01](#f-in-10-req-01--austrian-industry-is-distributed-by-site-data)) | — |
| AGGM estimates, `aggm_estimates_{yyyy}.csv`; one file per edition, first edition 2025 not yet published; CC-BY-4.0 | Scaled future Austrian demand per NUTS3, carrier, year and scenario ([F-IN-14-REQ-01](#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition) to [F-IN-14-REQ-05](#f-in-14-req-05--a-report-compares-the-estimates-with-every-run-that-uses-them)) | — |
| ÖNIP 2024, final, §4.6.2 p. 142, Table 8 p. 43 | 2040 industry H2 33 TWh = 7 energetic + 21 energy sector (DRI) + 5 non-energy | 2026-11-10 |
| Verbandsstatistiken (Austropapier Branchenbericht 2025; VÖZ; worldsteel), 2025 | Production amounts for validation ([F-IN-05-REQ-03](#f-in-05-req-03--association-and-company-data-validate-the-path)) | 2026-11-10 |
