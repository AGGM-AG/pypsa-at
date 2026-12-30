# §4.10 Gas grid

## Requirements index

| ID | Description |
|---|---|
| [F-GG-01-REQ-01](#f-gg-01-req-01--austrian-refinements-do-not-distort-the-european-results) | Austrian refinements are compared with runs without them; European results stay plausible. |
| [F-GG-01-REQ-02](#f-gg-01-req-02--gas-features-are-toggleable-and-robust-across-resolutions-and-scopes) | Every gas feature has a switch and works at every resolution and scope. |
| [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria) | The Austrian grid is AGGM's, strand by strand, with no region cut off by a data gap. |
| [F-GG-01-REQ-04](#f-gg-01-req-04--gaseous-carriers-are-counted-in-lower-heating-value) | Every gas quantity is in lower heating value; each source on gross calorific value is converted with a stated factor. |
| [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year) | No new methane pipelines and no growth beyond known projects up to the last restricted year (default 2040). |
| [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects) | Committed pipeline, storage and LNG projects enter in their commissioning horizon. |
| [F-GG-04-REQ-01](#f-gg-04-req-01--blocking-russian-gas-imports) | Russian pipeline gas is blocked on every route that carried it; residuals are sourced. |
| [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route) | Supply is split into LNG, pipeline and production, with prices and routes as sensitivities; gas imports deliver constant power. |
| [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) | Every production site delivers a flat band within a sourced annual cap: Eurostat base year, constant for Austria, the path of the pinned TYNDP edition elsewhere. |
| [F-GG-05-REQ-03](#f-gg-05-req-03--pipeline-entries-exist-only-at-the-edge-of-the-modelled-area) | Pipeline entries exist only for countries outside the model, at ENTSOG capacity; Norwegian gas flows through the network. |
| [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node) | Working gas volumes (no cushion gas) are fixed per site and placed at the grid connection node. |
| [F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy) | Gas transport uses compression energy in the right carrier; transmission compressors have no separate cost. |
| [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow) | Austrian corridors respect their directional capacity up to the last restricted year; after it, reversal is a costed option. |
| [F-GG-08-REQ-02](#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity) | Hydrogen retrofits give up methane capacity on the same pipe, from 2030, at ratio 0.6. |
| [F-GG-09-REQ-01](#f-gg-09-req-01--low-pressure-methane-distribution-grid) | A low-pressure link per region covers the peak demand of the low-pressure bus; biomethane enters there, and feeding back needs a compressor. |
| [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) | Distribution grid costs are a separate item at the ONE100 level, paid by the consumers of the pressure levels they use. |
| [F-GG-09-REQ-03](#f-gg-09-req-03--distribution-grid-vintages-and-decommissioning) | The low-pressure link has regional vintages; at their end of life the optimiser decides between decommissioning and reinvestment. |
| [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates) | Corridor lengths and line shapes follow the routed SciGRID_gas pipelines, checked against the ENTSOG/GIE map; gas buses sit at the electricity bus locations. |
| [F-GG-10-REQ-02](#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline) | Every methane, hydrogen and CO2 pipeline between two nodes, existing, project or candidate, has one length. |
| [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs) | Austrian pipelines enter at their build year and never retire by age; costs follow technology data, expansion projects carry KNEP or LFiP costs. |
| [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) | European cross-border capacities follow ENTSOG per direction, with one corridor per pair of connected regions outside Austria; Austrian borders are validated against ENTSOG. |
| [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) | Storage has injection and withdrawal limits (AGGM for Austria, AGSI elsewhere). |
| [F-GG-14-REQ-01](#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve) | Filling obligations and the strategic reserve can be switched on. |
| [F-GG-16-REQ-01](#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output) | Flows per border point and the transit share are reported and stay within technical capacities. |
| [F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) | Regions without a gas grid have no gas demand, no gas consumers and no methane production; NUTS2 totals are preserved and LPG is not modelled. |

## Introduction

AGGM uses PyPSA-AT to answer questions about the Austrian methane and hydrogen infrastructure
until 2050: how much transport and storage capacity Austria needs, how dependent it is on
imports and on which routes, how secure its supply is, which role the storage sites play, and
when and where methane pipelines should be repurposed for hydrogen (`SPECIFICATION.md` §2.2).
These questions need a methane grid that behaves like the real Austrian grid: directional
cross-border capacities, storage at the right place with the right size, supply split by
source, and a repurposing logic that never lets a pipe carry full methane and hydrogen
capacity at the same time.

Upstream PyPSA-Eur builds the European gas grid from SciGRID_gas. At NUTS3 resolution the
Austrian capacities are not realistic, every pipe becomes bidirectional and symmetric, storage
is freely extendable, and gas supply is one generator per entry node. PyPSA-DE switches the
gas network off. PyPSA-AT therefore replaces the Austrian part of the grid with AGGM expert
data, freezes the Austrian grid up to a last restricted year, couples hydrogen retrofits to it,
fixes storage volumes, blocks Russian routes and splits supply by source.

Austria is always solved inside the European system. The Austrian refinements must not distort
the European results, and European data improvements (ENTSOG capacities) stay
generic so they can go upstream. What is AT-specific: the AGGM corridors, directional limits,
frozen grid and storage data for Austria. What stays upstream: the European topology, the
retrofit mechanism and the pipeline cost data. The Austrian distribution grid costs are
AT-specific, because they dominate methane grid costs ([F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation)).

Despite its name, the domain covers the whole fossil methane chain up to the consumer: transport,
storage and supply from imports, LNG and domestic production. Biomass conversion to gas and
hydrogen (biogas upgrading, BioSNG, bio-H2) belongs to the Biomass domain (§4.12) and synthetic
methane to the Synthetic fuels domain (§4.13); this domain owns the injection of biomethane
into the gas grid. The domain also
owns the compression energy of gas transport ([F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy)). The own use of refineries, oil and gas
extraction and gas storage facilities is not modelled; comparisons subtract it from the
reference ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)). Power-plant own use
belongs to the Power plant fleet domain (§4.5).

The domain must support these sensitivities:

- gas fuel price, price factor and availability per route, including variants of the Russian block;
- storage size;
- pipeline capacity and timing of repurposing (last restricted year, retrofit start, known projects);
- weather year (cold winter, dunkelflaute);
- demand drivers on the grid: industrial demand paths and the speed of heat electrification.

## Non-functional Requirements

### F-GG-01-REQ-01 — Austrian refinements do not distort the European results

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [M] [I] | [F-GG-01](../FEATURE-MAP.md#f-gg-01), [F-GG-08](../FEATURE-MAP.md#f-gg-08), [F-GG-10](../FEATURE-MAP.md#f-gg-10), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM stakeholder (management), I want to know that the Austrian gas grid
refinements change Austrian results for the right reasons and leave the European picture
plausible, so that I can trust conclusions on transit and import dependence.

**Description.**
A run with all Austrian gas refinements is compared with a run without them. Where the two
differ, single refinements are compared one by one. Differences in European gas prices, flows
and pipeline decisions are explained by the refinements, not by artefacts at the border. The
European grid itself is checked against ENTSOG data before it is used as the reference. The
check runs during backtesting, close to the first stable release, and belongs to the validation
step of §9.

A large effect on Europe is not a defect in itself. Austria is a transit hub, so a more realistic
Austrian grid is expected to change European flows, and a result that differs from upstream is
not wrong for that reason. The default is therefore to document an effect and keep the
refinement; only an artefact, a difference with no physical or data reason, is fixed.

**Acceptance criteria.**
1. Before the first stable release, a run with all Austrian gas refinements and a run without
   them exist for every horizon. Where they differ above the tolerance, a run
   without the single refinement shows its share. [M]
2. The comparison reports per horizon: gas prices at Austrian and neighbouring buses, Austrian
   transit share, flows on every Austrian border, use of Austrian storage by neighbouring
   countries, and pipeline build and retrofit decisions. [M]
3. Each difference above the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) is classified as a legitimate effect or an artefact.
   Legitimate effects are documented with their cause and the refinement is kept. Artefacts are
   fixed at their cause, preferably by aligning the European side ([F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog)); until then the
   documentation lists them as a known limitation. [I]

**Depends on.** [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog); [F-GG-16-REQ-01](#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output); [F-VC-03](../FEATURE-MAP.md#f-vc-03); [F-VC-05](../FEATURE-MAP.md#f-vc-05) (§9 Validation and calibration,
backtesting).

**External dependencies and stakeholders.** ENTSOG (Transparency Platform), AGGM (market-area
data), E-Control statistics.

**Benefit / effort.** Medium: it makes the European side of the gas results checkable and separates artefacts from real effects of the Austrian refinements. High: paired runs per horizon, single-refinement runs where needed and the classification of every difference, in unknown number.

### F-GG-01-REQ-02 — Gas features are toggleable and robust across resolutions and scopes

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-GG-01](../FEATURE-MAP.md#f-gg-01)…[F-GG-06](../FEATURE-MAP.md#f-gg-06) |

**User story.** As an AGGM modeller, I want each gas feature to switch on and off on its own and
to work at every supported resolution and country scope, so that I can run sensitivities and
small test runs without crashes or silent skips.

**Description.**
Each gas feature can be switched off without breaking the others. It works the same way at AT10
and AT35, with any supported German resolution and with a reduced country list. A setting that
the feature cannot honour stops the run with a clear message instead of being skipped.

**Acceptance criteria.**
1. Each gas feature of this section has its own switch, and every combination of switches used
   in the scenario set runs. [T]
2. Switching on gas compression losses does not crash the supply split. [T]
3. The storage override works for any country list and any run name. [T]
4. Changing a gas setting re-runs the affected steps. [T]
5. The gas tests check the intended behaviour (directional capacity, positive lengths, retrofit
   coupling, block completeness, residual at most the unblocked capacity), not the current values. [T]
6. The documentation of the gas grid, the Russian block and the storage states the same regions,
   values and horizons as the data and the model. [I]

**Rationale and sources.** `CLAUDE.md`
(pypsa-at) requires a switch per feature section.

**Depends on.** [F-WF-02](../FEATURE-MAP.md#f-wf-02) (configuration contract).

**Benefit / effort.** Medium: it removes silent skips and crashes that give wrong storage or no result in non-default sensitivity runs. Medium: several defect fixes plus tests across resolutions, country scopes and switch combinations.

## Functional Requirements

### F-GG-01-REQ-03 — AGGM brownfield transport corridors for Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-GG-01](../FEATURE-MAP.md#f-gg-01), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM modeller, I want the Austrian methane transport grid to be AGGM's
grid at NUTS3, so that Austrian transport, transit and repurposing results rest on real
capacities instead of a coarse approximation.

**Description.**
All Austrian internal and cross-border corridors and their capacities come from AGGM. Large
pipelines with several strands (TAG, WAG) keep one link per strand, so that each strand can be
retrofitted on its own. Every Austrian region with gas demand is connected to the grid.
Regions without a gas grid have no gas demand ([F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid)).

**Acceptance criteria.**
1. Every Austrian corridor in the model equals an AGGM corridor, and no SciGRID corridor
   touching Austria remains. [T]
2. Parallel strands of one pipeline appear as separate strands with their own capacity. [T]
3. Every Austrian region with a gas load is connected by at least one corridor with positive
   capacity. [T]
4. The Austrian entry and exit capacity per border in the base year matches AGGM's figures
   within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
5. Austrian corridor data is maintained at NUTS3 only; the NUTS2 network is derived from it and
   reproduces the NUTS3 capacities per direction between the merged regions. [T]
6. A data test rejects corridors without a positive capacity and corridors whose buses do not
   exist in the model. [T]

**Rationale and sources.** The direction rows of a
corridor describe the same pipes, so there is one link per strand. Lungau and Osttirol have no
corridor; they have no public gas grid, which
[F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) handles. The NUTS3 file is the single source; AT10 is derived from it.

**Depends on.** [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) (known licence per source); [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow).

**External dependencies and stakeholders.** AGGM (gas data); Austrian TSOs and DSOs (connection
status of Lungau and Osttirol).

**Benefit / effort.** High: Austrian transport, transit and repurposing results rest on these capacities. Low: the strand-level NUTS3 data and the NUTS2 derivation exist; data tests and the base-year border check remain.

### F-GG-01-REQ-04 — Gaseous carriers are counted in lower heating value

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-GG-01](../FEATURE-MAP.md#f-gg-01), [F-H2-08](../FEATURE-MAP.md#f-h2-08), [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-VC-07](../FEATURE-MAP.md#f-vc-07) |

**User story.** As an AGGM modeller, I want one energy basis for every gas quantity, so that a
10 % error from mixed heating values cannot hide inside a tolerance.

**Description.** Every quantity of methane, biomethane and hydrogen in the model is energy in
lower heating value. Market and grid data are mostly in gross calorific value, about 10 % higher
for methane and 18 % for hydrogen. Every gas dataset the model reads or compares with states its
basis and, where it is gross calorific value, is converted with a stated factor: capacities,
flows, storage volumes and rates, production, demand and injection, from AGGM, ENTSOG, AGSI,
E-Control and Eurostat alike.

**Acceptance criteria.**
1. Every gas dataset in the dataset documentation names its heating-value basis and its
   conversion factor. [I]
2. One conversion factor per carrier is a configuration value, used by every conversion. [T]
3. A test converts a known gross-calorific quantity of each source and checks the model value. [T]
4. Every comparison with a gas reference states the basis of both sides. [I]

**Benefit / effort.** High: a mixed basis shifts every gas capacity, flow and volume by the size
of the check tolerance. Low: one factor per carrier and a documented basis per dataset.

### F-GG-02-REQ-01 — Frozen methane grid up to the last restricted year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-GG-02](../FEATURE-MAP.md#f-gg-02) |

**User story.** As an AGGM stakeholder (management), I want the methane grid fixed at today's
capacity plus known projects up to a last restricted year, so that results respect the regulated
planning framework and only show endogenous change where policy allows it.

**Description.**
Up to the last restricted year, no new methane pipelines are built in any modelled country and existing capacity grows only
through known projects ([F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects)). Capacity may shrink only through repurposing to hydrogen
([F-GG-08-REQ-02](#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity)). After the last restricted year the optimiser may build, repurpose and
reverse pipelines, at a cost. Transmission pipelines are never decommissioned. The last restricted year is the shared key of
[F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5.

**Acceptance criteria.**
1. Up to the last restricted year no methane pipeline is added endogenously in any country. [T]
2. Up to the last restricted year methane capacity per corridor equals its base-year capacity (AGGM in
   Austria, [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) elsewhere) plus known projects, minus hydrogen retrofits. [T]
3. The last restricted year can be varied per scenario ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5). [D]
4. After the last restricted year every change of methane capacity, including a reversal, has a
   cost. [T]

**Rationale and sources.** The default 2040 follows the regulatory planning
until 2040. Freezing the gas pipes would remove the retrofit
coupling, so they stay extendable within the target from 2030. The upstream
connectivity upgrade for isolated buses stays, whose candidates the freeze fixes at zero.

**Depends on.** [F-GG-08-REQ-02](#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity); [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects); [F-EQ-05](../FEATURE-MAP.md#f-eq-05) (upstream connectivity upgrade in the contract ledger).

**External dependencies and stakeholders.** AGGM (network planning); E-Control (KNEP approval).

**Benefit / effort.** High: without the freeze the optimiser changes the Austrian methane grid freely and moves capacity and repurposing results. Low: the freeze with retrofit coupling exists; the configurable year and the cost after it need tests.

### F-GG-03-REQ-01 — Known gas infrastructure projects

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-GG-03](../FEATURE-MAP.md#f-gg-03), [F-SC-06](../FEATURE-MAP.md#f-sc-06) |

**User story.** As an AGGM modeller, I want committed pipeline, storage and LNG projects to enter
the model in the horizon they are commissioned and planned projects to be candidates, so that near-term capacity follows the plans
instead of the optimiser.

**Description.**
Projects from LFiP, KNEP and the ENTSOG TYNDP are rows of the shared project register with their
status. The register and the way pipeline, storage and LNG projects enter the model are specified
in [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) and [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors). Up to the last restricted year, projects are the
only additions to the frozen methane grid ([F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year)).

**Acceptance criteria.**
1. Each gas project is held in the shared project register ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)). Austrian
   transmission projects take their cost from KNEP, distribution projects from LFiP. [I]
2. Cross-border projects touching Austria, Austrian storage projects and the LNG terminals of all
   modelled countries are covered. [I]

**Rationale and sources.** The projects sit in the shared project
register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) with gas pipelines, H2 pipelines, storage and LNG terminals. The European
brownfield update is not a project list and moves to [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog).

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors); [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year).

**External dependencies and stakeholders.** AGGM (LFiP, KNEP), E-Control (KNEP approval), ENTSOG
(TYNDP).

**Benefit / effort.** High: near-term Austrian pipeline, storage and LNG capacity follows the plans instead of the optimiser. Medium: collecting LFiP, KNEP and TYNDP gas projects into the shared register with status and costs.

### F-GG-04-REQ-01 — Blocking Russian gas imports

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] | [F-GG-04](../FEATURE-MAP.md#f-gg-04) |

**User story.** As an AGGM stakeholder (management), I want Russian pipeline gas blocked on every
route that carried it, with variants per route and year, so that import dependence and security
of supply are assessed for today's geopolitical situation.

**Description.**
Russian pipeline gas is blocked at every point where it enters the modelled area, from a start year
per route:

| Entry into | Route | Blocked from | Stays open |
|---|---|---|---|
| Finland, Estonia, Latvia, Lithuania | Russia, Belarus | 2025 | nothing |
| Poland | Belarus (Yamal), Ukraine | 2025 | nothing |
| Slovakia, Hungary (Bereg), Romania | Ukraine | 2025 | nothing |
| Bulgaria, Strandzha 2 (TurkStream) | Turkey | 2030 | nothing |
| Bulgaria, Strandzha | Turkey | not blocked | 118.1 GWh/d |
| Greece, Kipoi (TANAP/TAP, Azerbaijani gas) | Turkey | not blocked | 395 GWh/d |

The open capacities are gross calorific values of the ENTSOG System Capacity Map 2026; the model uses
4.4 GW and 14.8 GW in lower heating value ([F-GG-01-REQ-04](#f-gg-01-req-04--gaseous-carriers-are-counted-in-lower-heating-value)). TurkStream gas for Serbia
and Hungary passes Bulgaria and is blocked there. Nord Stream has no entry in the model. The routes,
years and end years are scenario parameters. This is the way to study long-lived, policy-driven
supply changes that span several years; short-lived outages are a non-goal.

**Acceptance criteria.**
1. Every entry from Ukraine into the EU is blocked from the start year, Beregdaróc into
   Hungary included: transit through Ukraine is zero. [T]
2. A completeness check fails if an entry of the table marked as blocked stays open. [T]
3. After the TurkStream block the Bulgarian entry from Turkey equals the capacity of Strandzha and is
   below the unblocked entry; the Greek entry holds the capacity of Kipoi. [T]
4. Start and end years per route can be varied per scenario; the defaults are 2025 for the
   Ukrainian route and 2030 for TurkStream. [T]

**Rationale and sources.** ENTSOG System Capacity Map 2026 (https://www.entsog.eu/sites/default/files/2026-03/System%20Capacity%20Map%202026%20-%20Capacities.xlsx, retrieved
2026-12-16): Strandzha 2 584.106 GWh/d, Strandzha 118.075 GWh/d from Turkey, Kipoi 395 GWh/d. The
702.2 GWh/d used as TANAP residual is the sum of the two Bulgarian points and raised the Bulgarian entry
from 17,205 MW to 29,258 MW; TANAP gas enters the EU in Greece. Regulation (EU) 2026/261 (in force since 2026-02-03) bans Russian pipeline gas in
steps until autumn 2027, long-term contracts last; 2030 is the first default horizon after the full ban.

**Depends on.** [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route). Research check: whether the
pipeline entry of Italy already contains TAP gas (Melendugno), which would count it twice, done before
implementation.

**External dependencies and stakeholders.** ENTSOG (capacity map); FGSZ (Hungarian flows); AGGM.

**Benefit / effort.** High: the open Hungarian entry and the TurkStream residual move import routes and volumes around Austria. Low: the completeness check, the corrected
capacities and the research check on TAP.

### F-GG-05-REQ-01 — Gas supply split by source and route

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-TC-04](../FEATURE-MAP.md#f-tc-04) |

**User story.** As an AGGM stakeholder (management), I want gas supply split into LNG, pipeline
imports and domestic production with their own prices and capacities, so that I can read import
dependence and LNG reliance from the results.

**Description.**
Supply at each entry is split by source: LNG, pipeline import and domestic production. Each has
its own capacity and price. The prices are flat in the MVP. LNG terminals, pipeline entries and, where
a scenario allows them, carbon-neutral methane imports give the model no flexibility: the optimiser chooses
one power level per entry and horizon, up to its capacity, and the entry delivers it in every snapshot, as the
hydrogen import bands do ([F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band)). The need for storage and other flexibility is therefore a
result of the model. LNG reaches Austria through the
terminals in Germany, Italy and Croatia, with terminal capacity per horizon. Each price is the gas
fuel price ([F-TC-09-REQ-01](technology-costs.md#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately)) times the factor of its source; the factors and the
availability per route are scenario parameters.

The split exists only where gas enters the European system. A bus holds no record of where its
gas came from, so LNG landed in Germany reaches Austria as a flow from Germany. Austrian supply is
therefore reported by entry route into Austria and by domestic production; the origin of the gas
beyond the Austrian border is not traced. The source mix (LNG, pipeline imports, production) is
reported at European level.

**Acceptance criteria.**
1. The LNG and pipeline import capacity per entry is unchanged by the split; domestic production
   is bounded by [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery). [T]
2. Each source has a documented price relative to the gas fuel price, with its source. [I]
3. Up to the last restricted year, LNG terminal capacity per horizon is taken from the
   project register for every terminal of the modelled countries; after it, terminal capacity is
   optimised freely together with the methane grid
   ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5). [T]
4. Results report Austrian gas supply by entry route into Austria and by domestic production,
   and the European supply by source, per horizon. [T]
5. Gas supply prices do not rise with the import level in the MVP; progressive import costs ([F-TC-04](../FEATURE-MAP.md#f-tc-04))
   are a candidate. [T]
6. Every gas import generator and import link delivers the same power in every snapshot of a horizon
   (relative deviation below 1e-6), at every temporal resolution. [T]

**Rationale and sources.** The split exists ([F-GG-05](../FEATURE-MAP.md#f-gg-05)); the cost factors in the configuration (LNG
1.2, pipeline 1.0, production 0.95) have no recorded source. Constant imports
are a deliberate choice: the optimiser knows every time step of the year in advance, while real market
participants do not and act less efficiently, so the optimisation systematically underestimates the need for
flexibility. Imports that cannot follow demand compensate for that.

**Depends on.** [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects); [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery); [F-TC-04](../FEATURE-MAP.md#f-tc-04). Research check: sourced price factors
of LNG, pipeline imports and domestic production relative to the gas fuel price, done before
implementation.

**External dependencies and stakeholders.** ENTSOG, GIE (LNG terminal data).

**Benefit / effort.** High: Austrian import dependence and LNG reliance are headline results of the domain. Medium: research on the price factors, LNG terminal capacity per horizon and reporting by entry route.

### F-GG-05-REQ-02 — Domestic gas production: sourced annual caps and flat delivery

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band) (precedent) |

**User story.** As an AGGM expert, I want every gas production site to deliver a flat band
bounded by the sourced annual production of its country, so that import dependence is not
understated and the flexibility the European system needs is not hidden in a production
generator that follows demand.

**Description.**
Gas production enters the model only through the production generators of the supply split
([F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route)). Their energy per country and horizon is a sourced annual cap, never the site
capacity times the hours of the year. The base year of every country is the natural gas primary
production of the Eurostat energy balances the workflow already retrieves (`nrg_bal_c`, item
PPRD, product G3000), converted from gross to net calorific value. For Austria the cap per
horizon is a configuration value, default the Eurostat base-year value held constant to 2050;
a small decline is possible and a scenario may override it. Depletion paths per field are a
scenario refinement, not a requirement. For every other country the cap per horizon follows the
national production path of the pinned TYNDP edition, scaled so that its base year matches Eurostat; Great
Britain, absent from Eurostat after 2020, takes the NSTA figure. National regulator forecasts
(Norwegian Offshore Directorate, EBN, Neptun Deep) are cross-checks only. The Global Energy
Monitor (GEM) data keep the site locations and split a country's cap among its sites in
proportion to the GEM capacity; the upstream fallback to 3 % of reserves bounds no energy any
more.

Each production site is an extendable generator without a capacity bound whose level the
optimiser chooses per horizon within the site's annual cap, and which then delivers that level
in every snapshot (`p_min_pu` = `p_max_pu` = 1), as the hydrogen import bands do
([F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band)). Flexibility comes from storage, not from the wells or from imports. The
optimiser may dispatch less than the cap, down to zero: a climate-neutral horizon without gas
production is a valid result, and no test asserts a dispatch level.

**Acceptance criteria.**
1. The annual energy cap of every country and horizon is a sourced input: the Eurostat base
   year (net calorific value), constant by default for Austria, the national
   production path of the pinned TYNDP edition scaled to the base year elsewhere, NSTA for Great Britain, with the
   sources in the configuration file; the sum of site capacities times hours is never the
   binding energy quantity. [T] [I]
2. The Austrian base-year cap lies within ±10 % of the E-Control value of 5.03 TWh for 2024
   (Versorgungssicherheitsbericht Gas 2025, p. 10), held as a hard-coded test value. [T]
3. The base-year cap of every other country equals its Eurostat value after the gross-to-net
   calorific conversion. [T]
4. The cap of a country is split among its production sites in proportion to their GEM
   capacity; the site caps sum to the country cap. [T]
5. No production generator has a capacity bound; the level the optimiser chooses times the
   hours of the year never exceeds the site's annual cap, enforced with the snapshot
   weightings. [T]
6. In every solved horizon, every production generator delivers the same power in every
   snapshot of the year (relative deviation below 1e-6). [T] [M]
7. The flat delivery holds at every temporal resolution the workflow supports. [T]
8. Results report Austrian and European production per horizon against the caps;
   the check of the Austrian base year against E-Control is criterion 2. [M]

**Rationale and sources.** The model produces 15.64 TWh/a in Austria in every horizon, three
times 2024. Cause: upstream `build_gas_input_locations.py` takes GEM production, then
design capacity, then 3 % of reserves; GEM has no production row for Austria, so the Matzen
reserves of 2014 (49,125 million m³) give 1,767 MWh/h, run at full load. The same fallback
hits every country without a GEM production row. E-Control, Versorgungssicherheitsbericht Gas
2025, p. 10: 5.03 TWh in 2024. Eurostat `nrg_bal_c` 2024, GWh gross calorific value: AT 5,362;
NO 1,281,993; RO 89,704; NL 83,383; PL 35,819; DE 35,405; IT 24,705; DK 17,021; HU 15,221;
HR 6,692; Norway is about 80 % of the modelled production. The flexibility problem of the
hydrogen import bands exists in gas production alike, so the same flat band applies. Eurostat
replaces a separate E-Control data file, which the repository does not hold, and E-Control stays
as the hard-coded test value.

**Depends on.** [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route); [F-VC-01](../FEATURE-MAP.md#f-vc-01).

**External dependencies and stakeholders.** Eurostat (energy balances, in the workflow);
ENTSOG (national production of the pinned TYNDP edition); NSTA (Great Britain); E-Control (test value); GEM
(site locations and split).

**Benefit / effort.** High: Austrian production is three times the real value today and hides imports and flexibility needs. Medium: Eurostat and TYNDP caps, the GEM split, the flat-band constraint and tests at every resolution.

### F-GG-05-REQ-03 — Pipeline entries exist only at the edge of the modelled area

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-GG-12](../FEATURE-MAP.md#f-gg-12) |

**User story.** As an AGGM stakeholder (management), I want gas to enter Europe where and in the amounts
the pipelines allow, so that import routes and the flows around Austria are credible.

**Description.** A pipeline import entry stands for a pipeline from a country outside the model: Algeria,
Libya, Turkey, Azerbaijan, Russia, Belarus and Ukraine. Its capacity comes from the ENTSOG System
Capacity Map 2026, converted to lower heating value ([F-GG-01-REQ-04](#f-gg-01-req-04--gaseous-carriers-are-counted-in-lower-heating-value)).

A route that is closed has no capacity, even if the map still lists it. This holds
for Tarifa, the pipeline from Algeria through Morocco, which has carried no gas to Spain since November 2021.

Norway is a modelled country. Its gas is produced in the Norwegian region within the annual cap of
[F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) and reaches the other countries only through the pipelines of the
modelled network, at their ENTSOG capacities. No import entry in Germany, Belgium, France, the
Netherlands, Denmark or Great Britain stands for Norwegian gas. LNG is traded worldwide and may land at
any terminal; only the terminal capacity limits it.

**Acceptance criteria.**
1. Every pipeline import entry belongs to a pipeline from a country outside the model and names its
   ENTSOG point. [T] [I]
2. The capacity of every entry equals the ENTSOG value in lower heating value, less the closed routes of
   the list in the configuration (default: Tarifa from Morocco) and less the blocks of
   [F-GG-04-REQ-01](#f-gg-04-req-01--blocking-russian-gas-imports). [T]
3. The pipelines from Norway to Germany, the Netherlands, Belgium, France, Great Britain and Denmark have
   their ENTSOG capacity, and no import entry duplicates them. [T]
4. LNG has no limit other than the terminal capacity. [T]

**Rationale and sources.** ENTSOG System Capacity Map 2026 (https://www.entsog.eu/sites/default/files/2026-03/System%20Capacity%20Map%202026%20-%20Capacities.xlsx,
retrieved 2026-12-16): Almería 337.1 GWh/d into Spain, and Tarifa, still listed with 442.9 GWh/d from Morocco although
Spain has exported gas to Morocco there since 2022 (Eurostat `nrg_te_gas`; closure:
https://www.cidob.org/en/publication/escalating-rivalry-between-algeria-and-morocco-closes-maghreb-europe-pipeline); Emden, Dornum, Zeebrugge,
Dunkerque, Easington, St. Fergus and the Danish North Sea entry from Norway. Algeria
delivered 95 TWh of pipeline gas to Spain in 2024 (Eurostat `nrg_ti_gas`).

**Depends on.** [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery); [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog).

**Benefit / effort.** High: import routes and volumes decide the flows around Austria. Medium: mapping
the ENTSOG points to entries and to the Norwegian pipelines.

### F-GG-06-REQ-01 — Fixed storage working volumes at the right node

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] [I] | [F-GG-06](../FEATURE-MAP.md#f-gg-06) |

**User story.** As an AGGM stakeholder (management), I want gas storage fixed to the real sites
and volumes and placed where it connects to the grid, so that storage roles and seasonal
balancing in the results are real.

**Description.**
Underground storage is geology-bound and regulated, so its working volume is fixed per region:
operator data for Austria, AGSI for most EU countries. Each site sits at the node through which
it physically feeds the grid, following one documented rule. GG owns the Austrian storage file: one row per site with region, site,
operator, working volume, the share per market area and horizon, and source. Storage grows only through
known projects, in every horizon ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5).

Large Austrian sites such as Haidach and 7Fields are marketed largely in Germany and are
physically connected to both the Austrian and the German grid through dedicated storage
pipelines. The model carries no dedicated pipeline, bus or link for these connections: the
working volume of such a site is split by the share marketed per market area, the Austrian share
sits at the Austrian connection node and the German share at the model node of the German
connection point. Transit through a store is impossible by construction, and the German use of
Austrian storage is neither blocked nor unlimited.

**Acceptance criteria.**
1. Austrian working volume per site matches the operator data, and the Austrian total is
   documented with its source. [V]
2. Every storage site is assigned to the node of its grid connection point, not of its
   geographic site. Haidach, 7Fields and Aigelsbrunn sit at AT311. Data, documentation and
   model agree on the node. [I]
3. A storage site the data source lists with a positive volume is not dropped without a stated
   reason. The Serbian storage (Banatski Dvor) is restored with its AGSI working volume. [T]
4. Every storage volume in the model is working gas volume and excludes cushion gas, in Austria
   and in Europe; the source of each volume states that it is working gas. [I] [V]
5. Storage volumes grow only through known projects, also after the last restricted year. [T]
6. A storage site with a physical connection to a neighbouring market area carries one
   documented volume share per connected market area and horizon in the storage file; the
   shares of a site sum to its operator working volume. The data needed are the list of sites
   connected to a neighbouring market area and the marketed share per site and horizon. [T] [I]
7. The foreign share of such a site is a store at the model node of the foreign connection
   point (for Haidach and 7Fields the German node of the Burghausen connection); no bus, link
   or pipeline is added for a storage connection. [T]
8. The gas working volume of a site shrinks when hydrogen storage is retrofitted there, by the
   storage retrofit ratio per site ([F-H2-08-REQ-02](h2.md#f-h2-08-req-02--repurposing-gas-storage-for-hydrogen)) and per region ([F-H2-08-REQ-01](h2.md#f-h2-08-req-01--underground-storage-sites-and-potentials)). [T]

**Rationale and sources.** The Haidach, 7Fields and Aigelsbrunn sites lie in
AT315 but may connect to the grid at AT311; the data has
AT315, the docs AT311. The Serbian 4.7 TWh store is dropped although labelled AGSI: the
data file sets its update value to 0, and the storage override removes every gas store without a
positive value. Banatski Dvor is Serbia's only storage, with 450 mcm working volume; AGSI data
show 5.06 TWh in storage on 1 November 2023 (Energy Community Secretariat, 2024 gas storage
report,
https://www.energy-community.org/dam/jcr:0184e45a-e114-4927-889d-0e84fc1dbfa6/ECS_2024_gas_storage_report_0524.pdf).
Cushion gas cannot be withdrawn without damaging the reservoir, so only working gas is usable
storage. The German use of Austrian storage may distort the model ([F-GG-01-REQ-01](#f-gg-01-req-01--austrian-refinements-do-not-distort-the-european-results)); splitting
the working volume by marketed share bounds it without a transit path through the store.
Dedicated storage links and buses are not used: they are a topology exception for single sites
and the dedicated pipelines are not modelled. The marketed share moves to the foreign node
instead.

**Depends on.** [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) (known licence per source); [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects); [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates).

**External dependencies and stakeholders.** RAG, SEFE, Uniper, OMV (operators); GIE AGSI.

**Benefit / effort.** High: storage volume and placement drive seasonal balancing, imports and the German use of Austrian storage. Medium: data on marketed shares per site, foreign-node stores, the Serbian fix and the retrofit shrink.

### F-GG-07-REQ-01 — Compression energy

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] [I] | [F-GG-07](../FEATURE-MAP.md#f-gg-07) |

**User story.** As an AGGM modeller, I want gas transport to use energy for compression, so that
transport and transit are not free and the energy for compression appears in the right
carrier.

**Description.**
Each methane pipeline consumes energy for compression, in proportion to its length and flow,
taken from gas or electricity in the shares of the compressor fleet. In the base year the fleet
is partly gas-driven and partly electric, with the split from AGGM data. No new gas-driven
compressors are built in Austria, only electric ones, so the gas-driven share fades out over the
horizons along an exogenous path, also from AGGM. One parameter set, holding the base-year split
and the projected split, applies to all gas pipelines in the model, Austrian and European, to
prevent distortions between regions. Compression electricity at Austrian buses counts as
Austrian consumption. Compressors of transmission pipelines get no separate cost: they are small next to the pipeline cost
per km, are built and decided independently, and have shorter lifetimes. Any compressor cost
stays inside the pipeline capital cost, which is identical for all generic pipelines; projects
carry their own cost ([F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects)).

**Acceptance criteria.**
1. Compression energy is proportional to pipeline length and flow, with a sourced value per
   length that replaces the 1 % placeholder. [I] [T]
2. The base-year split between gas-driven and electric compression comes from AGGM data
   and is configurable. [I]
3. The gas-driven share follows an exogenous, configurable fade-out per horizon from AGGM
   projections; in the myopic run each horizon uses its own share. [T]
4. One split and one fade-out path apply to every gas pipeline in the model, Austrian and
   European. [T]
5. No separate compressor cost component exists for transmission pipelines; the capital costs of generic (non-project)
   pipelines follow one source, Austrian and European. [T]
6. Compression electricity drawn at Austrian buses counts in the Austrian electricity balance. [T]

**Rationale and sources.** The 1 % methane loss is an educated guess to be replaced;
many Austrian compressors are gas-driven. In technology-data v0.14.0-2020-v2 (costs_2030.csv),
"CH4 (g) pipeline" costs 87.22 EUR/MW/km, a guesstimate from the Arab Gas Pipeline "presumed to
include booster station cost"; its electricity input of 1 % per 1000 km comes from the Danish
Energy Agency (one station per 100 km at 0.1 % each, electric compression). "H2 (g) pipeline"
explicitly includes compressor investment (European Hydrogen Backbone).

**Depends on.** [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates); §4.15 (EAG balance). Research check: compression energy per
length and flow, the base-year split between gas-driven and electric compression and its
fade-out per horizon, done before implementation.

**External dependencies and stakeholders.** AGGM (compressor fleet split and projection);
Austrian TSOs (compressor fleet).

**Benefit / effort.** Medium: about 1.5 to 2 TWh of compression electricity enters the Austrian balance, and gas transport is no longer free. Medium: research on energy per length and the compressor split, one parameter set for all pipelines and the accounting.

### F-GG-08-REQ-01 — Directional capacities and the cost of reversing flow

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-GG-08](../FEATURE-MAP.md#f-gg-08), [F-EG-10](../FEATURE-MAP.md#f-eg-10) |

**User story.** As an AGGM stakeholder (management), I want Austrian pipelines to carry gas
only in the directions and amounts their compressor stations allow, and a reversal to count as a
decision with a cost, so that transit and import routes in the results are physically possible.

**Description.**
Austrian corridors are symmetric, asymmetric or one-way, as AGGM's data says. The model never
lets a corridor carry more in a direction than AGGM states. Reversing or levelling out a corridor
is either impossible in a given horizon or a costed choice; it is never free. A reversal adapts
the compressor stations of an existing pipe, so it can never create more capacity than the pipe
carries in its main direction. Pairs of forward
and reverse legs stay a modelling device and never double the capacity or the cost.

**Acceptance criteria.**
1. In every horizon up to the last restricted year, the capacity in each direction of an Austrian
   corridor equals AGGM's directional capacity times the share of the physical pipe capacity that is
   not retrofitted to hydrogen. [T]
2. After the last restricted year, opening or widening the reverse direction of a corridor carries a
   cost and appears in the results as a decision. [T]
3. A corridor and its reverse leg are billed once. [T]
4. The capacity of a corridor in its reverse direction never exceeds the physical capacity of
   its pipes, which is the larger of its two AGGM directional capacities, minus any capacity
   retrofitted to hydrogen. [T]

**Rationale and sources.** Corridors are asymmetric or one-way, with one link per
strand. Reverse legs follow the forward leg from the retrofit start year (2030), on
the assumption that adapting compressor stations is cheap next to a retrofit;
the research check below finds that cost.

**Depends on.** [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria); [F-GG-08-REQ-02](#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity); [F-EG-10](../FEATURE-MAP.md#f-eg-10). Research check: the cost of
opening or widening the reverse direction of a corridor (compressor station adaptation),
done before implementation; the value goes into the AT cost file ([F-TC-01](../FEATURE-MAP.md#f-tc-01)).

**External dependencies and stakeholders.** AGGM (gas data, compressor stations); Austrian TSOs.

**Benefit / effort.** High: flows above the directional capacity distort Austrian transit and import routes. Medium: research on the reversal cost and a costed reverse option after the last restricted year.

### F-GG-08-REQ-02 — Hydrogen repurposing coupled to methane capacity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] [V] | [F-GG-02](../FEATURE-MAP.md#f-gg-02), [F-H2-03](../FEATURE-MAP.md#f-h2-03), [F-GG-08](../FEATURE-MAP.md#f-gg-08) |

**User story.** As an AGGM stakeholder (ÖNIP), I want methane pipelines to be repurposed for
hydrogen only by giving up methane capacity on the same pipe, so that the timing and location of
repurposing in the results are a real trade-off between the two gases.

**Description.**
From the retrofit start year, each methane pipeline may be repurposed for hydrogen. Methane
capacity plus hydrogen capacity divided by the retrofit ratio never exceeds the pipe's target
capacity, in the horizon of the retrofit and in every later horizon. The retrofit start year and
the ratio are scenario parameters.

A real pipe carries either methane or hydrogen. Each strand is its own link ([F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria)), so retrofits stay visible per strand. The
optional whole-pipe rounding and its re-solve are the Hydrogen domain's [F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions).

**Acceptance criteria.**
1. In every horizon and on every corridor, methane capacity plus hydrogen retrofit capacity
   divided by the retrofit ratio is at most the target capacity. [T]
2. Retrofits of earlier horizons reduce the methane capacity of later horizons. [T]
3. No retrofit is possible before the retrofit start year; the default is 2030. [T]
4. The retrofit ratio is stated with its source; the default is 0.6 MW of hydrogen per MW of
   methane. [I]
5. The retrofit potential of a corridor refers to its physical pipes, not to the sum of both
   flow directions. [T]
6. Austrian hydrogen capacity built by retrofit is compared with the AGGM H2 roadmap
   ([F-H2-03](../FEATURE-MAP.md#f-h2-03)). [V]

**Rationale and sources.** Retrofits start in 2030 against a fixed gas plus H2/0.6 target. The ratio 0.6 is the PyPSA-Eur default. Upstream fails to deduct
carried-over retrofits; the Austrian layer does it.

**Depends on.** [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates); [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow); [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year); §4.11 Hydrogen.

**External dependencies and stakeholders.** AGGM (H2 roadmap); ÖNIP; PyPSA-Eur (retrofit mechanism).

**Benefit / effort.** High: the timing and place of repurposing and the Austrian hydrogen grid depend on the coupling. Low: the coupling exists; the physical-pipe rule and the roadmap comparison remain.

### F-GG-09-REQ-01 — Low-pressure methane distribution grid

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-GG-09](../FEATURE-MAP.md#f-gg-09) |

**User story.** As an AGGM modeller, I want the Austrian low-pressure distribution grid to appear
in the model as its own asset between the transmission grid and the small consumers, so that its
capacity, costs and age can be attached to it.

**Description.**
Each Austrian region has a low-pressure gas bus. A low-pressure link connects the regional gas
bus with it and supplies the distribution grid. Decentral gas heating, i.e. gas boilers and micro-CHP
of households, services and small businesses, takes its gas from the low-pressure bus. All industry,
power plants and district heating plants take it from the regional gas bus. The optimiser must keep the capacity that the
consumers on the low-pressure bus need. Gas flows from high to low pressure without compression.
Feeding gas back from the low-pressure bus to the regional gas bus needs a compressor, which is its
own link with an investment cost and electricity use. Biomethane from upgrading enters at the
low-pressure bus; synthetic methane and BioSNG come from large plants and enter at the regional
gas bus. The costs of the low-pressure link are specified in [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation), its
vintages and decommissioning in [F-GG-09-REQ-03](#f-gg-09-req-03--distribution-grid-vintages-and-decommissioning).

**Acceptance criteria.**
1. Every Austrian region with a gas grid has a low-pressure bus, fed only by a low-pressure link
   from its regional gas bus and by biomethane upgrading plants; low-pressure consumers draw gas only from that bus. [T]
2. The capacity of the low-pressure link covers the peak gas demand of its low-pressure bus in
   every horizon. [T]
3. The mapping of gas consumer groups to the low-pressure bus or the regional gas bus is
   documented with its source. [I]
4. Each such region has one compressor link from the low-pressure bus to the regional gas bus. The
   optimiser sizes it; it has no capacity in the base year. [T]
5. The compressor link draws electricity at its region in proportion to its flow and carries an investment
   cost, both from a source for small stations. [T] [I]
6. Synthetic methane and BioSNG enter at the regional gas bus. [T]

**Rationale and sources.** Upstream has no gas distribution component. The distribution
grid is therefore modelled as a low-pressure link per region. The consumer groups follow an AGGM
decision (2026-12-29): the model has no split of industry by pressure level, so all industry counts
as connected to high pressure or transmission.

**Depends on.** [F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid); §4.7 Heat sector, §4.8 Industry demand (consumer groups).
Research check, done before implementation: investment cost and electricity use of a small
compressor station from distribution to transmission pressure, if possible from AGGM. The entry "CH4 (g)
fill compressor station" of the technology data does not fit: it is scaled from a hydrogen compressor
for a 6 GW pipeline.

**Temporary exception.** Lungau (AT321) and Osttirol (AT333) have no corridor to the Austrian gas grid. Until
[F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) removes their gas demand, they have no low-pressure bus, and their decentral gas
heating stays on the regional gas bus with the electricity-grid stand-in.

**External dependencies and stakeholders.** Austrian DSOs; AGGM (distribution areas).

**Benefit / effort.** Medium: it gives the distribution grid a place in the model so that its cost and age can act on gas use in buildings. Medium: a new bus and link per region and the mapping of consumer groups across heat and industry.

### F-GG-09-REQ-02 — Distribution grid costs and their allocation

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-GG-09](../FEATURE-MAP.md#f-gg-09), [F-TC-05](../FEATURE-MAP.md#f-tc-05), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want the costs of the low-pressure methane
distribution grid to appear in the model at their real level and to be paid by the consumers
connected to it, so that gas heating is weighed correctly against heat pumps and district heat.

**Description.**
Most of the cost of the Austrian methane grid sits in the low-pressure distribution grid, not in
transmission. The model therefore depicts the distribution grid as its own cost item for
Austria, carried by the low-pressure link of [F-GG-09-REQ-01](#f-gg-09-req-01--low-pressure-methane-distribution-grid), at a level that matches a ground
truth. The comparison of the cost level and of the distribution share with the AGGM ONE100
study, and the licence clearance of the ONE100 data, are specified in [F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity). Consumers
pay for the pressure levels they use: decentral gas heating carries the low-pressure grid; industry,
power plants and district heating plants do not. The existing grid is a sunk investment and pays operation
and maintenance only; reinvested capacity also pays the annuity of its investment.

**Acceptance criteria.**
1. Austrian gas distribution grid costs are a separate, reported cost item, carried by the
   low-pressure link and no longer derived from the electricity distribution grid cost; the
   electricity-grid stand-in on Austrian decentral gas boilers and micro-CHP is removed, so gas
   heating pays its distribution grid once. [T]
2. Each gas consumer group carries the costs of the pressure levels it uses. [T]
3. Existing capacity carries operation and maintenance costs only; reinvested capacity carries
   operation and maintenance costs and the annuity of its investment. [T]

**Rationale and sources.** Upstream adds the electricity distribution grid cost, times a factor,
to decentral gas boilers and micro-CHP only, and industry and other consumers carry none.
The costs need an allocation per sector and a ground truth for their level ([F-TC-05](../FEATURE-MAP.md#f-tc-05)).
The ground truth is the AGGM ONE100 study, where AGGM-internal data is available.

**Depends on.** [F-GG-09-REQ-01](#f-gg-09-req-01--low-pressure-methane-distribution-grid); [F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity) (ground truth for distribution costs); [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route).

**External dependencies and stakeholders.** AGGM (ONE100 study).

**Benefit / effort.** High: distribution costs dominate methane grid costs and decide gas heating against heat pumps and district heat. Medium: the cost item, its allocation per pressure level and removal of the electricity-grid stand-in.

### F-GG-09-REQ-03 — Distribution grid vintages and decommissioning

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-GG-09](../FEATURE-MAP.md#f-gg-09) |

**User story.** As an AGGM stakeholder (management), I want the distribution grid to age as it
does in reality and the optimiser to decide at its end of life between decommissioning and
reinvestment, so that keeping, shrinking or decommissioning the distribution grid is weighed
correctly against electrification and repurposing.

**Description.**
The low-pressure link of [F-GG-09-REQ-01](#f-gg-09-req-01--low-pressure-methane-distribution-grid) has brownfield vintages: AGGM data gives the installed
capacity in 2025 per region, distributed over the past lifetime years. Vintage ages differ by
region; east Austrian distribution grids are older than west Austrian ones. Vintages are grouped
in the same bins as power plants (five years by default), and their lifetime is the gas pipeline
lifetime by default. When a vintage reaches its end of life, the optimiser decides whether to
accept the decommissioning or to reinvest so that the consumers on that region's low-pressure bus
stay supplied. The infinite lifetime of transmission pipelines ([F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs)) does not apply
to this link.

**Acceptance criteria.**
1. The base-year low-pressure capacity per region is split into vintages from AGGM data,
   in configurable bins (five years by default) and with a
   configurable lifetime (the gas pipeline lifetime by default); the vintage ages differ by
   region. [I] [T]
2. A vintage that reaches its end of life leaves the model; the optimiser can replace it by
   reinvestment at a sourced cost, and results report per region and
   horizon which capacity was decommissioned and which was reinvested. [T]

**Rationale and sources.** The low-pressure link gets regional brownfield vintages, binned like
power plants; the vintage heuristic resembles the one used for existing wind capacities. AGGM
holds data on the age of the distribution grids per region. Until AGGM delivers them, a public estimate
stands in: the capacity of the decentral gas boilers per region, with an assumed age distribution that is
older in the east than in the west. The estimate does not prove criterion 1.

**Depends on.** [F-GG-09-REQ-01](#f-gg-09-req-01--low-pressure-methane-distribution-grid); [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) (reinvestment cost); [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs). Research check: base-year
low-pressure capacity and age per region from AGGM data, and the reinvestment cost per
capacity (value in the AT cost file, [F-TC-01](../FEATURE-MAP.md#f-tc-01)), done before implementation.

**External dependencies and stakeholders.** AGGM (capacity and age per region); Austrian DSOs.

**Benefit / effort.** Medium: ageing distribution grids make decommissioning against reinvestment a real choice in each region. Medium: the regional vintage data from AGGM, the binning and the reinvestment option with reporting.

### F-GG-10-REQ-01 — Routed corridor lengths, line shapes and node coordinates

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-GG-01](../FEATURE-MAP.md#f-gg-01), [F-GG-10](../FEATURE-MAP.md#f-gg-10) |

**User story.** As an AGGM modeller, I want every gas corridor to carry the length of its real
pipeline route and its line shape, so that pipeline costs, retrofit costs and compression energy
follow the real routes and the grid can be shown as it runs on the map.

**Description.**
Corridor lengths come from the routed pipeline segments of the SciGRID_gas dataset instead of the
distance between region points; their routes are checked against the ENTSOG/GIE System Development Map.
Lengths follow the real routes, also through the Alps. Each corridor stores its line shape in
the network, taken from SciGRID_gas and validated against the same map. Austrian corridors take
their lengths and line shapes from AGGM's GIS geometries instead. The point that represents a
region is arbitrary and is the electricity bus location; gas lengths no longer depend on it.

**Acceptance criteria.**
1. Every corridor has a positive length. [T]
2. The length of every non-Austrian corridor is derived from the SciGRID_gas pipe segments it
   represents, not from the distance between region points. [T]
3. Austrian corridor lengths and line shapes come from AGGM's GIS geometries (GeoJSON). [T] [I]
4. Corridor routes are checked against the ENTSOG/GIE System Development Map 2026, which shows routes
   but no lengths; wrong routes are listed and resolved or explained. [I]
5. Every corridor stores its line shape in the network. Outside Austria, shapes come from
   SciGRID_gas; all shapes are checked against the ENTSOG/GIE map; missing or wrong shapes are
   listed. [I]
6. The gas bus of a region uses the same coordinates as its electricity bus. [T]
7. Every hydrogen retrofit candidate on an Austrian corridor has a positive length, so that the
   retrofit cost defined in the Hydrogen domain is positive. [T]

**Rationale and sources.** A corridor without length would offer free
hydrogen retrofits.
Routed SciGRID_gas lengths replace the centroid distance, validated against the ENTSOG/GIE System
Development Map 2026
(https://www.entsog.eu/sites/default/files/2026-01/ENTSOG_GIE_SYSCAP_2026_1600x1200_FULL_016_FLAT.pdf),
and the electricity bus location is reused as the region point. SciGRID_gas pipe segments with
line shapes and segment lengths are already retrieved upstream, but only their end points are
used and lengths are recomputed after clustering. This takes up the routed-length intent of
[F-GG-10](../FEATURE-MAP.md#f-gg-10).

**Depends on.** [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria); [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog); F-EG (electricity bus locations).

**External dependencies and stakeholders.** SciGRID_gas (dataset); ENTSOG and GIE (System
Development Map); PyPSA-Eur (upstream length rule).

**Benefit / effort.** Medium: routed lengths make pipeline and retrofit costs and compression energy follow real routes; zero lengths are already fixed. Medium: deriving lengths and shapes from SciGRID_gas and AGGM GIS and checking them against the map.

### F-GG-10-REQ-02 — One length per node pair for every pipeline

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-GG-10](../FEATURE-MAP.md#f-gg-10), [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates), [F-H2-07-REQ-01](h2.md#f-h2-07-req-01--candidate-pipelines-on-gas-corridors-with-real-lengths), [F-CC-02-REQ-05](co2-infrastructure.md#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) |

**User story.** As an AGGM modeller, I want every pipeline between two nodes to have the same
length, whatever its carrier and whether it is existing, retrofitted, a project or a
candidate, so that projects do not compete with existing or new pipelines on a different
length.

**Description.** Methane, hydrogen (new and retrofitted) and CO2 pipelines between the same two
nodes share one length. Existing pipelines, register projects and free-expansion candidates use
it alike. Where a gas corridor joins the two nodes, the length is its routed length
([F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates)). Elsewhere it is the great-circle distance between the electricity bus
coordinates of the two regions times one detour factor, a configuration value with a source
that serves every carrier; such a pipeline is flagged as approximated. A project never carries
a length of its own: the route length its source states stays a register attribute and is
reported next to the model length. Its cost follows
[F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) criterion 8.

**Acceptance criteria.**
1. Between any two nodes, every methane, hydrogen and CO2 pipeline, existing, retrofitted,
   project or candidate, has the same length. [T]
2. Where a gas corridor joins the two nodes, that length is the routed length of
   [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates). [T]
3. Elsewhere it is the great-circle distance between the electricity bus coordinates of the two
   regions times the one configured detour factor, and the pipeline is flagged as
   approximated. [T]
4. For every project with a source route length, the run reports that length next to its
   model length. [M]

**Rationale and sources.** Today the lengths of one node pair differ by carrier. Gas uses region
centroids times 1.25 (`cluster_gas_network.py`, AT `modify_brownfield_gas_network_at.py`). New hydrogen and CO2 pipelines use the upstream corridors between bus coordinates
times `lines.length_factor` 1.25 (`build_transmission_topology.py`), and where both exist the
upstream corridor wins over the gas corridor (`prepare_sector_network.py`). Hydrogen
retrofits take the gas length. Projects with their own route length would sit next to existing
pipelines and candidates of another length on the same corridor. CO2Netz routes follow the gas
corridors. Research check: a sourced detour factor, done before implementation.

**Benefit / effort.** Medium: projects, existing pipelines and candidates compete on equal
lengths, which sets Austrian pipeline costs; the size is not quantified. Medium: one length
table per node pair, used by the methane, hydrogen and CO2 builders and by project creation.

### F-GG-11-REQ-01 — Pipeline build years and costs

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-GG-11](../FEATURE-MAP.md#f-gg-11), [F-GG-01](../FEATURE-MAP.md#f-gg-01) |

**User story.** As an AGGM modeller, I want Austrian pipelines to carry their build year and
planned expansions to carry their plan costs, so that the model knows when a pipe enters the grid
and what each expansion costs.

**Description.**
Austrian corridors exist only from their build year. Pipelines keep an infinite technical
lifetime, as upstream: they leave the methane grid only through repurposing. Generic pipeline costs come from technology data, in Austria as
elsewhere. They matter little, because methane capacity grows through the project list
([F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects)), and each project carries its own cost from KNEP or LFiP. Retrofit costs belong
to the Hydrogen domain.

**Acceptance criteria.**
1. A corridor with a build year after a planning horizon is absent from that horizon. [T]
2. No Austrian corridor retires by age; its capacity changes only through projects and
   repurposing. [T]
3. Austrian and non-Austrian pipelines use the technology-data pipeline costs by default. [T]
4. Non-Austrian pipelines keep the upstream lifetimes unless [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) changes them. [T]

**Rationale and sources.** The model does not apply
the AGGM build years. Gas pipelines upstream have an infinite lifetime
(existing gas pipelines are added with an infinite lifetime in upstream sector network
preparation). Transmission pipelines keep an infinite lifetime for this reason: they are
maintained and renewed section by section during operation, so they do not reach an end of life
as a whole. A finite lifetime would make the optimiser reinvest in a whole pipeline at full
greenfield capital cost, which does not happen in reality and must be prevented. Transmission
pipelines are not decommissioned in the model, unlike
the many small pipes of the distribution grid, whose aged vintages do retire
([F-GG-09-REQ-03](#f-gg-09-req-03--distribution-grid-vintages-and-decommissioning)).

**Depends on.** [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria); [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year); F-TC (technology costs).

**External dependencies and stakeholders.** AGGM (gas data, network planning); E-Control (KNEP
approval).

**Benefit / effort.** Low: almost every Austrian corridor exists in the base year and generic pipeline costs matter little next to the project costs. Low: applying the AGGM build years and tests on lifetimes and default costs.

### F-GG-12-REQ-01 — European brownfield pipeline capacities from ENTSOG

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [V] [T] | [F-GG-12](../FEATURE-MAP.md#f-gg-12), [F-GG-10](../FEATURE-MAP.md#f-gg-10), PyPSA/pypsa-eur#2191 |

**User story.** As an external researcher, I want European cross-border pipeline capacities to
match ENTSOG, including direction, so that the European context around Austria is credible.

**Description.**
European cross-border capacities per direction come from the ENTSOG System Capacity Map 2026,
replacing capacities estimated from pipe diameters. The target covers all European
cross-border points. Between two connected regions outside Austria there is one corridor; this
includes regions inside one country, such as the German regions. Parallel corridors per strand
exist only in Austria. Austrian border capacities come from AGGM; a validation step checks them
against ENTSOG. Directionality follows the same rules as in Austria. The data is used within its
licence and archived.

**Acceptance criteria.**
1. European 2025 cross-border capacities per direction match ENTSOG within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check))
   at all European cross-border points. [V]
2. Monodirectional European pipelines stay monodirectional (PyPSA/pypsa-eur#2191). [T]
3. Outside Austria, each pair of connected regions has exactly one corridor; across a border its
   capacity per direction is the ENTSOG target, inside a country the estimate from the pipe
   diameters stays. [T]
4. A validation dataset holds the firm technical and interruptible total capacity of every
   European cross-border interconnection point per direction, built reproducibly from the ENTSOG
   Transparency Platform API. Capacities derived from SciGRID_gas and the model's cross-border
   capacities are checked against it; deviations above the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check))
   are listed and explained. [V]
5. Per border of Austria and per direction, the sum of the AGGM corridor capacities matches the
   ENTSOG cross-border capacity within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check));
   deviations are listed and explained. [V]
6. Criteria 1, 3, 4 and 5 hold for the five-region and the sixteen-region clustering of Germany. [T]

**Rationale and sources.** The European pipeline data are a brownfield update, not
projects. The ENTSOG System Capacity Map 2026 is
the cross-border capacity target
(https://www.entsog.eu/sites/default/files/2026-03/System%20Capacity%20Map%202026%20-%20Capacities.xlsx).
A diameter-to-capacity formula becomes unnecessary where ENTSOG capacities exist. ENTSOG
technical capacities (indicators "Firm Technical" and "Interruptible Total") from the
Transparency Platform are the validation reference, because physical flows can understate
capacity. Example view:
https://transparency.entsog.eu/#/points/data?indicators=Firm%20Technical%2CInterruptible%20Total&points=nl-lso-0001lng-00027exit%2Cnl-tso-0001lng-00027entry;
the same data is available from the operational-data endpoint of the API
(https://transparency.entsog.eu/api/v1/operationaldata), per point direction, day and
indicator.

**Depends on.** [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow); [F-EQ-05](../FEATURE-MAP.md#f-eq-05) (upstream defect PyPSA/pypsa-eur#2191 in the contract
ledger); the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).

**External dependencies and stakeholders.** ENTSOG; AGGM (gas data).

**Benefit / effort.** Medium: European cross-border capacities around Austria become credible and validated. High: mapping ENTSOG points to model regions across Europe, one corridor per region pair and a reproducible validation dataset.

### F-GG-13-REQ-01 — Storage injection and withdrawal rates

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] | [F-GG-13](../FEATURE-MAP.md#f-gg-13), [F-GG-06](../FEATURE-MAP.md#f-gg-06), [F-H2-08-REQ-03](h2.md#f-h2-08-req-03--storage-conventions) |

**User story.** As an AGGM modeller, I want gas storage limited by its injection and withdrawal
capacity as well as its volume, so that winter peaks and fast refills are not easier in the
model than in reality.

**Description.**
Each storage region has a maximum injection rate and a maximum withdrawal rate. Austrian rates
come from AGGM, European rates from AGSI. The rates may depend on the filling level if the data
supports it. The limits give realistic peak deliverability and storage behaviour that survives a
cold-winter test.

The rates apply to gas storage: methane pipelines are historically large, and shrinking demand
leaves them unable to bound storage flows. Hydrogen stores have no such limits in the MVP ([F-H2-08-REQ-03](h2.md#f-h2-08-req-03--storage-conventions)).

**Acceptance criteria.**
1. Every storage region has an injection and a withdrawal limit with a source: AGGM for
   Austria, AGSI elsewhere. [T]
2. In the solved base year, no storage injects or withdraws above its limit. [T]
3. Austrian monthly storage withdrawal in the base year is reported next to AGSI, with a plot
   and without pass or fail ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]

**Rationale and sources.** Today the store has only a volume and no rate limit.
AGSI publishes technical injection and withdrawal capacity per site.

**Depends on.** [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node). Research check: injection and withdrawal rates per
Austrian site from AGGM and per European site from AGSI, and whether the data supports rates
that depend on the filling level, done before implementation.

**External dependencies and stakeholders.** AGGM (Austrian rates); GIE AGSI (European rates);
storage operators.

**Benefit / effort.** Medium: storage can no longer meet winter peaks or refill faster than in reality, which affects peak transport and imports. Medium: rate data per site from AGGM and AGSI, the limits on the stores and the base-year comparison.

### F-GG-14-REQ-01 — Storage filling obligations and strategic reserve

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MAY | [T] [I] [D] | [F-GG-14](../FEATURE-MAP.md#f-gg-14), [F-GG-06](../FEATURE-MAP.md#f-gg-06), F-RG |

**User story.** As an AGGM stakeholder (management), I want minimum filling levels and the
Austrian strategic gas reserve available as switchable constraints, so that I can see what the
storage regulation costs and whether it changes infrastructure needs.

**Description.**
Minimum filling levels on given dates and the Austrian strategic reserve can be switched on per
scenario; both are off by default. The values follow the legal text in force. The strategic
reserve (20 TWh) is temporary: its legal end date, 2029-04-01, is a sourced configuration value,
and keeping the reserve after that date is an assumption that a scenario states.

**Acceptance criteria.**
1. With the constraint on, storage levels meet the filling path of Regulation (EU)
   2022/1032 as amended. [T]
2. With the constraint on, the Austrian strategic reserve stays in storage and is available only
   in the cases the law allows. [T]
3. The legal end date of the strategic reserve is a sourced configuration value; in a horizon after
   it the reserve is zero unless the scenario states that it continues. [T] [I]
4. Results show the cost difference between runs with and without the constraint. [D]

**Rationale and sources.** Regulation (EU) 2022/1032 is a reason for fixed storage.
Values must be pinned to the legal
text. The end date comes from BGBl. II Nr. 172/2026 (GWG 2011 §§ 18a–18d). The filling path is a level by calendar date, which the corridor register of SC cannot hold (one value per horizon, [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register) criterion 8). The
constraint is therefore a named constraint of this feature.

**Depends on.** [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node); [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates); §4.15 Regulatory constraints. Research check:
filling targets and dates of Regulation (EU) 2022/1032 as amended per horizon, and the volume
and release conditions of the Austrian strategic reserve (GWG), done before implementation.

**External dependencies and stakeholders.** European Commission; BMWET and E-Control (strategic
reserve).

**Benefit / effort.** Medium: it shows the cost of storage regulation and whether it changes infrastructure needs when switched on. Medium: research on the legal filling path and reserve rules and a date-specific named constraint.

### F-GG-16-REQ-01 — Transit and border flows as a reported output

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] [T] | [F-GG-16](../FEATURE-MAP.md#f-gg-16), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM stakeholder (management), I want gas flows through Austria to Italy,
Slovenia, Hungary and Germany reported per border point and checked against history, so that the
transit role of the Austrian market area is visible and credible.

**Description.**
Results report physical flows per Austrian border and named interconnection point, per
direction, and the transit share of Austrian throughput. The base year is compared with the
technical capacities of the interconnection points. Transit is a first-class result.

This domain owns the data: corridors carry the names of their interconnection points, and the
flows and the transit share reach the statistics store ([F-WF-16](../FEATURE-MAP.md#f-wf-16)). The base-year comparison is part of the plausibility
checks of §9 ([F-VC-03](../FEATURE-MAP.md#f-vc-03)).

**Acceptance criteria.**
1. The statistics store holds flows per Austrian border and direction, and the transit share,
   per horizon ([F-WF-16](../FEATURE-MAP.md#f-wf-16)). [T]
2. Each border flow carries the name of its interconnection point (Baumgarten, Oberkappel,
   Überackern, Arnoldstein, Murfeld, Mosonmagyaróvár and others). [T]
3. Base-year border flows never exceed the ENTSOG technical capacity (firm technical plus
   interruptible total) of their interconnection point and direction. Recorded physical flows
   are not the reference for capacity, because they can understate what the border can carry;
   the comparison with physical flows is [F-VC-07-REQ-02](validation-calibration.md#f-vc-07-req-02--base-year-gas-flows-are-reported-next-to-entsog-per-border-point). [V]

**Depends on.** [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow); [F-VC-03](../FEATURE-MAP.md#f-vc-03); [F-WF-16](../FEATURE-MAP.md#f-wf-16).

**External dependencies and stakeholders.** ENTSOG Transparency Platform (technical capacities);
AGGM market-area data.

**Benefit / effort.** Medium: it makes the transit role reportable and the domain's base-year flows checkable. Low: naming interconnection points on corridors and exporting flows and the transit share to the statistics store.

### F-GG-17-REQ-01 — No gas demand in regions without a gas grid

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-GG-17](../FEATURE-MAP.md#f-gg-17), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-HT-02](../FEATURE-MAP.md#f-ht-02) |

**User story.** As an AGGM modeller, I want regions without a gas grid to have no gas demand and
no gas consumers, while the Bundesland totals stay intact, so that the model does not invent gas
supply where no grid exists.

**Description.**
Some Austrian NUTS3 regions have no public gas grid, such as Lungau and Osttirol. They receive
zero exogenous gas demand; industry is the only exogenous gas demand. The demand that the spatial
disaggregation would assign to them goes to the other NUTS3 regions of the same Bundesland, so
that the NUTS2 totals of industrial gas demand are preserved. Gas
consumers such as gas boilers and other gas-fired heat production get the same clean-up. This
domain owns the list of regions without a gas grid and the rule that they have no gas consumers.
The Heat sector (§4.7) owns where their existing gas heating stock goes ([F-HT-04-REQ-03](heat.md#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid)). LPG
supply to these regions is not modelled.

Gas demand is therefore moved, never dropped. Heat demand stays in the region and is met by
technologies that do not use gas. Methane is not produced there either: biogas is used directly,
for example in biogas CHPs, and is not upgraded.

**Acceptance criteria.**
1. A region without an existing gas pipeline in the base year is a region without a gas grid. With
   NUTS3 regions these are Lungau and Osttirol; the derivation is documented. The rule has no
   setting. [T] [I]
2. Regions on that list have zero exogenous gas demand in every horizon. [T]
3. Per NUTS2 region, the industrial gas demand of §4.8 is the same before and after the
   redistribution. [T]
4. Regions on that list have no gas-consuming components, such as gas boilers or gas-fired heat
   production. Their existing gas heating stock moves as [F-HT-04-REQ-03](heat.md#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid) sets out.
   This also holds in horizons in which the model may build a pipeline to the region. [T]
5. No region on that list produces synthetic methane to cover a gas demand. [T]
6. The moved gas demand is reported per source region, target region and horizon in TWh, so that
   its effect on the results can be judged. [T]
7. No region on that list has biogas upgrading or another methane production, existing or
   new. This also holds in horizons in which the model may build a pipeline to the region. [T]

**Rationale and sources.** Lungau and Osttirol have no corridor. Neither appears in the gas supply areas of Salzburg Netz
(https://www.salzburgnetz.at/content/website_salzburgnetz/de_at/Erdgasnetz/versorgung.html) or
TIGAS (https://www.tigas.at/uploads/tx_bh/696/tigas_infofolder.pdf). Regions without a gas grid
get zero gas demand with NUTS2 totals preserved, and LPG is not modelled: the demands are small and bring no gain for AGGM's grid-related research
questions, so LPG transport is not worth the extra complexity. The gas demands that upstream
assigns to these regions come from spatial heuristics and are not to be trusted; AGGM data will
update the gas demands in a way that is meaningful from a grid perspective and shift them to
neighbouring regions.

**Depends on.** [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria); [F-HT-04](../FEATURE-MAP.md#f-ht-04) Existing heating stock calibrated to Austria (§4.7; the
clean-up is [F-HT-04-REQ-03](heat.md#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid)); [F-HT-02](../FEATURE-MAP.md#f-ht-02) (NEA heat recalibration); §4.8 Industry demand (spatial
disaggregation of demand).

**External dependencies and stakeholders.** AGGM (gas data); Austrian DSOs (supply areas);
Statistik Austria (NEA).

**Benefit / effort.** Medium: it removes invented gas supply in two small regions while NUTS2 totals stay intact. Medium: moving demand within the Bundesland, removing gas consumers and reporting the moved demand.

## Relevant related domains and requirements

| Item | Owner | GG role |
|---|---|---|
| Whole-pipe retrofit decision, retrofit costs, storage retrofit ratio and new hydrogen pipelines on the gas corridors ([F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions), [F-H2-06-REQ-02](h2.md#f-h2-06-req-02--retrofit-costs), [F-H2-07-REQ-01](h2.md#f-h2-07-req-01--candidate-pipelines-on-gas-corridors-with-real-lengths), [F-H2-07-REQ-03](h2.md#f-h2-07-req-03--new-hydrogen-connections-only-after-the-last-restricted-year), [F-H2-08-REQ-02](h2.md#f-h2-08-req-02--repurposing-gas-storage-for-hydrogen), [F-H2-08-REQ-03](h2.md#f-h2-08-req-03--storage-conventions)) | H2 §4.11 | Retrofitted methane pipes and repurposed gas storage form part of the Austrian hydrogen system. The retrofit coupling of [F-GG-08-REQ-02](#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity) and the storage coupling of [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node) criterion 8 keep the methane side. Hydrogen shares the last restricted year of [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year) for new connections. The flat delivery of gas production ([F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery)) follows the hydrogen import bands ([F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band)). |
| Hydrogen stores have no injection and withdrawal rates in the MVP and follow [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) once it is implemented ([F-H2-08-REQ-03](h2.md#f-h2-08-req-03--storage-conventions)) | H2 §4.11 | [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) defines the rates for gas storage. |
| Gas heating stock in regions without a gas grid, and gas distribution costs and gas for heat in the heat sector ([F-HT-04-REQ-03](heat.md#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid), [F-HT-08-REQ-04](heat.md#f-ht-08-req-04--central-and-decentral-heat-technologies-carry-their-own-costs), [F-HT-08-REQ-05](heat.md#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon)) | HT §4.7 | Regions without a gas grid have no gas boilers or other gas-fired heat production ([F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid)). HT owns where the gas heating stock of those regions goes and the target region ([F-HT-04-REQ-03](heat.md#f-ht-04-req-03--no-gas-heating-in-regions-without-a-gas-grid)). Heat demand in those regions stays and is met by other technologies. |
| Forward and reverse legs of every branch, and the shared last restricted year ([F-EG-10-REQ-01](electricitygrid.md#f-eg-10-req-01--dc-links-are-bidirectional-with-the-ntc-per-direction), [F-EG-12-REQ-01](electricitygrid.md#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) | EG §4.2 | Splitting every branch into forward and reverse legs ([F-EG-10](../FEATURE-MAP.md#f-eg-10)) is the device behind [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow). The rule must not double capacity or cost on gas corridors, and it shares the region points with [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates). The gas-grid last restricted year of [F-GG-02-REQ-01](#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year) is one configuration key shared with the electricity grid ([F-EG-12-REQ-01](electricitygrid.md#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)). |
| Industrial gas demand profiles and gas demand at the gate ([F-IN-06-REQ-01](industry.md#f-in-06-req-01--austrian-gas-and-hydrogen-for-industry-follow-measured-hourly-profiles-per-nuts3), [F-IN-06-REQ-02](industry.md#f-in-06-req-02--gas-profiles-outside-austria), [F-IN-07-REQ-01](industry.md#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate), [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)) | IN §4.8 | Sub-annual profiles for industrial gas demand ([F-IN-06](../FEATURE-MAP.md#f-in-06)) drive seasonal storage use and peak transport load. Without them storage and pipeline utilisation are too flat. The AGGM data platform provides measured Austrian gas demand per sector and region; it is the source for [F-IN-06](../FEATURE-MAP.md#f-in-06) in Austria and the reference for checking modelled gas demand. Industry is the only exogenous gas Load: gas for heat follows endogenous heat production and gas for conversion is endogenous, so measured profiles of households and services serve validation only (see *Candidates*). IN specifies one hourly profile per Austrian NUTS3 region from aggregated AGGM data ([F-IN-06-REQ-01](industry.md#f-in-06-req-01--austrian-gas-and-hydrogen-for-industry-follow-measured-hourly-profiles-per-nuts3)) and the gas demand per region on the gate boundary, incl. feedstock gas of plants with on-site reforming ([F-IN-07-REQ-01](industry.md#f-in-07-req-01--industry-loads-are-final-energy-at-the-gate), [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)). |
| Shared project register and corridor register ([F-SC-01-REQ-01](solve-constraints.md#f-sc-01-req-01--single-austrian-constraint-entry-point), [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)) | SC §4.18 | The shared project register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) carries gas pipelines, storage and LNG terminals for [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects) and [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route), and defines how they enter the model. Constraints added by this domain must be wired like all others. A bound on the flow of a gas corridor is a directed row `A->B` of the corridor register with `bus_carrier=gas` ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3); the date-specific filling obligation of [F-GG-14-REQ-01](#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve) stays a named constraint. |
| Progressive import costs, distribution grid cost ground truth, pipeline costs and price rules ([F-TC-01-REQ-02](technology-costs.md#f-tc-01-req-02--grid-infrastructure-costs-are-given-per-km), [F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity), [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global), [F-TC-09-REQ-01](technology-costs.md#f-tc-09-req-01--fuel-prices-per-horizon-are-sourced-with-domestic-production-and-imports-priced-separately), [F-TC-09-REQ-02](technology-costs.md#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values), [F-TC-09-REQ-03](technology-costs.md#f-tc-09-req-03--no-supply-or-import-enters-without-a-price)) | TC §4.16 | Progressive import costs ([F-TC-04](../FEATURE-MAP.md#f-tc-04)) are a candidate after the MVP, so [F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route) criterion 5 keeps import prices flat. GG owns the methane import prices under the TC price rules. Distribution grid costs against a ground truth ([F-TC-05](../FEATURE-MAP.md#f-tc-05)) set the cost level that [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) allocates to gas consumers. Pipeline costs feed [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs); compression energy feeds [F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy). |
| Comparison of Austrian gas distribution grid costs and of the distribution share with the AGGM ONE100 study, and the licence clearance of ONE100 ([F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity)) | TC §4.16 | [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) allocates the cost level to consumer groups. |
| Fugitive methane from pipelines and compressors ([F-CA-04](../FEATURE-MAP.md#f-ca-04)) | CA §4.14 | Fugitive methane is an emission the Austrian inventory contains and the model lacks. Gas-driven compression ([F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy)) burns methane and must be counted. |
| Licence and attribution of AGGM expert data ([F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry), [F-DA-09-REQ-01](data.md#f-da-09-req-01--aggm-data-in-the-repository-is-cc-by-40-after-sign-off-by-default)) | DA §5 | AGGM expert data published in the repository is CC-BY-4.0 by default after sign-off by AGGM ([F-DA-09-REQ-01](data.md#f-da-09-req-01--aggm-data-in-the-repository-is-cc-by-40-after-sign-off-by-default)); its licence and attribution are recorded in the AT registry ([F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)). Withholding attributes such as pipeline diameters and using ENTSOG data within its terms are a team guideline, not a requirement. [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria), [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node) and [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) rely on that guideline. |
| Region codes and reduced country scope ([F-SP-01-REQ-01](spatial-temporal-resolution.md#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-07-REQ-01](spatial-temporal-resolution.md#f-sp-07-req-01--collision-free-german-macro-region-codes), [F-SP-08-REQ-01](spatial-temporal-resolution.md#f-sp-08-req-01--reduced-country-scope-with-boundary-entries)) | SP §4.1 | AGGM corridor and storage files use region codes. The German macro-region codes change ([F-SP-07](../FEATURE-MAP.md#f-sp-07)), and Austrian regions are NUTS3 or NUTS2 ([F-SP-01](../FEATURE-MAP.md#f-sp-01)). Data files and derived NUTS2 networks must follow the same codes. On a reduced country scope a pipeline into a left-out country becomes an entry of the modelled neighbour ([F-SP-08-REQ-01](spatial-temporal-resolution.md#f-sp-08-req-01--reduced-country-scope-with-boundary-entries)). |
| Contract ledger of upstream gas behaviour and upstream gas defects ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)) | EQ | The upstream gas behaviour this domain relies on (gas network on, retrofit mechanism and ratio, forward and reverse legs, connectivity candidates for isolated gas buses, storage and supply components, gas fuel cost) and the upstream gas defects (PyPSA/pypsa-eur#2191, retrofits not deducted in myopic runs, PyPSA/pypsa-eur#2326) with their Austrian workarounds are tracked in the contract ledger and walked at every upstream merge. |
| Biomass conversion to gas and hydrogen: biogas upgrading, BioSNG, bio-H2 ([F-BM-01](../FEATURE-MAP.md#f-bm-01)) | BM §4.12 | GG owns the injection of biomethane into the gas grid; the hydrogen side is H2's. |
| Validation quantities: border flows, transit share, domestic production and storage use ([F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-05](../FEATURE-MAP.md#f-vc-05)) | VC §9 | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery), [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) and [F-GG-16-REQ-01](#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output) provide their reference comparisons. |

## Non-goals

- **Hydraulic feasibility and line pack.** Reason: `SPECIFICATION.md` §1.3 excludes load-flow and
  hydraulic feasibility. The model does not compute pressures, flows by physics or line pack.
  Corridor capacities are transport limits.
- **Hydrogen blending into the methane grid.** Reason: pipelines carry either methane or
  hydrogen. Blending is a temporary transition technology that avoids a dedicated hydrogen grid,
  and it is not a focus research question of PyPSA-AT; AGGM already has many arguments why it is
  not a long-term solution. Technically, blending shares would have to be tracked against low
  thresholds in the methane mix, while energy on a PyPSA bus has no composition, so hydrogen
  shares can hardly be tracked. Not required for the MVP.
- **Short-lived outages and n-1 security-of-supply cases.** The model does not simulate the
  failure of a large supplier or asset within a single year. Reason: PyPSA-AT must meet all gas
  demand and upstream PyPSA-Eur has no gas load shedding, so the optimiser would ramp up biomass
  or other gas sources, or invest around an outage it knows in advance, which is not realistic
  for an unexpected failure. N-1 studies are done in hydraulic models today. Long-lived,
  policy-driven changes over several years, such as the Ukrainian transit stop, stay in scope
  through [F-GG-04-REQ-01](#f-gg-04-req-01--blocking-russian-gas-imports).
- **LPG distribution to Austrian regions.** Regions without a gas grid are not supplied with LPG
  in the model. Reason: the demands are small and bring no gain for AGGM's grid-related research
  questions, so LPG transport is not worth the extra complexity.
- **Storage and processing of AGGM-internal data.** Proprietary AGGM data is stored on a data
  volume of the production server and processed there: the processing aggregates it to a
  publishable state before it enters PyPSA-AT. Unlicensed or private AGGM data is never
  published. Reason: this is AGGM data handling, not part of PyPSA-AT. The modelling criteria are
  [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria) and [F-GG-01-REQ-02](#f-gg-01-req-02--gas-features-are-toggleable-and-robust-across-resolutions-and-scopes).
- **Dedicated storage pipelines across the border and storage buses.** The pipelines that
  connect Haidach and 7Fields to the German grid are not modelled, and no bus or link is added
  to represent them; the German use of these sites is a volume share at the German node
  ([F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node)). Reason: a topology exception for single sites that the model does not
  want, and the dedicated pipelines are outside the AGGM corridor data.
- **Gas transport tariffs.** Entry, exit and transit tariffs of Austrian and foreign gas grids are
  not modelled; gas transport costs only its compression energy ([F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy)). Reason:
  tariffs mostly pay for pipelines that already exist, so they are transfers and not costs of the
  energy system. Modelled transit can therefore differ from real transit, which follows tariffs.
- **Re-describing upstream gas behaviour** that the layer inherits without change (§1.3). Reason:
  it is listed in the contract ledger ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)), not specified here.

## Known shortcomings

- **Gas origin is not traced beyond the Austrian border.** Austrian supply is reported by entry
  route and domestic production only; LNG landed in a neighbouring country reaches Austria as a
  flow from that country ([F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route)). Origin tracking would need a carrier per source.
- **Constant Austrian gas production.** The default cap keeps the base-year production to 2050
  ([F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery)), although production has been falling, so Austrian import need may
  be understated. A sourced national production path would remove it.
- **Flat gas supply prices.** Gas supply prices do not rise with the import level, so import dependence
  may be overstated at high import levels ([F-GG-05-REQ-01](#f-gg-05-req-01--gas-supply-split-by-source-and-route) criterion 5). Progressive import costs
  ([F-TC-04](../FEATURE-MAP.md#f-tc-04)) would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Capacities per entry/exit and interconnection point (point names on corridors already serve reporting in [F-GG-16-REQ-01](#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output); capacities per point need AGGM data at a finer level than corridors) | — | GG |
| Measured gas demand profiles of households and services from the AGGM data platform, as validation only, because the profiles depend strongly on the weather year | AGGM data platform | VC |
| Regional biomethane injection limit from AGGM inGRID capacities | GG review | GG |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Regulation (EU) 2026/261 on phasing out Russian natural gas imports, https://eur-lex.europa.eu/eli/reg/2026/261/oj/eng (dates after the summary of the European Parliament, https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1885505) | [F-GG-04-REQ-01](#f-gg-04-req-01--blocking-russian-gas-imports) | 2026-12-15 |
| AGGM expert data: Austrian transport corridors at NUTS3 with capacity per direction, strands of TAG and WAG, and build years; storage working volumes aggregated from operator data, with the share per market area of sites connected to a neighbouring grid; compressor fleet split; distribution grid capacity and age. Pipeline diameters are withheld ([F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)). | [F-GG-01-REQ-03](#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria), [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node), [F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy), [F-GG-08-REQ-01](#f-gg-08-req-01--directional-capacities-and-the-cost-of-reversing-flow), [F-GG-09-REQ-03](#f-gg-09-req-03--distribution-grid-vintages-and-decommissioning), [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs), [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) | — |
| AGGM GIS: GeoJSON geometries of the Austrian pipelines | [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates) (Austrian corridor lengths and line shapes) | — |
| AGGM ONE100 study: gas distribution grid costs, from AGGM-internal data. Usable only after the licences of its data sources are cleared ([F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity)). | [F-GG-09-REQ-02](#f-gg-09-req-02--distribution-grid-costs-and-their-allocation) (via [F-TC-05-REQ-01](technology-costs.md#f-tc-05-req-01--distribution-grid-costs-match-a-ground-truth-for-gas-and-electricity)) | — |
| AGGM planning documents: LFiP (long-term infrastructure plan) and KNEP (coordinated network development plan) | [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects), [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs) | — |
| AGGM data platform: measured Austrian gas demand per sector and region | [F-IN-06](../FEATURE-MAP.md#f-in-06) (source in Austria); validation of modelled gas demand (*Candidates*) | — |
| SciGRID_gas: pipe segments with routed lengths and line shapes; upstream European pipelines, entry points and storage distribution in Germany | [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates), [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) | — |
| ENTSOG/GIE System Development Map 2026, https://www.entsog.eu/sites/default/files/2026-01/ENTSOG_GIE_SYSCAP_2026_1600x1200_FULL_016_FLAT.pdf | [F-GG-10-REQ-01](#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates) (validation of corridor lengths and line shapes) | — |
| ENTSOG System Capacity Map 2026, https://www.entsog.eu/sites/default/files/2026-03/System%20Capacity%20Map%202026%20-%20Capacities.xlsx. Licence still to be checked. | [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog) (European cross-border capacities) | — |
| ENTSOG Transparency Platform: firm technical and interruptible total capacity per interconnection point and direction, https://transparency.entsog.eu/api/v1/operationaldata | [F-GG-12-REQ-01](#f-gg-12-req-01--european-brownfield-pipeline-capacities-from-entsog), [F-GG-16-REQ-01](#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output) (validation dataset) | — |
| ENTSOG TYNDP: European gas projects | [F-GG-03-REQ-01](#f-gg-03-req-01--known-gas-infrastructure-projects) | — |
| TYNDP scenarios, pinned edition: national gas production paths per country outside Austria | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) | — |
| GIE AGSI: storage working volumes for most EU countries, and injection and withdrawal rates | [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node), [F-GG-13-REQ-01](#f-gg-13-req-01--storage-injection-and-withdrawal-rates) | — |
| Energy Community Secretariat, 2024 gas storage report, https://www.energy-community.org/dam/jcr:0184e45a-e114-4927-889d-0e84fc1dbfa6/ECS_2024_gas_storage_report_0524.pdf | [F-GG-06-REQ-01](#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node) (Banatski Dvor) | — |
| Statistik Austria, Nutzenergieanalyse (NEA): gas demand per NUTS2 region | [F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) (totals the regional disaggregation must preserve) | — |
| Eurostat energy balances (`nrg_bal_c`): base-year natural gas production per country, Austria included | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) | — |
| E-Control, Versorgungssicherheitsbericht Gas 2025 (p. 10: Austrian production 2024) and statistics for validation; the 2024 production is a hard-coded test value, not a data file | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery), [F-GG-01-REQ-01](#f-gg-01-req-01--austrian-refinements-do-not-distort-the-european-results) | — |
| NSTA: gas production of Great Britain | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) | — |
| National regulator forecasts (Norwegian Offshore Directorate, EBN, Neptun Deep) | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) (cross-checks only) | — |
| Global Energy Monitor (GEM): gas production sites | [F-GG-05-REQ-02](#f-gg-05-req-02--domestic-gas-production-sourced-annual-caps-and-flat-delivery) (site locations and split) | — |
| Technology data (PyPSA-Eur), v0.14.0-2020-v2 (costs_2030.csv): "CH4 (g) pipeline" and "H2 (g) pipeline", with the Danish Energy Agency and European Hydrogen Backbone as their sources | [F-GG-07-REQ-01](#f-gg-07-req-01--compression-energy), [F-GG-11-REQ-01](#f-gg-11-req-01--pipeline-build-years-and-costs) (default pipeline costs in Austria and Europe) | — |
| Salzburg Netz, gas supply areas, https://www.salzburgnetz.at/content/website_salzburgnetz/de_at/Erdgasnetz/versorgung.html | [F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) | — |
| TIGAS, information folder, https://www.tigas.at/uploads/tx_bh/696/tigas_infofolder.pdf | [F-GG-17-REQ-01](#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) | — |
| Regulation (EU) 2022/1032 (gas storage filling obligations) | [F-GG-14-REQ-01](#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve) | — |
| Gaswirtschaftsgesetz (GWG): Austrian strategic gas reserve | [F-GG-14-REQ-01](#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve) | — |
| BGBl. II Nr. 172/2026 of 2026-07-07: strategic gas reserve extended to 2029-04-01 (https://ris.bka.gv.at/Dokumente/BgblAuth/BGBLA_2026_II_172/BGBLA_2026_II_172.pdf) | [F-GG-14-REQ-01](#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve) | 2026-12-11 |
