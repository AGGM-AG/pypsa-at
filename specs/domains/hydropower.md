# §4.4 Hydropower

## Requirements index

| ID | Description |
|---|---|
| [F-HY-01-REQ-01](#f-hy-01-req-01--energy-conservation-across-resolutions-and-loud-failure-on-missing-data) | Hydro energy is conserved at every resolution and scope; missing data fails loudly. |
| [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components) | Run-of-river and reservoir plants are explicit components per plant, pumped storage is one component set per region, in every country. |
| [F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention) | Turbine and pump capacities and store volumes are stated and bounded on the electric side. |
| [F-HY-01-REQ-04](#f-hy-01-req-04--storage-operation-conventions) | Stores are cyclic per horizon, unused inflow is spillage and stays within the calibration tolerance in Austria, no operating rules exist beyond the physical bounds. |
| [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) | The non-AT base-year fleet is powerplantmatching with `hydro_capacities.csv` volumes; from the first TYNDP year PEMMDB per class sets it. |
| [F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping) | Net pumping of every Austrian pumped-storage region over any rolling window stays below the sum of its plants' lower-basin limits, and a per-plant disaggregation check measures what the aggregation hides. |
| [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff) | The shape of every inflow follows the runoff of the weather year, with peaks preserved as energy. |
| [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control) | Austrian inflow energy per region and class matches KLIEN and E-Control as delivered electricity. |
| [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor) | Non-AT inflow energy per class is the PEMMDB long-term mean times a year factor from hydro statistics, for every weather year. |
| [F-HY-03-REQ-01](#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon) | Non-AT hydro grows within PEMMDB bands per class, horizon and node share, bounded on the electric side. |
| [F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data) | Every curated plant row names its source; every hydro dataset is pinned. |
| [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) | The Austrian fleet per class and region matches E-Control within tolerance, built in a documented provenance order. |
| [F-HY-04-REQ-03](#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device) | Residual plants close the gap to the KLIEN catchment energy and are visible as such. |
| [F-HY-04-REQ-04](#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance) | The catchment energy of the ÖBB 16.7 Hz traction plants stays out of the Austrian inflow targets and the EAG floor expression. |
| [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares) | Border plants carry the Austrian share on the Austrian bus and the German share on the German bus, none lost or doubled. |
| [F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000) | Any E-Control year since 2000 scales the Austrian inflow; every horizon uses the scenario's weather year. |
| [F-HY-08-REQ-01](#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor) | New Austrian run-of-river is built only within the regional KLIEN corridor, at a yield no better than the existing fleet, in every horizon. |
| [F-HY-08-REQ-02](#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor) | The corridor follows the KLIEN selection of the run; `wocc` resolves to `mocc`; `stcc` is a sensitivity. |
| [F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps) | Austrian storage volumes stay fixed; turbines and pumps grow only through researched projects. |
| [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | One expression says which hydro flows count for EAG § 4 (4), RG applies it with dry-year slack; model paths map to E-Control categories for VC. |
| [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) | Pump full-load hours of every horizon stay inside the E-Control band; a lower-basin store is a candidate. |

## Introduction

Hydropower is Austria's largest source of electricity and its main flexibility: run-of-river
plants on the Danube, Inn, Drau, Enns and Salzach deliver the base of the balance, alpine
reservoirs and pumped-storage plants shift energy from summer to winter and compete with
gas-fired power and batteries in every scenario question AGGM asks (`SPECIFICATION.md` §2.2).
The domain makes the Austrian fleet, its inflows per weather year, its storage behaviour and
its expansion corridor trustworthy, and keeps European hydro consistent enough to set
Austria's import prices.

Upstream PyPSA-Eur represents hydro as `StorageUnit` components with inflow from the runoff
of the atlite cutout, scaled to national energy statistics. PyPSA-AT replaces that for every
country with explicit components (bus, charger, discharger, store, inflow generator) in three
plant classes, calibrates the Austrian fleet against E-Control and the KLIEN catchment study,
scales Austrian inflows to the weather year with E-Control full-load hours, bounds Austrian
run-of-river growth by the KLIEN catchment corridor, fixes Austrian storage volumes, takes the
other countries' base-year fleets from powerplantmatching, their fleets and growth corridors
from the first TYNDP year from PEMMDB and their inflow energy from the PEMMDB long-term mean
times a year factor from the hydro statistics of the weather year.

The domain supports the sensitivities weather year (from 2000), KLIEN climate scenario and
storyline, storage projects and their timing, and the EAG § 4 (4) hydro floor of RG §4.15.
Reservoir and pumped-storage flexibility against gas-fired power and batteries is judged at
3H. Research check: the Main sources marked — get a URL and retrieval date before
implementation.

## Non-functional Requirements

### F-HY-01-REQ-01 — Energy conservation across resolutions and loud failure on missing data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature) |

**User story.** As an AGGM modeller, I want to run the same hydro model at 365H, 3H or 1H, at
AT10 or AT35 and with a reduced country scope, so that no energy appears or disappears with
the resolution or the scope.

**Description.** Inflow energy, the peak redistribution of run-of-river and the store sizing
conserve energy under any snapshot aggregation, so a 365H run carries the same annual inflow
as a 3H run of the same weather year. Missing data fails loudly: a region or country without
an inflow value or a corridor row raises, it is never zero-filled in silence. The `enable`
switch of the hydro block follows the general toggle rule of [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature).

**Acceptance criteria.**
1. The annual inflow energy per region and class of a 365H network equals that of the 3H and
   1H networks of the same weather year within 0.1 %, including the redistributed run-of-river
   peaks. [T]
2. A region or country with capacity of a class but no inflow value, and a region with a
   corridor row but no component, fail the build with a message naming the region and class.
   [T]
3. The brownfield capacity threshold of [F-PP-04-REQ-01](powerplants.md#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen) never
   removes hydro capacity of any class, existing or new. [T]
4. The hydro chain builds for AT10 and AT35 and for a reduced country scope ([F-SP-08](../FEATURE-MAP.md#f-sp-08)) without
   code changes. [T]

**Rationale and sources.** Energy conservation across resolutions is
what makes the 365H acceptance basis of §3.4 valid for hydro.

**Depends on.** [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature) (toggles); [F-SP-04](../FEATURE-MAP.md#f-sp-04) (resolutions).

**Benefit / effort.** High: energy lost at 365H and zero-filled PEMMDB inflow change hydro generation in Austria and abroad. Medium: weighting fixes, missing-data guards and tests across resolutions and scopes.

### F-HY-04-REQ-01 — Traceable fleet curation and pinned data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-HY-05](../FEATURE-MAP.md#f-hy-05), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-03](../FEATURE-MAP.md#f-pp-03) |

**User story.** As an external researcher, I want every correction of the Austrian hydro
fleet to name its source and every hydro dataset to be pinned to a version, so that I can
reproduce the fleet and judge each correction.

**Description.** The Austrian fleet is powerplantmatching corrected by curated tables
(duplicates, reclassification and relocation, capacity corrections, border shares, missing
plants, catchment corrections, diversion overrides). Every row of these tables carries a note
naming its source (operator page, treaty, E-Control, KLIEN); a row without a source is a build
error. The datasets the fleet depends on (E-Control statistics, Anlagenregister, GeoNames
postal codes, KLIEN potentials, powerplantmatching, PEMMDB) are pinned to one version in the
registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)), with an archive copy where the licence allows ([F-DA-02](../FEATURE-MAP.md#f-da-02)). Numbers that are
documented (fleet per class, residual plant total, corridor) come from the built resources of
the documented commit, not from an earlier run.

**Acceptance criteria.**
1. Every row of the six curated hydro tables has a non-empty source note; the build fails on a
   row without one. [T]
2. The documentation states the fleet per class, the residual-plant total and the corridor of
   the commit it describes, generated from that commit's resources. [I]
3. The six curated tables and the register-derived plants list the plant identity
   (name, bus, capacity, technology) so that a reviewer can match them against E-Control and
   operator sources. [I]

**Rationale and sources.** `SPECIFICATION.md` §5.2 requires one
registry with reproducible versions.

**Depends on.** [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02).

**External dependencies and stakeholders.** E-Control (licence of the statistics, Zenodo
mirror 23317721), Klima- und Energiefonds (KLIEN, Zenodo 22671604).

**Benefit / effort.** Low: traceability of the fleet corrections; results do not change. Low: a source note per row and one build check.

## Functional Requirements

### F-HY-01-REQ-02 — Three plant classes with explicit components

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] [V] | [F-HY-01](../FEATURE-MAP.md#f-hy-01) |

**User story.** As an AGGM modeller, I want pumped storage and reservoirs as separate pump,
turbine, store and inflow components, so that pumping demand, natural inflow and storage
cycling are not conflated and each can be read from the results.

**Description.** Three plant classes exist in every country: run-of-river (a generator with
an inflow profile), reservoir with natural inflow (a water bus with inflow generator, store
and turbine link to the electricity bus) and pumped storage with natural inflow (the same plus
a pump link from the electricity bus). Run-of-river and reservoir plants are components per
plant. Pumped storage is one component set per region: the turbine, pump and volume of the
region's open- and closed-loop plants are summed, and the region's natural inflow is the sum
of its open-loop plants' inflow; a closed-loop plant is a pumped-storage plant with zero
natural inflow, not a separate class, and a reservoir without inflow likewise. The class of a
plant comes from the powerplantmatching technology, corrected for Austria by the curated
reclassification table (large river chains are run-of-river, not reservoirs) and outside
Austria from the first TYNDP year by the PEMMDB class totals ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)). The natural inflow of Austrian pumped
storage is the national E-Control value (pumped-storage generation minus generation from
pumped water) spread over the regions.

**Acceptance criteria.**
1. Every hydro plant of the model belongs to exactly one of the three classes; no
   `StorageUnit` represents hydro (`pypsa_eur.StorageUnit: []`). [T]
2. Every reservoir plant has an inflow generator, a store and a turbine link; every region
   with pumped storage has exactly one existing set of pumped-storage bus, store, inflow generator,
   turbine link and pump link carrying the summed capacities of its open- and closed-loop plants,
   and FID projects are further vintages on the same bus; the
   component carriers are `ror`, `hydro inflow`, `hydro store`, `hydro discharger`,
   `PHS inflow`, `PHS store`, `PHS charger`, `PHS discharger`. [T]
3. Austrian pumped-storage natural inflow equals the E-Control natural generation of the
   weather year (pumped-storage generation minus generation from pumped water, `BStGes-JR1`
   sheet `Erz`), spread over the regions in proportion to the KLIEN catchment energy of the
   region's stages booked under pumped storage where KLIEN publishes it, and to the region's
   pumped-storage turbine capacity elsewhere. [T] [V]
4. Results report, per class and region, pumping consumption, natural inflow, turbine output
   and store level as separate quantities in the statistics store (§7.5). [D]

**Rationale and sources.** Explicit components make natural inflow
into pumped storage and separate pump and turbine sizing possible. Three classes are
enough: the E-Control statistics separate only Laufkraft, Speicher and Pumpspeicher, and the
KLIEN study excludes pumped storage from `E_current`; closed-loop plants are the same
construct with a zero-inflow generator. Pumped storage is aggregated per region, with the
inflow weights above, because no Austrian source publishes which plant is closed-loop and the
model's resolution is the region.

**Depends on.** [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) (fleet and class per plant); [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control) (inflow per class).

**External dependencies and stakeholders.** E-Control, KLIEN, ENTSO-E (PEMMDB classes).

**Benefit / effort.** High: separates pumping from natural inflow, which sets Austrian hydro generation and storage results. Medium: regional aggregation of pumped storage and the spread of its natural inflow.

### F-HY-01-REQ-03 — Electric-side sizing convention

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-SC-07](../FEATURE-MAP.md#f-sc-07) |

**User story.** As an AGGM stakeholder, I want hydro turbine and pump capacities and store
volumes in the results to mean electricity at the grid, so that they compare directly with
E-Control, PEMMDB and operator data.

**Description.** Every hydro capacity datum of a source (powerplantmatching, E-Control,
PEMMDB, operator) is electric: MW at the generator terminal and MWh of deliverable
generation. The model keeps that meaning: a turbine's capacity bound, a pump's capacity
bound, a store's volume bound and every corridor row are stated as electricity delivered to
or taken from the grid, and the water-side variables are derived from them with the plant
efficiency.

**Acceptance criteria.**
1. For every reservoir and pumped-storage plant the electric turbine capacity (water-side
   capacity × efficiency) equals the source capacity in the base year; the Austrian
   Speicherkraftwerke and Pumpspeicher capacities of [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) criterion 1 are reached at
   the grid, not at the water bus. [T] [V]
2. Store volumes stated in MWh of generation (powerplantmatching duration, operator GWh) are
   entered so that the deliverable energy, after the turbine efficiency, equals the source
   value. [T]
3. Every hydro corridor row (PEMMDB bands, KLIEN corridor, projects) bounds the electric
   quantity; a PEMMDB turbine band of X MW allows X MW at the grid. [T]
4. The statistics store reports hydro capacities on the electric side, labelled as such
   (§7.5). [I]

**Rationale and sources.** powerplantmatching documents capacity as net electric MW and
duration as hours of generation; E-Control's Engpassleistung is electric; PEMMDB turbine and
pump capacities are MW_el. Store volumes and bands
therefore have the electric-side meaning.

**Depends on.** [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components); [F-SC-02](../FEATURE-MAP.md#f-sc-02) (corridor register).

**Benefit / effort.** High: reservoir turbines bounded on the water side misstate Austrian hydro capacity. Low: efficiency conversion in the bounds and tests.

### F-HY-01-REQ-04 — Storage operation conventions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [V] | [F-HY-01](../FEATURE-MAP.md#f-hy-01) |

**User story.** As an AGGM modeller, I want reservoir and pumped-storage operation to follow
a few stated conventions, so that seasonal storage results are comparable between horizons
and runs and the energy the fleet delivers stays at its calibration target.

**Description.** Stores are cyclic within each planning horizon (the level at the end of the
year equals the level at the start), carry nothing over between horizons and have no minimum
level, rule curve or end-of-year target beyond that. Inflow above the turbine capacity fills
the store; run-of-river inflow above the plant capacity is redistributed to other hours of the
same region as energy. Inflow that store and turbine cannot absorb is spilled: the inflow
generator is bounded above by the inflow profile and the optimiser leaves unused what it
cannot pass, which is energetically identical to a spillage component. Spilled energy is
reported per country and class, and the delivered natural-inflow energy per country and class
meets its calibration target in Austria; spillage beyond that tolerance is a fleet or profile defect to
fix, not a result to accept. Outside Austria spillage is only reported, because the base-year plants of some
countries (Albania, Montenegro) cannot use the whole PEMMDB inflow. Operation is cost-optimal within these bounds; whether the
resulting seasonal levels and pumping volumes are plausible is a validation check at 3H
([F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) criterion 3, [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history)), not a constraint.

**Acceptance criteria.**
1. Every hydro store is cyclic per planning horizon and starts the next horizon without a
   carried-over level. [T]
2. On every solved horizon the unused inflow (spillage) per country and class is reported,
   and the delivered natural-inflow energy per country and class equals its target within
   1 % for Austria ([F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control)). Elsewhere its deviation from the target
   ([F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor)) is reported and never fails a run.
   [T] [V]
3. No minimum level, rule curve or seasonal filling constraint is applied unless a named
   scenario enables it. [T]
4. At 3H, the Austrian reservoir level path is reported per run next to the ENTSO-E filling
   series, with a plot and without pass or fail ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)); pumping is
   checked by [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history). [M] [V]

**Rationale and sources.** Calibration targets are grid-injected energy, which already nets
out real spillage and evaporation; the model therefore carries no spillage cost or component,
but spillage must stay possible so that a saturated plant does not make the run infeasible.
Cyclic stores without carry-over are the convention PyPSA-AT also uses for gas and hydrogen
storage. Pumping volumes and seasonal levels are judged by validation rather than
constrained; HY owns both checks and VC supplies the default tolerances and the report.

**Depends on.** [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff), [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control), [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor).

**External dependencies and stakeholders.** ENTSO-E Transparency Platform (reservoir filling).

**Benefit / effort.** Medium: storage results become comparable between horizons and spillage stays visible. Low: cyclic stores exist; reporting and tests.

### F-HY-01-REQ-05 — Fleet outside Austria: powerplantmatching in the base year, PEMMDB from the first TYNDP year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] [V] | [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-OT-01](../FEATURE-MAP.md#f-ot-01) |

**User story.** As an AGGM modeller, I want the turbines, pumps and storage volumes of the
other countries to start from the same base-year plant data as every other technology and to
follow the TYNDP figures per class from the first TYNDP year, so that Norway, France or
Switzerland balance seasons as they do in reality and Austria's import prices are right.

**Description.** Outside Austria the base-year fleet per country and class (run-of-river
capacity, reservoir turbine and volume, pumped-storage turbine, pump and volume) comes from
powerplantmatching, with store volumes from the PyPSA-Eur `hydro_capacities.csv`, as for every
other technology ([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year); PP owns the base-year fleet). Germany keeps this fleet in every horizon. In the other countries, from the first TYNDP
year on, the PEMMDB market-node value per class of the horizon, summed over the country's
nodes and interpolated between TYNDP years, sets the fleet as [F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year) does for the
other technologies; the powerplantmatching plants place that capacity: within each class the
national value is split over the nodes in proportion to the plants' capacity, and a class
without plants in a country is placed by the node split of the country's hydro plants. A
plant whose capacity is corrected keeps its energy content, not its hours. Growth is bounded
by the PEMMDB bands ([F-HY-03-REQ-01](#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon)).

**Acceptance criteria.**
1. For every non-AT country and class the base-year turbine capacity, pump capacity and store
   volume of the network equal the powerplantmatching fleet, with volumes from
   `hydro_capacities.csv`, on the electric side ([F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention)). [T]
2. A plant whose capacity is corrected keeps its documented energy content (hours rescale),
   in Austria and elsewhere. [T]
3. From the first TYNDP year on, the existing turbine capacity, pump capacity and store volume
   per non-AT/DE country and class do not exceed the PEMMDB value of the horizon, interpolated
   between TYNDP years, on the electric side. [T]
4. For Austria's neighbours (DE, CZ, SK, HU, SI, IT, CH) the base-year turbine and pump
   capacity per class is within the tolerance VC sets
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) of Eurostat `nrg_inf_epc` (RA110, RA120, RA130) or the BFE
   statistics for Switzerland; volumes are checked against operator or TSO data where a
   source exists; deviations are listed with the chosen value. [V] [I]
5. Kosovo's fleet from the first TYNDP year comes from Kosovo's own PEMMDB node or a
   documented share, never from Serbia's full value. [T]

**Rationale and sources.** The base year of every other technology outside Austria keeps
powerplantmatching ([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)); PEMMDB has no base year. PEMMDB carries turbine MW, pump MW and
volume GWh per class and node in the `MarketNodeInfo` sheet of the hydro inflow files
(`tyndp 2024`). In some countries the
powerplantmatching fleet cannot absorb the PEMMDB inflow; from the first TYNDP year the PEMMDB
fleet replaces it. Austrian volumes are fixed by
[F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps).

**Depends on.** [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components); [F-OT-01](../FEATURE-MAP.md#f-ot-01) (PEMMDB data); [F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year); PP (base-year fleet).

**External dependencies and stakeholders.** ENTSO-E (PEMMDB), powerplantmatching, Eurostat, BFE.

**Benefit / effort.** High: improves the hydro fleet of the other countries, which sets Austria's import prices. High: PEMMDB fleet per class and node, plant placement, the Kosovo split and the neighbour checks.

### F-HY-01-REQ-06 — Regional lower-basin limit on net pumping

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-HY-09](../FEATURE-MAP.md#f-hy-09), [F-HY-10](../FEATURE-MAP.md#f-hy-10), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM modeller, I want the pumping of each aggregated pumped-storage
region bounded by the water its plants' lower basins can actually supply, and I want to know
how much the regional aggregation relaxes that bound, so that pumped storage does not pump
continuously against a lower basin that would run dry.

**Description.** Pumped storage is one component set per region ([F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components)) with an upper
store only. Each plant's lower basin limits the net water moved upward within a period: pumped
water minus turbined water. Within every rolling window of a set length, the net pumping of a
region (pump consumption times pump efficiency minus turbine withdrawal from the store, both on
the electric side; natural inflow excluded) must not exceed the regional lower-basin limit.
The regional limit is the **sum** over the region's plants of each plant's limit, never an
average. Each plant's limit is its lower-basin volume converted to electric energy with that
plant's own head, capped at what its pump can move in one window. Summing is the tightest
regional bound that every feasible plant-level schedule satisfies. It is still a relaxation,
because inside a region one plant can use another plant's lower basin. A disaggregation check
on every solved run measures how large that relaxation is, against the per-plant data as
ground truth. The limit comes from plant data alone; the pump full-load-hour band of
[F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) stays the independent validation and is never used to tune it.

**Acceptance criteria.**
1. For every Austrian pumped-storage region and every rolling window of the configured length,
   wrapping across the year end like the cyclic store, net pumping is at most the regional
   lower-basin limit. [T]
2. The regional limit equals Σ over the region's plants of min(lower-basin energy of the plant,
   pump capacity of the plant × window length). The lower-basin energy of a plant is its
   lower-basin volume times its own head (ρ·g·h), converted to MWh on the electric side
   ([F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention)). A unit test with two plants of different head and volume reproduces the
   sum and fails on the mean. [T]
3. A plant without a published lower-basin volume or head contributes pump capacity × window
   length, which leaves it unconstrained. Such plants are listed per region in the build log
   and in the plant table of criterion 5. [T] [I]
4. Windows are measured in hours from the snapshot weightings, so the bound holds at uneven
   temporal segmentation ([F-SP-10](../FEATURE-MAP.md#f-sp-10)). At a resolution where one snapshot is longer than the
   window, the constraint is not applied and the run log says so. [T]
5. Per region, a plant table is published with lower-basin volume, head, lower-basin energy,
   pump capacity and lower-basin hours (lower-basin energy over pump capacity), plus the
   spread of those hours, so that regions with very different plants are visible. [I]
6. On every 3H run, a disaggregation check splits each region's solved pump and turbine series
   across its plants, within each plant's pump capacity, turbine capacity, upper volume, and
   lower-basin limit, and minimises unservable energy. The check reports unservable energy per
   region in MWh and the number of affected snapshots; zero means the aggregation was exact for
   that run (hand-over to [F-VC-05](../FEATURE-MAP.md#f-vc-05)). [M]
7. New pumped-storage projects ([F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)) enter the regional limit with the lower-basin
   volume and head of their project source; a project without them is treated as in
   criterion 3. [T]
8. The constraint can be switched off per scenario and is on by default. [T]

**Rationale and sources.** The water balance of the
lower basin is pumped minus turbined water, so natural inflow into the upper basin does not
count against it. Summing per-plant limits is a relaxation of the plant-level constraints:
any schedule feasible per plant satisfies the regional sum, while the mean would cut off
feasible schedules by a factor of the number of plants. The disaggregation check turns the
remaining error into a reported number. This bound needs no extra bus or store per plant, so
the explicit lower-basin store stays a candidate.

**Depends on.** [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components), [F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention), [F-HY-01-REQ-04](#f-hy-01-req-04--storage-operation-conventions); [F-SP-10](../FEATURE-MAP.md#f-sp-10) (snapshot weightings).
Research check: lower-basin volume and head per Austrian pumped-storage plant (operator
publications; Montanuniversität Leoben lower-basin study in PyPSA), done before
implementation. Research check: a sourced window length, done before implementation.

**External dependencies and stakeholders.** Pumped-storage operators (Verbund, TIWAG, illwerke
vkw, KELAG, Energie AG); Montanuniversität Leoben.

**Benefit / effort.** Medium: bounds Austrian pumping by the lower basins; the limit binds only where plant data exist. High: a rolling-window constraint, per-plant data research and a disaggregation check.

### F-HY-02-REQ-01 — Inflow profile shape from the weather year's runoff

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] | [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-HY-07](../FEATURE-MAP.md#f-hy-07) |

**User story.** As an AGGM modeller, I want the hourly shape of every inflow to follow the
hydrology of the run's weather year, so that a dry spring or a wet autumn shows up in the
dispatch of that year.

**Description.** The shape of each region's inflow, in every country, is the runoff of the
weather year's atlite cutout aggregated to the region, normalised to one over the year,
without a runoff threshold; the shape says when the water comes, the energy of [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control)
and [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor) says how much. Run-of-river inflow above the plant capacity is
redistributed within the region so that the annual energy is kept; reservoir and
pumped-storage inflow above the turbine capacity fills the store. The weather year of the
shape is the weather year of the energy ([F-HY-07](../FEATURE-MAP.md#f-hy-07)).

**Acceptance criteria.**
1. For every region, the inflow profile is derived from the runoff of the cutout of the run's
   weather year; a run with weather year Y uses the cutout of Y for hydro ([F-SP-05](../FEATURE-MAP.md#f-sp-05)). [T]
2. No hour of any region is zeroed by a runoff threshold. [T]
3. The redistribution of run-of-river peaks never raises a plant above its capacity. [T]
4. The monthly Austrian run-of-river generation of the 2025 base year at 2025 weather is
   reported next to the E-Control monthly series (`MoMeGes_Bilanz_{year}.xlsx`, sheet
   `Erzeugung`: Laufkraftwerke, Speicherkraftwerke per month; sheet `Bilanz`: monthly pumping;
   retrieved 2026-10-22), with a plot and without pass or fail ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]

**Rationale and sources.** The upstream runoff threshold zeroed hours of small regions on large
rivers; it is switched off. A 2013 cutout with 2025 energy gives the 2013 hydrology
shape with 2025 volume; the base year runs with its own weather, which needs the 2025 cutout.

**Depends on.** [F-SP-05](../FEATURE-MAP.md#f-sp-05) (weather year), [F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000).

**External dependencies and stakeholders.** Weather data of the atlite cutout (ERA5 today).

**Benefit / effort.** Medium: the inflow timing of the weather year improves seasonal and hourly hydro dispatch. Low: the threshold is off; cutout selection and one monthly check.

### F-HY-02-REQ-02 — Austrian inflow energy per region and class from KLIEN and E-Control

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-HY-05](../FEATURE-MAP.md#f-hy-05), [F-HY-07](../FEATURE-MAP.md#f-hy-07) |

**User story.** As an AGGM stakeholder, I want the Austrian hydro energy of a run to equal
what the catchments deliver in that weather year, region by region, so that regional hydro
generation and the national total are credible against E-Control.

**Description.** Run-of-river and reservoir inflow energy per region comes from the KLIEN
catchment `E_current` (long-term Regelarbeitsvermögen, pumped storage excluded), allocated to
the plants of each catchment in proportion to capacity and capped at the catchment's
full-load hours; plants on diversions and border sections are pinned by the curated override
tables; pumped-storage natural inflow comes from E-Control ([F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components) criterion 3). All
energies are delivered electricity (stores receive inflow grossed up by the turbine
efficiency so that the delivered energy matches). The year factor of [F-HY-07](../FEATURE-MAP.md#f-hy-07) scales the
long-term values to the weather year. The sum over regions equals the national value within
the allocation's unallocated remainder, which is reported.

**Acceptance criteria.**
1. The sum of Austrian run-of-river and reservoir inflow targets at year factor 1.0 equals the
   KLIEN `E_current` total of the eligible catchments (Regelarbeitsvermögen of the existing
   plants without pumped storage: 44.1 TWh/a of 53.3 TWh/a in total, 6,649 plants, data status
   November 2024; KLIEN Langfassung ch. 4, retrieved 2026-10-22) minus the documented
   unallocated remainder, which is below 0.1 TWh/a, and minus the energy of plants excluded
   by [F-HY-04-REQ-04](#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance). [T]
2. No plant receives more full-load hours than its catchment; a catchment's energy is split
   among its plants in proportion to capacity unless a diversion override pins it. [T]
3. At the matching weather year, Austrian natural-inflow generation per class (run-of-river,
   Speicher without pumped storage, pumped-storage natural inflow) is within the tolerance VC
   sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) of the E-Control Betriebsstatistik of that year; for 2025 the
   reference is 37.09 TWh gross hydro including 3.80 TWh from pumped water (`BStGes-JR1_Bilanz`,
   2025). [V]
4. The energy of each plant stage is booked in exactly one class: a stage that E-Control
   books under pumped storage (Kühtai, Kaprun, Malta) enters as pumped-storage natural inflow
   and not again as KLIEN reservoir inflow of its catchment; the Kühtai stage is excluded
   from catchment 30407 explicitly. Cascades are not affected: every stage of a chain counts
   its own energy, in KLIEN, in E-Control and in the model. [T] [I]
5. Inflow energy at a store is grossed up by the turbine efficiency so that the delivered
   energy equals the target electricity supply. [T]
6. The annual inflow energy of the network per Austrian region and class equals the inflow
   target of the weather year within 1 %. [T]

**Rationale and sources.** KLIEN `E_current` is the only regional long-term energy per
catchment for Austria; E-Control publishes national generation per class only. KLIEN counts
storage energy that E-Control books under pumped-storage plants, hence the explicit exclusion
of the Kühtai stage.

**Depends on.** [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) (fleet), [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares) (border catchments), [F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000).

**External dependencies and stakeholders.** Klima- und Energiefonds (KLIEN catchments),
E-Control.

**Benefit / effort.** High: sets the Austrian hydro generation per region and class, the largest Austrian electricity source. Medium: catchment allocation, the single-class booking of each stage and tests.

### F-HY-02-REQ-03 — Inflow energy outside Austria from the PEMMDB mean and a year factor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] [I] | [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-OT-02](../FEATURE-MAP.md#f-ot-02), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-SP-05](../FEATURE-MAP.md#f-sp-05) |

**User story.** As an AGGM stakeholder, I want European hydro energy to rest on the
TSO-reported PEMMDB inflows and to follow the hydrology of the weather year, so that the
import prices Austria faces are consistent with TYNDP and every weather year of a scenario
can be built.

**Description.** For every country outside Austria and every weather year, the annual
natural-inflow energy of reservoir and pumped storage is the mean PEMMDB inflow energy of the
market nodes of the country over all weather scenarios of the pinned edition, times the year factor of the
country. Run-of-river energy is the mean PEMMDB yield per MW (run-of-river plus pondage) over
the same weather scenarios, times the year factor, times the powerplantmatching capacity. One factor per
country applies to all three classes.

The year factor is the full-load hours of the country's hydropower in the weather year (gross
hydro generation over installed capacity at mid-year) divided by their mean over 1991–2017, so
that fleet growth does not enter the factor and the factors of the reference period average
to 1. The statistic is the first of these sources that holds the value: Eurostat
(`nrg_bal_peh`, RA100, with `nrg_inf_epc`), ENTSO-E Transparency (generation per production
type), EIA. The weather-year value comes from the first source that covers the weather year,
the reference mean from the first source that covers the reference period; each source is a
registered dataset ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). A weather year that no source covers for a country
fails the build.

The PEMMDB folder is the one of the horizon, interpolated between TYNDP years, from the TYNDP
edition pinned in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)), delivered by OT through the zone table
([F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)). The energy is spread over the nodes of each class with the fleet of [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year);
the shape is the runoff of the weather year ([F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff)). New capacity within the PEMMDB
bands carries the existing profile of its node. Kosovo takes its share of the joint
Serbia–Kosovo market node through the zone table and never Serbia's full value.

**Acceptance criteria.**
1. For every non-AT country the annual natural-inflow energy of reservoir and pumped storage
   in the network equals the mean PEMMDB inflow energy over all weather scenarios of the pinned edition
   times the year factor of the weather year within 1 %. [T]
2. A weather year for which none of the sources holds the hydro statistic of a country fails
   the build with a message naming the country, the year and the sources. [T]
3. The run-of-river energy per non-AT country equals the mean PEMMDB yield per MW
   (run-of-river plus pondage) over all weather scenarios times the year factor times the
   powerplantmatching run-of-river capacity within 1 %, documented per country. [T] [I]
4. Each horizon reads the PEMMDB folder of that horizon; a horizon between two TYNDP years
   interpolates between their folders. [T]
5. Serbia and Kosovo together receive the inflow of their joint market node once. [T]
6. The delivered natural-inflow energy per country is reported next to the hydro statistic of the
   weather year; it never fails a run. [M]
7. The year factor per country equals the ratio of the year's full-load hours to their
   1991–2017 mean; the factors of 1991–2017 average to 1. [T]

**Rationale and sources.** The form follows the Austrian rule, a long-term energy times a
year factor from full-load hours ([F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000)), so every weather year with a hydro
statistic builds with one method; TYNDP 2026 gives 30 numbered weather scenarios per horizon and no historical years, so it
supplies the long-term level only. The level stays PEMMDB and not the national
statistic, because the PEMMDB inflow tables deviate from the national statistics by −20 to
−25 % for Germany and +15 to +22 % for Norway (TYNDP 2024, 2026-10-23). The 2030 means of TYNDP 2026 lie within 7 % of
those of TYNDP 2024 for Switzerland, Germany, France, Italy, Norway, Spain and Sweden; Albania falls from 11.4 to 7.4 TWh. 1991–2017
is the reference period of the year factor, because Eurostat, ENTSO-E and EIA cover it in most countries;
the Austrian rule uses 1991–2020. Eurostat `nrg_bal_peh` (update of
2026-12-10, retrieved 2026-12-14) holds 2025 for Germany and France and not for Norway. The
Kosovo proxy is OT's
([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)).

**Depends on.** [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) (fleet), [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff) (shape), [F-SP-05](../FEATURE-MAP.md#f-sp-05) (weather year),
[F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain).

**External dependencies and stakeholders.** ENTSO-E (PEMMDB of the pinned TYNDP edition,
Transparency Platform), Eurostat and EIA.

**Benefit / effort.** Medium: improves hydro energy of the other countries and with it Austria's import prices, and lets every MVP weather year build. Medium: PEMMDB mean per horizon, year factor from three sources, Serbia–Kosovo split and the checks.

### F-HY-03-REQ-01 — Hydro corridors outside Austria from PEMMDB per horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] | [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want European hydro to grow only within the TYNDP
capacity bands per country and class, so that the European context is the ENTSO-E scenario
and not a cost-optimal artefact.

**Description.** For every country outside Austria and Germany the PEMMDB market-node tables give the
capacity per class (run-of-river, reservoir turbine and volume, pumped-storage turbine, pump
and volume) for 2030, 2035, 2040 and 2050; these are upper bounds through the corridor register
([F-SC-02](../FEATURE-MAP.md#f-sc-02)), interpolated for other horizons, compared on the electric side ([F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention)),
and never zero where the table has no row (the build fails instead); from the first TYNDP
year the fleet follows PEMMDB ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)), so no band lies below the existing capacity. New
run-of-river enters as vintages whose headroom per node is the node's share of the national
headroom by existing capacity; Kosovo is bounded by its own share, not Serbia's. Austria
follows KLIEN and the project register, Germany the PyPSA-DE layer ([F-EQ-11-REQ-02](engineering.md#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record)).

**Acceptance criteria.**
1. Hydro capacity per non-AT/DE country and class never exceeds the PEMMDB band of the horizon;
   horizons without a PEMMDB folder interpolate. [T]
2. A country or class without a PEMMDB row fails the build instead of a zero band. [T]
3. New run-of-river per node is bounded by the node's share of the national headroom;
   Kosovo's bound is its own. [T]
4. The corridor duals are reported per country and class. [M]

**Rationale and sources.** The PEMMDB bands come from the pinned edition ([F-OT-01](../FEATURE-MAP.md#f-ot-01));
the corridor register is [F-SC-02](../FEATURE-MAP.md#f-sc-02).

**Depends on.** [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SP-11](../FEATURE-MAP.md#f-sp-11).

**External dependencies and stakeholders.** ENTSO-E.

**Benefit / effort.** Medium: keeps hydro growth of the other countries within the TYNDP scenario. Medium: band interpolation, node shares and missing-row guards.

### F-HY-04-REQ-02 — Austrian fleet composition and provenance order

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] [I] | [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-PP-04](../FEATURE-MAP.md#f-pp-04) |

**User story.** As an AGGM stakeholder, I want the Austrian hydro fleet of the base year to
match the E-Control Bestandsstatistik per class and to sit in the right regions, so that
regional generation, grid use and the EAG balance start from the real fleet.

**Description.** The Austrian fleet is assembled in one documented provenance order, each
step correcting the previous: powerplantmatching rows; duplicates dropped; technologies,
capacities and locations corrected from operator sources; border plants reduced to the treaty
share ([F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares)); powerplantmatching plants ≤ 10 MW replaced by the Anlagenregister
small-hydro class, placed by the rule of [F-PP-01-REQ-02](powerplants.md#f-pp-01-req-02--plants-stand-where-they-are-uncertain-locations-are-split-by-area) and scaled to the E-Control ≤ 10 MW
capacity; plants > 10 MW missing in both sources added from operator data; KLIEN residual
plants for the remaining catchment energy ([F-HY-04-REQ-03](#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device)). The result per class matches
E-Control nationally within tolerance and per region is plausible against the KLIEN
catchments. Hydropower plants of every class are owned here; §4.5 provides the register and
the powerplantmatching pipeline.

**Acceptance criteria.**
1. Austrian base-year capacity per class (run-of-river, Speicherkraftwerke without pumped
   storage, Pumpspeicher) is within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) of the E-Control
   Bestandsstatistik of the base year; for 2025: 6,146 MW, 3,442 MW, 6,172 MW
   (`BeStGes-2025_KW2EPLTyp.xlsx`). Run-of-river includes the residual plants, which are
   reported separately ([F-HY-04-REQ-03](#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device)). [V]
2. Plants ≤ 10 MW come from the Anlagenregister only, scaled to the E-Control ≤ 10 MW classes
   (Laufkraftwerke and Speicherkraftwerke bis 10 MW; 1,543 MW in 2025); no plant ≤ 10 MW is
   added by the missing-plants table or kept from powerplantmatching in any class; their
   class label is run-of-river. [T]
3. Every plant appears once: no duplicate by name and capacity across powerplantmatching,
   curated tables and register, and no border plant on both sides at full capacity
   ([F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares)). [T]
4. The provenance order is documented and every step is a named function with a test; a
   step whose source changes (new E-Control or register version) changes the fleet only through
   that step. [I] [T]
5. Regional capacity per NUTS3 region and class is compared with the KLIEN `C_current` of the
   region's catchments and with the Anlagenregister aggregate ([F-PP-01](../FEATURE-MAP.md#f-pp-01)); deviations above
   the §9.4 tolerance are listed in the documentation with their cause. [V] [I]

**Rationale and sources.** The powerplantmatching fleet alone falls far short of the
E-Control run-of-river capacity, and an uncalibrated model rebuys the gap.
Run-of-river lies above E-Control because residual plants and plants E-Control does not count
are included, reservoir below because the large river chains are reclassified. E-Control
counts Engpassleistung of plants feeding the public grid. Register plants ≤ 10 MW are never
in the missing-plants list, because that would count them twice, and keep the run-of-river
label.

**Depends on.** [F-PP-01](../FEATURE-MAP.md#f-pp-01) (register), [F-PP-03](../FEATURE-MAP.md#f-pp-03) (shared correction step), [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares).

**External dependencies and stakeholders.** E-Control, operators, Kleinwasserkraft Österreich.

**Benefit / effort.** High: an uncalibrated fleet rebuys missing run-of-river capacity and misplaces Austrian generation. High: provenance steps as tested functions and the regional comparison, depending on open curation.

### F-HY-04-REQ-03 — KLIEN residual plants as a flagged calibration device

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [D] | [F-HY-04](../FEATURE-MAP.md#f-hy-04) |

**User story.** As an external researcher, I want to see which part of the Austrian
run-of-river fleet is synthetic, so that I can judge the calibration and exclude it from
plant-level comparisons.

**Description.** The KLIEN catchment energy that no known plant can deliver is given to one
synthetic run-of-river plant per catchment, sized at the catchment's full-load hours. These
residual plants stay in the brownfield as a documented calibration device; they are flagged
in the fleet table and in the network so that evaluations can show them separately, and
their total is documented per commit. They shrink as curation adds real plants.

**Acceptance criteria.**
1. Every residual plant is identifiable by name and by an attribute in the plant table and in
   the network; the statistics store can report residual capacity and energy separately. [T] [D]
2. The documentation states the residual total (MW, GWh/a) and the five largest catchments of
   the documented commit ([F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data) criterion 2). [I]
3. A residual plant exists only where the catchment's `E_current` exceeds what its known
   plants deliver at the catchment full-load hours; a fully covered catchment has none. [T]
4. Residual plants carry no cost advantage or disadvantage against real run-of-river plants
   of the same region (same marginal cost, same profile). [T]

**Rationale and sources.** The residual plants put the run-of-river fleet above E-Control
because KLIEN `E_current` also counts plants that E-Control does not (industrial
self-suppliers, plants off the public grid) and plants built after the E-Control reference.
They stay in the fleet, flagged, as a calibration device.

**Depends on.** [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control).

**External dependencies and stakeholders.** Klima- und Energiefonds.

**Benefit / effort.** Low: makes the synthetic part of the fleet visible; results do not change. Low: one attribute and a report.

### F-HY-04-REQ-04 — ÖBB 16.7 Hz plants and the 50 Hz balance

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-PP-08](../FEATURE-MAP.md#f-pp-08), [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model), [F-ED-01](../FEATURE-MAP.md#f-ed-01), `missing_hydro_plants_AT.csv` |

**User story.** As an AGGM stakeholder, I want the rail electricity system treated the same
way on the supply and the demand side, so that the Austrian 50 Hz balance is neither short of
the ÖBB plants' output nor burdened with demand they cover.

**Description.** ÖBB-Infrastruktur runs its own hydro plants and a 16.7 Hz traction grid
(55/110 kV, more than 2,000 km); about half of the traction demand is covered by its own and
partner plants, the rest is bought from the 50 Hz grid through converter stations. Plants that
feed the 16.7 Hz traction grid directly are excluded from the Austrian 50 Hz fleet, together
with the traction demand they cover; plants that feed the 50 Hz grid stay. ÖBB's own and
partner 16.7 Hz plants and the demand they supply stay outside the model. All eight operating
ÖBB hydro plants (Spullersee, Enzingerboden, Schneiderau, Uttendorf I, Uttendorf II, Braz,
Fulpmes, Obervellach II) are 16.7 Hz traction plants; Rosenbach and the Tauernmoos project
(170 MW, 2028) feed the 50 Hz grid (ÖBB-Infrastruktur traction-current overview, 2026-10-22).
The generic rule for plants of every technology, the grid marking of each plant and the test
that no traction plant is in the 50 Hz fleet are [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet); this requirement applies the
rule to the hydro inflow targets and the EAG floor expression. The demand side and the
matching of the excluded generation with rail demand are TR's ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand),
[F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)).

**Acceptance criteria.**
1. The KLIEN catchment energy of excluded plants is excluded from the Austrian inflow targets
   and from the EAG floor expression ([F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories)), so that no residual plant replaces
   them. [T]

**Rationale and sources.** E-Control's plant-registration boundary (plants feeding the public
grid) remains the reference for HY. TR models only the public-grid share of rail demand
([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)); the plant scope is unchanged.

**Depends on.** [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet) (traction-grid rule); [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model) (rail
demand definition and matching boundary).

**External dependencies and stakeholders.** ÖBB-Infrastruktur.

**Benefit / effort.** Medium: keeps traction-grid hydro out of the Austrian inflow targets and the EAG floor. Low: the plant list exists; one exclusion and a test.

### F-HY-05-REQ-01 — Border plants at treaty shares

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE | MUST | [T] [I] [V] | [F-HY-05](../FEATURE-MAP.md#f-hy-05), [F-HY-02](../FEATURE-MAP.md#f-hy-02) |

**User story.** As an AGGM stakeholder, I want the jointly owned Inn and Danube plants to
count with the Austrian share in Austria and the German share in Germany, so that Austrian
hydro generation is neither lost nor doubled.

**Description.** Every border plant on the Inn and the Danube (Oberaudorf-Ebbs, Nußdorf,
Egglfing-Obernberg, Ering-Frauenstein, Braunau-Simbach, Schärding-Neuhaus, Passau-Ingling,
Jochenstein) appears twice: the Austrian share on the Austrian bus, the German share on the
German bus, with the treaty share per plant (50 % unless the treaty says otherwise) and a
source. The KLIEN border catchments are allocated to both twins so that only the Austrian
share of their energy lands in the Austrian targets; the German twin's energy is part of the
German inflow from PEMMDB ([F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor)). The Austrian–German treaties define the plants; no plant
is missing from the list.

**Acceptance criteria.**
1. The border-plant table lists every Austrian–German border plant on the Inn and Danube with
   capacity, share and treaty or operator source; Oberaudorf-Ebbs is included at share 0.5.
   [I] [T]
2. For every border plant the Austrian and German capacities sum to the plant capacity, and
   neither bus carries the full capacity. [T]
3. The Austrian inflow targets of the border catchments contain the Austrian share of the
   catchment energy only; the German twin's energy is not added to the Austrian total. [T]
4. The sum of Austrian border-plant capacity is compared with the Austrian share of the
   operators' figures: seven Inn plants 546.9 MW / 3,029 GWh/a (Verbund, *Die
   Wasserkraftwerke am Inn*; Oberaudorf-Ebbs 60 MW / 268 GWh/a) and Jochenstein 132 MW /
   850 GWh/a (Donaukraftwerk Jochenstein AG), half each by treaty (Jochenstein treaty of
   1952-02-13 Art. 14 (1); ÖBK founding agreement 1950), retrieved 2026-10-22. [V]

**Rationale and sources.** A border plant missing from the treaty list is carried at full
capacity on both sides; Oberaudorf-Ebbs is therefore listed at share 0.5. Oberaudorf-Ebbs
was built 1988–1992 by the Österreichisch-Bayerische Kraftwerke AG (ÖBK), founded on the
Austrian–Bavarian government agreement of 1950 (Verbund, *Die Wasserkraftwerke am Inn*); ÖBK
is today wholly owned within VERBUND, so ownership does not give the share, and 0.5 is a
documented assumption until the split under the 1950 agreement is confirmed. The Inn plants are
operated by Verbund Innkraftwerke under the Austrian–German Inn treaty; Jochenstein by the
Donaukraftwerk Jochenstein AG.

**Depends on.** [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order); [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control).
Research check: the Austrian share of Oberaudorf-Ebbs under the 1950 Austrian–Bavarian
government agreement (treaty text or ÖBK / VERBUND source), done before implementation.

**External dependencies and stakeholders.** Verbund, Verbund Innkraftwerke GmbH,
Donaukraftwerk Jochenstein AG.

**Benefit / effort.** Medium: border plants are neither lost nor doubled between Austria and Germany. Low: one table with shares and sources.

### F-HY-07-REQ-01 — Weather-year scaling for any E-Control year since 2000

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-HY-07](../FEATURE-MAP.md#f-hy-07), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-SN-03](../FEATURE-MAP.md#f-sn-03) |

**User story.** As an AGGM modeller, I want to run any weather year since 2000 and get the
Austrian hydro energy of that year, so that dry and wet years are sensitivities and the 2025
base year is validated at 2025 hydrology.

**Description.** The long-term KLIEN energies are scaled per class by a year factor from
E-Control: the full-load hours of the class in the weather year (generation over mid-year
capacity) divided by their mean over a reference period, so that fleet growth does not leak
into the factor; the pumped-storage natural inflow uses the per-year published pumped-water
series. Every year with a complete E-Control entry (annual since 2000) is valid; a year
without one fails the build. One national factor per class applies to every region; regional
differentiation of dry years is a candidate.

**Acceptance criteria.**
1. For every year 2000–2025 the build produces Austrian inflow targets; a weather year without
   a complete E-Control entry fails with a message naming the year. [T]
2. The year factor per class equals the ratio of the year's full-load hours (generation over
   mid-year capacity) to the reference-period mean (1991–2020 where at least 20 years exist);
   a fleet that grows at constant hydrology has a factor of 1.0. [T]
3. The pumped-storage factor uses the per-year natural generation (pumped-storage generation
   minus generation from pumped water, `BStGes-JR1` sheet `Erz`), not a constant share. [T]
4. Every horizon of a run scales to the hydrology of the scenario's weather year. [T]

**Rationale and sources.** The factors use full-load hours at mid-year capacity, the PHS
natural inflow comes from the published pumped-water series, and the runoff threshold is off.
E-Control publishes annual generation and capacity per class since 2000 in
`BStGes-JR1_Bilanz.xlsx` and `BeStGes-JR_KWEPL.xlsx`. Regional droughts (east Austria 2022)
are averaged by a national factor: see *Candidates*.

**Depends on.** [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control); [F-SP-05](../FEATURE-MAP.md#f-sp-05).

**External dependencies and stakeholders.** E-Control.

**Benefit / effort.** High: dry and wet years move Austrian hydro generation by several TWh, and the base year is validated at its own hydrology. Medium: year factors per class, reference period and failure on incomplete years.

### F-HY-08-REQ-01 — Austrian run-of-river expansion within the KLIEN catchment corridor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-HY-08](../FEATURE-MAP.md#f-hy-08), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM stakeholder, I want new Austrian run-of-river capacity only where
the KLIEN catchment study finds realisable potential and only with the energy it finds there,
so that hydro expansion in the results is a credible pathway and not a cheap filler.

**Description.** The realisable KLIEN increment of run-of-river and reservoir capacity per
catchment (`C_2040`, `C_2070` for the chosen climate scenario and storyline) is the corridor of
new Austrian run-of-river capacity, located in the region of the catchment and interpolated
for any horizon from the 2025 fleet through 2040 to 2070; the whole increment is
run-of-river; reservoir turbines grow only through projects ([F-HY-09](../FEATURE-MAP.md#f-hy-09)). New
capacity enters as a vintage per region and horizon with the region's existing profile scaled
by min(1, marginal full-load hours / existing full-load hours), so a new MW never yields more
than the fleet of its region. The corridor binds in every horizon, and its shadow price is reported.

**Acceptance criteria.**
1. New Austrian run-of-river capacity per region and horizon never exceeds the cumulative
   KLIEN increment of the region's catchments for the chosen pathway (the GTIF catchment file
   of `klien_potentials 2026-v3` carries `C_2040` and `C_2070` per catchment; the Langfassung
   publishes no MW); the corridor is derived from the KLIEN file and not from a fitted value.
   [T]
2. A new vintage's annual energy per MW is at most the existing fleet's energy per MW in the
   same region and at most the KLIEN marginal yield of its catchments. [T]
3. The whole KLIEN increment is run-of-river; no reservoir turbine capacity is derived from
   it. [T]
4. Every planning horizon between 2025 and 2070, including single-horizon runs, gets the interpolated corridor. [T]
5. The corridor's dual value per region and horizon is reported in the results. [M]
6. Austrian run-of-river capacity never decreases between horizons; existing plants do not
   retire (see *Non-goals*). [T]

**Rationale and sources.** A national corridor without a regional yield cap places all
additions at the best regional profile. KLIEN publishes realisable additions per
catchment for 2040 and 2070 (Langfassung §4.3). The whole increment is run-of-river, the
vintage yield is capped by the existing regional full-load hours, every horizon interpolates
and the duals are reported. RE keeps the shared KLIEN data preparation ([F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data)).

**Depends on.** [F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data) (KLIEN data), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order), [F-SC-02](../FEATURE-MAP.md#f-sc-02) (corridors
interface).

**External dependencies and stakeholders.** Klima- und Energiefonds.

**Benefit / effort.** High: bounds new Austrian run-of-river capacity and its yield per region. Medium: regional corridor from the KLIEN file, yield cap and interpolation for every horizon.

### F-HY-08-REQ-02 — Climate scenario and storyline of the hydro corridor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-HY-08](../FEATURE-MAP.md#f-hy-08), [F-RE-01](../FEATURE-MAP.md#f-re-01), [F-SN-03](../FEATURE-MAP.md#f-sn-03) |

**User story.** As an AGGM modeller, I want the hydro corridor to follow the KLIEN selection of the
run and to run the strong-climate-change scenario as a
sensitivity, so that the effect of a warmer climate on hydro is visible.

**Description.** The hydro corridor reads the KLIEN climate scenario and storyline of the run
([F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data) criterion 3). KLIEN publishes hydro for `mocc` (moderate) and `stcc`
(strong climate change) only, so `wocc` resolves to `mocc`; with the defaults the corridor is
`mocc` / High. `stcc` is a sensitivity, not the baseline. Climate effects on the existing
fleet's inflow (beyond the corridor) are a candidate.

**Acceptance criteria.**
1. The hydro corridor uses the storyline of the run and its climate scenario; with the default
   selection it is the KLIEN `mocc` / High corridor. [T]
2. A run with `stcc` produces the KLIEN `stcc` corridor; `wocc` resolves to `mocc` with a
   documented reason. [T]

**Rationale and sources.** KLIEN's climate pathways are the ÖKS15 scenarios (Chimani et al.
2016), medium RCP 4.5 and medium RCP 8.5, delta approach on an HBV-type runoff model
calibrated 2005–2015; 2040 is the mean of 2035–2045 and 2070 of 2065–2075 (KLIEN Langfassung,
2026-03-25, ch. 4; retrieved 2026-10-22). The dataset labels `mocc` / `stcc` are the GTIF field
names for these two pathways; the Langfassung itself does not use them.

**Depends on.** [F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data).

**External dependencies and stakeholders.** Klima- und Energiefonds.

**Benefit / effort.** Low: default results do not change; the climate sensitivity becomes possible. Low: two configuration keys.

### F-HY-09-REQ-01 — Austrian storage hydro: fixed volumes, project-bound turbines and pumps

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-HY-09](../FEATURE-MAP.md#f-hy-09), [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) |

**User story.** As an AGGM stakeholder, I want Austrian pumped storage and reservoirs to grow
only through the projects that operators are building or planning, so that storage flexibility
in the results is the real fleet plus known projects and not a free optimisation result.

**Description.** Austrian reservoir and pumped-storage volumes are built out and fixed at the
brownfield value in every horizon (KLIEN finds no realisable storage potential). Turbine and
pump capacity grows only through rows of the project register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)): FID
projects enter as fixed capacity in their commissioning horizon, planned projects raise the upper
bound; no free cost-based expansion of Austrian turbines, pumps or volumes exists. Hydro
projects are non-grid projects of the register with class (reservoir or pumped storage), MW
turbine, MW pump, GWh volume, commissioning year and source. The authoritative sources are
the operators' publications (plant pages, annual reports, press conferences) and the UVP /
permitting notices; HY compiles the list once, SC owns the register.

**Acceptance criteria.**
1. Austrian reservoir and pumped-storage store volumes equal the brownfield value in every
   horizon; no horizon adds volume. [T]
2. Austrian reservoir and pumped-storage turbine and pump capacity changes between horizons
   only by register projects with FID or planned status, each with commissioning year, MW,
   GWh and source; the list is register data. A plant counts as existing fleet when the
   E-Control register of the base year contains it and as a project otherwise, never both. [T] [I]
3. Without register projects the Austrian turbines and pumps keep their brownfield capacity
   (no free expansion); a run that enables free expansion is a named scenario. [T]
4. An Austrian plant without a documented store volume keeps the inherited default (6 hours
   for pumped storage; for reservoirs its share of the national energy total); the run reports
   the number and capacity of such plants. [T] [M]

**Rationale and sources.** Initial register rows (operator sources, retrieved 2026-10-22): Limberg III 480 MW (Verbund,
Kaprun; built, generator repair until winter 2026, FID), Reißeck II+ 45 MW (Verbund;
commissioned 2025-06-02, brownfield), Kühtai 2 130 MW turbine / 140 MW pump (TIWAG; full
operation end-2027, FID), Ebensee 170 MW turbine / 150 MW pump (Energie AG; commercial 2028,
FID), Tauernmoos 170 MW (ÖBB, 50 Hz; 2028, FID), Kaunertal Versetz ≈ 400 MW (TIWAG; UVP,
planned), Lünerseewerk II 1,100 MW (illwerke vkw; 2037, planned), Schaufelberg 480 MW and Salza
480 MW (Verbund; UVP in preparation, under discussion), Energiespeicher Riedl 300 MW (Verbund,
Bavaria, DE node; 2026/27 works, planned).

Austria's pumped-storage pipeline is project-driven (Limberg III
commissioned 2025, Reißeck II+ 2025, Kühtai 2 under construction, Ebensee under construction,
Lünerseewerk II planned for 2037; operator sources above). The hydro project sources are
operator publications and UVP notices.

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors); [F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention).

**External dependencies and stakeholders.** Verbund, TIWAG, illwerke vkw, Energie AG, KELAG,
Salzburg AG, EVN; BMK / Landesregierungen (UVP notices).

**Benefit / effort.** High: Austrian pumped-storage and reservoir capacity follows real projects instead of free expansion. Medium: compiling the project list with sources and entering it into the register.

### F-HY-10-REQ-01 — Hydro energy accounting: EAG floor expression and validation categories

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-HY-10](../FEATURE-MAP.md#f-hy-10), [F-RG-02](../FEATURE-MAP.md#f-rg-02), [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-VC-07](../FEATURE-MAP.md#f-vc-07) |

**User story.** As an AGGM stakeholder, I want the EAG § 4 (4) hydro target evaluated on the
same generation basis as the law, so that a scenario's compliance with the hydro target is
read like Statistik Austria and E-Control read it.

**Description.** HY defines the Austrian natural-inflow hydro generation: run-of-river
generation plus the delivered energy of reservoir and pumped-storage natural inflow (inflow
weighted by the turbine efficiency), excluding generation from pumped water. This expression
is the left-hand side of the EAG § 4 (4) hydro floor and of the hydro row of the validation
(criterion 3). RG owns the floor: its mechanism, level, on/off switch and dry-year exception
([F-RG-02-REQ-01](regulatory-constraints.md#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), [F-RG-02-REQ-02](regulatory-constraints.md#f-rg-02-req-02--the-targets-are-hard-with-one-exception-for-hydro-in-dry-years)).

**Acceptance criteria.**
1. The expression counts run-of-river generation and the efficiency-weighted natural inflow
   of reservoirs and pumped storage, and excludes generation from pumped water; a unit test
   with one plant per class shows each term. [T]
2. With the floor active, the floor is a `natural_inflow` row of the corridor register
   ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)); the constraint's left-hand side equals the expression, with
   aligned weights and one term per generator. [T]
3. The documentation maps every hydro model path (component carriers and attributes) to its
   E-Control, Anlagenregister, KLIEN, ENTSO-E or PEMMDB category with the reference version,
   and lists the 2025 reference values (capacity per class of [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) criterion 1;
   generation of [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control) criterion 3; 5.73 TWh pumping; E-Control 2025), for HY's
   capacity, generation and pumping checks and for the reported monthly profile and reservoir filling
   of every 3H run. Dispatch, cycling and the monthly
   profile are judged at 3H only. [I] [V]

**Rationale and sources.** EAG § 4 (4) (BGBl. I 150/2021 idF 47/2026, RIS, retrieved
2026-10-22): "ausgehend von der Produktion im Jahr 2020 ist die jährliche Stromerzeugung aus
erneuerbaren Quellen bis zum Jahr 2030 mengenwirksam um 27 TWh zu steigern. Davon sollen …
5 TWh auf Wasserkraft … entfallen"; the law names no generation basis. Statistik Austria's
Energiebilanz books hydro without generation from pumped water (Standarddokumentation
Energiebilanzen; 2020: 42.0 TWh, 2024: 45.7 TWh), hence 47 TWh. E-Control's
EAG-Monitoringbericht 2025 monitors the E-Control gross generation including pumped-water
generation against 2020 (45.4 TWh, +3.97 TWh by 2024), which would read as 50.4 TWh; RG
records it as the alternative reading. The expression is η-weighted and uses the Statistik
Austria basis, not the E-Control monitoring reading.

**Depends on.** [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control), [F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000); [F-RG-02](../FEATURE-MAP.md#f-rg-02) (mechanism).

**External dependencies and stakeholders.** BMK (EAG), Statistik Austria, E-Control
(EAG-Monitoring).

**Benefit / effort.** High: the EAG § 4 (4) hydro floor is evaluated on the legal generation basis. Medium: the expression, its alignment with the constraint and the mapping to the reference categories.

### F-HY-10-REQ-02 — Pumping full-load hours plausible against the E-Control history

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT (EU where data exist) | MUST | [M] [I] [V] | [F-HY-10](../FEATURE-MAP.md#f-hy-10), [F-HY-01](../FEATURE-MAP.md#f-hy-01), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM stakeholder, I want the pumped-storage plants of a scenario to pump
about as many hours a year as the real plants do, so that storage flexibility against gas-fired
power and batteries is not overstated by pumping that no lower basin could supply.

**Description.** The model has no lower-basin store: a pumped-storage plant is one upper store
between a pump and a turbine, and net pumping is bounded by pump capacity, the free upper
volume, the yearly cycle and the regional lower-basin limit of [F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping). In reality the
lower basin and the river supply bound the pumped volume, which shows in the E-Control history
as a stable band of pump full-load hours. Because those physical limits do not change with the
scenario, every planning horizon must show Austrian pump full-load hours inside the historical
band of E-Control; a run outside the band is a finding of the validation suite ([F-VC-05](../FEATURE-MAP.md#f-vc-05)),
judged at 3H. A lower-basin store per plant is a candidate, not a requirement.

**Acceptance criteria.**
1. For every planning horizon the Austrian pump full-load hours (pumping consumption over
   pump capacity, electric side) lie inside the band of the E-Control years 2013–2025
   (pumping consumption 4.3–6.5 TWh/a on 4.2–5.0 GW of Pumpleistung, `BStGes-JR1_Bilanz`
   sheet `Erz`, `BeStGes-JR_KWEPL`; 2025: 5,725 GWh on 5,035 MW = 1,137 h), with the tolerance
   set by VC before looking; a run outside the band is reported as a finding, not re-tuned
   (§9.4). [V]
2. The check runs on every 3H run as part of the validation suite and reports pumping
   consumption, pump capacity and full-load hours per horizon next to the E-Control band
   (hand-over to [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05)). [M]
3. Outside Austria the same check runs per country where ENTSO-E generation per type (B10,
   Hydro Pumped Storage) gives a history; countries without data are listed as unchecked. [V]
4. New pumped-storage projects ([F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)) enter the band with their own pump capacity;
   the band is on full-load hours, not on volume, so project additions do not fail it. [I]

**Rationale and sources.** E-Control pumping consumption 2013–2025: 5.37, 5.47, 4.91, 4.34,
5.55, 5.02, 4.83, 4.78, 5.42, 6.45, 5.50, 5.21, 5.73 TWh (`BStGes-JR1_Bilanz.xlsx`, Datenstand
May 2026, retrieved 2026-10-22); Pumpleistung 4,192 MW (2020), 4,520 MW (2024), 5,035 MW
(2025) (`BeStGes-JR_KWEPL.xlsx`). The validation band is chosen over lower-basin stores,
whose complexity is not justified by the benefit. Montanuniversität Leoben (MUL) has modelled
the Austrian lower basins in PyPSA; the publication is not yet available and is the intended
basis of the lower-basin candidate.

**Depends on.** [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components), [F-HY-01-REQ-04](#f-hy-01-req-04--storage-operation-conventions); [F-VC-05](../FEATURE-MAP.md#f-vc-05).

**External dependencies and stakeholders.** E-Control, ENTSO-E Transparency Platform.

**Benefit / effort.** Medium: makes Austrian pumping plausible against history. Low: one check on existing results.

## Relevant related domains and requirements

| Item | Owner | HY role |
|---|---|---|
| Shared Anlagenregister retrieval and aggregation, the powerplantmatching pipeline, the single curated correction step and the capacity threshold | PP §4.5 ([F-PP-01](../FEATURE-MAP.md#f-pp-01), [F-PP-03](../FEATURE-MAP.md#f-pp-03), [F-PP-04](../FEATURE-MAP.md#f-pp-04)) | HY owns hydropower plants of every class, including their curated corrections, register small hydro and residual plants ([F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order)); PP does not specify hydro rows |
| Traction-grid plants outside the 50 Hz fleet: the rule by grid fed, the grid marking of every plant of a traction-grid operator and the fleet test | PP §4.5 ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)) | applies the rule to the hydro inflow targets and the EAG floor expression ([F-HY-04-REQ-04](#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)) |
| Rail demand, its traction/public-grid boundary and the matching of excluded traction generation with rail demand | TR §4.9 ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)) | keeps the plant scope unchanged ([F-HY-04-REQ-04](#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)) |
| Electricity base-load interface, not a competing rail total | ED §4.6 ([F-ED-01](../FEATURE-MAP.md#f-ed-01)) | none |
| KLIEN data preparation for every technology field | RE §4.3 ([F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data)) | reads the KLIEN data; specifies the hydro corridor ([F-HY-08-REQ-01](#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor)) |
| Corridor register: hydro corridors are its `capacity` rows | SC §4.18 ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)) | the corridor writer of [F-HY-03-REQ-01](#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon) produces the register format ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register) criterion 1; no transitional reader exists) |
| Projects register: hydro projects are its non-grid rows, FID projects become vintages through SC's generic step ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 2) | SC §4.18 ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)) | names the project sources and classes ([F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)) |
| A project commissioned by the base year is brownfield and appears in the fleet, not in the register | SC §4.18 ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register) criterion 6) | applies it to Austrian storage hydro projects ([F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)) |
| Existing capacity of every extendable brownfield component carries no annuity in the objective | SC §4.18 ([F-SC-07-REQ-01](solve-constraints.md#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective)) | hydro is the largest case ([F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention)) |
| PEMMDB fleet from the first TYNDP year, inflow energy, bands and class shares for the non-AT nodes, the Kosovo joint band and the TYNDP data licence | OT §4.17 ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) | states the fleet, energy and electric-side requirements for hydro ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year), [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor), [F-HY-03-REQ-01](#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon)); the non-AT inflow energy comes from PEMMDB |
| Base-year fleet outside Austria, hydro included, is powerplantmatching (hydro volumes from `hydro_capacities.csv`); PEMMDB from the first TYNDP year | PP §4.5; OT §4.17 ([F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)) | states the hydro classes and the electric-side sizing of that fleet ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)) |
| EAG § 4 (4) hydro floor mechanism, its level, on/off and the dry-year slack with reported shortfall | RG §4.15 ([F-RG-02](../FEATURE-MAP.md#f-rg-02)) | supplies the natural-inflow expression ([F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories)) |
| Weather year of a run, the 2025 base-year weather and the 2025 cutout | SP §4.1 ([F-SP-05](../FEATURE-MAP.md#f-sp-05)); DA §5 (2025 cutout, [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)); VC §9 ([F-VC-07](../FEATURE-MAP.md#f-vc-07)) | delivers the inflow for any E-Control year ([F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000)) and the validation categories ([F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) criterion 3, [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history)) |
| Default tolerances and report for the pumping and reservoir-filling plausibility checks | VC §9 ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) | owns the checks ([F-HY-01-REQ-04](#f-hy-01-req-04--storage-operation-conventions), [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history)) |
| Run-of-river peak redistribution conserves the inflow energy at uneven snapshot weightings | SP §4.1 ([F-SP-10-REQ-01](spatial-temporal-resolution.md#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer)) | relies on it ([F-HY-01-REQ-01](#f-hy-01-req-01--energy-conservation-across-resolutions-and-loud-failure-on-missing-data), [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff)) |
| Weather-year, climate-pathway and project-timing sensitivity runs; horizons other than 2025/2030/2040/2050 | SN §6 ([F-SN-03](../FEATURE-MAP.md#f-sn-03)); SP §4.1 ([F-SP-11](../FEATURE-MAP.md#f-sp-11)) | supplies the hydro inputs of these runs |
| PHS, reservoir and run-of-river cost entries | TC §4.16 | only cites them |
| Eurostat and EIA hydro series, licences and Zenodo mirrors of E-Control (23317721) and KLIEN (22671604); pinning of datasets ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | DA §5 | uses the series as check of [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor); pins its datasets ([F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data)) |
| Statistics store and hydro tests | WF §7.5; EQ §11 | specifies hydro quantities per class ([F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories)) |

## Non-goals

- **Reservoir operating rules beyond cyclic stores** (minimum levels, rule curves,
  end-of-year targets, ice, winter-only pumping). Reason: operation is cost-optimal;
  plausibility is the HY validation check of [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) at 3H.
- **Plant retirement and refurbishment cost.** Reason: Austrian hydro plants do not retire and
  refurbishment is not modelled, because Austrian plants are refurbished, not
  abandoned, and KLIEN's upgrade potential enters through the corridor; outside Austria the
  fleet follows PEMMDB from the first TYNDP year ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)).
- **Cross-border inflow cascades** (Inn and Danube continuity across the German border, Drau
  into Slovenia, catchments abroad). Reason: each node's inflow is a given energy; river
  continuity is hydraulic detail outside `SPECIFICATION.md` §1.3.
- **Ecological flow and hydropeaking** (Restwasser, Schwall-Sunk). Reason: all calibration
  targets are grid-injected energy; losses before the grid injection are outside the model
  boundary. KLIEN excludes Restwasser-, Schwall- and Staustrecken from the potential without
  quantifying a loss; the BOKU/AIT RestStrom study (2026-06-23, for BMLUK and Oesterreichs
  Energie) estimates −3 to −7 % (1.2–2.6 TWh/a of 39.5 TWh/a) for full Restwasser
  implementation; the NGP 2021 deadline is 2027-12-22. A future statistic will show the effect
  in the E-Control year factors.
- **Hydraulic and water-management feasibility** of plants and cascades. Reason: outside
  `SPECIFICATION.md` §1.3.
- **Plant-level fleet outside Austria.** Reason: national totals per class come from
  powerplantmatching in the base year and from PEMMDB from the first TYNDP year
  ([F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year)); which plant carries them is not calibrated (§9 non-goal).
- **A base year other than 2025.** Reason: the Austrian fleet, inflow and validation are
  calibrated to 2025; the weather year varies, the base year does not.

## Known shortcomings

- **Lower-basin data missing.** Until lower-basin volume and head are sourced per plant, every
  Austrian pumped-storage plant contributes pump capacity × window length, so the regional
  lower-basin limit does not bind and pumping is bounded only by the pump capacity
  ([F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping) criterion 3). The research checks of [F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping) remove it.
- **Oberaudorf-Ebbs share assumed.** The Austrian share of 0.5 is an assumption; a different
  treaty split moves up to 30 MW and 134 GWh/a between Austria and Germany
  ([F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares)). Confirming the split under the 1950 agreement removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Regional weather-year factors (per Bundesland or river basin) instead of one national factor per class, so that regional droughts such as east Austria 2022 are not averaged away | §3 completeness check, 2026-10-22 | HY ([F-HY-07](../FEATURE-MAP.md#f-hy-07)) |
| Climate change on the existing fleet's inflow (KLIEN `mocc` / `stcc` effect on `E_current`, not only on the corridor) as a sensitivity | [F-HY-08-REQ-02](#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor); `klien_potentials 2026-v3` | HY / SN |
| Retire the KLIEN residual plants once the > 10 MW register reconciliation names the missing real plants | [F-HY-04-REQ-03](#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device) (residual plants kept, flagged) | HY ([F-HY-04](../FEATURE-MAP.md#f-hy-04)) |
| Upstream-catchment inflow profile for Danube regions instead of the region's own runoff | — | HY ([F-HY-02](../FEATURE-MAP.md#f-hy-02)) |
| Lower-basin store per pumped-storage plant (volume from operator data) so that pumping is bounded physically instead of by the full-load-hour band of [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) | Not chosen: complexity not justified by the benefit; MUL lower-basin study in PyPSA, unpublished | HY ([F-HY-01](../FEATURE-MAP.md#f-hy-01)) |
| Regional reference for Austrian reservoir energy (operator data for Ill/Kops/Lünersee, Kaprun) to validate the regional split | — | VC |
| Calibration of hydropower production outside Austria to the generation ENTSO-E publishes per country and type, or to another European source such as Eurostat, instead of the PEMMDB inflow level | PEMMDB deviates from national statistics by −20 to −25 % (Germany) and +15 to +22 % (Norway) | HY ([F-HY-02](../FEATURE-MAP.md#f-hy-02)) |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| E-Control, Bestandsstatistik (`BeStGes-{year}_KW2EPLTyp.xlsx`, dataset `e-control`): installed capacity per class (Laufkraftwerke, Speicherkraftwerke ohne Pumpspeicher, Pumpspeicher) and the ≤ 10 MW classes; plants feeding the public grid | [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components), [F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order), [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | 2026-10-22 |
| E-Control, Betriebsstatistik Jahresreihe (`BStGes-JR1_Bilanz.xlsx`, sheet `Erz`; `BeStGes-JR_KWEPL.xlsx`, sheet `Leistung`; Datenstand May 2026): annual generation per class since 2000, pumped-water generation, pumping consumption, year-end capacities | [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components), [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control), [F-HY-07-REQ-01](#f-hy-07-req-01--weather-year-scaling-for-any-e-control-year-since-2000), [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories), [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) | 2026-10-22 |
| E-Control, monthly series `MoMeGes_Bilanz_{year}.xlsx` (Laufkraft, Speicher, pumping per month) | [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff) | 2026-10-22 |
| E-Control, EAG-Monitoringbericht 2025 | [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | — |
| E-Control, Anlagenregister (dataset `anlagenregister`, [F-PP-01](../FEATURE-MAP.md#f-pp-01)): small hydro ≤ 10 MW per postal code | [F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) | — |
| GeoNames postal codes (dataset `geonames-postal-codes-at`): postal-code centroids | [F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) | — |
| Klima- und Energiefonds (KLIEN), *Erneuerbare Energiepotenziale in Österreich 2030/2040*, Langfassung (2026-03-25), ch. 4 / §4.3 hydro catchments, and the GTIF catchment file (dataset `klien_potentials 2026-v3`): `E_current`, `C_current`, realisable additions per climate pathway and ambition for 2040 and 2070 | [F-HY-02-REQ-02](#f-hy-02-req-02--austrian-inflow-energy-per-region-and-class-from-klien-and-e-control), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order), [F-HY-04-REQ-03](#f-hy-04-req-03--klien-residual-plants-as-a-flagged-calibration-device), [F-HY-08-REQ-01](#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor), [F-HY-08-REQ-02](#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor) | 2026-10-22 |
| Chimani et al. 2016, ÖKS15 climate scenarios for Austria | [F-HY-08-REQ-02](#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor) | — |
| powerplantmatching (dataset `powerplants 0.8.1`) and the six curated files of `data/pypsa-at/` | [F-HY-01-REQ-02](#f-hy-01-req-02--three-plant-classes-with-explicit-components), [F-HY-01-REQ-03](#f-hy-01-req-03--electric-side-sizing-convention), [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year), [F-HY-04-REQ-01](#f-hy-04-req-01--traceable-fleet-curation-and-pinned-data), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order) | — |
| Operator sources: Verbund, TIWAG, illwerke vkw, KELAG, Salzburg AG, EVN, Energie AG, ÖBB-Infrastruktur plant pages, annual reports and press conferences | [F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping), [F-HY-04-REQ-02](#f-hy-04-req-02--austrian-fleet-composition-and-provenance-order), [F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps) | 2026-10-22 |
| UVP / permitting notices (BMK, Landesregierungen) | [F-HY-09-REQ-01](#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps) | — |
| Verbund, *Die Wasserkraftwerke am Inn* (January 2026), https://power.verbund.com/media/kwao5nyg/die-wasserkraftwerke-am-inn.pdf: Oberaudorf-Ebbs 60 MW / 268 GWh/a, built 1988–1992 by ÖBK, ÖBK founded on the Austrian–Bavarian government agreement of 1950, border plants 100 % owned by ÖBK and Donaukraftwerk Jochenstein AG | [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares) | 2026-12-10 |
| Austrian–German treaties on the Inn and Danube border plants (Jochenstein treaty of 1952-02-13 Art. 14 (1); ÖBK founding agreement 1950) and Donaukraftwerk Jochenstein AG plant data | [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares) | 2026-10-22 |
| ÖBB-Infrastruktur, Geschäftsbericht 2025, Zahlen Daten Fakten 2026 and traction-current overview | [F-HY-04-REQ-04](#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance) | 2026-10-22 |
| ENTSO-E, TYNDP 2026 PEMMDB and hydro inflow files (PECD 4.2): turbine, pump and volume per class and market node, capacity bands per horizon, inflow energy per class | [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year), [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor), [F-HY-03-REQ-01](#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon) | — |
| Eurostat `nrg_bal_peh` (gross electricity production, RA100 Hydro, generation from pumped water excluded; same series as the `eurostat_balances` dataset) | [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor) | 2026-10-23 |
| EIA, net hydro generation (`data/eia_hydro_annual_generation.csv`) for Switzerland and Great Britain after 2019 | [F-HY-02-REQ-03](#f-hy-02-req-03--inflow-energy-outside-austria-from-the-pemmdb-mean-and-a-year-factor) | — |
| Eurostat `nrg_inf_epc` (net maximum electrical capacity, RA110, RA120, RA130) | [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) | 2026-10-23 |
| Austria-Forum, *Österreichisch-Bayerische Kraftwerke*, https://austria-forum.org/af/AustriaWiki/%C3%96sterreichisch-Bayerische_Kraftwerke: ÖBK wholly owned by VERBUND AG since April 2013 | [F-HY-05-REQ-01](#f-hy-05-req-01--border-plants-at-treaty-shares) | 2026-12-10 |
| PyPSA-Eur, `data/hydro_capacities.csv` (store volumes of the non-AT base-year fleet) | [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) | — |
| BFE, Swiss electricity statistics | [F-HY-01-REQ-05](#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) | — |
| Runoff of the atlite cutout of the weather year (`renewable.hydro.cutout`; ERA5 today) | [F-HY-02-REQ-01](#f-hy-02-req-01--inflow-profile-shape-from-the-weather-years-runoff) | — |
| ENTSO-E Transparency Platform: reservoir filling and generation per type (B10, Hydro Pumped Storage) | [F-HY-01-REQ-04](#f-hy-01-req-04--storage-operation-conventions), [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) | — |
| Statistik Austria, Energiebilanz (Standarddokumentation Energiebilanzen; data 1970–2024): hydro without generation from pumped water | [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | 2026-10-22 |
| RIS, EAG § 4 (BGBl. I 150/2021 idF 47/2026): +5 TWh hydro target against 2020 | [F-HY-10-REQ-01](#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | 2026-10-22 |
| Montanuniversität Leoben, lower-basin study in PyPSA (unpublished) | [F-HY-01-REQ-06](#f-hy-01-req-06--regional-lower-basin-limit-on-net-pumping), [F-HY-10-REQ-02](#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history) | — |
| BOKU / AIT, RestStrom study (2026-06-23, for BMLUK and Oesterreichs Energie) | Non-goal "Ecological flow and hydropeaking" | — |
