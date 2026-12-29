# §4.12 Biomass and biogas

## Requirements index

| ID | Description |
|---|---|
| [F-BM-01-REQ-01](#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs) | All biogas users carry the same fermentor add-on costs. |
| [F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield) | The existing injecting biomethane plants are upgrading brownfield where they inject today. |
| [F-BM-01-REQ-03](#f-bm-01-req-03--2025-split-of-austrian-biogas-between-chp-and-injection) | The 2025 uses of Austrian biogas, CHP and injection, are fixed at the statistical values. |
| [F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned) | Upstream biomass behaviour is pinned. |
| [F-BM-03-REQ-02](#f-bm-03-req-02--the-solid-biomass-generator-stands-in-for-storage) | The solid biomass Generator stands in for storage. |
| [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) | Sustainable and unsustainable supply stay separate. |
| [F-BM-03-REQ-04](#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost) | Biomass supply carries a sourced marginal cost. |
| [F-BM-03-REQ-05](#f-bm-03-req-05--the-biogenic-co2-potential-is-specified-per-source) | The biogenic CO2 potential is specified per source. |
| [F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers) | A documented rule maps bioenergy plants to carriers. |
| [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used) | Bioenergy-to-power in Austria is CHP, with its heat where it is used. |
| [F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum) | Biogas CHPs run constantly with a share set per year; solid biomass CHPs follow heat and reach at least their real annual production. |
| [F-BM-04-REQ-04](#f-bm-04-req-04--existing-plants-retire-when-their-support-ends) | Existing plants retire when their support ends. |
| [F-BM-05-REQ-01](#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border) | Cross-border solid biomass trade is bounded per border. |
| [F-BM-06-REQ-01](#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year) | BioSNG and biomass-to-hydrogen start in a configured year. |
| [F-BM-06-REQ-02](#f-bm-06-req-02--bm-supplies-buildout-values-to-the-corridor-register) | BM supplies buildout values to the corridor register. |

## Introduction

How biomass feedstock becomes available and enters conversion pathways: fermentation, the
bioenergy CHP fleet, cross-border solid biomass trade and biomass use as feedstock. Potentials
are RE's ([F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits)). BM owns biomass conversion to gas and hydrogen (biogas upgrading,
BioSNG, biomass-to-hydrogen); GG owns the injection into the gas grid, H2 the hydrogen side
only, and SF the conversion to liquids and methanol.

Facts without another date were retrieved on 2026-10-15. A 2025 anchor uses 2025 data where published and the latest
published year, unscaled, otherwise; each criterion names its year. Research check: the Main
sources marked — get a URL and retrieval date before implementation.

## Non-functional Requirements

### F-BM-03-REQ-01 — Upstream biomass behaviour is pinned

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-BM-05](../FEATURE-MAP.md#f-bm-05), [F-BM-06](../FEATURE-MAP.md#f-bm-06), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want every upstream biomass behaviour that the
AT layer relies on to be pinned with a version and a ledger row, so that an upstream merge or a
new dataset release cannot change Austrian biomass results silently.

**Description.**
The AT layer inherits the biomass supply, its conversion technologies and the transport links
from PyPSA-Eur and PyPSA-DE. Datasets are pinned to fixed versions ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned); today
`enspreso_biomass` and `eurostat_balances` resolve to `latest`, `config.default.yaml:1420-1422,
1453-1455`), and each behaviour the
requirements of this file build on is a row in the upstream contract ledger, which EQ owns
([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)); the rows name BM as consuming domain.

**Acceptance criteria.**
1. The solved network's `n.meta` is the authoritative run ledger. It records effective
   configuration for all required dataset versions, biomass mappings and scenario selections,
   with status for each contract. This includes the
   ENSPRESO scenario and year
   (`ENS_Med`, horizon-interpolated in myopic runs); the `biomass: classes` mapping (biogas =
   manure and sludge only); the unsustainable potentials from Eurostat primary production of
   `min(horizon, latest_year)`, where `latest_year` is 2019 while GB is in `countries` and 2021
   without it (`build_biomass_potentials.py:246-320`), with the Austrian override of
   [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate);
   `share_unsustainable_use_retained` and `share_sustainable_potential_available`; Generator
   `p_nom` equal to the annual potential in MWh with `e_sum_max` as the binding limit, and
   `e_sum_min = e_sum_max` for unsustainable carriers (Austrian biogas excepted, [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate)); `biomass_transport` links (50 GW, not
   extendable, distance-based marginal cost); `solid_biomass_import`; the switches `biosng`,
   `biosng_cc`, `bioH2`, `electrobiofuels`, `biomass_to_liquid(_cc)`, `biomass_to_methanol(_cc)`,
   `biogas_upgrading(_cc)`, `municipal_solid_waste`; and the powerplantmatching `Bioenergy`
   mapping to `urban central solid biomass CHP` (`add_existing_baseyear.py:211`). [I]

**Benefit / effort.** Medium: the ledger guards the inherited base-year biomass balance; the tests of
[F-BM-03-REQ-02](#f-bm-03-req-02--the-solid-biomass-generator-stands-in-for-storage) and [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) catch result changes. Low: about 15 ledger rows recorded in
`n.meta`.

## Functional Requirements

### F-BM-01-REQ-01 — All biogas users carry the same fermentor add-on costs

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate), [F-BM-03-REQ-04](#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost), [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-TC-06](../FEATURE-MAP.md#f-tc-06) |

**User story.** As an AGGM stakeholder, I want biogas upgrading and direct biogas use to include
the same fermentation costs.

**Description.** All biogas users carry the same add-on fermentor costs to make sure that
upgrading (biogas to gas) and direct usage technologies (biogas CHP) contain fermentation costs.
The fermentation cost term applies in every country; the unsustainable biogas of each
country stands for its existing fermentors, so there is no fermentor capacity component.

**Acceptance criteria.**
1. Biogas upgrading and biogas CHP each carry the same fermentor add-on cost per MWh of biogas.
   [T]

**Benefit / effort.** Medium: the cost comparison between biogas upgrading and biogas CHP
becomes fair. Low: one shared add-on cost.

### F-BM-01-REQ-02 — Biomethane upgrading brownfield

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the existing biomethane plants to sit in
the model where they inject today, so that 2025 injection and its regions start from reality.

**Description.**
Austria has 14 injecting biomethane plants (biomethanregister.at, statistics 2025). They are
brownfield upgrading capacity at the clusters that contain their NUTS3 regions. GG owns how
much the grid can take ([F-GG-09](../FEATURE-MAP.md#f-gg-09), [F-GG-17](../FEATURE-MAP.md#f-gg-17)); this requirement owns the plants.

**Acceptance criteria.**
1. The upgrading brownfield in 2025 consists of the injecting plants of biomethanregister.at
   (14 plants, 143.93 GWh injected in 2025, 123.45 GWh in 2024) at the clusters that contain
   their NUTS3 regions; the
   E-Control register (`typ` Gas, "Erneuerbare Gase": 25 units, 73.0 MW, 168.3 GWh in 2025,
   `anlagenregister 2026-08`) is the source of location and capacity, reconciled with the
   biomethanregister plant count. [T] [V]
2. Brownfield upgrading capacity carries no investment cost and follows its own build years
   and lifetime. [T]
3. No upgrading brownfield sits in a region without a gas grid ([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid): Lungau AT321,
   Osttirol AT333). [T]
4. Biomethane injection occurs at the low-pressure bus. [T]

**Benefit / effort.** Medium: places the 2025 biomethane injection in the right regions of
the gas grid. Low: 14 plants from two registers.

### F-BM-01-REQ-03 — 2025 split of Austrian biogas between CHP and injection

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] [M] | [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM modeller, I want the 2025 use of Austrian biogas to match the
statistics, so that the base year does not invert the real use of biogas.

**Description.**
In 2025 most Austrian biogas goes to power and heat; about one tenth is upgraded and injected. The split follows from the brownfield of [F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield), the
CHP-only bioenergy power rule of [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used), the fleet of [F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers) and the dispatch
of [F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum); this requirement states the target. In the base year both uses are fixed at their statistical
values, and the supply follows them ([F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate)). The check of 2025 electricity from
biogas against E-Control is VC's ([F-VC-05](../FEATURE-MAP.md#f-vc-05)).

**Acceptance criteria.**
1. 2025 biomethane injection matches E-Control (0.16 TWh in 2025, EAG-Monitoringbericht 2026,
   Tab. 42) within the §9.4 tolerance. [V]
2. Biogas production equals the sum of its uses in every horizon, and the base-year shares of
   CHP and injection are reported. [M]
3. In the base year, the constant electricity output of the Austrian biogas CHPs and the biomethane
   injection are fixed at the E-Control values of 2025. [T]

**Depends on.** Research check: AGGM injection data per plant for 2025 as a second reference
for criterion 1, done before implementation.

**Benefit / effort.** High: corrects the 2025 biogas use, about 2.5 TWh, between gas and
power. Low: one check and one report once [F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield) and [F-BM-04](../FEATURE-MAP.md#f-bm-04) are met.

### F-BM-03-REQ-02 — The solid biomass Generator stands in for storage

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-IN-01](../FEATURE-MAP.md#f-in-01) |

**User story.** As an AGGM modeller, I want solid biomass to be usable whenever it is needed
within the year, so that the model reflects that wood is stored without a store component.

**Description.**
Solid biomass is storable, but the model has no biomass store. The solid biomass Generators
therefore have a capacity equal to their annual potential, and only the annual energy is
bounded. Upstream already does this (`p_nom` = annual potential in MWh, `e_sum_max` = annual
potential). The proxy matters only for annual energy and availability; it carries no storage
investment cost. All consumers of a region draw from the same solid biomass supply: boilers and
heating plants (HT), industry (IN), CHPs ([F-BM-04](../FEATURE-MAP.md#f-bm-04)) and the conversion technologies ([F-BM-06](../FEATURE-MAP.md#f-bm-06)).
These consumers are the biomass-use categories that VC compares with the Austrian plans
([F-VC-09-REQ-02](validation-calibration.md#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans)).

**Acceptance criteria.**
1. For every solid biomass Generator, sustainable and unsustainable, `p_nom` is at least the
   annual potential in MWh and the annual energy is bounded by the potential. [T]
2. No solid biomass Store exists, and no solid biomass Generator has a time-varying
   availability. [T]
3. Each solid biomass consumer in a region takes its fuel from that region's solid biomass
   bus; no consumer has a supply of its own. Demand and boilers belong to HT and the
   industry demand to IN. [T]
4. Per horizon, the statistics store reports Austrian solid biomass use by category (boilers,
   district heat, industry, CHP, bioH2, BioSNG, liquids) next to the supply and net imports,
   and biomethane by origin (upgrading, BioSNG). [M]

**Benefit / effort.** Medium: the use categories make the comparison with Austrian plans
possible, and the tests guard seasonal heat results. Low: tests and one report.

### F-BM-03-REQ-03 — Sustainable and unsustainable supply stay separate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] [V] | [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) |

**User story.** As an AGGM modeller, I want today's biomass use to be forced until the
optimiser takes over, so that the base year uses as much biomass as Austria does and later
horizons decide freely within the potentials.

**Description.**
The split into sustainable and unsustainable Generators stays. The unsustainable part is the
forced base-year use and must be used in full. For Austria it comes from Eurostat
for the latest published year (2024) through an AT override; upstream takes 2019
while GB is in `countries` ([F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned)).

Austrian biogas is the exception: its uses are fixed in the base year
([F-BM-01-REQ-03](#f-bm-01-req-03--2025-split-of-austrian-biogas-between-chp-and-injection)) and its supply only has an upper limit.
The limit is the Eurostat primary production minus the biogas that industry burns directly, because
the model does not contain this use: 2.23 − 0.47 = 1.76 TWh in 2024. Where the fixed uses of the base
year need slightly more, for example because the statistics cover different years, they set the limit.

The unsustainable part fades out along
`share_unsustainable_use_retained`, while the sustainable potential fades in along
`share_sustainable_potential_available`; in Austria the sustainable potentials are KLIEN's
([F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits)). The split applies to every country; Switzerland, which upstream exempts, gets
it in the AT layer (`mods/network/biomass.py`). The values of both paths are potential
values and belong to RE; BM owns the mechanism. BM also owns the biomass categories: wet
biomass (biogas) holds the ENSPRESO classes manure and sewage sludge, solid biomass the rest;
VC benchmarks the European wet versus solid split ([F-VC-05-REQ-08](validation-calibration.md#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics)).

**Acceptance criteria.**
1. In every country and horizon with a share above zero, the unsustainable solid biomass and
   biogas Generators produce exactly their potential; Austrian biogas produces at most its
   potential. [T]
2. The sustainable Generators produce at most their potential and are not forced. [T]
3. Switzerland has the same split for solid biomass as every other country; the guard
   against the upstream exemption stays. [T]
4. Austria's 2040 sustainable potential of biogas and of solid biomass, including firewood,
   covers today's use of each carrier; RE closes a gap through the KLIEN mapping
   ([F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) criterion 1). [V]
5. The upper limit of the Austrian base-year supply of biogas is the Eurostat `nrg_bal_c` primary
   production minus the direct use in industry, both of the latest published year (2024 today), or the
   need of the fixed uses where that is larger; the difference is reported. For solid biomass the one reference is Eurostat gross inland
   consumption (60.1 TWh in 2024, `nrg_cb_rw`): the forced supply is this value minus net imports. Both
   hold whatever the country list. [T]
6. The documentation has a table of wet and solid biomass potentials per country and horizon,
   with the categories each contains. [I]
7. The report shows the modelled Austrian solid biomass use of the base year next to the reference. The
   model calculates its use from the weather year and its own efficiencies, so a difference is reported
   and never fails. [M]

**Benefit / effort.** High: the forced use sets the Austrian base-year biomass supply. Low:
the mechanism exists; the AT override and tests.

### F-BM-03-REQ-04 — Biomass supply carries a sourced marginal cost

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-BM-01-REQ-01](#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs), [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-TC-06](../FEATURE-MAP.md#f-tc-06) |

**User story.** As an AGGM stakeholder (management), I want each component of the biomass
supply cost to be named and sourced, so that I can judge how cheap domestic biomass is in the
model.

**Description.**
BM states which cost components each biomass Generator carries and where each component
ends; the values and their source records live in the AT cost file of TC ([F-TC-02](../FEATURE-MAP.md#f-tc-02)). Today the components are not separable: biogas costs 62.68 €/MWh
"JRC and Zappa" and solid biomass 13.78 €/MWh (technology-data v0.14.0, 2030).

**Acceptance criteria.**
1. Each biomass Generator carrier (solid biomass, unsustainable solid biomass, biogas,
   unsustainable biogas, bioliquids feedstock) lists its cost components: feedstock (and, for
   biogas, the fermentation term of [F-BM-01-REQ-01](#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs)); the value of each component is a row of TC's
   cost file with source and currency year ([F-TC-06](../FEATURE-MAP.md#f-tc-06)). [I]
2. No cost component appears twice along a pathway, for example fermentation in the biogas
   price and in the upgrading Link. [T]
3. A difference in cost between sustainable and unsustainable supply of the same carrier is
   documented with its reason. [I]

**Benefit / effort.** Low: makes biomass prices traceable; the values stay with TC. Low: a
list of components per carrier and one test.

### F-BM-03-REQ-05 — The biogenic CO2 potential is specified per source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [M] | [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-CC-07-REQ-03](co2-infrastructure.md#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials), [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) |

**User story.** As an AGGM stakeholder, I want to know how much biogenic CO2 each Austrian
biomass source can deliver for capture, so that BECCS results can be judged against what the
biomass supply allows.

**Description.** BM specifies the biogenic CO2 potential per source: for each biomass carrier
and each conversion with a capture option (biogas upgrading, BioSNG, biomass-to-hydrogen,
solid biomass CHP, industrial solid biomass use), the CO2 contained in the biomass it can use
within the potentials of RE, from the CO2 intensity of the carrier in the cost data. CC reports
biogenic capture and checks it against the sourced band ([F-CC-07-REQ-03](co2-infrastructure.md#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials)); CA books it.

**Acceptance criteria.**
1. Per horizon, the Austrian biogenic CO2 potential is reported per source and carrier, with
   the CO2 intensity used. [M]

**Benefit / effort.** Medium: makes the BECCS check against the biomass supply possible. Low:
a post-processing table.

### F-BM-04-REQ-01 — A documented rule maps bioenergy plants to carriers

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an external researcher, I want to know which register and
powerplantmatching plants become which bioenergy carrier, so that I can trace every MW of the
Austrian bioenergy fleet.

**Description.** Biomass power plants are part of the BM domain; PP keeps the generic register
import ([F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-05](../FEATURE-MAP.md#f-pp-05)). This requirement maps E-Control register categories and
powerplantmatching `Bioenergy` to carriers. Biogas, sewage gas (Klärgas) and landfill gas
(Deponiegas) are biogas. Solid biomass includes wood gas CHPs (Holzgas-KWK), which the register
books under "Biomasse fest"; they have no carrier of their own. Waste goes to RE ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)). Today only biogas, Klärgas and
Deponiegas are read from the register (`overwrite_powerplants_at.py:188`); solid biomass comes from
7 powerplantmatching plants with 132 MW, and the 308 register plants "Biomasse fest"
(1,103 MW) are not modelled.

**Acceptance criteria.**
1. Every bioenergy and waste category of the register aggregate (`anlagenregister 2026-08`:
   Biogas, Klärgas, Deponiegas, Biomasse fest, Biomasse flüssig, Ablauge, Klärschlamm,
   Abfall categories, Wood - unspecified, Process heat - Biogenic) and powerplantmatching
   `Bioenergy` and `Waste` maps to exactly one carrier, or is excluded with a reason. [T] [I]
2. No plant is counted twice between the register and powerplantmatching. [T]
3. Plants that the rule excludes (today the 5 MW cut drops 6 plants with 238 MW, among them
   Gratkorn 140 MW and Hallein 37.7 MW) are listed with their capacity and reason; a large
   register unit enters only with a checked carrier. [T] [I]
4. Wood gas CHPs are part of the solid biomass fleet; the documentation states the estimate of
   about 30 plants with about 8 MW_el (Servicestelle Erneuerbare Gase, Marktbericht 2024) as a
   plausibility check. [I]
5. The mapping table is in the documentation, with the counts and MW per category before and
   after mapping. [I]
6. Biogas and solid biomass CHPs sit at the cluster that contains the NUTS3 region of their
   register entry; the register sets the location and the national capacity per carrier
   follows the E-Control base-year statistics (Bestands- und Betriebsstatistik 2025: solid
   biomass 429 MW, biogas 133.5 MW, of which 36.5 MW run on sewage and landfill gas, held by PP in
   [F-PP-11-REQ-01](powerplants.md#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours)), minus industrial autoproducers, scaled per region; the
   reconciliation of register and statistics is documented. The capacity and production
   checks of both fleets are VC's ([F-VC-05](../FEATURE-MAP.md#f-vc-05)). [T] [I]
7. E-Control's "other biogenic fuels" are assigned: waste bio-share to RE
   ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)), black liquor to IN, and the rest to the solid biomass fleet or excluded
   with a reason. [I]

**Benefit / effort.** High: puts the Austrian solid biomass fleet where the register plants stand, at the national
capacity of the E-Control statistics.
Medium: mapping of about 20 categories, reconciliation of register and statistics, regional
scaling and tests.

### F-BM-04-REQ-02 — Bioenergy-to-power in Austria is CHP, with its heat where it is used

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-HT-03](../FEATURE-MAP.md#f-ht-03) |

**User story.** As an AGGM modeller, I want every Austrian bioenergy power plant to be a CHP
that delivers its heat where it is used, so that biomass electricity and district heat come
from the same plants as in reality.

**Description.**
There are no power-only bioenergy units in Austria: EAG § 10 (1) requires a fuel efficiency of
at least 60 % for biomass and above 65 % for new biogas plants. Biogas CHPs deliver heat to the
local rural or decentral heat bus with a sourced heat-use share; solid biomass CHPs feed urban
central heat (district heat). Today the `biogas CHP` Links have no heat output and the
efficiency of a large wood-chip CHP.

**Acceptance criteria.**
1. No Austrian bioenergy Link produces electricity without a heat output. [T]
2. Biogas CHP delivers a capped share of its heat (the heat-use share) to the rural or
   decentral heat bus of its region; the rest is unused. The share comes from BOKU 2024
   (secondary source: decentral biogas plants report about 430 GWh heat for 540 GWh_el). [T] [V]
3. Biogas CHP efficiencies come from a small-engine source (DEA el&DH sheet 06 "Gas engines,
   biogas": electrical 41–43 % in 2020), not from the wood-chip CHP row. [I]
4. Solid biomass CHP feeds urban central heat. Heat that industrial autoproducer
   CHPs sell to district heat (for example Gratkorn, 140 MW) is supplied by
   [F-IN-13-REQ-01](industry.md#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once). [T]

**Depends on.** Research check: a primary source for the heat-use share of Austrian biogas
CHPs, done before implementation.

**Benefit / effort.** High: bioenergy electricity and district heat come from the same plants.
Medium: heat outputs, a sourced heat-use share and new efficiencies.

### F-BM-04-REQ-03 — Biogas CHPs run constantly, solid biomass CHPs follow heat with an annual minimum

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM modeller, I want biogas CHPs to run constantly and solid biomass CHPs to follow
the heat demand, so that the 2025 fleet runs as it does in reality and can become flexible later.

**Description.**
Biogas CHPs run on fixed tariffs or premiums and a steady gas yield, so they produce constantly. A
configuration sets, per year, the share of constant and of flexible operation of the biogas CHPs
(default 2025: all constant). The constant share produces the E-Control full-load hours
([F-VC-05-REQ-06](validation-calibration.md#f-vc-05-req-06--biogas-chp-fleet-matches-e-control)).

Solid biomass CHPs follow the heat demand and the electricity price. They reached about 5,300 full-load
hours in 2025 (2,274 GWh from 429 MW, [F-PP-11-REQ-01](powerplants.md#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours)), so they run neither constantly nor only in
winter. The existing fleet has a minimum annual electricity production, equal to this statistic in 2025;
the optimiser chooses the hours. In later horizons the minimum falls in proportion to the capacity
that is still in operation, so it ends with the support ([F-BM-04-REQ-04](#f-bm-04-req-04--existing-plants-retire-when-their-support-ends)).

The unit-commitment limits of [F-TC-14-REQ-01](technology-costs.md#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters) apply to the flexible operation of both, not to the
constant share of biogas CHPs.

**Acceptance criteria.**
1. Biogas CHP has a share of constant operation per year between 0 and 1; years between two configured
   years are interpolated or held, as documented, and a switch from 1 to 0 between two consecutive
   horizons is possible. [T]
2. The constant share of biogas CHP produces the same output in every snapshot. [T]
3. The annual electricity of the existing Austrian solid biomass CHPs is at least the E-Control
   production of 2025, multiplied by the share of the 2025 fleet capacity still in operation. [T]
4. Solid biomass CHP has no constant share. [T]

**Rationale and sources.** Without the minimum, solid biomass CHPs produce nothing from May to October. In reality Austrian electricity from all renewable fuels was only about 18 % lower
in June to August than in January, February and December 2025 (Eurostat `nrg_cb_pem`, CF_R, retrieved
2026-12-16).

**Depends on.** Research check: the gap between the 2025 solid biomass CHP production of the
E-Control Bestands- und Betriebsstatistik 2025 (2,274 GWh) and of the EAG-Monitoringbericht
2026, Tab. 13 (2,585 GWh, 6,022 h), gross or net basis or scope, done before implementation.
Research check: a source for the constant share of biogas CHPs after 2025, done before implementation.

**Benefit / effort.** High: fixes the idle 2025 bioenergy fleet. Medium: a configurable
constant share for biogas and an annual minimum for solid biomass.

### F-BM-04-REQ-04 — Existing plants retire when their support ends

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the existing bioenergy CHPs to leave the
system when their support ends, so that the biogas and wood they free up follow the real
contracts.

**Description.**
Each plant has a commissioning year and retires when its support ends. The register has no
commissioning dates; they come from the start of the plant's OeMAG or E-Control support
contract, and where no contract is found, from a build-year distribution per carrier from the
E-Control Ökostromberichte. Today every biogas plant gets build year 2003
and a 25-year lifetime, so the fleet is gone by 2030 (`overwrite_powerplants_at.py:201`);
solid biomass plants take the powerplantmatching `DateIn` plus about 30 years and retire
2036–2050.

**Acceptance criteria.**
1. Each existing biogas and solid biomass CHP has a commissioning year equal to the start of
   its OeMAG or E-Control support contract; a plant without a contract record takes its year
   from the build-year distribution per carrier of the E-Control Ökostromberichte, and the
   plants concerned are listed. [T] [I]
2. A plant retires at the end of its 30th operating year, the cap of the follow-up premiums
   (EAG § 52 biomass, § 53 biogas, RIS, BGBl. I 69/2025). [T]
3. A biogas plant above 250 kW_el within 10 km line length of the gas grid retires after the
   36-month follow-up premium of EAG § 53 (plus the one-time 18 months for contracts ending in
   2026), or earlier at its 30th operating year; the distance comes from the AGGM grid GIS
   (internal licence), pinned in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). [T]

**Benefit / effort.** High: decides how much biogas is free for injection after 2030. Medium:
commissioning years and grid distances per plant.

### F-BM-05-REQ-01 — Cross-border solid biomass trade is bounded per border

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] [V] | [F-BM-05](../FEATURE-MAP.md#f-bm-05), [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-VC-07](../FEATURE-MAP.md#f-vc-07) |

**User story.** As an AGGM stakeholder (management), I want solid biomass imports and exports
to stay within sourced bounds per border, so that results on domestic renewable gas do not
rest on unlimited imported wood.

**Description.**
Today every cross-border solid biomass link carries 50 GW. In reality Austria is a net exporter of
solid biofuels (Energiebilanz 2024: about 8.3 PJ imports, 15.2 PJ exports, mostly pellets to
Italy). Each border and direction gets an annual volume bound per horizon. The base-year bounds
come from Eurostat Comext (reporter AT, by partner and HS code), converted with sourced heating
values and scaled to the Energiebilanz totals, and are held flat per horizon by design unless
a scenario overrides them. The bounds are upper limits. Links between Austrian regions stay
unlimited. Residues of imported roundwood count as domestic today; this is a documented
limitation, and RE may add an import share later.

**Acceptance criteria.**
1. Every cross-border solid biomass link of Austria has an annual volume bound per direction
   and horizon; links between Austrian regions have none. [T]
2. The base-year bounds come from Eurostat Comext DS-045409, 2024 (for example pellets
   783,563 t to IT; conifer chips 361,389 t from DE), with heating values per HS code from a
   named source, scaled so that the national totals equal the Energiebilanz (imports and
   exports of Scheitholz, Pellets+Holzbriketts, Holzkohle). [I] [V]
3. Austria can export solid biomass. [T]
4. The 2025 imports and exports per border are reported against the bounds' base data and
   against the Österreichischer Biomasse-Verband, *Basisdaten Bioenergie Österreich 2025*
   (map "Pellets: Produktionsstandorte und Außenhandel 2024", p. 42: pellets per partner country,
   imports 223,552 t, exports 852,959 t, 85 % of exports to Italy); a deviation is reported, not
   tuned away. [M]
5. Extra-EU `solid_biomass_import` stays off by default; a scenario can switch it on with a
   sourced price. [T]

**Rationale and sources.** Österreichischer Biomasse-Verband, *Basisdaten Bioenergie Österreich
2025* (11th edition, published 2025-10-22),
https://www.biomasseverband.at/wp-content/uploads/Basisdaten-Bioenergie-2025.pdf (retrieved
2026-12-01); it covers pellet trade by partner country only, so firewood and wood chips are
compared with Comext and the Energiebilanz alone. Cross-border solid biomass is validated
in BM, not in VC.

**Benefit / effort.** High: unbounded imports exceed the domestic supply by 2050. Medium:
Comext data per partner and HS code, heating values, scaling and one bound per link.

### F-BM-06-REQ-01 — BioSNG and biomass-to-hydrogen start in a configured year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-BM-06](../FEATURE-MAP.md#f-bm-06), [F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source), F-GG, [F-H2-04](../FEATURE-MAP.md#f-h2-04) |

**User story.** As an AGGM stakeholder, I want BioSNG and solid biomass-to-hydrogen pathways
to be available only from configured years, so results do not assume premature deployment.

**Description.** BM owns biomass conversion to gas and hydrogen; GG owns the injection of
the gas and H2 the hydrogen side. This requirement covers BioSNG and solid biomass-to-hydrogen
pathways, including their CC variants.
Neither has an Austrian brownfield. Each gets a configurable start year, default 2030. Today
they are allowed from 2025. Existing wood gas CHPs are not in this group; they are brownfield ([F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)). The start years enter TC's list of first years
([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)), which keeps a technology free of new capacity before its start year and names
the source of each year.

**Acceptance criteria.**
1. BioSNG and solid biomass-to-hydrogen, with and without CC, each have a configured start
   year, default 2030. [T]
2. A technology with a European brownfield outside Austria keeps it; the start year applies
   only to new capacity. [T]

**Benefit / effort.** High: BioSNG and bioH2 dominate biomass use from 2040 in the run. Low:
the `first_technology_occurrence` mechanism exists (`modify_prenetwork.py:17-28`).

### F-BM-06-REQ-02 — BM supplies buildout values to the corridor register

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] [I] | [F-BM-06](../FEATURE-MAP.md#f-bm-06), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-SF-07-REQ-02](synthetic-fuels.md#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity) |

**User story.** As an AGGM modeller, I want to give minimum and maximum capacities per year for
the biomass conversion technologies, so that market introduction follows a plan where one
exists and the optimiser decides where none does.

**Description.** BM supplies scenario-specific buildout values for biomass-related pathways to
the unified corridor register ([F-SC-02](../FEATURE-MAP.md#f-sc-02), `corridors.csv`); SC owns the interface, and
each output domain owns its technologies. Without values the model optimises freely. Buildout
values of biomass-to-methanol, electrobiofuels and biomass-to-liquid are SF's ([F-SF-07-REQ-02](synthetic-fuels.md#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity)).

**Acceptance criteria.**
1. Values can be given per year, region and technology for: biogas upgrading, BioSNG, solid
   biomass to hydrogen, their CC variants, and the bioenergy CHPs. [T]
2. A technology without values is bounded only by its start year ([F-BM-06-REQ-01](#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)) and the
   potentials. [T]
3. No default values ship; values come only from scenario sources (ÖNIP 2024, AGGM LFiP) and
   name their source. [I]

**Benefit / effort.** Low: no default values ship, so default results do not change; scenarios
gain control over market introduction. Low: the interface exists.

## Relevant related domains and requirements

| Item | Owner | BM role |
|---|---|---|
| First-appearance years: one list per technology with year and source; no new capacity before the first year | TC §4.16 ([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)) | supplies the start years of BioSNG and solid biomass-to-hydrogen ([F-BM-06-REQ-01](#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)) |
| Buildout values of biomass-to-methanol, electrobiofuels and biomass-to-liquid, with their CC variants | SF §4.13 ([F-SF-07-REQ-02](synthetic-fuels.md#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity)) | none |
| Values and source records of the biomass cost components, with currency year | TC §4.16 ([F-TC-02-REQ-05](technology-costs.md#f-tc-02-req-05--biomass-supply-costs-are-sourced-cost-records), [F-TC-06](../FEATURE-MAP.md#f-tc-06)) | names the cost components ([F-BM-01-REQ-01](#f-bm-01-req-01--all-biogas-users-carry-the-same-fermentor-add-on-costs), [F-BM-03-REQ-04](#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost)) |
| Generic register import of power plants | PP §4.5 ([F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-05](../FEATURE-MAP.md#f-pp-05)) | maps bioenergy plants to carriers and places the fleet ([F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)) |
| 2025 reference of the Austrian bioenergy CHP fleet: E-Control Bestands- und Betriebsstatistik 2025 (solid biomass 429 MW, 2,274 GWh) | PP §4.5 ([F-PP-11-REQ-01](powerplants.md#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours)) | uses it as the national capacity and the dispatch reference ([F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers), [F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum)) |
| Capacity, production and full-load-hour checks of the 2025 biogas and solid biomass CHP fleets | VC §9 ([F-VC-05-REQ-06](validation-calibration.md#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](validation-calibration.md#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)) | supplies the plant mapping ([F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)) |
| Benchmark of the wet versus solid biomass split outside Austria against Eurostat | VC §9 ([F-VC-05-REQ-08](validation-calibration.md#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics)) | defines the biomass categories ([F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate)) |
| Comparison of future biomethane and solid biomass use with Austrian plans (ÖNIP, KLIEN) | VC §9 ([F-VC-09-REQ-02](validation-calibration.md#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans)) | supplies the biomass-use categories ([F-BM-03-REQ-02](#f-bm-03-req-02--the-solid-biomass-generator-stands-in-for-storage)) |
| Upstream contract ledger, including the biomass rows | EQ §11 ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) | names the biomass behaviours it relies on ([F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned)) |
| Injection of biomethane and BioSNG into the gas grid | GG §4.10 ([F-GG-09](../FEATURE-MAP.md#f-gg-09)) | owns the upgrading and BioSNG plants ([F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield), [F-BM-06-REQ-01](#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)) |
| Default tolerances (§9.4) | VC §9 | uses them in the base-year checks |
| Biogenic capture check and reporting | CC §4.20 ([F-CC-07-REQ-03](co2-infrastructure.md#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials)) | supplies the biogenic CO2 potential per source ([F-BM-03-REQ-05](#f-bm-03-req-05--the-biogenic-co2-potential-is-specified-per-source)) |
| Small-biomass capacity corridor outside Austria and Germany from PEMMDB | OT §4.17 ([F-OT-01-REQ-02](opentyndp.md#f-ot-01-req-02--technologies-with-a-corridor)) | none |

## Non-goals

- **Biomass and waste potentials.** Reason: RE owns them ([F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits), [F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)).
- **Regulatory constraints.** Reason: RG §4.15 owns the biomass floor, the green-gas target, EAG
  volumes and green electricity.
- **Carbon accounting.** Reason: CA §4.14 owns biogenic CO2, BECCS and the waste fossil share
  ([F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance)).
- **Solid biomass for industry.** Reason: IN §4.8 owns the demand, its meaning, the
  Energiebilanz mapping and double counting; BM hands its findings over to IN.
- **Heat demand, biomass boilers and heating plants.** Reason: HT §4.7 owns them
  ([F-HT-04-REQ-01](heat.md#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), [F-HT-09-REQ-01](heat.md#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025); the DH mix check is part of the heat
  validation [F-HT-11](../FEATURE-MAP.md#f-ht-11), with thresholds set by VC). BM supplies the regional solid
  biomass bus they draw from ([F-BM-03-REQ-02](#f-bm-03-req-02--the-solid-biomass-generator-stands-in-for-storage)). The wood share of district-heat fuel input
  (Energiebilanz 2024: Holzabfall 40,307 TJ) is checked in HT, where most of it is burnt in
  heating plants.
- **Gas grid injection capacity.** Reason: GG §4.10 owns it ([F-GG-09-REQ-01](gasgrid.md#f-gg-09-req-01--low-pressure-methane-distribution-grid)),
  including the candidate of a regional biomethane injection limit from AGGM inGRID capacities.
- **The corridor register.** Reason: SC owns it ([F-SC-02](../FEATURE-MAP.md#f-sc-02)); BM only supplies values
  ([F-BM-06-REQ-02](#f-bm-06-req-02--bm-supplies-buildout-values-to-the-corridor-register)).
- **Visualisations.** Reason: out of scope of this specification (§8).
- **Digestate and nutrient limits.** Reason: agricultural nutrient flows are not part of an
  energy system model; where they bind, they enter through the realisable potential.
- **Charcoal.** Reason: Holzkohle has no production in Austria and small trade (Energiebilanz
  2024: 343 TJ imports, 37 TJ exports).
- **Gas quality.** Reason: biomethane is methane on the gas bus; energy on a bus has no
  composition.
- **Cross-border biomethane trade (certificates, injection abroad).** Reason: biomethane is
  methane on the gas bus, so its trade is gas trade.
- **Wet biomass storability.** Reason: Austrian biogas plants run without flexibility, and the
  gas grid provides it; fermentation has no model component to constrain.
- **Re-describing upstream biomass behaviour that the layer inherits unchanged.** Reason: it is
  pinned in the ledger ([F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned)).

## Known shortcomings

- **Residues of imported roundwood count as domestic.** Austrian solid biomass supply and the
  import bounds understate the role of imported wood ([F-BM-05-REQ-01](#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border)). An import share
  of residues in RE's potentials would remove it.
- **Biogas CHP heat-use share from a secondary source.** The heat delivered by biogas CHPs
  rests on BOKU 2024 ([F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used) criterion 2). A primary source would remove it.
- **Constant share of biogas CHPs after 2025 unsourced.** The default split between constant and flexible
  operation of biogas CHPs after 2025 has no source ([F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum)), so the
  flexibility of the fleet in later horizons is an assumption. A sourced tariff-expiry path
  would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Retrofit of existing biogas CHPs to upgrading and injection, with EAG § 60 grants (up to 45 %) and the 36-month rule of EAG § 53 | AGGM experts: too costly | BM |
| Feedstock split of biogas (manure, energy crops, residues, biowaste, sewage sludge, landfill gas) and solid biomass (forest wood, residues, black liquor, pellets), where use or cost differs | ENSPRESO biogas holds manure and sludge only | BM (potentials RE) |
| Plant size and economies of scale in fermentation and upgrading, distance to the gas grid | register median plant about 0.2 MW_el | BM |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| JRC, ENSPRESO biomass potentials (dataset `enspreso_biomass`, version 2019-06-20, scenario `ENS_Med`) | [F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned), [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) | 2026-10-15 |
| Eurostat, energy balances `nrg_bal_c` (dataset `eurostat_balances`; primary production 2024, data updated 2026-08-27) | [F-BM-03-REQ-01](#f-bm-03-req-01--upstream-biomass-behaviour-is-pinned), [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) | 2026-10-15 |
| biomethanregister.at, statistics 2025 (injecting plants and injected volumes) | [F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield) | 2026-10-15 |
| E-Control, Anlagenregister (`anlagenregister 2026-08`) | [F-BM-01-REQ-02](#f-bm-01-req-02--biomethane-upgrading-brownfield), [F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers) | 2026-10-15 |
| E-Control, EAG-Monitoringbericht 2026 (Tab. 13, 42) | [F-BM-01-REQ-03](#f-bm-01-req-03--2025-split-of-austrian-biogas-between-chp-and-injection), [F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum) | 2026-10-15 |
| E-Control, Bestands- und Betriebsstatistik 2025 (Datenstand May 2026; reference held by PP) | [F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers), [F-BM-04-REQ-03](#f-bm-04-req-03--biogas-chps-run-constantly-solid-biomass-chps-follow-heat-with-an-annual-minimum) | — |
| OeMAG and E-Control support contracts (contract start per plant); E-Control Ökostromberichte (build-year distribution per carrier) | [F-BM-04-REQ-04](#f-bm-04-req-04--existing-plants-retire-when-their-support-ends) | — |
| Statistik Austria, Energiebilanz 2024 | [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used), [F-BM-05-REQ-01](#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border), Non-goals | 2026-10-15 |
| Austrian Federal Government, ÖNIP 2024 | [F-BM-06-REQ-02](#f-bm-06-req-02--bm-supplies-buildout-values-to-the-corridor-register) | 2026-10-15 |
| KLIEN study on Austrian biomass potentials, Kurzfassung March 2026 | [F-BM-03-REQ-03](#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) | 2026-10-15 |
| technology-data v0.14.0 (biomass costs 2030) | [F-BM-03-REQ-04](#f-bm-03-req-04--biomass-supply-carries-a-sourced-marginal-cost) | 2026-10-15 |
| Servicestelle Erneuerbare Gase, Marktbericht 2024 (wood gas CHPs) | [F-BM-04-REQ-01](#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers) | 2026-10-15 |
| Erneuerbaren-Ausbau-Gesetz (EAG) § 10, § 52, § 53, § 60, RIS, BGBl. I 69/2025 | [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used), [F-BM-04-REQ-04](#f-bm-04-req-04--existing-plants-retire-when-their-support-ends), Candidates | 2026-10-15 |
| BOKU 2024 (heat use of decentral biogas plants; secondary source) | [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used) | 2026-10-15 |
| Danish Energy Agency, technology data for electricity and district heat, sheet 06 "Gas engines, biogas" | [F-BM-04-REQ-02](#f-bm-04-req-02--bioenergy-to-power-in-austria-is-chp-with-its-heat-where-it-is-used) | 2026-10-15 |
| AGGM grid GIS (internal licence; distance of biogas plants to the gas grid) | [F-BM-04-REQ-04](#f-bm-04-req-04--existing-plants-retire-when-their-support-ends) | — |
| Eurostat Comext DS-045409, 2024 (solid biomass trade by partner and HS code) | [F-BM-05-REQ-01](#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border) | 2026-10-15 |
| Österreichischer Biomasse-Verband, *Basisdaten Bioenergie Österreich 2025* (11th edition, published 2025-10-22), https://www.biomasseverband.at/wp-content/uploads/Basisdaten-Bioenergie-2025.pdf | [F-BM-05-REQ-01](#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border) | 2026-12-01 |
| AGGM LFiP (scenario buildout values) | [F-BM-06-REQ-02](#f-bm-06-req-02--bm-supplies-buildout-values-to-the-corridor-register) | — |
