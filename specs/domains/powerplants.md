# §4.5 Power plant fleet

## Requirements index

| ID | Description |
|---|---|
| [F-PP-01-REQ-01](#f-pp-01-req-01--the-anlagenregister-locates-austrian-plants-as-one-pinned-aggregate) | The Anlagenregister locates Austrian plants as one pinned aggregate. |
| [F-PP-01-REQ-02](#f-pp-01-req-02--plants-stand-where-they-are-uncertain-locations-are-split-by-area) | Plants stand where they are; uncertain locations are split by area. |
| [F-PP-03-REQ-01](#f-pp-03-req-01--curated-corrections-are-sourced-dated-and-tested) | Curated corrections are sourced, dated and tested. |
| [F-PP-04-REQ-01](#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen) | The aggregation threshold drops no inventory capacity unseen. |
| [F-PP-05-REQ-01](#f-pp-05-req-01--the-austrian-gas-fired-fleet-is-built-plant-by-plant-from-the-inventory) | The Austrian gas-fired fleet is built plant by plant from the inventory. |
| [F-PP-07-REQ-01](#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects) | Nuclear capacity comes only from the existing fleet and researched projects. |
| [F-PP-07-REQ-02](#f-pp-07-req-02--nuclear-availability-is-one-documented-value) | Nuclear availability is one documented value per country, from IAEA PRIS load factors. |
| [F-PP-08-REQ-01](#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet) | No traction-grid plant in the 50 Hz fleet. |
| [F-PP-09-REQ-01](#f-pp-09-req-01--one-plant-inventory-for-austria-and-europe) | One plant inventory for Austria and Europe. |
| [F-PP-09-REQ-02](#f-pp-09-req-02--no-plant-appears-twice) | No plant appears twice. |
| [F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity) | The inventory is complete above a stated capacity. |
| [F-PP-09-REQ-04](#f-pp-09-req-04--every-plant-carries-a-proper-technology-classification) | Every plant carries a proper technology classification. |
| [F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test) | Source versions are pinned; a version bump is a decision with a diff test. |
| [F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way) | Every inventory plant enters the model in one documented way. |
| [F-PP-09-REQ-07](#f-pp-09-req-07--waste-to-energy-and-non-gas-fossil-plants-are-in-the-inventory) | Waste-to-energy and non-gas fossil plants are in the inventory. |
| [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset) | Every fleet input is checked against a reference dataset. |
| [F-PP-10-REQ-01](#f-pp-10-req-01--unknown-build-years-follow-historical-additions-else-a-uniform-spread) | Unknown build years follow historical additions, else a uniform spread. |
| [F-PP-10-REQ-02](#f-pp-10-req-02--plants-with-blocks-of-different-age-retire-block-by-block) | Plants with blocks of different age retire block by block. |
| [F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies) | Existing plants retire at build year plus vintage lifetime, unless a sourced date applies. |
| [F-PP-10-REQ-04](#f-pp-10-req-04--european-build-years-from-powerplantmatching-checked-for-the-main-plants) | European build years from powerplantmatching, checked for the main plants. |
| [F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year) | Existing plants take the lifetime of their build year. |
| [F-PP-11-REQ-01](#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours) | The Austrian base-year thermal fleet reproduces historical electricity, heat and full-load hours. |
| [F-PP-11-REQ-02](#f-pp-11-req-02--the-german-base-year-fleet-equals-the-pypsa-de-fleet) | The German base-year fleet equals the PyPSA-DE fleet. |
| [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) | The European base-year fleet matches national statistics. |
| [F-PP-12-REQ-01](#f-pp-12-req-01--chp-plants-deliver-heat-where-they-do-in-reality) | CHP plants deliver heat where they do in reality. |
| [F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year) | Existing batteries are in the base year. |
| [F-PP-14-REQ-01](#f-pp-14-req-01--behind-the-meter-capacity-and-its-self-consumption-are-on-the-same-side-of-the-balance) | Behind-the-meter capacity and its self-consumption are on the same side of the balance. |
| [F-PP-15-REQ-01](#f-pp-15-req-01--new-gas-fired-plants-in-austria-are-a-cost-decision) | New gas-fired plants in Austria are a cost decision from 2030; capacity and output are reported. |

## Introduction

This domain owns the existing power plant fleet of Austria and Europe in the base year
(inventory, classification, placement, build years, retirement, base-year check), existing
batteries, the rule for new gas-fired plants in Austria, and nuclear capacity in every horizon. Hydropower is HY's (§4.4); bioenergy CHPs are
BM's (§4.12).

Gas-fired power plants and CHPs are key drivers of Austrian gas demand, and every pathway starts
from the existing fleet. This domain answers one question: does the model start from the real
power plant fleet in Austria and Europe, as one deduplicated, complete, correctly classified and
placed inventory that reproduces historical electricity and heat output, and does that fleet
retire in a plausible, sourced way?

Terms used throughout: the **register** is the E-Control Anlagenregister; the **capacity
basis** says what a capacity value measures (electric output or fuel input, gross or net of the
plant's own electricity use); a **block** is a generating unit with its own build year at a site
with several units (Kraftwerksblock). The Austrian base-year references are the E-Control
Bestands- and Betriebsstatistik 2025 (Datenstand May 2026), which give capacity, generation and
plant count per plant type but no heat quantities.

Research check before implementation: fill URL and retrieval date for the Main sources
marked —.

## Non-functional Requirements

### F-PP-09-REQ-05 — Source versions are pinned; a version bump is a decision with a diff test

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an AGGM modeller, I want the plant sources frozen and every update reviewed,
so that the base-year fleet never changes without anybody noticing.

**Description.** The brownfield needs the sources only for the base year, so PyPSA-AT freezes
the powerplantmatching dataset, the Anlagenregister and the E-Control files at exact versions.
A bump is a deliberate change: a test compares national capacities per carrier and CHP flag
before and after, and a reviewer decides on every deviation. A known example of a silent
change: powerplantmatching 0.8.x tags several large German lignite units as CHP, which the
German CHP filter would drop (`CHANGELOG.AT.md`). DA owns the registry rows.

**Acceptance criteria.**
1. A bump test compares the national capacity per carrier and CHP flag of the old and the new
   version and fails on every difference above the exact tolerance of VC
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [T]
2. Every bump is recorded with its diff and the reviewer's decision. [I]

**Depends on.** [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned).

**Benefit / effort.** Medium: a source update can no longer change the base-year fleet
unseen. Low: registry rows and one test.

### F-PP-09-REQ-06 — Every inventory plant enters the model in one documented way

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-TC-10](../FEATURE-MAP.md#f-tc-10), [F-PP-04-REQ-01](#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen) |

**User story.** As an external researcher, I want to know what a capacity value means for each
technology and to see that the model holds what the inventory holds, so that I can compare the
fleet with statistics.

**Description.** The meaning of a capacity may differ by technology (electric output or fuel
input; gross or net of own use) and is documented per technology. The fleet is net of the
plants' own electricity use (Eigenbedarf: 1,841 GWh in 2025, 2.2–2.5 % of gross generation,
E-Control); every check against a gross statistic subtracts the own use per technology. Efficiencies come from technology-data through TC; for Austrian thermal
plants a sourced plant-specific efficiency (powerplantmatching or operator) may replace it. A
test shows, per country and technology, that the inventory capacity is represented in the model.

**Acceptance criteria.**
1. The documentation states per technology the capacity basis (electric output or fuel input),
   the gross or net basis of each source and the source of the efficiency. [I]
2. A test compares per country and technology the inventory capacity, net of the capacity that
   [F-PP-04-REQ-01](#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen) reports as removed and of industrial autoproducers, with the existing model capacity on the documented basis and
   fails above the exact tolerance of VC
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [T]
3. Every plant-specific efficiency names its source; every other plant uses the TC value. [I]
4. Every check of the fleet against a gross statistic subtracts the own use per technology. [I]

**Depends on.** [F-PP-09-REQ-01](#f-pp-09-req-01--one-plant-inventory-for-austria-and-europe); [F-TC-10](../FEATURE-MAP.md#f-tc-10). Research check: the gross or net basis
of each source (powerplantmatching, Anlagenregister Engpassleistung, E-Control) and the own use
per technology, done before implementation.

**Benefit / effort.** Medium: every capacity check compares like with like. Medium: research
of the basis of each source and a test per country and technology.

### F-PP-09-REQ-08 — Every fleet input is checked against a reference dataset

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-01-REQ-01](#f-pp-01-req-01--the-anlagenregister-locates-austrian-plants-as-one-pinned-aggregate), [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM modeller, I want every dataset that feeds the fleet checked against an
independent dataset, so that errors such as duplicates, dormant registrations or missing plants
do not enter the fleet unseen.

**Description.** Every input of the inventory (powerplantmatching, the Anlagenregister, curated
rows, hydro and battery tables) has a named reference dataset for its capacity per country and
technology, for example the E-Control Bestandsstatistik for the register and Eurostat
`nrg_inf_epc` for powerplantmatching outside Austria. A deviation above the tolerance raises at
least a warning; whether it fails the build follows VC's failure rule ([F-VC-03-REQ-01](validation-calibration.md#f-vc-03-req-01--the-validation-report-is-always-kept-and-a-failure-flags-the-run)). A
deviation is resolved only by a documented correction ([F-PP-03](../FEATURE-MAP.md#f-pp-03)).

**Acceptance criteria.**
1. Every inventory input names its reference dataset per technology. [I]
2. For every input, capacity per country and technology is compared with its reference dataset of
   the same year; reference for the register: E-Control Bestandsstatistik 2025. [V]
3. A deviation above the tolerance VC sets for inputs against an independent reference
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) raises at least a warning; whether it fails the build follows [F-VC-03-REQ-01](validation-calibration.md#f-vc-03-req-01--the-validation-report-is-always-kept-and-a-failure-flags-the-run). [T]
4. An input row that disagrees with its reference beyond the tolerance enters the inventory only
   through a correction row with source. [I]

**Rationale and sources.** The reference check applies to all input data, not only to the
register.

**Depends on.** Research check: ENTSO-E Transparency installed capacity per production type and
unit, and IAEA PRIS for nuclear, as further reference datasets, done before implementation.

**Benefit / effort.** Medium: makes validation of every fleet input possible. Medium: one
reference per input.

## Functional Requirements

### F-PP-01-REQ-01 — The Anlagenregister locates Austrian plants as one pinned aggregate

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an AGGM modeller, I want every domain to read the same register data, so that
Austrian plants stand in the same place and carry the same technology everywhere in the model.

**Description.** The register tells where Austrian plants stand and which technology they use.
It is the public view of the guarantee-of-origin database, with postal code, Bundesland,
technology, Engpassleistung and six years of feed-in; it has no plant names or operators and
almost no commissioning dates. The guarantee-of-origin database itself is not public. The
register holds renewable and fossil plants: plants that feed the public grid, plants that supply
their owner and plants that feed in only partly (§ 82 (1) EAG requires registration also for
renewable plants that supply their owner or feed in only partly, and exempts only plants below
0.8 kW and emergency generators). In snapshot 2026-08, 21,297 PV entries and 14 heavy-oil entries
(2,238 MW) report no feed-in in 2025 and 2026. The inventory marks which plants are autoproducers
([F-PP-09-REQ-04](#f-pp-09-req-04--every-plant-carries-a-proper-technology-classification)). Every consumer reads the same pinned register aggregate; the
consumers are [F-PP-05](../FEATURE-MAP.md#f-pp-05), [F-RE-03](../FEATURE-MAP.md#f-re-03), [F-BM-04](../FEATURE-MAP.md#f-bm-04) and [F-HY-04](../FEATURE-MAP.md#f-hy-04). Like every fleet input, the register is
checked against a reference dataset ([F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset)); for the register this is the E-Control
Bestandsstatistik of the same year.

**Acceptance criteria.**
1. Every technology that reads the register reads the one pinned register aggregate. [T]
2. The register documentation states its contents, its scope (grid-feeding and self-supply
   plants, renewable and fossil) and its limits (no names, almost no commissioning dates). [I]

**Rationale and sources.** Register content: E-Control Anlagenregister (retrieved
2026-11-04); scope: § 82 EAG.

**Depends on.** [F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset).

**Benefit / effort.** Medium: Austrian plants stand in the same region with the same technology
in every domain. Low: the consumers switch to one aggregate.

### F-PP-01-REQ-02 — Plants stand where they are; uncertain locations are split by area

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-SP-01](../FEATURE-MAP.md#f-sp-01) |

**User story.** As an AGGM stakeholder (ÖNIP), I want each plant in the NUTS3 region where it
stands, so that regional generation, the fuel demand of every plant and the grid flows are where
they are in reality.

**Description.** A plant is placed by its best location information: coordinates, then postal
code. Where the location is uncertain, for example a postal code that covers several NUTS3
regions, the capacity is split by the area share of each NUTS3 region. Population or demand keys
never place plants. The placement serves every Austrian clustering (AT10, AT35).

**Acceptance criteria.**
1. Every Austrian inventory plant carries its location source (coordinates, postal code or
   manual entry). [T]
2. A postal code that intersects more than one NUTS3 region splits the capacity by area share;
   a test with such a postal code shows the split. [T]
3. A plant without a mappable location stops the build with an error naming the plant. [T]

**Depends on.** [F-SP-01](../FEATURE-MAP.md#f-sp-01).

**Benefit / effort.** Medium: correct regional gas demand and flows. Low: an area split in the
placement step.

### F-PP-03-REQ-01 — Curated corrections are sourced, dated and tested

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-HY-05](../FEATURE-MAP.md#f-hy-05) |

**User story.** As an external researcher, I want every manual change of the plant table to name
its source, so that I can trace each deviation from powerplantmatching and the register.

**Description.** Known errors of powerplantmatching and the register are corrected in one AT
step before the fleet is built. Each correction names the plant, the field, the value, the
source and its retrieval date. Retirement dates of plants abroad follow operator decisions, for
example Axpo's decision of 2024-12-04 to run Beznau 2 until 2032 and Beznau 1 until 2033.
Corrections of hydropower rows are HY's ([F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-HY-05](../FEATURE-MAP.md#f-hy-05)); PP owns the mechanism.

**Acceptance criteria.**
1. Every correction row names the field, the new value, the source and the retrieval date. [I]
2. A test checks that every correction is present in the built fleet table. [T]
3. Beznau 2 operates until 2032 and Beznau 1 until 2033; a test on the fleet table checks both
   dates. [T]

**Rationale and sources.** Axpo media release 2024-12-04 (retrieved 2026-11-04).

**Benefit / effort.** Medium: one source error can remove a country's nuclear fleet. Low: a
correction table and one test.

### F-PP-04-REQ-01 — The aggregation threshold drops no inventory capacity unseen

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-PP-04](../FEATURE-MAP.md#f-pp-04), [F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity) |

**User story.** As an AGGM modeller, I want to see every megawatt that a size threshold removes,
so that small plants at NUTS3 do not disappear silently.

**Description.** PyPSA-Eur drops existing capacity below a threshold, summed per region,
build-year bin and carrier, in every country. The threshold may merge small capacity but never
removes Austrian inventory capacity, and every dropped megawatt is reported. The threshold value
is set per technology with its unit and a reason; one value for all technologies is acceptable
only where each technology is checked. PP owns the shared key
`existing_capacities.threshold_capacity`; the other domains that apply it read PP's value.

**Acceptance criteria.**
1. Capacity removed by the threshold is reported per country, carrier and horizon. [M]
2. In Austria the existing capacity per technology after the threshold equals the inventory
   capacity without industrial autoproducers within the exact tolerance of VC
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [T]
3. The threshold value per technology, its unit and its scope are documented with a reason. [I]

**Rationale and sources.** Code state at pypsa-at `main` @ `aad3ab0a0`: one value of
2 MW for every carrier and every country (`existing_capacities.threshold_capacity`). It applies
to existing conventional plants in electric MW, to existing renewables per resource class, to
existing heating capacities, to Austrian biogas plants, and in later horizons to optimised
capacity in the unit of each component (fuel-input MW for links, MWh for stores).

**Depends on.** Research check: the capacity removed by the powerplantmatching source floors and
by `threshold_capacity`, and the plants dropped because their build year plus lifetime lies
before the base year, reported per country and carrier before the base-year check of
[F-PP-11](../FEATURE-MAP.md#f-pp-11).

**Benefit / effort.** Medium: completeness of the Austrian fleet at NUTS3. Low: a report and
threshold values per technology.

### F-PP-05-REQ-01 — The Austrian gas-fired fleet is built plant by plant from the inventory

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-PP-05](../FEATURE-MAP.md#f-pp-05), [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-RE-03](../FEATURE-MAP.md#f-re-03), [F-RE-04](../FEATURE-MAP.md#f-re-04), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM stakeholder (ÖNIP), I want every Austrian gas-fired plant in the
model with its real capacity, place and CHP role, so that gas demand for power and heat starts
from the real fleet.

**Description.** The Austrian gas-fired fleet comes from the inventory plant by plant:
powerplantmatching rows with sourced Austrian corrections, and the register for plants that
powerplantmatching does not list. The E-Control Bestandsstatistik 2025 counts 4,814 MW in 67
gas-fired plants; the completeness check of
[F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity) and the model
check of [F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way)
hold the fleet to it. Register PV vintages are RE's ([F-RE-03](../FEATURE-MAP.md#f-re-03), [F-RE-04](../FEATURE-MAP.md#f-re-04)); solid
biomass and biogas plants are BM's ([F-BM-04](../FEATURE-MAP.md#f-bm-04)), placed by PP ([F-PP-01-REQ-02](#f-pp-01-req-02--plants-stand-where-they-are-uncertain-locations-are-split-by-area)).

**Acceptance criteria.**
1. Every Austrian gas plant of the inventory carries its sources, CHP flag, autoproducer flag
   and region. [T]

**Rationale and sources.** E-Control Bestandsstatistik 2025 (retrieved 2026-11-04). All register
consumers read the one register aggregate ([F-PP-01-REQ-01](#f-pp-01-req-01--the-anlagenregister-locates-austrian-plants-as-one-pinned-aggregate)).

**Benefit / effort.** High: gas-fired plants drive Austrian gas demand. Low: the gas inventory
exists.

### F-PP-07-REQ-01 — Nuclear capacity comes only from the existing fleet and researched projects

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-OT-01](../FEATURE-MAP.md#f-ot-01) |

**User story.** As an AGGM stakeholder (management), I want nuclear capacity abroad to come from
the existing fleet and researched projects, so that the European nuclear fleet matches reality in
every horizon.

**Description.** Nuclear capacity in any country and horizon is the existing fleet still
operating (with sourced retirement dates) plus the projects of the project register
([F-SC-06](../FEATURE-MAP.md#f-sc-06)) with commissioning year and capacity. This includes small modular reactors. For
nuclear, the project register applies to every planning horizon. Life extensions also come from
operator decisions or the project register. Nuclear is never built endogenously; TYNDP nuclear
values serve only as evidence for the desk research and as a check. Every TYNDP nuclear ramp-up
is traced to its projects; a ramp-up without a project gives no expansion. Existing reactors come from the plant inventory, cross-checked with IAEA PRIS. New
units come from the Global Energy Monitor Global Nuclear Power Tracker: units under construction or
with a signed construction contract enter by default, other announced units are a scenario choice. A project enters as a fixed addition
from its commissioning year; no project raises an upper bound.

**Acceptance criteria.**
1. In every horizon, nuclear capacity per country equals the existing plants still operating
   plus the projects commissioned by that horizon. [T]
2. No nuclear component is extendable in any horizon. [T]
3. Every nuclear project and life extension in the project register names its source and retrieval
   date. [I]

**Rationale and sources.** Examples (retrieved 2026-11-04): Dukovany II contract signed
2025-06-04; Mochovce 4 connected to the grid 2026-10-15; Paks II first concrete 2026-02-05;
Doel 4 and Tihange 3 until 2035; Beznau until 2032/2033.

**Depends on.** Research check: licence and coverage of the Global Nuclear Power Tracker, done
before implementation. [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register).

**Benefit / effort.** High: nuclear new build abroad changes Austrian imports. Medium: desk
research per country.

### F-PP-07-REQ-02 — Nuclear availability is one documented value

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [V] | [F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-OT-03-REQ-01](opentyndp.md#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) |

**User story.** As an AGGM stakeholder (management), I want nuclear plants to run as often as
they do in reality, so that European nuclear output and Austrian imports are not overstated.

**Description.** Every nuclear plant of a country, existing or from the project register, has the
same maximum availability: the five-year mean of the IAEA PRIS load factors of that country. A
country without reactors in these years, such as Poland, takes the EU mean.
The value per country is checked against generation over capacity from Eurostat `nrg_bal_peh`
and `nrg_inf_epc`. The PyPSA-DE value of 0.85 of capacity applies until this is implemented; it
is not a target. Base-year nuclear generation per country is checked against Eurostat in
[F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics).

**Acceptance criteria.**
1. Every nuclear component of a country has in every horizon a maximum output equal to the
   five-year mean of the IAEA PRIS load factors of that country, or to the EU mean where the country
   has no reactor in these years. [T]
2. The value per country is compared with generation over capacity from Eurostat `nrg_bal_peh`
   and `nrg_inf_epc` of the same years, and the comparison is documented. [V]

**Rationale and sources.** [F-OT-03-REQ-01](opentyndp.md#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet) leaves nuclear availability to PP. A multi-year mean
per country smooths outage years; the IAEA Power Reactor Information System (PRIS) reports load
factors per reactor and country.

**Benefit / effort.** Medium: nuclear output abroad. Low: one value per country from PRIS.

### F-PP-08-REQ-01 — No traction-grid plant in the 50 Hz fleet

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-PP-08](../FEATURE-MAP.md#f-pp-08), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-EG-11](../FEATURE-MAP.md#f-eg-11) |

**User story.** As an AGGM modeller, I want every plant that feeds the ÖBB 16.7 Hz traction
grid kept out of the 50 Hz fleet regardless of its technology, so that the Austrian
electricity balance holds neither their output nor the demand they cover.

**Description.** ÖBB-Infrastruktur feeds its 16.7 Hz traction grid from its own plants: eight
hydropower plants and smaller photovoltaic and wind plants that feed the traction grid
directly; it names no thermal plant. The rule is by the grid a
plant feeds, not by its technology: a plant that feeds the 16.7 Hz grid directly is not in the
Austrian 50 Hz fleet of any carrier, and a plant of the same operator that feeds the 50 Hz
grid stays. The goal is to keep the supply of the rail system out of the 50 Hz balance,
whatever the technology, with one rule that every fleet domain applies. HY applies the rule to
the hydro fleet and the inflow targets ([F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)), TR defines the matching traction demand
and public-grid purchases ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)), ED keeps the base-load interface
([F-ED-01](../FEATURE-MAP.md#f-ed-01)), and EG excludes the grid assets ([F-EG-11-REQ-01](electricitygrid.md#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)).

**Acceptance criteria.**
1. Every plant of a traction-grid operator in the fleet tables carries the grid it feeds
   (16.7 Hz traction or 50 Hz public) with its source. [I]
2. No plant feeding the 16.7 Hz grid directly is in the Austrian 50 Hz fleet of any carrier;
   a test on the fleet tables finds none. [T]
3. Plants of a traction-grid operator that feed the 50 Hz grid stay in the fleet. [T]

**Rationale and sources.** The rule goes by the grid fed; it belongs to PP and is
technology-agnostic; EG only excludes the grid. ÖBB-Infrastruktur, Zahlen Daten Fakten 2025/26
(status 2025-12-31, retrieved 2026-10-23; scope rechecked 2026-11-09): eight hydropower plants
for traction power. The 1,702 GWh consumption figure is Austrian ÖBB group consumption; the
infrastructure report's 1,944 GWh is a different 2025 system boundary. ZDF's 49 % public-grid
supply mix is not automatically a national NEA allocation. TR models the public-grid share with
a configured share ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)). E-Control registers only plants feeding the public grid
(parliamentary answer 3414/AB-BR/2019), so the traction plants are outside the statistics the
fleet is calibrated against.

**Depends on.** [F-PP-01](../FEATURE-MAP.md#f-pp-01) (register retrieval). Research check: the list of plants that feed the
ÖBB 16.7 Hz traction grid directly (hydropower, photovoltaic, wind) with capacity and location,
from ÖBB-Infrastruktur publications, done before implementation.

**External dependencies and stakeholders.** ÖBB-Infrastruktur.

**Benefit / effort.** Medium: no hidden traction supply in the Austrian 50 Hz balance. Low: one
flag column and one test.

### F-PP-09-REQ-01 — One plant inventory for Austria and Europe

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-PP-05](../FEATURE-MAP.md#f-pp-05), [F-OT-04](../FEATURE-MAP.md#f-ot-04), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-PP-09-REQ-02](#f-pp-09-req-02--no-plant-appears-twice) |

**User story.** As an AGGM modeller, I want one table of every existing plant with its sources,
so that every domain reads the same fleet and nothing is counted twice or lost.

**Description.** One inventory combines powerplantmatching, the Anlagenregister and further
sources (operator data, E-Control, curated rows). Every downstream step reads it ([F-PP-05](../FEATURE-MAP.md#f-pp-05),
[F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-PP-11](../FEATURE-MAP.md#f-pp-11), [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-RE-03](../FEATURE-MAP.md#f-re-03)). Outside Austria and Germany the base-year
fleet follows [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics). The Austrian sources join after `build_powerplants`, which
reads the pre-matched powerplantmatching dataset; every merge with a powerplantmatching row is
logged ([F-PP-09-REQ-02](#f-pp-09-req-02--no-plant-appears-twice)). Hydropower rows are HY's.

**Acceptance criteria.**
1. Every inventory row names its sources and their versions. [T]
2. Every existing plant in the model traces to one inventory row. [T]
3. The inventory is a workflow output that can be inspected per country and technology. [I]
4. The Austrian sources join after `build_powerplants`. [T]

**Benefit / effort.** Medium: every domain reads the same fleet. High: the sources that join in
several places across PP, HY, BM and RE move into one inventory step.

### F-PP-09-REQ-02 — No plant appears twice

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), VC |

**User story.** As an AGGM modeller, I want each plant once in the inventory, so that capacity
reported by several sources is not doubled.

**Description.** A plant reported by several sources (powerplantmatching, the Anlagenregister,
curated rows, the hydro tables) appears once. PP owns the property and its deduplication data
check.

**Acceptance criteria.**
1. The deduplication data check of PP finds no plant twice in the inventory. [T]
2. Every merge of source rows into one inventory row is logged with all source identifiers. [I]

**Benefit / effort.** High: duplicates inflate the Austrian fleet. Medium: matching rules across
four sources.

### F-PP-09-REQ-03 — The inventory is complete above a stated capacity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-04](../FEATURE-MAP.md#f-pp-04), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) |

**User story.** As an AGGM stakeholder (management), I want every real plant above a stated size
in the inventory, so that the base year needs no invented capacity.

**Description.** The base year has exogenous buildout only ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)), so the inventory
must hold the base-year capacity of every technology. In Austria it holds every plant of the
register, without size floor; autoproducers carry their flag. Plants flagged as industrial
autoproducers stay in the inventory but not in the fleet, because their output is behind the gate
([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)); this holds for gas, biomass and waste alike. In other countries it
is complete down to the documented floors of the powerplantmatching sources (1 MW for GEO, GPD,
JRC and OPSD; 3 MW for GEM and OPSD solar); smaller capacity enters through statistics where the
owning domain says so. PP holds the completeness data check. It is an input data check and
runs for every country from the start; the interim rule of
[F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) pauses only VC's validation of foreign results.

**Acceptance criteria.**
1. The Austrian inventory capacity per technology matches the E-Control Bestandsstatistik of the
   base year within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
2. The completeness floor per source and country is documented. [I]
3. The completeness data check of PP lists every country and technology whose gap exceeds the
   tolerance. [T]

**Rationale and sources.** Source floors: powerplantmatching 0.8.0 package configuration.

**Depends on.** The research check of [F-PP-04-REQ-01](#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen) (capacity lost by source floors, threshold
and build year plus lifetime).

**Benefit / effort.** High: the base year cannot be right with gaps. Medium: research per
country.

### F-PP-09-REQ-04 — Every plant carries a proper technology classification

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-08](../FEATURE-MAP.md#f-pp-08), [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate) |

**User story.** As an AGGM modeller, I want every plant mapped to the right technology, so that
CHPs, power-only plants and autoproducers behave as they do in reality.

**Description.** Every inventory row carries its fuel, technology (for example CCGT, OCGT, steam
turbine, engine), CHP or power-only, autoproducer or public supply, and the grid it feeds
([F-PP-08](../FEATURE-MAP.md#f-pp-08)). One documented table maps each classification to exactly one model carrier.

**Acceptance criteria.**
1. Every inventory row has fuel, technology, CHP flag, autoproducer flag and grid fed, each with
   its source. [T]
2. One documented table maps each classification to one model carrier; no row maps to none. [T]
3. Rows with unknown technology receive a documented default per fuel and are listed. [I]

**Benefit / effort.** High: classification decides heat output and dispatch. Low: one mapping
table; the flags come from the sources.

### F-PP-09-REQ-07 — Waste-to-energy and non-gas fossil plants are in the inventory

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits), [F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the remaining Austrian waste, coal-gas and
oil-fired plants in the inventory, so that the fleet matches the statistic and no fuel use is
missing.

**Description.** Existing Austrian waste-to-energy plants are in the inventory with capacity,
location, build year and CHP role; RE keeps the waste resource and expansion ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)).
The remaining fossil plants of the E-Control Bestandsstatistik 2025 are in the inventory with
their classification: hard coal 8.24 MW (1 plant), coal derivatives (steelworks gases) 409 MW
(7 plants), oil products 148 MW (3 plants). Most of them are autoproducers, which leave the PP
fleet ([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)).

**Acceptance criteria.**
1. Austrian waste-to-energy capacity in the inventory matches the base-year statistic found by
   the research check below within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
2. The hard coal, coal-derivative and oil-fired plants of the E-Control Bestandsstatistik 2025
   are in the inventory with fuel and autoproducer flag. [T]
3. No hard coal or lignite capacity is added in Austria in any horizon. [T]

**Rationale and sources.** E-Control Bestandsstatistik 2025 (retrieved 2026-11-04).

**Depends on.** Research check: a statistic of the Austrian waste-to-energy capacity in 2025,
done before implementation.

**Benefit / effort.** Medium: about 0.6 GW and 2 TWh of fossil generation. Low: a few plants
and one research check.

### F-PP-10-REQ-01 — Unknown build years follow historical additions, else a uniform spread

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) |

**User story.** As an AGGM stakeholder (management), I want plants without known build year to
retire in a plausible spread, so that no capacity cliff appears in one horizon.

**Description.** Capacity without build year is spread over past years following the national
capacity additions per technology (year-on-year changes of Eurostat `nrg_inf_epc`; for Austria
the register's first feed-in year where it shows one). Where no series exists, it is spread
uniformly over one lifetime before the base year. The uniform spread is a last-resort fallback,
used only where no historical series or other build-year source exists for the technology and
country. In the powerplantmatching 0.8.1 dataset alone, the share of operating capacity without
build year is 1.1 % in Austria, 0 % in Germany and up to 24 % elsewhere (GR 24 %, PL 16 %,
IT 13 %); the Austrian rows are mostly large plants whose sources carry a build year. The
register has almost no commissioning dates, so plants that PyPSA-AT adds from the register need
an assumed build year (today one fixed year for biogas plants).

**Acceptance criteria.**
1. Every inventory row without a build year receives one from this rule and is marked as
   assumed. [T]
2. Where a historical series exists, the assumed build years follow its additions per
   technology. Only where no such source exists do they spread uniformly over one lifetime
   before the base year, and each such case is documented. [T]
3. The share of capacity with assumed build year is reported per country and technology. [I]

**Rationale and sources.** powerplantmatching 0.8.1 dataset (retrieved 2026-11-04).

**Benefit / effort.** Medium: smooth retirement in countries with gaps. Low: one rule over a
national series.

### F-PP-10-REQ-02 — Plants with blocks of different age retire block by block

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-PP-03](../FEATURE-MAP.md#f-pp-03) |

**User story.** As an AGGM modeller, I want the blocks of one site to retire at their own dates,
so that a site with blocks from the 1970s and the 2000s does not leave the model at once.

**Description.** powerplantmatching merges the blocks of a site into one row with one build year.
Where a source (operator, GEM unit tracker, register) lists the blocks with their own build year
and capacity, each block is an inventory row of its own. The large Austrian thermal sites are
cross-checked once against operator publications.

**Acceptance criteria.**
1. Where a source lists the blocks, each block is a separate inventory row with its own build
   year and capacity. [T]
2. A site kept as one row documents why no block source exists and the source of its build
   year. [I]
3. The large Austrian gas and biomass sites are checked once against operator publications
   (capacity, blocks, build years), and deviations enter as corrections ([F-PP-03](../FEATURE-MAP.md#f-pp-03)). [V]

**Rationale and sources.** Example: powerplantmatching 0.8.1 lists Simmering gas as one 1,180 MW
row with build year 2009, merged from two GEM unit identifiers and three OPSD entries; the build
years of its blocks are not yet verified. Operator publications of large Austrian thermal sites:
Verbund Mellach, Wien Energie Simmering and Donaustadt, Linz AG Umwelterklärung, EVN Theiß.

**Benefit / effort.** Medium: realistic retirement of large Austrian sites. Medium: manual
research.

### F-PP-10-REQ-03 — Existing plants retire at build year plus vintage lifetime, unless a sourced date applies

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year), [F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime), RG |

**User story.** As an AGGM stakeholder (management), I want the existing fleet to retire when
real plants of that age retire, so that new-build needs in 2030 and 2040 are plausible.

**Description.** An existing plant retires at its build year plus the lifetime of its technology
and build year ([F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year)). TC defines the one lifetime per technology ([F-TC-10](../FEATURE-MAP.md#f-tc-10)). A sourced
retirement date (operator decision, [F-PP-03](../FEATURE-MAP.md#f-pp-03)) overrides the lifetime. Early decommissioning by
enacted law (coal and nuclear phase-outs in every EU country) is a sourced retirement date
that names the law.

**Acceptance criteria.**
1. Every existing plant retires at build year plus its vintage lifetime, unless a sourced
   retirement date applies. [T]
2. A plant reported as operating in the base year is in the base-year fleet, whatever its age; a plant
   already older than its lifetime retires in the next horizon unless a sourced date applies. [T]
3. Retired capacity is reported per country, technology and horizon. [M]
4. A plant under an enacted phase-out retires at the date of the law; the retirement row names
   the law. [T] [I]

**Depends on.** [F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year); RG.

**Benefit / effort.** High: retirement of any plant drives the investment decisions for new
capacity. Low: the rule exists upstream; sourced dates override it.

### F-PP-10-REQ-04 — European build years from powerplantmatching, checked for the main plants

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [V] [I] | [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-OT-04](../FEATURE-MAP.md#f-ot-04) |

**User story.** As an AGGM modeller, I want the build years of the largest European plants
confirmed, so that the European fleet retires on a sound basis.

**Description.** Build years outside Austria come from powerplantmatching. For each country the
largest thermal and nuclear plants are checked once against a reliable source. Proposal for
"reliable": a unit-level primary source (register or operator) for the same unit, with the
retrofit year where capacity changed by more than half.

**Acceptance criteria.**
1. For every country, the largest plants that make up the share of thermal and nuclear capacity
   fixed by the research check below have their build year and capacity checked against a
   reliable source; deviations enter as corrections ([F-PP-03](../FEATURE-MAP.md#f-pp-03)). [V]
2. The criterion for a reliable build-year source is documented. [I]

**Depends on.** Research check: the share of thermal and nuclear capacity per country whose
build years are checked, chosen from the capacity distribution of powerplantmatching per
country, done before implementation.

**Benefit / effort.** Medium: European retirement rests on checked build years. Medium: desk
research.

### F-PP-10-REQ-05 — Existing plants take the lifetime of their build year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies), [F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime), [F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution) |

**User story.** As an AGGM modeller, I want an existing plant to live as long as plants of its
build year were expected to live, so that the existing fleet retires when it really does.

**Description.** Brownfield vintages reach back before the base year. Each existing vintage
takes the lifetime of its technology in its build year. TC owns the lifetime values and their
sources ([F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)) and supplies them from cost data for the years before the base year; PP
applies them to the fleet. Where no record exists for the build year, the closest available year
applies. [F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies) uses these lifetimes. HT applies the same rule to its existing heating
fleet ([F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution)).

**Acceptance criteria.**
1. For every technology with existing capacity, a lifetime is available for the build years of
   the existing fleet, or the documented closest available year. [I]
2. A test shows that an existing vintage takes the lifetime of its build year, and of the
   closest available year where its own year is missing. [T]

**Depends on.** [F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime).

**Benefit / effort.** Medium: realistic retirement of old plants. Medium: applying historical
cost records per build year.

### F-PP-11-REQ-01 — The Austrian base-year thermal fleet reproduces historical electricity, heat and full-load hours

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [V] | [F-PP-11](../FEATURE-MAP.md#f-pp-11), [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-HT-11](../FEATURE-MAP.md#f-ht-11), [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-BM-04](../FEATURE-MAP.md#f-bm-04), CA, [F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way) |

**User story.** As an AGGM stakeholder (management), I want the 2025 Austrian thermal plants to
produce what they produced in reality, so that the gas demand of power and heat starts at the
right level.

**Description.** The base-year fleet is checked, not calibrated: no dispatch floor or must-run
applies to Austrian gas-fired plants. Per technology, electricity and full-load hours are
compared with the E-Control Betriebsstatistik. E-Control publishes no heat quantities, so CHP
heat is compared with Eurostat `nrg_bal_peh`. Autoproducer plants are not part of the fleet, so the references are reduced by autoproducer
generation and capacity. The fleet is net; the gross statistics are
reduced by the own use per technology ([F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way)). The tolerance allows for weather-year
differences (VC). The capacity and output checks of the biogas and solid biomass CHP fleets,
against the same E-Control statistics, are VC's
([F-VC-05-REQ-06](validation-calibration.md#f-vc-05-req-06--biogas-chp-fleet-matches-e-control),
[F-VC-05-REQ-07](validation-calibration.md#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)). A failed check names the domain that owns its cause ([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)), for example a binding
carbon budget (CA) or the bioenergy fleet (BM).

**Acceptance criteria.**
1. Base-year electricity generation and full-load hours per thermal technology (gas, waste,
   oil, coal derivatives) match E-Control Betriebsstatistik 2025 within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)); gas 9,542 GWh, about 1,982 h. [V]
2. Base-year CHP heat output per fuel matches Eurostat `nrg_bal_peh` of the latest available
   year within the tolerance VC sets; gas CHP 5,130 GWh in 2024. [V]
3. No technology with real base-year generation outside autoproducers has zero generation in
   the model. [M]
4. No dispatch floor or must-run applies to Austrian gas-fired plants. [T]

**Rationale and sources.** E-Control Betriebsstatistik 2025 and Eurostat `nrg_bal_peh`
(retrieved 2026-11-04) are the Austrian references. Bioenergy CHP output is BM's ([F-BM-04](../FEATURE-MAP.md#f-bm-04)).

**Depends on.** Research check: the autoproducer share of the E-Control references per technology (gas 4,814 MW, 9,542 GWh), done before implementation. [F-PP-12-REQ-01](#f-pp-12-req-01--chp-plants-deliver-heat-where-they-do-in-reality), [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check), [F-VC-03-REQ-03](validation-calibration.md#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg).

**Benefit / effort.** Medium: validates the base-year gas demand of power plants, where the stakeholder
question starts. Low: the references exist.

### F-PP-11-REQ-02 — The German base-year fleet equals the PyPSA-DE fleet

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| DE | MUST | [M] [V] | [F-PP-11](../FEATURE-MAP.md#f-pp-11), [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an AGGM modeller, I want the German fleet of PyPSA-AT to be the PyPSA-DE
fleet, so that results for Germany stay comparable with the upstream model.

**Description.** For the technologies both models have, the German base-year fleet of PyPSA-AT
equals that of PyPSA-DE. This is checked once, and its capacity per carrier is compared with the
Bundesnetzagentur Kraftwerksliste.

**Acceptance criteria.**
1. Once, the German base-year capacity per carrier of a PyPSA-AT run is compared with a PyPSA-DE
   run of the pinned version for every shared carrier, and every difference is explained. [M]
2. German base-year capacity per carrier is compared with the Bundesnetzagentur Kraftwerksliste
   (Datenstand 2026-06-26) within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]

**Rationale and sources.** Bundesnetzagentur Kraftwerksliste (German units ≥ 10 MW; retrieved
2026-11-04).

**Benefit / effort.** Medium: German results stay comparable with PyPSA-DE. Low: one
comparison.

### F-PP-11-REQ-03 — The European base-year fleet matches national statistics

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [V] [T] | [F-PP-11](../FEATURE-MAP.md#f-pp-11), [F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-OT-04](../FEATURE-MAP.md#f-ot-04), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) |

**User story.** As an AGGM stakeholder (management), I want the 2025 European fleet as it was, so
that Austrian imports and exports in the base year are plausible.

**Description.** Outside Austria and Germany, the base-year fleet per country and technology
comes from powerplantmatching (thermal, nuclear) and IRENA (wind, solar), calibrated to the
national capacity statistic (Eurostat `nrg_inf_epc`, IRENA where Eurostat has none). The base
year reads no PEMMDB value as installed capacity; from the first TYNDP year on OT sets the fleet
([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)). PEMMDB of the first TYNDP year serves as a check on the base year. These are
PP's input data checks and stay active while the interim rule of
[F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) pauses VC's validation of foreign results. Hydropower is HY's.

In a country with island nodes ([F-SP-03-REQ-01](spatial-temporal-resolution.md#f-sp-03-req-01--island-and-mainland-splits)), the wind and
solar fleet stands where the plants are: the capacity of an island node comes from a regional
statistic, and the mainland node holds the rest of the national capacity. The land potential of
a node does not decide its existing capacity.

**Acceptance criteria.**
1. Base-year capacity per non-AT/DE country and technology matches Eurostat `nrg_inf_epc` (IRENA
   where Eurostat has none) within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
2. Base-year generation per country and conventional carrier, nuclear included, is compared
   with Eurostat `nrg_bal_peh`; a deviation above the tolerance VC sets raises at least a
   warning. [V]
3. The base year reads no PEMMDB value as installed capacity. [T]
4. In a country with island nodes, base-year wind and solar capacity per node and technology
   matches the regional statistic within the tolerance of criterion 1, and the nodes sum to the
   national capacity of the model. [V] [T]

**Rationale and sources.** In the base year `n.statistics.installed_capacity` also
counts the existing capacity of extendable components. Regional statistics: SDES (France, with
Corsica) and Terna (Italy, with Sicily and Sardinia).

**Depends on.** The research check of [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset) (ENTSO-E Transparency and IAEA PRIS as
further reference datasets); [F-SP-03-REQ-01](spatial-temporal-resolution.md#f-sp-03-req-01--island-and-mainland-splits)
(island nodes). Research check: regional wind and solar capacity for the two Danish nodes and
Northern Ireland.

**Benefit / effort.** Medium: the neighbours' fleets set Austria's trade. Medium: calibration
per country.

### F-PP-12-REQ-01 — CHP plants deliver heat where they do in reality

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-PP-12](../FEATURE-MAP.md#f-pp-12), [F-PP-09-REQ-04](#f-pp-09-req-04--every-plant-carries-a-proper-technology-classification), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-HT-11](../FEATURE-MAP.md#f-ht-11) |

**User story.** As an AGGM stakeholder (ÖNIP), I want Austrian gas and waste CHPs to deliver
district heat, so that gas demand for heat and power is split as in reality.

**Description.** Every Austrian gas or waste plant flagged CHP in the inventory is a CHP with
heat output into the district heat of its region; the heat of industrial autoproducer CHPs
follows IN and is behind the gate. A plant flagged CHP without a source for heat feed-in is
reviewed once. Bioenergy CHPs are BM's ([F-BM-04](../FEATURE-MAP.md#f-bm-04)). The heat total is checked in [F-PP-11-REQ-01](#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours).

**Acceptance criteria.**
1. Every Austrian gas or waste plant flagged CHP, industrial autoproducers excepted, has a heat
   output to the district heat of its region. [T]
2. No Austrian gas or waste plant flagged CHP is power-only in the model. [T]
3. Plants flagged CHP without a heat source are listed and reviewed once. [I]

**Rationale and sources.** Eurostat `nrg_bal_peh` 2024: gas CHP 5,265 GWh electricity,
5,130 GWh heat (retrieved 2026-11-04).

**Benefit / effort.** High: CHP heat ties gas demand to the heat sector. Medium: CHP links per
plant.

### F-PP-13-REQ-01 — Existing batteries are in the base year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-PP-13](../FEATURE-MAP.md#f-pp-13), [F-PP-10](../FEATURE-MAP.md#f-pp-10), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) |

**User story.** As an AGGM modeller, I want the batteries that exist in 2025 in the base year, so
that the base year needs no invented storage and later horizons start from the real stock.

**Description.** Existing utility-scale and home batteries in Austria and the EU enter the base
year with power and energy capacity and build years from sourced statistics; they retire by
[F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies). From the first TYNDP year on, OT corridors apply outside Austria and Germany
([F-OT-01](../FEATURE-MAP.md#f-ot-01)). The Austrian stock is checked against real 2025 data. According to APG, Austria had
1.1 GW of storage power at the end of 2025, mostly small batteries; at the end of 2024 there were
165,045 home systems with 2,201.91 MWh. The EU fleet was above 100 GWh at the end of 2025.

**Acceptance criteria.**
1. Austrian base-year battery power and energy, split into utility-scale and home, match the
   2025 statistics within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)): total storage power 1.1 GW (APG); home and
   utility-scale batteries from the research check below. [V]
2. Every EU country has a base-year battery stock from a named statistic. [I]
3. Existing batteries carry build years and retire by [F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies). [T]

**Rationale and sources.** BMWET *Onepager Stromspeicher* (2026-09), *PV-Batteriespeicher
Marktentwicklung 2024* (2,201.91 MWh at the end of 2024), SolarPower Europe *European Battery
Market Outlook 2026–2030* (all retrieved 2026-11-04).

**Depends on.** Research check: Austrian home battery power and energy at the end of 2025 (the
2025 edition of the BMWET PV-Batteriespeicher market report) and utility-scale battery power
and energy at the end of 2025, done before implementation.

**Benefit / effort.** Medium: storage shapes base-year dispatch. Medium: data for utility-scale
batteries is thin.

### F-PP-14-REQ-01 — Behind-the-meter capacity and its self-consumption are on the same side of the balance

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-PP-14](../FEATURE-MAP.md#f-pp-14), [F-RE-03](../FEATURE-MAP.md#f-re-03), [F-ED-08](../FEATURE-MAP.md#f-ed-08), [F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate) |

**User story.** As an AGGM modeller, I want generation consumed behind the meter to appear in the
fleet only together with the matching consumption, so that the Austrian electricity balance is
neither inflated nor short.

**Description.** Some capacity serves consumption behind the meter: rooftop PV self-consumption
and autoproducers. E-Control counts both the self-consumed generation and the matching
consumption. Eurostat `nrg_bal_peh` reports Austrian autoproducer generation of 15,242 GWh of
82,407 GWh gross generation in 2024 (18.5 %), about 9 % without PV. The fleet holds behind-the-meter capacity only if the load holds the self-consumed
share; otherwise neither side holds it. RE owns the rooftop PV quantity, ED the load definition
and the E-Control bridge check, VC the tolerances.

**Acceptance criteria.**
1. For every technology with behind-the-meter output, the documentation states whether the
   self-consumed share is in both the fleet and the load, or in neither. [I]
2. A test shows that the Austrian load includes self-consumed electricity for every technology
   whose behind-the-meter capacity is in the fleet. [T]
3. Autoproducer plants leave the PP fleet; their fuels are IN industry fuel Loads
   ([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)). [I]

**Rationale and sources.** E-Control brochure glossary (final consumption includes own-plant
electricity) and Bestandsstatistik footnote (PV generation includes an estimate of
self-consumption), retrieved 2026-11-04.

**Benefit / effort.** High: avoids an imbalance of several TWh in the Austrian electricity
balance. Low: a load check per technology.

### F-PP-15-REQ-01 — New gas-fired plants in Austria are a cost decision

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-PP-15](../FEATURE-MAP.md#f-pp-15), [F-H2-09](../FEATURE-MAP.md#f-h2-09), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an AGGM stakeholder (management), I want to see how many new gas-fired plants
Austria needs, so that I know the future gas demand of power and district heat.

**Description.** The existing gas-fired fleet retires by lifetime, most of it between 2030 and
2040. From 2030 the optimiser may build new gas-fired power plants and CHPs in Austria, with and
without capture, wherever they pay. No plant is forced and no limit applies. The CO2 limits (CA)
and the renewable electricity balance ([F-RG-01](../FEATURE-MAP.md#f-rg-01)) restrict
their use: from 2030, Austrian renewable gas production covers their gas over the year. Hydrogen plants follow the same rule ([F-H2-09-REQ-01](h2.md#f-h2-09-req-01--endogenous-hydrogen-power-plants)).

**Acceptance criteria.**
1. Methane-fired OCGT, CCGT and CHP, the CHP also with capture, are extendable in Austria from
   2030 on; in 2025 none is. No lower or upper bound applies to them. [T]
2. The contract ledger ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) lists this behaviour as inherited from upstream. [I]
3. Every run reports the electric capacity, generation, heat output, gas use and full-load hours
   of Austrian gas-fired plants per technology and horizon, existing and new plants
   separately. [M]

**Rationale and sources.** Upstream lets the optimiser build gas-fired plants in every country.

**Depends on.** [F-PP-10](../FEATURE-MAP.md#f-pp-10) (retirement); [F-TC-13](../FEATURE-MAP.md#f-tc-13) (first years).

**Benefit / effort.** High: new gas-fired plants decide the Austrian gas demand for power after
2030. Low: the behaviour exists; the first year, the ledger row and the report are new.

## Relevant related domains and requirements

| Item | Owner | PP role |
|---|---|---|
| Every hydro class with its curated corrections, small hydro, border plants and the traction-grid plants of the hydro fleet | HY §4.4 ([F-HY-04-REQ-01](hydropower.md#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data), [F-HY-04-REQ-02](hydropower.md#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order), [F-HY-04-REQ-03](hydropower.md#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device), [F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance), [F-HY-05-REQ-01](hydropower.md#f-hy-05-req-01--border-plants-at-treaty-shares)) | shared register and powerplantmatching pipeline, correction mechanism, deduplication |
| The bioenergy CHP fleet, its output, heat use and retirement | BM §4.12 ([F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers) to [F-BM-04-REQ-04](biomass.md#f-bm-04-req-04--existing-plants-retire-when-their-support-ends)) | places the plants |
| PV and wind vintages from the register, the waste resource ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)), rooftop PV | RE §4.3 | register aggregate; rooftop PV for [F-PP-14-REQ-01](#f-pp-14-req-01--behind-the-meter-capacity-and-its-self-consumption-are-on-the-same-side-of-the-balance) |
| Onwind full-load hours | RE §4.3 or SP §4.1 | none |
| Heat-only DH plants and the build-year rule for heat technologies | HT §4.7 ([F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution), [F-HT-09-REQ-01](heat.md#f-ht-09-req-01--existing-district-heat-plants-without-electricity-output-dh-heat-pumps-and-dh-storage-exist-in-2025)) | CHPs are PP's (gas, waste) and BM's |
| Autoproducer heat and fuel; on-site generation: autoproducer plants leave the fleet, IN counts electricity net of autoproduction and the fuels to on-site plants | IN §4.8 ([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) | classification and autoproducer flag ([F-PP-09-REQ-04](#f-pp-09-req-04--every-plant-carries-a-proper-technology-classification)) |
| The load definition behind [F-PP-14-REQ-01](#f-pp-14-req-01--behind-the-meter-capacity-and-its-self-consumption-are-on-the-same-side-of-the-balance) | ED §4.6 | own use of power plants is PP's: the fleet is net, gross statistics are reduced by own use ([F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way)) |
| The European fleet from the first TYNDP year ([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)), availability and must-run of the European thermal fleet ([F-OT-03-REQ-01](opentyndp.md#f-ot-03-req-01--must-run-and-availability-of-the-european-thermal-fleet)), corridors including batteries ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) | OT §4.17 | base-year fleet; nuclear availability ([F-PP-07-REQ-02](#f-pp-07-req-02--nuclear-availability-is-one-documented-value)) |
| The project register carries nuclear projects ([F-SC-06](../FEATURE-MAP.md#f-sc-06)); no new-build annuity on existing capacity ([F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective)) | SC §4.18 | names the nuclear project sources ([F-PP-07-REQ-01](#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects)) |
| Base year with exogenous buildout only ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)), one lifetime without a split into technical and economic lifetime, the lifetime values per build year and their sources ([F-TC-10-REQ-03](technology-costs.md#f-tc-10-req-03--annuities-use-sourced-discount-rates-and-one-lifetime)), lifetime extension, efficiencies | TC §4.16 ([F-TC-10](../FEATURE-MAP.md#f-tc-10)) | applies lifetimes and lifetime extensions to the existing fleet ([F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year)) |
| Which fuels count for the EAG | RG §4.15 ([F-RG-01-REQ-01](regulatory-constraints.md#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030)) | none; phase-outs by law are PP's ([F-PP-10-REQ-03](#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies)) |
| Tolerances ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)), the capacity and output checks of the biogas and solid biomass CHP fleets ([F-VC-05-REQ-06](validation-calibration.md#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](validation-calibration.md#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)), validation of foreign results ([F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays)), the PEMMDB cross-check | VC §9 | uses the tolerances; supplies the 2025 E-Control fleet references, including solid biomass CHP 429 MW and 2,274 GWh |
| A failed check names the domain that owns its cause | VC §9 ([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)) | names the owner in [F-PP-11-REQ-01](#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours) |
| The Austrian carbon budget that decides base-year gas dispatch | CA §4.14 | none |
| Gas demand of power plants | GG §4.10 | fleet |
| Hydrogen plants ([F-H2-09-REQ-01](h2.md#f-h2-09-req-01--endogenous-hydrogen-power-plants)) | H2 §4.11 | none |
| Traction-grid assets ([F-EG-11-REQ-01](electricitygrid.md#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)) | EG §4.2 | none |
| The demand matching traction-grid plant exclusion; TR models only the public-grid share | TR §4.9 ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)) | traction-grid plants ([F-PP-08-REQ-01](#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)) |
| Clusterings that placement serves ([F-SP-01](../FEATURE-MAP.md#f-sp-01)); population keys | SP §4.1 | placement ([F-PP-01-REQ-02](#f-pp-01-req-02--plants-stand-where-they-are-uncertain-locations-are-split-by-area)) |
| Registry rows and pins of `powerplants`, `anlagenregister`, `e-control` | DA §5 ([F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | pinning ([F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test)) |

## Non-goals

- **Security of supply.** Reason: the model has no reserve margin, operating reserve or plant outages, and
  sizes capacities for the weather year of the scenario. Gas plant capacity is a cost result for that
  year, not the capacity Austria needs for a secure supply; ENTSO-E's ERAA is the reference for that
  question. The only security element is the 70 % line rating ([F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)).
  The weather-year sweep is the sensitivity.
- **Hydropower plants.** Reason: HY owns them (§4.4); PP keeps the shared register and
  powerplantmatching pipeline, the correction mechanism and the deduplication.
- **The Austrian grid reserve (Netzreserve) in the MVP.** Reason: reserve plants count as
  existing capacity. The APG calls for tenders 2025/26 contract 551.64 MW in winter and
  2,194.64 MW in summer and publish no plant names.
- **Lifetime and cost values.** Reason: TC owns them ([F-TC-10](../FEATURE-MAP.md#f-tc-10)).

## Known shortcomings

- **No sourced split of the Austrian 2025 battery stock.** Only the total storage power (1.1 GW,
  APG) has a source; the split into home and utility-scale batteries and their energy is not
  checked, so base-year battery dispatch may be misrepresented
  ([F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year)). The research check of
  [F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year) removes it.
- **No reference for Austrian waste-to-energy capacity.** The waste-to-energy capacity of the
  inventory is unchecked ([F-PP-09-REQ-07](#f-pp-09-req-07--waste-to-energy-and-non-gas-fossil-plants-are-in-the-inventory)). The research check of
  [F-PP-09-REQ-07](#f-pp-09-req-07--waste-to-energy-and-non-gas-fossil-plants-are-in-the-inventory) removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Endogenous lifetime extension at a cost below new build (costs found only for nuclear) | PP specification | TC (PP applies it to the fleet) |
| Grid reserve contracted by APG, out of market dispatch | PP specification | PP / RG |
| Heat-led operation of gas CHPs | — | PP / HT |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| E-Control, Bestandsstatistik and Betriebsstatistik 2025 (Datenstand May 2026; `BeStGes-2025_KW2EPLTyp.xlsx`, `BStGes-JR1_Bilanz.xlsx`; dataset `e-control` in the dataset registry, [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)), incl. brochure glossary and footnotes | [F-PP-05-REQ-01](#f-pp-05-req-01--the-austrian-gas-fired-fleet-is-built-plant-by-plant-from-the-inventory), [F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity), [F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-PP-09-REQ-07](#f-pp-09-req-07--waste-to-energy-and-non-gas-fossil-plants-are-in-the-inventory), [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset), [F-PP-11-REQ-01](#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours), [F-PP-14-REQ-01](#f-pp-14-req-01--behind-the-meter-capacity-and-its-self-consumption-are-on-the-same-side-of-the-balance) | 2026-11-04 |
| E-Control, Anlagenregister (dataset `anlagenregister`, AGGM Zenodo mirror; snapshot 2026-08) | [F-PP-01-REQ-01](#f-pp-01-req-01--the-anlagenregister-locates-austrian-plants-as-one-pinned-aggregate), [F-PP-09-REQ-01](#f-pp-09-req-01--one-plant-inventory-for-austria-and-europe), [F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-PP-10-REQ-01](#f-pp-10-req-01--unknown-build-years-follow-historical-additions-else-a-uniform-spread) | 2026-11-04 |
| Erneuerbaren-Ausbau-Gesetz (EAG), § 82 (1) | [F-PP-01-REQ-01](#f-pp-01-req-01--the-anlagenregister-locates-austrian-plants-as-one-pinned-aggregate) | — |
| Eurostat `nrg_bal_peh` (latest year 2024) | [F-PP-07-REQ-02](#f-pp-07-req-02--nuclear-availability-is-one-documented-value), [F-PP-11-REQ-01](#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours), [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics), [F-PP-12-REQ-01](#f-pp-12-req-01--chp-plants-deliver-heat-where-they-do-in-reality) | 2026-11-04 |
| Eurostat `nrg_inf_epc` (electricity capacity per country and fuel) | [F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity), [F-PP-09-REQ-08](#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset), [F-PP-10-REQ-01](#f-pp-10-req-01--unknown-build-years-follow-historical-additions-else-a-uniform-spread), [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) | 2026-11-04 |
| IRENA capacity statistics (wind, solar) | [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) | — |
| SDES, *Tableau de bord : éolien*, regional and departmental capacity per quarter since 2005, https://www.statistiques.developpement-durable.gouv.fr/tableau-de-bord-eolien-troisieme-trimestre-2026 | [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) | 2026-12-29 |
| Terna, renewable capacity per Italian region | [F-PP-11-REQ-03](#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics) | — |
| powerplantmatching dataset 0.8.1 (pre-matched; dataset `powerplants`) and package 0.8.0 configuration (sources GEM, ENTSO-E, OPSD, GPD, GEO, JRC, BEYONDCOAL, MaStR, EESI and others) | [F-PP-09-REQ-01](#f-pp-09-req-01--one-plant-inventory-for-austria-and-europe), [F-PP-09-REQ-03](#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity), [F-PP-09-REQ-05](#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-PP-10-REQ-01](#f-pp-10-req-01--unknown-build-years-follow-historical-additions-else-a-uniform-spread), [F-PP-10-REQ-02](#f-pp-10-req-02--plants-with-blocks-of-different-age-retire-block-by-block), [F-PP-10-REQ-04](#f-pp-10-req-04--european-build-years-from-powerplantmatching-checked-for-the-main-plants) | 2026-11-04 |
| Bundesnetzagentur, Kraftwerksliste (Datenstand 2026-06-26) | [F-PP-11-REQ-02](#f-pp-11-req-02--the-german-base-year-fleet-equals-the-pypsa-de-fleet) | 2026-11-04 |
| PyPSA-DE (German base-year fleet; nuclear availability 0.85) | [F-PP-07-REQ-02](#f-pp-07-req-02--nuclear-availability-is-one-documented-value), [F-PP-11-REQ-02](#f-pp-11-req-02--the-german-base-year-fleet-equals-the-pypsa-de-fleet) | — |
| Axpo, media release 2024-12-04, https://www.axpo.com/ch/en/newsroom/media-releases/2024/axpo-will-operate-the-beznau-nuclear-power-plant-until-2033--inv.html | [F-PP-03-REQ-01](#f-pp-03-req-01--curated-corrections-are-sourced-dated-and-tested), [F-PP-07-REQ-01](#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects) | 2026-11-04 |
| Announcements of nuclear projects and life extensions (Dukovany II, Mochovce 4, Paks II, Doel 4, Tihange 3) | [F-PP-07-REQ-01](#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects) | 2026-11-04 |
| ÖBB-Infrastruktur, Zahlen Daten Fakten 2025/26 (status 2025-12-31) | [F-PP-08-REQ-01](#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet) | 2026-10-23 |
| Austrian parliament, answer 3414/AB-BR/2019 | [F-PP-08-REQ-01](#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet) | — |
| BMWET, *Onepager Stromspeicher* (2026-09) | [F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year) | 2026-11-04 |
| FH Technikum Wien for BMWET, *PV-Batteriespeicher Marktentwicklung 2024* (2025-06) | [F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year) | 2026-11-04 |
| SolarPower Europe, *European Battery Market Outlook 2026–2030* (2026-06) | [F-PP-13-REQ-01](#f-pp-13-req-01--existing-batteries-are-in-the-base-year) | 2026-11-04 |
| APG, grid reserve calls for tenders 2025/26 | Non-goals (grid reserve) | 2026-11-04 |
| Operator publications of large Austrian thermal sites (Verbund Mellach, Wien Energie Simmering and Donaustadt, Linz AG Umwelterklärung, EVN Theiß) | [F-PP-10-REQ-02](#f-pp-10-req-02--plants-with-blocks-of-different-age-retire-block-by-block) | 2026-11-04 |
| IAEA, Power Reactor Information System (PRIS), load factors per reactor and country, https://pris.iaea.org/ | [F-PP-07-REQ-02](#f-pp-07-req-02--nuclear-availability-is-one-documented-value) | 2026-12-10 |
| Technology-data lifetimes and efficiencies, through TC (§4.16) | [F-PP-09-REQ-06](#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way), [F-PP-10-REQ-05](#f-pp-10-req-05--existing-plants-take-the-lifetime-of-their-build-year) | — |
