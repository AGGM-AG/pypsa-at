# §4.20 Carbon capture, transport and storage

## Requirements index

| ID | Description |
|---|---|
| [F-CC-01-REQ-01](#f-cc-01-req-01--process-emissions-can-be-captured-on-a-parallel-capture-route) | Process emissions can be captured on a parallel capture route. |
| [F-CC-01-REQ-02](#f-cc-01-req-02--captured-co2-is-reported-per-industry-subsector-and-compared-with-published-pathways) | Austrian capture is reported per industry subsector and shown next to published pathways. |
| [F-CC-01-REQ-03](#f-cc-01-req-03--austrian-capture-sits-at-real-point-source-regions) | Austrian capture sits at real point-source regions. |
| [F-CC-02-REQ-01](#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list) | Up to the last restricted year, Austrian CO2 pipelines come only from the project list. |
| [F-CC-02-REQ-02](#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink) | In a region and horizon where no CO2 pipeline can be built yet, captured CO2 leaves through a regional synthetic sink. |
| [F-CC-02-REQ-03](#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects) | Up to the last restricted year, CO2 pipelines outside Austria exist only on PCI/PMI project rows; CA closes the Austrian border. |
| [F-CC-02-REQ-04](#f-cc-02-req-04--after-the-last-restricted-year-the-co2-network-expands-freely-transit-included) | After the last restricted year the CO2 network expands freely, transit included. |
| [F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair) | CO2 pipelines take the common length of their node pair. |
| [F-CC-02-REQ-06](#f-cc-02-req-06--each-region-keeps-a-non-final-co2-buffer) | Each region keeps a non-final CO2 buffer. |
| [F-CC-03-REQ-01](#f-cc-03-req-01--geological-storage-is-final) | Geological storage is final. |
| [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file) | Austrian storage sites come from a sourced site file. |
| [F-CC-03-REQ-03](#f-cc-03-req-03--every-site-has-a-cumulative-capacity-and-an-annual-injection-limit-without-compounding) | Every site has a cumulative capacity and an annual injection limit, without compounding. |
| [F-CC-03-REQ-04](#f-cc-03-req-04--storage-takes-co2-as-fast-as-it-arrives) | Storage takes CO2 as fast as it arrives. |
| [F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped) | Austrian storage opens at a configurable first year and is capped. |
| [F-CC-03-REQ-06](#f-cc-03-req-06--each-geological-potential-counts-once) | Each geological potential counts once. |
| [F-CC-03-REQ-07](#f-cc-03-req-07--potentials-abroad-are-offshore-unless-a-pcipmi-project-validates-an-onshore-site) | Potentials abroad are offshore unless a PCI/PMI project validates an onshore site. |
| [F-CC-05-REQ-01](#f-cc-05-req-01--one-cost-data-set-serves-every-cc-technology-in-every-region) | One cost data set serves every CC technology in every region. |
| [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor) | CO2 pipeline costs carry a terrain factor. |
| [F-CC-05-REQ-03](#f-cc-05-req-03--storage-cost-is-exogenous-and-differs-only-between-onshore-and-offshore) | Storage cost is exogenous and differs only between onshore and offshore. |
| [F-CC-06-REQ-01](#f-cc-06-req-01--captured-co2-is-non-dense-pipelines-carry-dense-co2-conditioning-connects-the-two) | Captured CO2 is non-dense, pipelines carry dense CO2, conditioning connects the two. |
| [F-CC-06-REQ-02](#f-cc-06-req-02--every-conditioning-step-is-counted-once-with-a-sourced-energy-use) | Every conditioning step is counted once, with a sourced energy use. |
| [F-CC-06-REQ-03](#f-cc-06-req-03--capture-routes-keep-their-upstream-energy-inputs-and-costs) | Capture routes keep their upstream energy inputs and costs. |
| [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input) | Base-year capture capacity comes from sourced input. |
| [F-CC-07-REQ-02](#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported) | Capture dispatches freely, and its profile is reported. |
| [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials) | Biogenic capture is monitored against sourced potentials. |
| [F-CC-07-REQ-04](#f-cc-07-req-04--power-plants-and-chps-can-be-built-with-capture-to-compare-with-industrial-capture) | Power plants and CHPs can be built with capture, to compare with industrial capture. |
| [F-CC-08-REQ-01](#f-cc-08-req-01--the-upstream-co2-behaviour-cc-relies-on-is-pinned-and-tested) | The upstream CO2 behaviour CC relies on is pinned and tested. |
| [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned) | CC datasets are pinned. |
| [F-CC-08-REQ-03](#f-cc-08-req-03--the-ccs-chain-is-documented) | The CCS chain is documented. |
| [F-CC-08-REQ-04](#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) | The Austrian CO2 chain is reported and balances per horizon and partner. |

## Introduction

This domain covers the CO2 chain from capture at industrial, power and biogenic point sources
through conditioning and a new pipeline network to geological storage in Austria and abroad.
It answers one question: from which year, along which corridors and at what energy and cost
can Austrian CO2 be captured, transported and permanently stored until 2050?

CC owns the capture options and their energy use, the conditioning of CO2, the CO2 pipeline
network (projects, first years, free expansion), the regional CO2 buffer, geological storage
sites and their potentials in Austria and abroad, the costs CC names, and the reporting of the
Austrian CO2 chain. Booking of CO2 in any budget, the storage permission and the legal cap are
CA (§4.14); CCU plants are SF (§4.13); host plants are IN, HT, BM, H2 and PP.

Today the AT layer implements nothing of the chain; what runs is upstream PyPSA-Eur behaviour
switched on by `config/config.at.yaml` (`co2_network`, `co2_network_liquefaction`, regional
sequestration potentials). Each requirement therefore says in *Rationale* whether upstream
already fulfils it (*upstream*), fulfils it with a configuration change (*config*), or needs
new AT logic (*new*). Research check: fill URL and retrieval date for the Main sources marked
—, done before implementation.

Terms used throughout (Conditioning, Final storage, Last restricted year and Synthetic sink
are in the glossary):
- **Capture option.** A model route that captures CO2 from a host process, in parallel to the
  route without capture (for example `gas for industry` and `gas for industry CC`).
- **Non-dense CO2.** CO2 at capture pressure on the regional `co2 stored` bus; capture and CCU
  use it.
- **Dense CO2.** CO2 conditioned to pipeline pressure (dense or liquid phase) on the regional
  `co2 dense` bus; pipelines connect dense buses.
- **Buffer.** The non-final regional `co2 stored` Store.
- **Project phase.** The horizons up to the last restricted year; CO2 pipelines only from
  project rows.
- **Site file.** The sourced table of Austrian storage sites ([F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file)).
- **Project list.** The AGGM list of Austrian CO2 pipeline projects, held as rows of the SC
  project register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)).

## Non-functional Requirements

### F-CC-08-REQ-01 — The upstream CO2 behaviour CC relies on is pinned and tested

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-08](../FEATURE-MAP.md#f-cc-08), [F-CA-01-REQ-02](carbon-accounting.md#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger) |

**User story.** As an AGGM modeller, I want every upstream CO2 mechanism the AT layer relies on
written down and tested, so that an upstream merge cannot change the CO2 chain unseen.

**Description.** CC relies on upstream PyPSA-Eur for the CO2 buses, the buffer, the
conditioning chain, the sequestration Link, the pipeline topology and the capture routes. CA's
rows of the contract ledger pin the configuration keys ([F-CA-01-REQ-02](carbon-accounting.md#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger) crit. 1); CC adds the
behaviours below. A synthetic test fails when a behaviour changes.

**Acceptance criteria.**
1. The contract ledger lists for CC: the regional `co2 stored` buffer (extendable, cyclic); the
   conditioning chain `co2 stored` → `co2 dense` → `co2 stored`; the one-way sequestration Link
   into `co2 sequestered`; the per-horizon `e_nom_max` rule of `co2 sequestered`; the pipeline
   topology rule; the capture routes in parallel to the uncaptured routes; `co2_vent: false`;
   `co2_sequestration_lifetime`. [I]
2. A synthetic test fails when one of the behaviours of criterion 1 changes. [T]
3. The ledger names for each behaviour whether a CC requirement keeps it or replaces it. [I]

**Rationale and sources.** Upstream as-is today, nothing pinned. Code locations on pypsa-at
`main` @ `1a6ae0821`: `scripts/prepare_sector_network.py` `add_co2_tracking` (:670-885),
`create_network_topology` (:289-347), `add_co2_network` (:888-975); `scripts/solve_network.py`
`add_co2_sequestration_limit` (:178-217). CO2 purity, liability and the perfect-foresight
carry-over stay pinned values, not requirements (non-goals).

**Depends on.** [F-CA-01-REQ-02](carbon-accounting.md#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger).

**Benefit / effort.** Medium: an upstream merge cannot silently change the CO2 chain, which is
entirely upstream. Low: eight ledger rows and one synthetic test.

### F-CC-08-REQ-02 — CC datasets are pinned

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-CC-08](../FEATURE-MAP.md#f-cc-08), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an external researcher, I want every dataset of the CO2 chain pinned at a
version, so that I can reproduce the potentials, projects and costs of a run.

**Description.** CO2Stop is pinned today. The Austrian site file, which AGGM delivers and maintains (region, site, type,
cumulative capacity, annual injection, first year), the Austrian CO2 project list from the
AIT/AGGM CO2Netz study (endpoints, capacity, commissioning year), the regional limits and the
road and rail cost of the synthetic sink, the PCI/PMI list used for validation, and the
CO2Netz, CaCTUS and CCS-Hubs values that enter through TC are not. DA owns the registry rows
and the rule that no dataset resolves to `latest` ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)); CC names the datasets.

**Acceptance criteria.**
1. The dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) holds a row for each of: CO2Stop, the Austrian site file, the AGGM CO2
   project list, the regional limits and cost of the synthetic sink, the second Union
   list of PCI/PMI, the IEA CCUS Projects Database. [I]
2. CO2Netz, CaCTUS and CCS-Hubs are cited with title, date and retrieval date wherever a value
   from them is used. [I]

**Rationale and sources.** Config / new: only CO2Stop is pinned in the dataset registry
([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).

**Depends on.** [F-DA-01](../FEATURE-MAP.md#f-da-01); [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned).

**Benefit / effort.** Low: reproducibility of potentials, projects and costs; results do not
change. Low: registry rows and citations.

### F-CC-08-REQ-03 — The CCS chain is documented

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-CC-08](../FEATURE-MAP.md#f-cc-08), [F-CA-01](../FEATURE-MAP.md#f-ca-01) |

**User story.** As an AGGM stakeholder, I want one page that explains how CO2 is captured,
conditioned, transported and stored in the model and where it deviates from reality, so that I
can read CCS results without reading code.

**Description.** The PyPSA-AT documentation gets a page or section on the CCS infrastructure,
next to CA's accounting page. It states the phases and conditioning steps, the project phase
and the last restricted year, the storage rules, and every deliberate deviation from
reality, above all the synthetic sink.

**Acceptance criteria.**
1. The documentation describes the chain capture → buffer → conditioning → pipeline →
   storage or CCU, with the carriers and buses used. [I]
2. It lists the configurable first years and their defaults with sources. [I]
3. It states every deviation from reality with its reason; at least the synthetic
   sink ([F-CC-02-REQ-02](#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink)) and the reservoirs counted for CO2 storage and for gas or
   hydrogen storage at the same time (Known shortcomings). [I]

**Rationale and sources.** Base-year deviations from reality need very good documentation.

**Benefit / effort.** Low: makes CCS results readable; results do not change. Low: one
documentation page.

## Functional Requirements

### F-CC-01-REQ-01 — Process emissions can be captured on a parallel capture route

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-01](../FEATURE-MAP.md#f-cc-01), [F-CC-07](../FEATURE-MAP.md#f-cc-07), [F-IN-09](../FEATURE-MAP.md#f-in-09) |

**User story.** As an AGGM modeller, I want the model to choose whether to capture process
emissions at extra investment, so that cement, lime and chemicals can reach low emissions
without the model inventing a free sink.

**Description.** Process emissions are an exogenous flow of each industry region. The model
either vents them or sends them through a capture route that costs investment and energy, in
the same way as `gas for industry` and `gas for industry CC`. The generic upstream
`process emissions CC` route is available in the MVP. From 2030 the capture route is
freely optimised; before 2030 its capacity follows [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input). Topology changes are
allowed, after an analysis that shows the effect on the CO2 balance.

**Acceptance criteria.**
1. Every region with process emissions has one uncaptured and one capture route; their sum
   equals the process emissions in every time step. [T]
2. The capture route sends its capture rate to `co2 stored` and the rest to `co2 atmosphere`. [T]
3. From 2030 the capture route is extendable without an upper bound other than the process
   emissions. [T]
4. A topology change to the process-emission routes comes with a written analysis of its effect
   on the CO2 balance. [I]

**Rationale and sources.** Upstream: the routes exist and are always built
(`prepare_sector_network.py:5262-5318`, process emissions CC extendable from 2025, capture 0.9,
electricity only). The 2030 start and the base-year limit ([F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input)) are new.

**Depends on.** [F-IN-09](../FEATURE-MAP.md#f-in-09) (process emissions per subsector); [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input).

**Benefit / effort.** High: process emissions are the hard-to-abate core of Austrian
emissions. Low: mostly upstream; a 2030 start.

### F-CC-01-REQ-02 — Captured CO2 is reported per industry subsector and compared with published pathways

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] [M] | [F-CC-01](../FEATURE-MAP.md#f-cc-01), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-09](../FEATURE-MAP.md#f-in-09), [F-VC-03](../FEATURE-MAP.md#f-vc-03) |

**User story.** As an AGGM stakeholder, I want Austrian capture per industry subsector to stay
within published pathways, so that the CCS volume the model builds is credible.

**Description.** Capture of fossil and process CO2 per horizon is compared with published
Austrian pathways per subsector. A deviation is a validation finding, not a constraint.

**Acceptance criteria.**
1. Austrian capture of fossil and process CO2 is reported per IN subsector and horizon, split after
   the solve by each subsector's share of the region's emissions; no constraint uses the split. [M]
2. Total Austrian capture per horizon (fossil, process and biogenic CO2 together, with the
   biogenic part shown) is reported next to UBA REP-1009 (9.15 Mt captured in 2040, of which about
   4.8 Mt biogenic), and fossil and process capture next to the fossil figure of CO2Netz Table 2-8
   (8.1 / 12.1 / 10.1 Mt/a in 2030 / 2040 / 2050, "CCS residual"); no deviation fails
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]

**Rationale and sources.** New: no check exists. CO2Netz (retrieved 2026-11-05), UBA REP-1009
(retrieved 2026-11-13).

**Depends on.** Research check: what the CO2Netz term "CCS residual" counts, done
before implementation. [F-IN-09](../FEATURE-MAP.md#f-in-09); [F-VC-03](../FEATURE-MAP.md#f-vc-03).

**Benefit / effort.** Medium: makes the validation of capture volumes possible. Low: one
report and one comparison.

### F-CC-01-REQ-03 — Austrian capture sits at real point-source regions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] | [F-CC-01](../FEATURE-MAP.md#f-cc-01), [F-CC-07](../FEATURE-MAP.md#f-cc-07) |

**User story.** As an AGGM modeller, I want CO2 captured in the regions where the large emitters
are, so that pipeline corridors connect real sources.

**Description.** Capture routes sit at the region of their host load (`co2_spatial`). The
regional distribution of Austrian capture capacity is checked against the regional
distribution of ETS point sources.

**Acceptance criteria.**
1. In every horizon, the annual Austrian industrial capture per region is at most the ETS verified
   emissions of 2025 of the industrial point sources in the region
   (Emissionshandelsregister "Stand der Einhaltung"). [V]
2. No Austrian industrial capture capacity sits in a region without an industrial point source. [V]

**Rationale and sources.** Upstream places capture at the host region; the check is new.

**Depends on.** [F-IN-01](../FEATURE-MAP.md#f-in-01) (regional industry distribution).

**Benefit / effort.** Medium: makes the regional placement of capture verifiable. Medium:
ETS registry data aggregated per region and subsector.

### F-CC-02-REQ-01 — Up to the last restricted year, Austrian CO2 pipelines come only from the project list

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) |

**User story.** As an AGGM stakeholder, I want Austrian CO2 pipelines in the near term only where
projects are planned, so that the model does not build a network that nobody plans.

**Description.** Up to the last restricted year (the CO2 key of [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5, default
2035), every Austrian CO2 pipeline is a row of the AGGM project list, held in the SC project
register. CC sets the first year of CO2 pipelines: no CO2 pipeline exists in 2025, the first
Austrian pipeline is the first project row commissioned, and free expansion starts after the
last restricted year. Domestic pipelines have no first-year key of their own. Each row carries its
endpoints, capacity, commissioning year and source (row attributes: [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register) crit. 1);
rows may connect regions the topology finder does not connect. Length and cost follow the same
rule as free-expansion candidates ([F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair), [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)), so that a project corridor
does not lose against a shorter computed corridor in later horizons. Modellers add the rows
from the AIT/AGGM CO2Netz study. A year that falls between solved horizons applies from the
first solved horizon at or after it ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) crit. 2).

**Acceptance criteria.**
1. Up to the last restricted year, no Austrian CO2 pipeline capacity exists except the project
   rows commissioned by that horizon. [T]
2. A project row may connect any two regions, including pairs without a topology candidate. [T]
3. The last restricted year for CO2 is its own configuration value ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5). [T]
4. With the project list switched off ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) per-sector switch), no Austrian CO2 pipeline
   exists up to the last restricted year. [T]

**Rationale and sources.** New. Project lengths follow the common length of their node pair
([F-GG-10-REQ-02](gasgrid.md#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline)), as later corridors do, instead of the project's route length.
CO2Netz routes follow gas corridors (East–West Lower–Upper Austria, North–South Upper
Austria–Carinthia via Styria). Today pipelines are extendable from 2025 without first year
(`add_co2_network`, `prepare_sector_network.py:888-975`).

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register); [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets); [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors); [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned).

**Benefit / effort.** High: decides where Austrian CO2 flows up to the last restricted year. Medium: register rows from CO2Netz and the length and cost rule.

### F-CC-02-REQ-02 — Where no CO2 pipeline can be built yet, captured CO2 leaves through a regional synthetic sink

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CC-08-REQ-03](#f-cc-08-req-03--the-ccs-chain-is-documented), [F-CC-08-REQ-04](#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year), [F-CA-06](../FEATURE-MAP.md#f-ca-06) |

**User story.** As an AGGM modeller, I want small base-year capture to have a destination
without modelling road, rail or a pipeline network that does not exist, so that the base year
stays close to reality.

**Description.** Without a CO2 pipeline, small volumes move by truck and rail to
uses the model does not represent (for example CO2 for beverages and food). In every horizon in which no CO2 pipeline can be built in
an Austrian region, this region may send captured CO2 from its
`co2 stored` bus to a synthetic sink, up to a sourced limit per region, at a road and rail cost
per tonne. The sink stands for that transport and use; it is not storage, and the CO2 is
released again. The sink is gone from the first horizon in which a
pipeline can be built in the region, whether the optimiser builds it or not. Up to the last restricted year
a pipeline can be built in a region when a project row of that horizon ends there
([F-CC-02-REQ-01](#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list)); after it, free expansion makes it possible. CA books the sink flow as an emission ([F-CA-06-REQ-01](carbon-accounting.md#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal)).

**Acceptance criteria.**
1. In 2025 no Austrian CO2 pipeline capacity exists. [T]
2. An Austrian region has one synthetic sink in every horizon in which no project row and no
   free-expansion candidate ends in it. The sink is fed from the region's `co2 stored` bus, limited to the
   region's sourced value and priced at a sourced road and rail cost per tonne. [T]
3. A region has no synthetic sink in a horizon in which a project row or a free-expansion candidate ends
   in it, also when no pipeline is built. [T]

**Rationale and sources.** New. A sink avoids a pipeline network that does not exist and a rail
network the model would need for it. The 2025 capture total stays bounded by CA
([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 3) and the cross-border flow by [F-CC-02-REQ-03](#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects). Reality 2025: no CO2
pipeline in Austria (CO2Netz; ÖNIP 2024 holds no CO2 network).

**Depends on.** [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input); [F-CA-06](../FEATURE-MAP.md#f-ca-06) (booking of the sink). Research check: regional limits of the
synthetic sink (CO2 moved by road and rail per region in the base year) and a road and rail
cost per tonne, done before implementation.

**Benefit / effort.** Medium: base-year capture gets a destination without a fake network.
Medium: regional limits and a road and rail cost need data work.

### F-CC-02-REQ-03 — Up to the last restricted year, CO2 pipelines abroad exist only as PCI/PMI projects

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 4 |

**User story.** As an AGGM stakeholder, I want no CO2 export from Austria before pipelines to
foreign sinks can realistically exist, so that Austrian capture is not cleared by a sink that
is not there.

**Description.** No CO2 PCI/PMI project involves Austria. Up to the last restricted year no
CO2 crosses the Austrian border. CA's flow-zero row of the corridor register closes the
border ([F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit)); CC sets no zero-capacity rule for cross-border pipelines. Abroad, CO2
pipelines exist only as PCI/PMI project rows (OT or SC register). CC supplies the corridor rows;
CA owns the permission and the flow bound.

**Acceptance criteria.**
1. Up to the last restricted year, CO2 pipeline capacity outside Austria exists only on PCI/PMI
   project rows of the second Union list (OJ L 2026/764). [T]

**Rationale and sources.** Second Union list (retrieved 2026-11-13): 17 CO2 projects,
none in Austria, none ending at the Austrian border. Today pipelines to every electrically
connected neighbour are extendable from 2025.

**Depends on.** [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit); [F-SC-06](../FEATURE-MAP.md#f-sc-06); [F-OT-01](../FEATURE-MAP.md#f-ot-01) (if PCI/PMI rows come from TYNDP).
Research check: promoters and commissioning years of the CO2 projects of the second Union list
of PCI/PMI, done before implementation.

**Benefit / effort.** High: removes the largest base-year error of the chain. Low: PCI/PMI
rows abroad; the border bound is CA's.

### F-CC-02-REQ-04 — After the last restricted year the CO2 network expands freely, transit included

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit) crit. 2, [F-CC-08-REQ-04](#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) |

**User story.** As an AGGM modeller, I want the CO2 network to expand freely in the long term,
including flows through Austria, so that the model finds the cost-optimal European network.

**Description.** After the last restricted year, every candidate of the upstream topology
finder is extendable in Austria and abroad, in both directions; CO2 may enter Austria and
leave it again. Candidate lengths are the common lengths of their node pairs
([F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair)); their costs carry the terrain factor, which makes alpine corridors such as
IT–AT–DE expensive ([F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)).

**Acceptance criteria.**
1. After the last restricted year, every CO2 pipeline candidate is extendable and
   bidirectional. [T]

**Rationale and sources.** Upstream after the first year: candidates are bidirectional and
extendable. Transit is allowed, because the CCS ban (RIS 20007616 §2) covers exploration and
storage, not transport.

**Depends on.** [F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair); [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor).

**Benefit / effort.** High: long-term export and transit change Austrian capture and
storage. Low: upstream behaviour after the last restricted year.

### F-CC-02-REQ-05 — CO2 pipelines take the common length of their node pair

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-GG-10-REQ-02](gasgrid.md#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline), [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor) |

**User story.** As an AGGM modeller, I want CO2 pipeline lengths close to real routes and equal
to those of other pipelines on the same corridor, so that pipeline cost and corridor choice are
realistic.

**Description.** Free-expansion candidates come from the upstream topology finder. Every CO2
pipeline, project row or free-expansion candidate, has the length that GG sets for its node
pair ([F-GG-10-REQ-02](gasgrid.md#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline)): the routed gas-corridor length where a gas corridor
joins the nodes, else the distance between the bus coordinates times the common detour factor.
On top of the length, the terrain factor scales the cost; the cost rule is
[F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor) crit. 1.

**Acceptance criteria.**
1. Free-expansion CO2 pipeline candidates come from the upstream topology rule. [T]
2. The length of every CO2 pipeline, project row or free-expansion candidate, equals the length
   of its node pair under [F-GG-10-REQ-02](gasgrid.md#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline). [T]

**Rationale and sources.** Upstream topology (`build_transmission_topology.py`): candidates
between bus coordinates, great-circle length times `lines.length_factor` 1.25. CO2Netz routes
follow the gas corridors, so routed gas lengths fit them. One length per node pair keeps
project corridors comparable with existing gas and hydrogen pipelines and with later candidates.

**Benefit / effort.** Medium: realistic pipeline cost and corridor choice. Low: uses the GG
length table.

### F-CC-02-REQ-06 — Each region keeps a non-final CO2 buffer

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CC-08-REQ-01](#f-cc-08-req-01--the-upstream-co2-behaviour-cc-relies-on-is-pinned-and-tested) |

**User story.** As an AGGM modeller, I want a small, costed buffer of non-dense CO2 per region,
so that capture, CCU and pipelines need not balance in every time step while final storage
stays final.

**Description.** The upstream regional `co2 stored` Store stays: extendable, cyclic, priced by
the TC cost row for CO2 storage tanks. It is the only non-final CO2 storage. Its volume stays
unbounded and cost-limited, as upstream; the built volume is reported and checked against a
sourced reference. A per-region bound from a sourced tank size is added if that check fails.

**Acceptance criteria.**
1. Every region with a `co2 stored` bus has one extendable, cyclic buffer Store with the TC cost
   of a CO2 storage tank. [T]
2. No other non-final CO2 Store exists. [T]
3. The built buffer volume per region and horizon is reported next to the sourced reference. [M]

**Rationale and sources.** Upstream as-is (`prepare_sector_network.py:753-762`). The buffer is
kept and pinned ([F-CC-08-REQ-01](#f-cc-08-req-01--the-upstream-co2-behaviour-cc-relies-on-is-pinned-and-tested)); hub or CCU-site buffers are a candidate.

**Depends on.** Research check: a sourced reference size of regional CO2 buffer tanks,
done before implementation.

**Benefit / effort.** Medium: makes the buffer volume verifiable. Low: upstream Store,
one report and one comparison.

### F-CC-03-REQ-01 — Geological storage is final

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-03](../FEATURE-MAP.md#f-cc-03) |

**User story.** As an AGGM stakeholder, I want CO2 in geological storage to stay there, so that
stored CO2 is never reused for e-fuels or released.

**Description.** Sequestration is Endlagerung: CO2 enters a `co2 sequestered` Store through a
one-way Link and never leaves it, neither to CCU nor to the atmosphere.

**Acceptance criteria.**
1. No component withdraws CO2 from a `co2 sequestered` Store. [T]
2. A `co2 sequestered` Store does not cycle and never decreases within a horizon. [T]
3. No Link connects a `co2 sequestered` bus to `co2 atmosphere`, `co2 stored` or `co2 dense` as
   output. [T]

**Rationale and sources.** Upstream as-is (one-way sequestration Link, `co2_vent: false`).

**Benefit / effort.** High: the core property of the sink. Low: upstream behaviour and
tests.

### F-CC-03-REQ-02 — Austrian storage sites come from a sourced site file

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-CC-03](../FEATURE-MAP.md#f-cc-03), [F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria) |

**User story.** As an AGGM stakeholder, I want Austrian storage potentials from a sourced
Austrian site file, so that domestic CO2 sinks rest on Austrian knowledge, not on a European
default.

**Description.** A sourced site file lists the Austrian storage sites: region, site
or field group, type (depleted gas field, oil field, aquifer), cumulative capacity, annual
injection, first year, source. It overrides CO2Stop for Austria. The sites lie in the regions
of the existing gas storage (Weinviertel; Upper Austria).

**Acceptance criteria.**
1. Austrian `co2 sequestered` potentials come only from the site file. [T]
2. Every row of the site file names region, site, type, cumulative capacity (Mt), annual injection
   (Mt/a), first year and source. [I]
3. Every site lies in a region that holds existing gas storage or a field named in CO2Netz Table
   2-7 or CaCTUS Table A1. [I]
4. The site file's total capacity is compared with CO2Netz (about 150 Mt operator evaluation) and
   CaCTUS (about 300 Mt static) and lies within or below that range, or the deviation is
   explained. [V]

**Rationale and sources.** New. Today Austria has no potential: `include_onshore: false`
(`config.at.yaml:121`) and CO2Stop's eight Austrian units carry 0 Mt conservative estimate.

**Depends on.** [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned). Research check: sourced values per Austrian site (cumulative
capacity, annual injection, first year), done before implementation.

**Benefit / effort.** High: Austria's own sink. Medium: site values from CO2Netz, CaCTUS
and the research check.

### F-CC-03-REQ-03 — Every site has a cumulative capacity and an annual injection limit, without compounding

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-03](../FEATURE-MAP.md#f-cc-03), [F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria), pypsa-eur#2368, pypsa-eur#2369 |

**User story.** As an AGGM modeller, I want each storage site limited per year and over its
lifetime, so that a reservoir is not filled faster or fuller than it can be.

**Description.** Each site has a cumulative capacity (Mt) and a maximum annual injection
(Mt/a). Abroad the annual limit is 1/25 of the cumulative capacity, because CO2Stop gives no injection
rate; in Austria it comes from the site file. The annual limit applies in each solved horizon; the cumulative capacity is consumed
across horizons. Adding a horizon never adds new capacity to a site.

**Acceptance criteria.**
1. Injection into a site within one horizon year is at most its annual injection limit. [T]
2. Cumulative injection into a site over all solved horizons, each weighted by the years it
   stands for ([F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps)), is at most its cumulative capacity. [T]
3. The cumulative capacity of a site is the same in every horizon. [T]
4. Outside Austria the annual limit of a site equals its cumulative capacity divided by the configured
   years of storage, default 25. [T]

**Rationale and sources.** Config / new. Today the per-region annual limit is
potential / `years_of_storage` (25) as `e_nom_max` of one Store per horizon; old Stores stay,
so the allowance compounds (pypsa-eur#2368; PR #2369 open on 2026-11-13).

**Depends on.** [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file).

**Benefit / effort.** High: compounding overstates storage abroad, the main sink. Medium:
adopt pypsa-eur#2369 or an AT fix.

### F-CC-03-REQ-04 — Storage takes CO2 as fast as it arrives

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-03](../FEATURE-MAP.md#f-cc-03) |

**User story.** As an AGGM modeller, I want no hourly injection limit at a site, so that the
annual limits alone shape storage.

**Description.** CO2 reaching a site is injected in the same time step. There is no separate
hourly injectivity limit beyond the annual and cumulative limits.

**Acceptance criteria.**
1. The sequestration Link of a site has no hourly capacity limit. [T]

**Rationale and sources.** Upstream as-is (sequestration Link `p_nom` infinite). The annual
limit binds, and the buffer and the conditioning chain smooth the arriving flow. An hourly injectivity limit is a candidate.

**Benefit / effort.** Low: confirms upstream. Low: one test.

### F-CC-03-REQ-05 — Austrian storage opens at a configurable first year and is capped

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CC-03](../FEATURE-MAP.md#f-cc-03), [F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria) |

**User story.** As an AGGM stakeholder, I want Austrian storage only from a plausible first year
and within the legal cap, so that results follow the draft law.

**Description.** Austrian storage is off before a configurable first year (default 2032); from
that year it is on and capped by CA's legal cap. With CA's toggle off ([F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria)) it is
off in every horizon. CA owns the toggle and the cap; CC owns the
first year per site and the geological limits.

**Acceptance criteria.**
1. Before the configured first year no Austrian `co2 sequestered` Store takes CO2. [T]
2. The first year is one configuration value, default 2032; a site's own later first year
   overrides it. [T]
3. A first year between two solved horizons takes effect from the first solved horizon at or after
   it. [T]
4. The workflow stops with an error naming the configuration keys when a horizon has Austrian
   CO2 pipeline capacity while Austrian storage, cross-border CO2 flow and CCU routes are all
   unavailable in that horizon. [T]

**Rationale and sources.** New. An Austrian CO2 network without any sink is an inconsistent
configuration and fails loud. 2032: CCS-Hubs "im optimistischsten Fall bis 2032"; CO2Netz: injection not before 2035. KSp-G bill §19(6): 3 Mt/a until 2029-12-31,
7 Mt/a from 2030 to 2034 (139/ME and Regierungsvorlage 800 d.B.); CA applies 7 Mt/a
from horizon 2030 ([F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria)).

**Depends on.** [F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria); [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file).

**Benefit / effort.** High: decides whether Austria has a domestic sink. Low: one first-year
key and a configuration check.

### F-CC-03-REQ-06 — Each geological potential counts once

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] | [F-CC-03](../FEATURE-MAP.md#f-cc-03) |

**User story.** As an AGGM modeller, I want every reservoir counted once, so that the storage
abroad is not doubled.

**Description.** The regional potential is the sum of distinct CO2Stop attributes (gas fields,
oil fields, aquifers). An attribute that is itself a sum of others is not added: the attribute
"conservative estimate Mt" is dropped from `config.at.yaml`.

**Acceptance criteria.**
1. The clustered potential of each region that takes its potential from CO2Stop equals the sum of the gas, oil and aquifer attributes
   of CO2Stop, each counted once. [T]

**Rationale and sources.** Config. `config.at.yaml:116-120` lists "conservative estimate Mt"
(the sum of the other three, `build_co2_sequestration_potentials.py:185-190`) next to GAS, OIL
and aquifer; upstream removed it in pypsa-eur PR #2086 (2026-08-12) to avoid double counting.

**Benefit / effort.** High: halves a wrong sink abroad. Low: one configuration line.

### F-CC-03-REQ-07 — Potentials abroad are offshore unless a PCI/PMI project validates an onshore site

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [V] | [F-CC-03](../FEATURE-MAP.md#f-cc-03), [F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria) |

**User story.** As an AGGM stakeholder, I want foreign storage only where it is plausible, so
that Austrian CO2 is not cleared by unsourced onshore sinks.

**Description.** CC owns the storage potentials and injection limits abroad. They are set per site; no
EU-wide potential per horizon applies. Abroad, potentials come from CO2Stop offshore regions. An onshore site abroad
is added only where a PCI/PMI project of the second Union list stores CO2 there. EU potentials
are compared with the storage capacities of PCI/PMI projects.

**Acceptance criteria.**
1. Outside Austria, an onshore region has a potential only if a PCI/PMI project names storage in
   it. [T]
2. Modelled potentials per country are compared with the storage of PCI/PMI projects in that
   country; a country with modelled storage but no project is reported. [V]
3. No constraint limits the summed sequestration of all countries per horizon. [T]

**Rationale and sources.** Config / new. All 17 CO2 projects of the second Union list store
offshore or at coastal sites (retrieved 2026-11-13).

**Depends on.** [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned).

**Benefit / effort.** Medium: credible sinks abroad. Medium: mapping of PCI/PMI projects to
regions.

### F-CC-05-REQ-01 — One cost data set serves every CC technology in every region

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-05](../FEATURE-MAP.md#f-cc-05), [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-TC-07](../FEATURE-MAP.md#f-tc-07) |

**User story.** As an AGGM modeller, I want the same cost for a CC technology in every country,
so that differences in results come from the system, not from cost tables.

**Description.** Capture, conditioning, buffer and storage costs come from one data set owned by
TC and are equal in all modelled countries and regions. Only pipeline construction differs, by
terrain and through project rows.

**Acceptance criteria.**
1. Every capture, conditioning and buffer component takes its cost from the TC cost file, equal
   in all regions. [T]
2. Every CC cost row names its source (CO2Netz, CaCTUS, technology-data) through TC. [I]

**Rationale and sources.** Upstream as-is (one global cost table). TC owns the cost data.
CaCTUS holds flat €/t only (storage 15, transport 45, Table A3); CO2Netz Table 4-8 holds
pipeline CAPEX per DN.

**Depends on.** [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-TC-07](../FEATURE-MAP.md#f-tc-07).

**Benefit / effort.** Low: confirms the upstream global cost table. Low: source per cost
row through TC.

### F-CC-05-REQ-02 — CO2 pipeline costs carry a terrain factor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-05](../FEATURE-MAP.md#f-cc-05), [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global) |

**User story.** As an AGGM stakeholder, I want alpine CO2 pipelines to cost more than lowland
ones, so that the model's corridors reflect the terrain.

**Description.** Every CO2 pipeline, project or free expansion, in Austria and abroad, carries a
terrain factor on its per-km cost. TC owns the rule and the values: a sourced terrain rule
(slope or elevation class per region) that applies to CO2 pipelines EU-wide, to project rows
and to free expansion; CC requires it. Project rows
use the same length rule and terrain factor as free expansion and, without a published plan cost, the same per-km cost ([F-CC-02-REQ-05](#f-cc-02-req-05--co2-pipelines-take-the-common-length-of-their-node-pair)).

**Acceptance criteria.**
1. Every CO2 pipeline, free-expansion candidate or project row without a published plan cost,
   has a cost equal to the TC per-km cost times its length times its terrain factor and the country
   price level of [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global); a project row with a published plan cost carries that cost
   ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) criterion 8). [T]
2. The terrain rule names its source and its regional resolution. [I]

**Rationale and sources.** New. The terrain factor applies EU-wide. It is a carrier-specific
factor for CO2; a common terrain model for all carriers, electricity included, is a TC
candidate. [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global) lists CO2 pipelines among the cases whose cost
differs by place.
CO2Netz has no terrain factor; terrain enters its costs only through routing. Today:
`co2_network_cost_factor: 1`.

**Depends on.** [F-TC-07](../FEATURE-MAP.md#f-tc-07) (terrain rule; TC research check for the terrain source).

**Benefit / effort.** Medium: corridor realism in the Alps. Medium: a sourced terrain rule
applied to every CO2 pipeline.

### F-CC-05-REQ-03 — Storage cost is exogenous and differs only between onshore and offshore

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-05](../FEATURE-MAP.md#f-cc-05), [F-TC-02-REQ-06](technology-costs.md#f-tc-02-req-06--co2-chain-costs-are-sourced-cost-records) |

**User story.** As an AGGM modeller, I want one onshore and one offshore storage cost, so that
Austrian and foreign storage compete fairly.

**Description.** Storage cost per tonne is exogenous and equal inside and outside Austria; the
only distinction is onshore and offshore. TC owns the values.

**Acceptance criteria.**
1. Every onshore site has the same storage cost per tonne, and every offshore site the same. [T]
2. Both values come from the TC cost file with source and lie within the CO2Netz ranges (onshore
   9.8–36.6 €/t, offshore 22.8–85.4 €/t); a value outside names its reason. [I]

**Rationale and sources.** New. CaCTUS gives 15 €/t onshore. The default of 30 €/t lies
within both ranges. The storage cost is the CCS price of research question RQ3; the runs that answer it
vary the cost through the cost overlay file ([F-TC-01-REQ-04](technology-costs.md#f-tc-01-req-04--a-scenario-cost-overlay-file-varies-costs-per-scenario)).

**Depends on.** [F-TC-02-REQ-06](technology-costs.md#f-tc-02-req-06--co2-chain-costs-are-sourced-cost-records).

**Benefit / effort.** Medium: domestic and foreign sinks compete at sourced costs. Low: two
cost values.

### F-CC-06-REQ-01 — Captured CO2 is non-dense, pipelines carry dense CO2, conditioning connects the two

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-06](../FEATURE-MAP.md#f-cc-06) |

**User story.** As an AGGM modeller, I want the phase of CO2 represented where it matters, so
that same-region CCU does not pay pipeline compression and long-distance transport does.

**Description.** Capture and CCU work with non-dense CO2 at the regional bus. Every
cross-region pipeline carries dense CO2. A conditioning Link per region (compression or
liquefaction) moves CO2 from the regional bus to the pipeline bus and carries the conditioning
cost and electricity; an expansion Link moves it back. The MVP has dense-phase pipelines only;
gas-phase transport is a candidate.

**Acceptance criteria.**
1. Capture routes deliver and CCU routes draw at the regional non-dense bus. [T]
2. Every CO2 pipeline connects two dense buses. [T]
3. CO2 moves from the non-dense to the dense bus only through the conditioning Link, which draws
   electricity. [T]
4. CCU in the region of capture draws no dense-phase conditioning electricity. [T]

**Rationale and sources.** Upstream via AT config (`co2_network_liquefaction: true`,
`config.at.yaml:128`; `prepare_sector_network.py:775-818`). The upstream layout is kept; dense
phase at 150 bar (CO2Netz PN150).

**Benefit / effort.** High: compression electricity is large. Low: upstream.

### F-CC-06-REQ-02 — Every conditioning step is counted once, with a sourced energy use

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-CC-06](../FEATURE-MAP.md#f-cc-06), [F-TC-06](../FEATURE-MAP.md#f-tc-06) |

**User story.** As an AGGM stakeholder, I want the electricity of each pressure step counted
exactly once, so that the large conditioning demand is neither missed nor doubled.

**Description.** The conditioning Link carries the whole compression from capture pressure to dense
phase, 0.1051 MWh/t. Capture routes carry no compression: neither its electricity nor its waste heat. They
keep the electricity and heat of the capture process itself and their investment cost.

**Acceptance criteria.**
1. The documentation lists every pressure step of the chain with its start and end pressure,
   energy use and source. [I]
2. No capture route, direct air capture included, has a compression electricity input or a compression
   heat output. [T]
3. CO2 pipelines carry no further compression energy unless a sourced booster value is
   documented. [T]

**Rationale and sources.** New check. Today capture Links carry DEA
`compression-electricity-input` (0.085 MWh/t in technology-data, 0.15 for direct air capture) and the
conditioning Link 0.1051 MWh/t (AIT) on top. The AIT value already covers 0 to 150 bar, so compression is
counted almost twice. CO2Netz Table 4-10 (retrieved 2026-11-13): 0 → 150 bar 105.1 kWh/t, gas to liquid
61.2–70.1 kWh/t, boosters 2.4–4.1 kWh/t. The 30 bar and 120 bar of [F-CC-06](../FEATURE-MAP.md#f-cc-06) are in no source.

**Depends on.** [F-TC-06](../FEATURE-MAP.md#f-tc-06).

**Benefit / effort.** Medium: up to about 0.1 MWh of electricity per tonne of CO2. Low:
the compression input and heat output of the capture Links are removed.

### F-CC-06-REQ-03 — Capture routes keep their upstream energy inputs and costs

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-CC-06](../FEATURE-MAP.md#f-cc-06), [F-CC-07](../FEATURE-MAP.md#f-cc-07), [F-HT-08](../FEATURE-MAP.md#f-ht-08) |

**User story.** As an AGGM modeller, I want capture to use the energy and costs of the upstream
capture routes, so that the MVP adds no unsourced AT capture parameters.

**Description.** In the MVP the AT layer does not differentiate capture options. Every capture
route keeps its upstream topology, energy inputs (electricity at the host region's bus, heat
where upstream has a heat input), capture rate and costs. PyPSA-AT adds no capture parameter. The one exception is compression, which
the conditioning Link carries ([F-CC-06-REQ-02](#f-cc-06-req-02--every-conditioning-step-is-counted-once-with-a-sourced-energy-use)).

**Acceptance criteria.**
1. Every capture route has the inputs, capture rate and cost of its upstream definition; the AT layer changes none of them except the compression of [F-CC-06-REQ-02](#f-cc-06-req-02--every-conditioning-step-is-counted-once-with-a-sourced-energy-use). [T]

**Rationale and sources.** Upstream as-is: heat input for CHP capture; process emissions CC and
industrial capture draw electricity only (`prepare_sector_network.py:5299-5318`). Per-option
values and a heat cost where upstream has no heat input are a candidate.

**Benefit / effort.** Low: keeps capture consistent with upstream. Low: one test.

### F-CC-07-REQ-01 — Base-year capture capacity comes from sourced input

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] | [F-CC-07](../FEATURE-MAP.md#f-cc-07), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 3, 5, [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) |

**User story.** As an AGGM stakeholder, I want capture in the base year to match the plants that
exist, so that the model does not capture millions of tonnes in 2025.

**Description.** Every capture option is available from 2025. Before 2030 its capacity is the
sourced existing capacity (pilots and plants in operation), in Austria from the research check below, abroad
from the IEA CCUS Projects Database; from 2030 it is extendable. A country without an entry has none. This is a named exception to [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous): outside Austria, too, capture
capacity in 2025 does not expand towards the TYNDP corridor; it stays at the sourced existing
capacity in every country.

**Acceptance criteria.**
1. In 2025 the capacity of each capture option per region equals the sourced existing capacity,
   or zero without a source. [T]
2. From 2030 every capture option is extendable. [T]
3. Austrian 2025 capture is compared with the sourced capture of plants in operation in
   2025. [V]

**Rationale and sources.** New. Today every capture option is extendable from 2025 without first
year (`first_technology_occurrence` has no CC entry).
Known Austrian projects (retrieved 2026-11-05): Holcim Mannersdorf C2PATplus, Rohrdorfer
CryoCEM up to 30 kt/a after autumn 2026, RHI Magnesita Hochfilzen 50 kt/a in 2028, voestalpine
pilot; no committed capture at waste, pulp or SMR plants.

**Depends on.** [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year); [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous). Research check: captured CO2 of
Austrian plants in operation in 2025, done before implementation. Research check: the licence of
the IEA CCUS Projects Database allows its use in an open model, done before implementation.

**Benefit / effort.** High: removes the largest base-year error of capture. Medium:
data on plants in operation.

### F-CC-07-REQ-02 — Capture dispatches freely, and its profile is reported

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-CC-07](../FEATURE-MAP.md#f-cc-07), [F-CC-08-REQ-04](#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) |

**User story.** As an AGGM modeller, I want to see how capture operates over the year, so that I
can judge whether baseload or flexible operation results.

**Description.** Capture is bound to its host: per time step it captures at most the CO2 the
host emits, so the host's profile (for example the industrial demand profile) limits it. Within
that bound the model chooses the captured share per time step, as upstream; no further capture
profile is imposed. The capture profile per option is reported at the run's resolution.

**Acceptance criteria.**
1. Captured CO2 of an option per time step is at most the CO2 its host emits in that step. [T]
2. No constraint beyond criterion 1 and the unit-commitment limits of
   [F-TC-14-REQ-01](technology-costs.md#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters) fixes the captured share of a host per time step. [T]
3. For each capture option in Austria, the run reports the utilisation of its capacity per time
   step, its annual full-load hours, its captured CO2 and its annualised cost per tonne
   captured, with the run's temporal resolution. [M]

**Rationale and sources.** Upstream as-is. Sources on operation (retrieved 2026-11-13):
IEAGHG 2012/06 (assessments assume base load), IEAGHG 2020-06 (waste-to-energy about 90 %
availability). Minimum stable load, start-up cost and ramp limits of Austrian capture routes
with fixed capacity are TC's ([F-TC-14-REQ-01](technology-costs.md#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters)).

**Benefit / effort.** Low: reporting only. Low: one report.

### F-CC-07-REQ-03 — Biogenic capture is monitored against sourced potentials

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] [M] | [F-CC-07](../FEATURE-MAP.md#f-cc-07), BM (§4.12), [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) |

**User story.** As an AGGM stakeholder, I want Austrian BECCS volumes checked against realistic
biogenic potentials, so that the national budget does not reward implausible negative
emissions.

**Description.** The national budget rewards negative CO2 booked in Austria, including the CO2 uptake
of biofuels produced in Austria and burnt abroad ([F-CA-06](../FEATURE-MAP.md#f-ca-06)). Austrian biogenic capture and its destination are reported and checked against
a sourced band of biogenic CO2. A sensitivity without the budget credit shows how much of the
result rests on it. BM specifies the biogenic CO2 potential per source ([F-BM-03-REQ-05](biomass.md#f-bm-03-req-05--the-biogenic-co2-potential-is-specified-per-source)); CC reports against it.
A hard cap on biogenic capture is a candidate.

**Acceptance criteria.**
1. Austrian biogenic capture per option and horizon is reported with its destination (CCU,
   Austrian storage, export). [M]
2. Austrian biogenic capture per horizon is reported next to the sourced potentials, which are
   biogenic CO2 available and not captured: CO2Netz Table 2-8
   (9.3 / 9.8 / 10.8 Mt/a in 2030 / 2040 / 2050, plus 0.9 / 1.4 / 1.5 Mt/a biogenic waste),
   CaCTUS (10.5–15.4 Mt/a in 2050); and next to the biogenic capture of UBA REP-1009 (about
   4.8 Mt in 2040). No deviation fails. [V]
3. A sensitivity run without the budget credit for biogenic capture (biogenic capture outside
   negative_ETS, [F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)) reports Austrian biogenic capture next to the default run. [M]

**Rationale and sources.** New. CO2Netz, CaCTUS and UBA REP-1009 give the band.

**Depends on.** [F-CA-06](../FEATURE-MAP.md#f-ca-06) (booking); [F-BM-03-REQ-05](biomass.md#f-bm-03-req-05--the-biogenic-co2-potential-is-specified-per-source) (potential).

**Benefit / effort.** Medium: makes Austrian BECCS volumes verifiable. Low: one comparison
and one sensitivity run.

### F-CC-07-REQ-04 — Power plants and CHPs can be built with capture, to compare with industrial capture

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-CC-07](../FEATURE-MAP.md#f-cc-07), [F-CC-07-REQ-02](#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported), [F-CC-06-REQ-03](#f-cc-06-req-03--capture-routes-keep-their-upstream-energy-inputs-and-costs), [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input) |

**User story.** As an AGGM stakeholder, I want to compare capturing an amount of CO2 at an
industrial site, with a small capture plant at high full-load hours, against capturing it at a
power plant or CHP, with a larger capture plant at lower full-load hours, so that I can judge
where capture costs the system less.

**Description.** Capture at power plants and CHPs uses the upstream new-build plants with
capture: urban central gas CHP CC, urban central solid biomass CHP CC, waste CHP CC and gas
CCGT CC. Gas CCGT CC (`sector.ccgt_cc`) is off upstream and is switched on. Each is a new plant
whose investment covers the plant and its capture unit. They compete with the industrial
capture routes (`gas for industry CC`, `solid biomass for industry CC`, `process emissions CC`),
which are regional and aggregated over the industry subsectors. All options keep their upstream
inputs and costs ([F-CC-06-REQ-03](#f-cc-06-req-03--capture-routes-keep-their-upstream-energy-inputs-and-costs)) and the first years of
[F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input). The trade-off between capture capacity and full-load hours is
endogenous; it is meaningful at 3H or finer.

**Acceptance criteria.**
1. From 2030, gas CHP CC, solid biomass CHP CC, waste CHP CC and gas CCGT CC are extendable in
   every country. [T]
2. For a solved run at 3H or finer, the report of [F-CC-07-REQ-02](#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported) criterion 3 lists every
   Austrian capture option at power plants, CHPs and industry side by side. [M]

**Rationale and sources.** A stakeholder asks whether a small capture plant at an industrial
site (a paper mill) with high full-load hours beats a larger one at a gas CHP with lower
full-load hours for the same captured CO2. Upstream flags: `chp.fuel_cc` (gas, solid biomass),
`waste_to_energy_cc` (on in PyPSA-DE), `ccgt_cc` (off; PyPSA-Eur #2418, 2026-11-16). No OCGT
with capture exists upstream.

**Benefit / effort.** Medium: lets AGGM answer where Austrian capture is cheapest; the effect on
Austrian headline quantities is not quantified. Low: one switch, the report columns of
[F-CC-07-REQ-02](#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported) and one test.

### F-CC-08-REQ-04 — The Austrian CO2 chain is reported and balances per horizon and partner

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] [T] | [F-CC-08](../FEATURE-MAP.md#f-cc-08), [F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting) |

**User story.** As an AGGM stakeholder, I want one table that shows where Austrian CO2 is
captured, moved and stored, so that I can follow every tonne.

**Description.** CC adds infrastructure columns to SF's carbon-flow table, not a second table:
capture per option (fossil and process, biogenic, waste, air), synthetic sink, buffer
change, conditioning electricity, pipeline capacity and flow per corridor, gross import, export
and transit per partner, injection per site. The chain balances per horizon. This full balance
is the identity of the carbon-flow table. Each column has one owner: CC owns capture, pipelines
and storage; SF owns CCU use by origin ([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)), which the balance reads; CA owns the
booking columns ([F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting)). The IAMC export does not contain these columns in the MVP.

**Acceptance criteria.**
1. The carbon-flow table holds the CC columns per horizon for Austria. [M]
2. Capture, including capture from the air, equals CCU plus Austrian injection plus net export plus
   synthetic sink plus buffer change, per horizon, within 0.1 % of the captured amount. [T]
3. Gross import, export and transit are reported per partner country. [M]
4. Every run reports, per horizon, the Austrian CO2 pipeline capacity and length next to the storage cost
   per tonne and the Austrian CCS chain cost per tonne stored: annual capital and operating cost of
   capture, conditioning, pipelines and storage, divided by the Austrian CO2 stored. [M]

**Rationale and sources.** New.

**Depends on.** [F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu); [F-WF-15](../FEATURE-MAP.md#f-wf-15).

**Benefit / effort.** Medium: the balance identity makes the CO2 chain verifiable. Medium:
new columns of the carbon-flow table.

## Relevant related domains and requirements

| Item | Owner | CC role |
|---|---|---|
| Austrian storage toggle and legal cap ([F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria)); DAC ([F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria)); permission, booking and the flow-zero register row that closes the border up to the last restricted year ([F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-07-REQ-02](carbon-accounting.md#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2)); every booking of captured, transported, stored and reused CO2 ([F-CA-06](../FEATURE-MAP.md#f-ca-06)); the national budget that drives BECCS ([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year)); the 2025 capture limit and zero 2025 cross-border flow ([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 3, 4, 5); the ledger ([F-CA-01-REQ-02](carbon-accounting.md#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger)); the reporting columns ([F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting)) | CA §4.14 | supplies sites, potentials, project lists, first years and energy use |
| CCU plants; the carbon-flow table and its CCU-by-origin columns ([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)); pyrolysis carbon ([F-SF-01-REQ-01](synthetic-fuels.md#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation)) | SF §4.13 | adds columns to the carbon-flow table |
| BECCS and biogas-upgrading host plants; biogenic CO2 potential per source ([F-BM-03-REQ-05](biomass.md#f-bm-03-req-05--the-biogenic-co2-potential-is-specified-per-source)); BioSNG and bioH2 CC start years ([F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)) | BM §4.12 | capture options at BM hosts; biogenic monitoring ([F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials)) |
| Process emissions per subsector and host plants ([F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-09](../FEATURE-MAP.md#f-in-09)) | IN §4.8 | process-emission capture ([F-CC-01](../FEATURE-MAP.md#f-cc-01)) |
| Waste CHP CC host plants and heat buses for capture heat ([F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-HT-09](../FEATURE-MAP.md#f-ht-09)) | HT §4.7 | capture options at HT hosts |
| SMR CC hosts; gas and hydrogen stores in the same regions ([F-H2-08-REQ-01](h2.md#f-h2-08-req-01--underground-storage-sites-and-potentials)) | H2 §4.11 | none: shared reservoir volumes are a Known shortcoming and a CC candidate |
| Methane pipeline retrofit priority ([F-GG-08-REQ-02](gasgrid.md#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity)) | GG §4.10 | non-goal: no methane-to-CO2 retrofit |
| Gas CHP CC and Allam hosts | PP §4.5 | capture options at PP hosts |
| Project register, per-sector switch and last restricted year ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)); net-flow rows ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)) | SC §4.18 | CO2 project rows and CO2 last restricted year ([F-CC-02-REQ-01](#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list)) |
| Project-register mechanics: row attributes ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register) crit. 1) and the rule that a commissioning year between solved horizons takes effect from the first solved horizon at or after it ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) crit. 2) | SC §4.18 | none: applies to CO2 project rows ([F-CC-02-REQ-01](#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list)) |
| Cost values, per-km rule, terrain rule ([F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global) with its CO2 exception); a common terrain model for all carriers is a TC/EG/SC candidate | TC §4.16 | requires the carrier-specific terrain factor for CO2 ([F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)) and one cost data set ([F-CC-05-REQ-01](#f-cc-05-req-01--one-cost-data-set-serves-every-cc-technology-in-every-region)) |
| Base-year rule: no extendable Austrian asset; abroad, expansion up to the TYNDP corridor ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)) | TC §4.16 | named exception: capture capacity stays at its sourced existing value in 2025 in every country ([F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input)) |
| PCI/PMI CO2 rows if imported from TYNDP; ENTSOG TYNDP 2024 lists 4 CO2 investments, none in Austria ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) | OT §4.17 | rows abroad up to the last restricted year ([F-CC-02-REQ-03](#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects)) |
| Mapping of legal years onto model years ([F-RG-08-REQ-04](regulatory-constraints.md#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)) | RG §4.15 | follows it for the first storage year and the cap ([F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped)) |
| Tolerances | VC §9 | validation checks ([F-CC-01-REQ-02](#f-cc-01-req-02--captured-co2-is-reported-per-industry-subsector-and-compared-with-published-pathways), [F-CC-01-REQ-03](#f-cc-01-req-03--austrian-capture-sits-at-real-point-source-regions), [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials)) |
| The statistics store | WF §7.5 | chain reporting ([F-CC-08-REQ-04](#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)) |
| Sensitivities (ban on and off, potential low and high, first years, project list on and off) | SN §6 | none |
| Dataset rows; the rule that no dataset resolves to `latest` ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | DA §5 | names the CC datasets ([F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned)) |

## Non-goals

- **Retrofitting methane pipelines to CO2.** Reason: hydrogen retrofits take precedence and
  pressure levels differ. CO2Netz: only about 66 km of methane pipeline are reusable, for the
  gas phase only.
- **Tracking the origin of CO2 in storage and CCU products** (RED III style). Reason: not needed
  for PyPSA-AT's questions.
- **Withdrawal from final storage and reuse of sequestered CO2 for e-fuels.** Reason: storage is
  Endlager ([F-CC-03-REQ-01](#f-cc-03-req-01--geological-storage-is-final)).
- **CO2 purity and quality, storage liability, CO2 venting, the perfect-foresight carry-over of
  `co2 sequestered`.** Reason: pinned upstream values, no AT decision ([F-CC-08-REQ-01](#f-cc-08-req-01--the-upstream-co2-behaviour-cc-relies-on-is-pinned-and-tested)).
- **Booking of captured, transported, stored and reused CO2, the national budget, the storage
  permission and legal cap.** Reason: CA owns them (§4.14).

## Known shortcomings

- **Shared reservoir volumes.** Reservoirs that are current or former gas storage (CaCTUS: 7
  of 30 fields, 32.1 Mt) can be counted for CO2 storage and for gas or hydrogen storage at the
  same time, so Austrian storage volumes may be overstated when the CO2 storage toggle is on
  ([F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file)). Coupled volumes per reservoir (see Candidates) would remove it.
- **No terrain factor yet.** Until TC's terrain rule exists, CO2 pipelines cost the same per km
  in the Alps and in the lowlands, so cross-alpine corridors are too cheap
  ([F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor)). TC's sourced terrain rule removes it.
- **Capture at power plants means a new plant.** Existing Austrian CHPs and gas power plants
  cannot be retrofitted with capture, so capture at a power plant always pays for a new plant,
  while industrial capture pays only for the capture unit. Industrial capture is regional and
  aggregated over subsectors, so a single site such as a paper mill is not visible, and capture
  costs are linear, so a small plant costs as much per unit as a large one. Comparisons of
  industrial and power-plant capture ([F-CC-07-REQ-04](#f-cc-07-req-04--power-plants-and-chps-can-be-built-with-capture-to-compare-with-industrial-capture)) therefore favour industrial
  capture. A capture add-on for existing plants (see Candidates) would remove the first part.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Rail and road transport of CO2 ([F-CC-04](../FEATURE-MAP.md#f-cc-04)); the base scenario has pipeline transport only | [F-CC-02-REQ-02](#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink) | CC |
| CO2 hubs and last-mile collection (AIT CCS-Hubs, 7 hub candidates) | CCS-Hubs; [F-CC-04](../FEATURE-MAP.md#f-cc-04) | CC |
| Gas-phase CO2 collection grids (PN40, 10–35 barg) feeding the dense trunk | CO2Netz | CC / TC |
| Buffer storage at hubs or CCU sites beyond the regional buffer | [F-CC-02-REQ-06](#f-cc-02-req-06--each-region-keeps-a-non-final-co2-buffer) | CC / SF |
| Hard cap on Austrian biogenic capture by BM's sourced potential | [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials) | CC / BM |
| Coupled volumes per reservoir: CO2 storage against gas and hydrogen storage | CaCTUS; Kulich & Ott | CC |
| Per-region bound on the `co2 stored` buffer from a sourced tank size, if the buffer check fails | [F-CC-02-REQ-06](#f-cc-02-req-06--each-region-keeps-a-non-final-co2-buffer) criterion 3 | CC |
| Pipeline booster compression energy for long dense-phase routes | CO2Netz Table 4-10 | CC / TC |
| One AT list of capture options (host route, availability, capture rate, electricity, heat input or heat cost per option; one capture cost row); post-MVP | [F-CC-06-REQ-03](#f-cc-06-req-03--capture-routes-keep-their-upstream-energy-inputs-and-costs) | CC / TC |
| Capture add-on for existing and new Austrian gas CHPs, gas power plants, waste and biomass CHPs (endogenous CC retrofitting): the host emits to a flue-gas bus that a vent or an extendable capture unit takes; capture costs per size class; separate industrial capture hosts per subsector (e.g. pulp and paper) | [F-CC-07-REQ-04](#f-cc-07-req-04--power-plants-and-chps-can-be-built-with-capture-to-compare-with-industrial-capture) | CC / TC / IN |
| Hourly injectivity limit per site (annual limit / 8760 times a sourced peak factor) | [F-CC-03-REQ-04](#f-cc-03-req-04--storage-takes-co2-as-fast-as-it-arrives) | CC |
| List of excluded cross-alpine corridors for the topology finder (e.g. IT–AT–DE), next to the terrain factor | [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor) | CC / TC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| CO2Netz: AIT, MUL, AGGM, Frontier Economics, *Machbarkeitsstudie über ein CO2-Sammel- und Transportnetz in Österreich*, October 2024, for BMK (https://www.ait.ac.at/fileadmin/user_upload/CO2Netz_Bericht_241007.pdf; the BMLUK copy `241007-v4_Bericht_CO2Netz_Barrierefrei.pdf` is byte-identical) | [F-CC-01-REQ-02](#f-cc-01-req-02--captured-co2-is-reported-per-industry-subsector-and-compared-with-published-pathways), [F-CC-02-REQ-01](#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list), [F-CC-02-REQ-02](#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink), [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file), [F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped), [F-CC-05-REQ-01](#f-cc-05-req-01--one-cost-data-set-serves-every-cc-technology-in-every-region), [F-CC-05-REQ-02](#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor), [F-CC-05-REQ-03](#f-cc-05-req-03--storage-cost-is-exogenous-and-differs-only-between-onshore-and-offshore), [F-CC-06-REQ-01](#f-cc-06-req-01--captured-co2-is-non-dense-pipelines-carry-dense-co2-conditioning-connects-the-two), [F-CC-06-REQ-02](#f-cc-06-req-02--every-conditioning-step-is-counted-once-with-a-sourced-energy-use), [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned), non-goal on retrofit. Key values: gas-phase collection grids PN40 at 10–35 barg feed a dense-phase trunk PN150 at 85–145 barg; compression from 0 bar to 150 bar 105.1 kWh/t, gas to liquid 61.2–70.1 kWh/t, boosters from 85 bar 2.4–4.1 kWh/t (Table 4-10); pipeline CAPEX in EUR/m per DN for PN40 and PN150 (Table 4-8); no terrain factor, terrain enters through routing; biogenic CO2 supply 9.3 / 9.8 / 10.8 Mt/a in 2030 / 2040 / 2050 plus 0.9 / 1.4 / 1.5 Mt/a biogenic waste (Table 2-8); 29 anonymised candidate fields in the Vienna Basin and the Upper Austrian Molasse, operator evaluation about 150 Mt and 5.9 Mt/a (Table 2-7); injection in Austria not before 2035; cross-border connections from 2033; export at Überackern/Burghausen (DE), Arnoldstein/Tarvisio (IT) and Nußdorf am Inn (DE) in 2040/50; onshore storage 9.8–36.6 €/t, offshore 22.8–85.4 €/t | 2026-11-05, 2026-11-13 |
| CaCTUS: Klimafonds ACRP14 final report, 2025-04-30 (https://www.klimafonds.gv.at/wp-content/uploads/2025/10/C265120-ACRP14-CaCTUS-KR21KB0K00001-EB.pdf). 73 hydrocarbon fields, about 300 Mt static, 264 Mt in 30 fields above 2 Mt (Table A1, with injectivity = capacity / 30 a); 7 of these 30 fields (32.1 Mt) are or were gas storage; flat costs storage 15 €/t, transport 45 €/t (Table A3), no per-km pipeline cost; biogenic emissions 10.5–15.4 Mt/a in 2050 | Known shortcoming on shared reservoir volumes, [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file), [F-CC-05-REQ-01](#f-cc-05-req-01--one-cost-data-set-serves-every-cc-technology-in-every-region), [F-CC-05-REQ-03](#f-cc-05-req-03--storage-cost-is-exogenous-and-differs-only-between-onshore-and-offshore), [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned) | 2026-11-13 |
| CCS-Hubs in Österreich: AIT, FFG project 5137900 (https://projekte.ffg.at/projekt/5137900). Hubs, storage and transport "im optimistischsten Fall bis 2032", full capacity "vermutlich nicht vor 2040"; storage 100–200 Mt, 3.5–10 Mt/a; hub candidates Linz, Attnang-Puchheim, Kremsmünster, Vienna, Gänserndorf, Zeltweg, Gleisdorf | [F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned), candidate CO2 hubs | 2026-11-13 |
| KSp-G bill: Bundesministerium für Finanzen, Ministerialentwurf 139/ME XXVIII. GP, 2026-09-22 (https://www.parlament.gv.at/dokument/XXVIII/ME/139/fname_1779478.pdf, Erläuterungen https://www.parlament.gv.at/dokument/XXVIII/ME/139/fname_1779480.pdf), and Regierungsvorlage 800 d.B. XXVIII. GP, 2026-12-02 (https://www.parlament.gv.at/gegenstand/XXVIII/I/800), §19 unchanged: Art. 2 §19(6) national cap 3 Mt/a until 2029-12-31 and 7 Mt/a from 2030-01-01 to 2034-12-31; §19(7) evaluation by 2033-06-30 | [F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped) | 2026-12-10 |
| CCS ban: RIS 20007616, Fassung vom 2026-11-13: ban unchanged; §2 covers exploration and storage, not transport | [F-CC-02-REQ-04](#f-cc-02-req-04--after-the-last-restricted-year-the-co2-network-expands-freely-transit-included), [F-CC-03-REQ-05](#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped) | 2026-11-13 |
| Second Union list of PCI/PMI: Delegated Regulation C(2025) 8144, OJ L 2026/764 of 2026-04-09 (annex read through https://www.qualenergia.it/wp-content/uploads/2025/12/delegated-regulation-second-union-list-projects-common-and-mutual-interest_Annex_en.pdf): 17 CO2 network projects (13.1–13.18), none involves Austria and none ends at the Austrian border. Promoters and commissioning years are a research check (EC transparency platform unreachable on 2026-11-13) | [F-CC-02-REQ-03](#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects), [F-CC-03-REQ-07](#f-cc-03-req-07--potentials-abroad-are-offshore-unless-a-pcipmi-project-validates-an-onshore-site), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned) | 2026-11-13 |
| UBA REP-1009 (Umweltbundesamt Wien 2026, https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep1009.pdf): 31 plants, 9.15 Mt captured in 2040, of which about 4.8 Mt biogenic | [F-CC-01-REQ-02](#f-cc-01-req-02--captured-co2-is-reported-per-industry-subsector-and-compared-with-published-pathways), [F-CC-07-REQ-03](#f-cc-07-req-03--biogenic-capture-is-monitored-against-sourced-potentials) | 2026-11-13 |
| CO2Stop (pinned in the dataset registry, [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), 26-august-2020), potentials abroad | [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file), [F-CC-03-REQ-06](#f-cc-03-req-06--each-geological-potential-counts-once), [F-CC-03-REQ-07](#f-cc-03-req-07--potentials-abroad-are-offshore-unless-a-pcipmi-project-validates-an-onshore-site), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned) | 2026-11-13 |
| technology-data, through TC (§4.16), for every cost and energy value | [F-CC-05-REQ-01](#f-cc-05-req-01--one-cost-data-set-serves-every-cc-technology-in-every-region), [F-CC-06-REQ-02](#f-cc-06-req-02--every-conditioning-step-is-counted-once-with-a-sourced-energy-use) | 2026-11-13 |
| Kulich & Ott, DGMK 2024 (https://dgmk.de/app/uploads/2024/03/41-Kulich.pdf): CCS in depleted gas fields is likely in competition with underground hydrogen storage | Known shortcoming on shared reservoir volumes; candidate coupled volumes | 2026-11-13 |
| GIE AGSI storage listing (https://agsi.gie.eu/api/about?show=listing) and the RAG storage page: Austrian gas storage sites Schönkirchen/Reyersdorf, Tallesbrunn (OMV; Weinviertel); Puchkirchen/Haag, 7Fields, Haidach, Aigelsbrunn (RAG, SEFE, Uniper; Upper Austria and Salzburg) | [F-CC-03-REQ-02](#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file), Known shortcoming on shared reservoir volumes | 2026-11-13 |
| IEAGHG 2012/06 *Operating flexibility of power plants with CCS* and 2020-06 *CCS on waste to energy* (publications.ieaghg.org): capture assessments assume base load; European waste-to-energy lines run at about 90 % availability | [F-CC-07-REQ-02](#f-cc-07-req-02--capture-dispatches-freely-and-its-profile-is-reported), [F-TC-14-REQ-01](technology-costs.md#f-tc-14-req-01--austrian-plants-with-limited-flexibility-are-committable-with-sourced-parameters) | 2026-11-13 |
| PyPSA/pypsa-eur issue #2368 and PR #2369 (open on 2026-11-13): sequestration potentials compound across myopic horizons | [F-CC-03-REQ-03](#f-cc-03-req-03--every-site-has-a-cumulative-capacity-and-an-annual-injection-limit-without-compounding) | 2026-11-13 |
| PyPSA/pypsa-eur PR #2086 (2026-08-12): removes "conservative estimate Mt" to avoid double counting | [F-CC-03-REQ-06](#f-cc-03-req-06--each-geological-potential-counts-once) | — |
| Emissionshandelsregister "Stand der Einhaltung" (ETS verified emissions) | [F-CC-01-REQ-03](#f-cc-01-req-03--austrian-capture-sits-at-real-point-source-regions) | — |
| ÖNIP 2024 (holds no CO2 network) | [F-CC-02-REQ-02](#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink) | — |
| Austrian capture projects: Holcim Mannersdorf C2PATplus, Rohrdorfer CryoCEM, RHI Magnesita Hochfilzen, voestalpine pilot | [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input) | 2026-11-05 |
| ENTSOG TYNDP 2024 (4 CO2 investments, none in Austria) | related domain OT | — |
| IEA CCUS Projects Database, https://www.iea.org/data-and-statistics/data-product/ccus-projects-database | [F-CC-07-REQ-01](#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input), [F-CC-08-REQ-02](#f-cc-08-req-02--cc-datasets-are-pinned) | — |
