# PyPSA-AT: Specification

## 1. Purpose, audience, non-goals, relation to upstream

### 1.1 Purpose
*Intent:* State what PyPSA-AT is for: answering cost-optimal long-term questions about the
Austrian energy system in its European context, for AGGM's planning and for stakeholder
scenarios, with results that are indicative rather than
technical planning statements.

### 1.2 Audience
*Intent:* Modellers at AGGM, stakeholders reading results, external researchers reusing
the model, and upstream contributors; the document is written for energy-system experts
who are not programmers (`REVIEW.md` §4).

### 1.3 Non-goals
*Intent:* The presentation of results (views, plots, maps, the regret matrix and the
UI), upstream features the layer merely inherits,
implementation detail, load-flow or hydraulic feasibility, security of supply (apart from the
70 % line rating), forecasts.

### 1.4 Relation to PyPSA-Eur, PyPSA-DE and Open-TYNDP
*Intent:* Upstream is a dependency described by the contract ledger; the AT layer adds,
replaces or constrains. PyPSA-Eur is the primary upstream and every PyPSA-Eur release is
merged; the requirements assume PyPSA-Eur v2026.11.1. The PyPSA-DE layer (`scripts/pypsa-de/`,
`rules/pypsa-de/`, `data/pypsa-de/`, `config/config.de.yaml`) is imported from a named PyPSA-DE
commit on demand and before each release, last import `dfd0a3c25` (2026-12-11), and counts as
upstream. Every PyPSA-DE feature has a keep-or-drop record, keep by default; kept PyPSA-DE
patches inside PyPSA-Eur files are AT-maintained, marked, and moved out of PyPSA-Eur code when
large ([F-EQ-11](FEATURE-MAP.md#f-eq-11)). The
DE5/DE16 resolution and the KN2045_Mix baseline settings stay; CA sets the German CO2 budget ([F-CA-01](FEATURE-MAP.md#f-ca-01)). Small edits inside
upstream files are allowed when vendoring would cost more, each wrapped in a marked
`Block Maintained by PyPSA-AT` ([F-EQ-08](FEATURE-MAP.md#f-eq-08)). A ledger classifies every
workflow and tooling file as AT-owned, AT-extended, upstream or mixed, with its merge rule
([F-WF-14](FEATURE-MAP.md#f-wf-14)).

Requirements: [Workflow and configuration](domains/workflow.md) ([F-WF-14](FEATURE-MAP.md#f-wf-14));
[Engineering quality](domains/engineering.md) ([F-EQ-05](FEATURE-MAP.md#f-eq-05), [F-EQ-08](FEATURE-MAP.md#f-eq-08), [F-EQ-11](FEATURE-MAP.md#f-eq-11)).

## 2. Personas and primary use cases

### 2.1 Personas
*Intent:* AGGM modeller, AGGM stakeholder (management, ÖNIP, APG), external researcher,
upstream contributor; what each needs from a run and from the documents.

### 2.2 Scenario questions the model must answer
*Intent:* The questions behind the AGID narratives, the MVP and the BOKU coupling:
Austrian gas and hydrogen infrastructure need to 2050, EAG compliance paths, import
dependence, storage roles. The research questions:

- RQ1: Which pipeline infrastructure does Austria need in 2040 and 2050, methane against
  hydrogen?
- RQ2: What role does the gas sector play in a CO2-neutral energy system?
- RQ3: Does Austria need a CO2 pipeline network, and which CCS prices drive its build-out? The CCS
  price is the storage cost per tonne of CO2; the model calculates capture and transport itself.
- RQ4: How does the system reach climate neutrality by 2040 and 2050, and which
  decarbonisation routes are the cheapest? Austrian climate neutrality is defined in
  `GLOSSARY.md`; a scenario imposes it through the Austrian budget
  ([F-CA-01-REQ-08](domains/carbon-accounting.md#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario)).
- RQ5: At which hydrogen import prices does the system shift between imports and domestic
  production?

The questions are broad context and define no model runs. They are answered during the
development process, before MVP delivery.

Requirements: none (context for the domains).

## 3. Model scope

### 3.1 Geography
*Intent:* 34 countries; Austria at NUTS3 (default) or NUTS2, Germany at DE5 or NUTS1,
islands split ([F-SP-01](FEATURE-MAP.md#f-sp-01), [F-SP-03](FEATURE-MAP.md#f-sp-03)). The German
macro regions carry the codes `DEH`, `DEJ`, `DEK`, `DEL`, `DEM`, which are not NUTS codes
([F-SP-07](FEATURE-MAP.md#f-sp-07)). Countries far from Austria may leave the explicit
modelling area, with gas and hydrogen entries at the boundary and no electricity exchange, where the sensitivity analysis shows that
the Austrian results do not change by more than 5 % ([F-SP-08](FEATURE-MAP.md#f-sp-08), [F-PF-02](FEATURE-MAP.md#f-pf-02)).

### 3.2 Sectors and carriers
*Intent:* Electricity, methane, hydrogen, heat, biomass, oil, methanol, CO2 across
industry, transport, residential, services and agriculture, with the AT-specific carriers
(`H2 for industry`, split PHS/hydro components, sectoral electricity loads).

### 3.3 Planning horizons and foresight
*Intent:* Myopic; every five-year horizon from 2025 to 2050 can be run and solves, one-year
steps are a candidate; SP owns the horizon requirements, SN the horizons of each scenario
([F-SP-11](FEATURE-MAP.md#f-sp-11)). Requirements:
[`domains/spatial-temporal-resolution.md`](domains/spatial-temporal-resolution.md) [F-SP-11](FEATURE-MAP.md#f-sp-11).

### 3.4 Spatial and temporal resolution
*Intent:* 365H for tests and development, 3H for the baseline and validation,
segmentation (`1460seg`) for regular runs and sweeps, 1H target after the MVP;
time steps of unequal length are respected by all AT code ([F-SP-10](FEATURE-MAP.md#f-sp-10)); one weather year per run, 2013
being the first calibration year of the baseline and not a representative year; in
principle plausible results for every weather year since 2010; which run proves which criterion
is the table of [F-EQ-01-REQ-02](domains/engineering.md#f-eq-01-req-02--standard-test-configurations) ([F-SP-04](FEATURE-MAP.md#f-sp-04), [F-SP-05](FEATURE-MAP.md#f-sp-05), [F-SN-03](FEATURE-MAP.md#f-sn-03)).
The resolution needed to depict reality sufficiently is determined by comparison with a
3H reference, including time steps of varying length that resolve periods of
relevance finer than others ([F-SP-04](FEATURE-MAP.md#f-sp-04)). The base-year validation does not
need weather year 2025: the 2025 base year runs with any weather year that has a cutout; weather-independent checks (capacities, fleet) apply to every weather year, generation is compared by full-load hours and shares within tolerances, and absolute weather-dependent quantities (cross-border trade, final energy, emissions) are compared strictly only with weather year 2025, which also tightens every tolerance ([F-SN-01-REQ-02](domains/scenarios.md#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios)).

Requirements: [`domains/spatial-temporal-resolution.md`](domains/spatial-temporal-resolution.md)
[F-SP-04](FEATURE-MAP.md#f-sp-04), [F-SP-05](FEATURE-MAP.md#f-sp-05), [F-SP-10](FEATURE-MAP.md#f-sp-10).

## 4. Epics

Each subsection corresponds to one epic of `FEATURE-MAP.md`; the workflow, scenario, data, validation,
performance and engineering epics have their own sections (5–7, 9–11).

### 4.1 Spatial and temporal resolution
*Intent:* Austria is resolved where its infrastructure questions live (NUTS3) without
losing the European context; population and demand keys are correct at that resolution;
the five German macro regions carry codes that collide with no German NUTS code, so a
region code is never mistaken for a Bundesland: `DEH`, `DEJ`, `DEK`, `DEL`, `DEM`, while
the configuration names `AT10DE5` / `AT35DE5` stay ([F-SP-01](FEATURE-MAP.md#f-sp-01)…[F-SP-07](FEATURE-MAP.md#f-sp-07));
the explicit modelling area and the temporal resolution are as small and as coarse as a
comparison shows the Austrian results allow ([F-SP-04](FEATURE-MAP.md#f-sp-04), [F-SP-08](FEATURE-MAP.md#f-sp-08));
one library distributes totals to regions and time steps ([F-SP-09](FEATURE-MAP.md#f-sp-09)); the planning horizons
are SP's ([F-SP-11](FEATURE-MAP.md#f-sp-11)).

Requirements: [`domains/spatial-temporal-resolution.md`](domains/spatial-temporal-resolution.md).

### 4.2 Electricity grid
*Intent:* Only the 50 Hz grid and HVDC links inside `countries` are modelled; the Austrian
transmission grid including the 110 kV feeds of regions without a ≥ 220 kV substation is
selected by documented rules and a sourced override table from a pinned OSM archive, which also
serves the grid outside Austria at ≥ 220 kV; the NTC per border,
direction and snapshot bounds cross-border exchange in every horizon, in tandem with the 70 %
line rating and applied to the zone pair of multi-node countries (zone table §4.17);
cross-border and Austrian capacity grows through TYNDP interconnector and APG / DSO projects as
components of the project register by commissioning year up to the last restricted year shared with
the gas grid (default 2040), cost-optimal afterwards (no NTC
floor); VC validates the Austrian grid against APG data and the NTCs against the OSM capacity
([F-VC-03](FEATURE-MAP.md#f-vc-03))
([F-EG-01](FEATURE-MAP.md#f-eg-01)…[F-EG-03](FEATURE-MAP.md#f-eg-03), [F-EG-05](FEATURE-MAP.md#f-eg-05), [F-EG-06](FEATURE-MAP.md#f-eg-06), [F-EG-10](FEATURE-MAP.md#f-eg-10)…[F-EG-12](FEATURE-MAP.md#f-eg-12)). The grid serves the gas questions: its
accuracy is judged by border exchange, domestic congestion and the growth rule.

Requirements: see [Electricity grid](domains/electricitygrid.md).

### 4.3 Renewable potentials and existing RES capacities
*Intent:* KLIEN potentials cap Austrian PV and wind per horizon; the other countries keep the
land-based potentials of PyPSA-Eur, together with the PEMMDB bands outside Germany; existing
capacity sits where the plants are; profiles reflect alpine reality ([F-RE-01](FEATURE-MAP.md#f-re-01)…[F-RE-05](FEATURE-MAP.md#f-re-05), [F-RE-08](FEATURE-MAP.md#f-re-08)).

Requirements: see [Renewable potentials and existing RES capacities](domains/renewables.md).

### 4.4 Hydropower
*Intent:* Austrian hydro (≈ 60 % of generation; E-Control 45.67 TWh in 2013) is represented with explicit pump, turbine, store and inflow components in three
plant classes (run-of-river, reservoir with natural inflow, pumped storage with natural
inflow), calibrated to E-Control and KLIEN catchment data
with any E-Control weather year since 2000, growing only within the KLIEN run-of-river
corridor and through researched storage projects; elsewhere the fleet per class and the
growth corridors come from PEMMDB and the annual inflow energy from the PEMMDB long-term mean
scaled by the hydro statistic of the weather year, with the hourly shape from the weather year's runoff everywhere
([F-HY-01](FEATURE-MAP.md#f-hy-01)…[F-HY-05](FEATURE-MAP.md#f-hy-05), [F-HY-07](FEATURE-MAP.md#f-hy-07)…[F-HY-10](FEATURE-MAP.md#f-hy-10)). Hydropower plants
of every class, including their curated corrections, are HY (§4.5 keeps the shared register
and powerplantmatching pipeline); the KLIEN hydro expansion limits are HY's as well.

Requirements: see [Hydropower](domains/hydropower.md).

### 4.5 Power plant fleet
*Intent:* The model starts from the real power plant fleet in Austria and Europe: one
deduplicated, complete and classified inventory of powerplantmatching, the E-Control register
and curated, sourced corrections, each input checked against a reference dataset, placed where
the plants stand ([F-PP-01](FEATURE-MAP.md#f-pp-01), [F-PP-03](FEATURE-MAP.md#f-pp-03), [F-PP-09](FEATURE-MAP.md#f-pp-09)). The Austrian 2025 thermal fleet is checked, not calibrated, against
E-Control electricity and full-load hours and Eurostat CHP heat; gas and waste CHPs deliver heat
([F-PP-05](FEATURE-MAP.md#f-pp-05), [F-PP-11](FEATURE-MAP.md#f-pp-11), [F-PP-12](FEATURE-MAP.md#f-pp-12)). The German fleet equals PyPSA-DE; the rest of Europe comes from
powerplantmatching and IRENA calibrated to Eurostat, and from the first TYNDP year on PEMMDB sets
it (§4.17). Unknown build years follow historical additions; plants retire at build year plus
vintage lifetime (TC) unless a sourced date applies ([F-PP-10](FEATURE-MAP.md#f-pp-10)). Existing batteries are in the base
year ([F-PP-13](FEATURE-MAP.md#f-pp-13)); behind-the-meter capacity stays consistent with the load ([F-PP-14](FEATURE-MAP.md#f-pp-14)). The
bioenergy CHP fleet is §4.12 ([F-BM-04](FEATURE-MAP.md#f-bm-04)). Hydropower plants of every class, including
their curated corrections, register small hydro and residual plants, are §4.4 ([F-HY-04](FEATURE-MAP.md#f-hy-04)); PP keeps
the shared register and powerplantmatching pipeline. Nuclear plants
are long-term infrastructure (lifetime 50 years): nuclear capacity expands in any country only
where a researched project in the project register (§4.18) justifies it, in every
planning horizon ([F-PP-07](FEATURE-MAP.md#f-pp-07)). Plants feeding the ÖBB 16.7 Hz traction grid are
outside the 50 Hz fleet regardless of technology ([F-PP-08](FEATURE-MAP.md#f-pp-08)).

Requirements: see [Power plant fleet](domains/powerplants.md).

### 4.6 Electricity demand
*Intent:* The Austrian electricity base load is calibrated to the Statistik Austria NEA,
is scaled by one factor per horizon that calibrates the Austrian system demand to the ÖNIP
projection built on UBA Transition, is distributed to NUTS3 by Austrian sector data without
fixed-ratio heuristics and gets sectoral profiles and a temperature-driven cooling Load;
upstream deductions stay consistent with HT (no negative Loads is SC's); the Austrian
system demand is guarded against ÖNIP by its gross definition; European base load stays as
measured by ENTSO-E ([F-ED-01](FEATURE-MAP.md#f-ed-01)…[F-ED-03](FEATURE-MAP.md#f-ed-03), [F-ED-05](FEATURE-MAP.md#f-ed-05)…[F-ED-11](FEATURE-MAP.md#f-ed-11));
VC supplies the default tolerances of the ED checks. Railway demand, profiles, allocation and its own
activity factor belong to TR §4.9; the ED factor excludes rail and ED retains the
electricity/base-load interface.

Requirements: see `domains/electricity-demand.md`.

### 4.7 Heat sector
*Intent:* Heat demand is space heat and hot water in useful heat, from the NEA in the base year
and the Austrian Heat Map path named by the scenario; district heat grows along a sourced
exogenous path; the 2025 heating stock and district-heat fleet are fixed vintages with sourced
build-year distributions that reproduce the NEA fuel mix; scenarios bound each heat technology's
production per region and horizon; the baseline has no bound on gas boilers, and building law is
documented as not represented
([F-HT-01](FEATURE-MAP.md#f-ht-01)…[F-HT-05](FEATURE-MAP.md#f-ht-05), [F-HT-08](FEATURE-MAP.md#f-ht-08)…[F-HT-11](FEATURE-MAP.md#f-ht-11)).

Requirements: see [Heat sector](domains/heat.md).

### 4.8 Industry demand
*Intent:* Industry Loads are final energy at the plant gate per carrier, sector and region,
incl. feedstock and coal for steel, without anything produced behind the gate; the Austrian
base year comes from the latest pinned NEA and Energiebilanz; after it, Austrian final energy
per sector and carrier follows the NEFI scenario chosen in the configuration, distributed by site keys
that stay constant to 2050; Europe keeps its reference production and DE the PyPSA-DE
updates; electricity follows aligned sector profiles at every node, Austrian gas and
hydrogen for industry measured hourly profiles per NUTS3; process and combustion emissions
are separate, with capture options per source; one switch lets the AGGM estimates replace the
future exogenous Austrian Loads of every mapped carrier without changing production amounts
([F-IN-01](FEATURE-MAP.md#f-in-01)…[F-IN-03](FEATURE-MAP.md#f-in-03), [F-IN-05](FEATURE-MAP.md#f-in-05)…[F-IN-14](FEATURE-MAP.md#f-in-14)).

Requirements: see [Industry demand](domains/industry.md).

### 4.9 Transport demand
*Intent:* Austrian road, rail, aviation and inland shipping have distinct demand definitions
and exogenous activity paths relative to 2025. Road distinguishes the two
mass groups with ICE, EV and H2 kilometre shares,
regional stock and Austrian traffic profiles. TR owns railway demand, allocation, profiles
and growth; ED retains the electricity/base-load interface. Aviation is allocated to the
six physical airport regions and shipping to Danube regions, conserving the Austrian totals
after documented redistribution ([F-TR-01](FEATURE-MAP.md#f-tr-01)…[F-TR-08](FEATURE-MAP.md#f-tr-08)).

Requirements: [Transport demand](domains/transport.md).

### 4.10 Gas grid
*Intent:* The Austrian methane grid is AGGM's, directional, frozen until 2040 except for
known projects and repurposing to hydrogen, with Russian imports blocked, supply unravelled by source and storage
volumes fixed ([F-GG-01](FEATURE-MAP.md#f-gg-01)…[F-GG-14](FEATURE-MAP.md#f-gg-14), [F-GG-16](FEATURE-MAP.md#f-gg-16), [F-GG-17](FEATURE-MAP.md#f-gg-17)).

Requirements: see [Gas grid](domains/gasgrid.md).

### 4.11 Hydrogen
*Intent:* Hydrogen imports follow TYNDP corridors as flat, switchable bands with sourced
prices; the Austrian and European hydrogen grids grow through projects,
repurposing (whole pipes when the rounding is on) and new pipelines along existing corridors, with new connections only after the last restricted year; underground
storage exists only at listed sites and converts from gas at 0.33; hydrogen power plants are
endogenous; existing production is brownfield and the AGGM estimates can set Austrian demand
([F-H2-01](FEATURE-MAP.md#f-h2-01)…[F-H2-10](FEATURE-MAP.md#f-h2-10)).

Requirements: see [Hydrogen](domains/h2.md).

### 4.12 Biomass and biogas
*Intent:* Biomass feedstock supply and use, including fermentation costs, the biomethane
upgrading brownfield and 2025 biogas split, the Austrian bioenergy CHP fleet, bounded
cross-border solid biomass trade, and BM-specific start years and buildout values. Conversion
plants otherwise belong to their output domains. ([F-BM-01](FEATURE-MAP.md#f-bm-01), [F-BM-03](FEATURE-MAP.md#f-bm-03)…[F-BM-06](FEATURE-MAP.md#f-bm-06)).

Requirements: see `domains/biomass.md`.

### 4.13 Synthetic fuels, oil and methane pyrolysis
*Intent:* Carbon flows through synthetic fuels and CCU are traceable and calibrated to the
2025 base year; the supply mix and node balances of the pooled EU oil and methanol buses are
reported (no unravelled buses, no attribution to Austrian consumers); ethanol is mixed into oil;
fossil methanol is an EU-wide supply; carbon-neutral imports are off by default and can be allowed in scenarios; there is no ammonia carrier, and
ammonia is counted at the plant gate as hydrogen for industry plus electricity (in Austria as gas
for industry); methane pyrolysis is off by default, and its carbon is a documented MVP limitation ([F-SF-01](FEATURE-MAP.md#f-sf-01), [F-SF-02](FEATURE-MAP.md#f-sf-02), [F-SF-04](FEATURE-MAP.md#f-sf-04)…[F-SF-11](FEATURE-MAP.md#f-sf-11)).

Requirements: see `domains/synthetic-fuels.md`.

### 4.14 Carbon accounting
*Intent:* National budgets for effort-sharing emissions only (ETS emissions under the EU
cap), Austrian climate neutrality defined on the effort-sharing balance, sequestration limits and
Austrian geological CO2 storage from 2032, capped per year as in the draft
Kohlenstoffspeichergesetz (the CCS ban in force is a toggled sensitivity),
the baseline driven by caps, with exogenous CO2 prices per horizon and the ETS2 price marker as levers that are off by default; modelled Austrian carbon emissions amount to the emissions
reported by the Umweltbundesamt, a NUTS3 disaggregation being nice-to-have
([F-CA-01](FEATURE-MAP.md#f-ca-01)…[F-CA-08](FEATURE-MAP.md#f-ca-08)).

Requirements: see `domains/carbon-accounting.md`.

### 4.15 Regulatory constraints
*Intent:* Austrian energy targets that the model can count are hard constraints, on by default
and switchable: renewable electricity covers consumption from 2030 ([F-RG-01](FEATURE-MAP.md#f-rg-01)), PV, wind,
hydro and biomass reach their EAG targets ([F-RG-02](FEATURE-MAP.md#f-rg-02)), and renewable generation reaches the
EABG totals of 2030 and 2035 and the 2030 values of each Bundesland, as far as weather and potential
allow ([F-RG-19](FEATURE-MAP.md#f-rg-19)). Austria has at least 1 GW of electrolysis
([F-RG-03](FEATURE-MAP.md#f-rg-03)), 5 GW of grid-scale batteries ([F-RG-20](FEATURE-MAP.md#f-rg-20)) and 5 TWh of renewable gas
production ([F-RG-10](FEATURE-MAP.md#f-rg-10)). A target applies from the first horizon at or after its legal year
and stays in force ([F-RG-08](FEATURE-MAP.md#f-rg-08)). One register lists every relevant law and how the model
treats it ([F-RG-07](FEATURE-MAP.md#f-rg-07)). EU fuel and sector targets and the targets of
neighbour countries are candidates. Climate law stays with CA, building law with HT, and border
limits stay with EG.

Requirements: [Regulatory constraints](domains/regulatory-constraints.md).

### 4.16 Technology costs
*Intent:* One chain of sourced cost files (technology-data pinned, the PyPSA-DE overlay, the AT
file on top) on one currency basis (2025 €) sets the costs of every technology. Costs are global:
Austria and the EU see the same values, and a change for Austria applies to the EU. Every cost
change passes a gate, and humans review every sector before MVP ([F-TC-01](FEATURE-MAP.md#f-tc-01)…[F-TC-03](FEATURE-MAP.md#f-tc-03), [F-TC-05](FEATURE-MAP.md#f-tc-05)…[F-TC-14](FEATURE-MAP.md#f-tc-14)).

Requirements: [`domains/technology-costs.md`](domains/technology-costs.md).

### 4.17 Open-TYNDP integration
*Intent:* Every modelled country except Austria and Germany follows the TSO-reported TYNDP /
PEMMDB data of the pinned edition: capacity corridors, the fleet from the first TYNDP year on,
operating data, and storage and transmission projects with realisation categories. Austria
follows Austrian planning, Germany PyPSA-DE ([F-OT-01](FEATURE-MAP.md#f-ot-01)…[F-OT-05](FEATURE-MAP.md#f-ot-05)).
The data arrives through a reproducible extract archived on
Zenodo and one zone table read by every TYNDP consumer ([F-OT-02-REQ-01](domains/opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table),
[F-OT-02-REQ-03](domains/opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo)); the pinned edition is TYNDP 2026.

Requirements: see [Open-TYNDP integration](domains/opentyndp.md).

### 4.18 Solve and constraints wiring
*Intent:* One entry point and one corridor register that unifies every bound
(PyPSA-DE limits, PEMMDB bands, TYNDP lower bounds, hydro corridors, projects) with cumulative
values per planning horizon; no negative loads; one register of known infrastructure projects
with the statuses FID, planned and under discussion. Grid projects enter the asset of their bus
pair with their own cost and build year; non-grid projects form per-technology corridors in which only FID
capacity raises the lower bound. Per-sector settings switch project-based bounds and set the
last restricted year (default 2040); nuclear stays project-bound in every horizon ([F-SC-01](FEATURE-MAP.md#f-sc-01),
[F-SC-02](FEATURE-MAP.md#f-sc-02), [F-SC-05](FEATURE-MAP.md#f-sc-05), [F-SC-06](FEATURE-MAP.md#f-sc-06), [F-SC-09](FEATURE-MAP.md#f-sc-09), [F-PP-07](FEATURE-MAP.md#f-pp-07)). The provenance
of the solved network is [F-SC-08](FEATURE-MAP.md#f-sc-08) (§7.4, §10.2).

Requirements: see [Solve and constraints wiring](domains/solve-constraints.md).

### 4.19 Model coupling
*Intent:* Soft coupling only. **Model coupling** is an exchange with a partner
model or an AGGM planning instrument where deliveries are tied to a specific partner run or
edition, or where PyPSA-AT results flow back to the partner. **Data input** is a published,
frozen dataset that PyPSA-AT reads like any other source, even when a model produced it (NEFI,
JRC-IDEES, ENSPRESO, technology-data, PyPSA-DE/Ariadne, AGGM estimates); the sector domain
that uses it owns it, and DA governs it. PyPSA-AT offers an IAMC reporting layer
for partner models ([F-MC-01](FEATURE-MAP.md#f-mc-01): the variables and definitions of
`maxnutz/pypsa_validation_processing`, vendored and kept as they are, exported on demand;
manual upload to the IIASA Scenario Explorer in the MVP, through the API after it). Research
projects are the first users and couple on their side. The
carbon-cycle model is a candidate ([F-MC-03](FEATURE-MAP.md#f-mc-03)).

Requirements: see [Model coupling](domains/model-coupling.md).

### 4.20 Carbon capture, transport and storage
*Intent:* From which year, along which corridors and at what energy and cost Austrian CO2 can
be captured, transported and permanently stored, in Austria or abroad, until 2050. One list of
capture options with sourced base-year capacity; captured CO2 non-dense, pipelines dense, each
conditioning step counted once; a synthetic sink in regions and horizons where no CO2 pipeline
can be built yet; Austrian CO2 pipelines only from the AGGM project list and no CO2 flow across the Austrian border up to the last restricted year for CO2 (default 2035), then free expansion with transit; final geological storage
from a sourced Austrian site file and validated potentials abroad, without compounding across
horizons; Austrian storage from a configurable first year (default 2032) within CA's legal cap, unless CA's toggle keeps the ban
([F-CC-01](FEATURE-MAP.md#f-cc-01)…[F-CC-03](FEATURE-MAP.md#f-cc-03), [F-CC-05](FEATURE-MAP.md#f-cc-05)…[F-CC-08](FEATURE-MAP.md#f-cc-08)). Booking and the storage permission stay
with CA (§4.14).

Requirements: see [Carbon capture, transport and storage](domains/co2-infrastructure.md).

## 5. Data

### 5.1 Sources
*Intent:* Every data source PyPSA-AT adds (KLIEN, E-Control register and statistics,
Statistik Austria NEA / Kfz-Bestand / RegGemVz, Austrian Heatmap, AGGM gas data and estimates,
FfE profiles, wind production, GeoNames, OSM-AT, TYNDP) appears on one documentation page
generated from the AT registry, with description, owner, link, licence, attribution, archive
status, party and kind. Files that hold AGGM modelling decisions are not listed ([F-DA-04](FEATURE-MAP.md#f-da-04)).

### 5.2 Registry and pinning
*Intent:* `data/pypsa-at/versions.csv` is the AT registry, read after the upstream
`data/versions.csv`; every data source PyPSA-AT adds has rows there and a `data:` entry. A CI
test keeps production configurations free of `latest` and allows `unknown` only for `primary`
rows; every result carries the `data:` configuration and a hash of the registry files ([F-DA-01](FEATURE-MAP.md#f-da-01),
[F-DA-05](FEATURE-MAP.md#f-da-05), [F-DA-06](FEATURE-MAP.md#f-da-06)).

### 5.3 Archiving
*Intent:* Every data source PyPSA-AT adds whose licence permits it has an archive (Zenodo, the
repository, or a pinned third-party archive) with a build path; any other source keeps only its
primary source and is marked not archivable ([F-DA-02](FEATURE-MAP.md#f-da-02), [F-DA-07](FEATURE-MAP.md#f-da-07)).

### 5.4 Licensing
*Intent:* Every data source PyPSA-AT adds has a known licence in the AT registry. AGGM data in
the repository is CC-BY-4.0 by default after sign-off, and every result states its
licence ([F-DA-04](FEATURE-MAP.md#f-da-04), [F-DA-09](FEATURE-MAP.md#f-da-09)).

*Non-goals:* licence clearance, confidentiality and sign-off (a team guideline); re-describing
or archiving upstream datasets; a bump procedure of its own; hosting infrastructure;
confidential AGGM data for internal runs (private GitLab packages); the schedule of dataset
bumps.

Requirements: see [Data registry, archiving and licensing](domains/data.md).

## 6. Configuration and scenario contract

### 6.1 Configuration stack
*Intent:* Defaults → plotting → PyPSA-DE → `config.at.yaml` → `plotting.at.yaml` →
scenario file; last wins; the AT file holds the Austrian baseline ([F-WF-01](FEATURE-MAP.md#f-wf-01)). Every AT key lives
under `mods`; `data` is the only exception. Long-lived scenarios live in
`scenarios.manual.yaml` and are selected by `run.name`.

### 6.2 Feature toggles
*Intent:* Every `mods` feature block has `enable` as its first key; toggles are per feature,
not per rule. The workflow graph may depend on a toggle, but every
toggle-dependent input is selected with `branch()`, the code reads the same key, and no toggle
makes Snakemake fall back to an upstream rule. The aliases are retired in one PR
with the schema; full pydantic models cover `mods` and the AT `data` entries so unknown keys
fail at parse time ([F-WF-02](FEATURE-MAP.md#f-wf-02), [F-WF-08](FEATURE-MAP.md#f-wf-08)); `demand`
moves into `mods`.

### 6.3 Shared resources
*Intent:* Nothing is shared between scenarios until the shareable files are named and a test
proves that scenario overrides still rebuild everything else ([F-WF-05](FEATURE-MAP.md#f-wf-05)).

### 6.4 Scenario files and the baseline
*Intent:* A scenario is one optimisation run: the baseline or a narrative plus one value for
each sensitivity it varies; a sensitivity is one configuration dimension and its values, such
as the weather year (climate year in ENTSO-E TYNDP, PECD and Open-TYNDP; the year of the
cutout). The baseline `baseline` follows no narrative and is an entry without overrides, so it
equals `config.at.yaml` on KN2045_Mix; every other scenario carries only deltas, is named
`{narrative}_wy{weather_year}_{clustering}` and may override weather year, costs, toggles,
countries and clustering. Temporal resolution, solver, foresight and planning horizons are
shared by all scenarios of a run, and `run.prefix` names the resolution. The MVP sweeps the
baseline over weather years 2010, 2013, 2019, 2025 and clusterings AT10DE5, AT35DE5, AT35DE16.
Results record their scenario. The 2025 base year runs
with any weather year that has a cutout and is validated by full-load hours within tolerances
([F-SN-01](FEATURE-MAP.md#f-sn-01), [F-SN-03](FEATURE-MAP.md#f-sn-03), [F-SN-07](FEATURE-MAP.md#f-sn-07) … [F-SN-09](FEATURE-MAP.md#f-sn-09)).

*Non-goals:* defining narratives; `sysgf` and `scenarios.report.2026.yaml` as AT files;
different resolutions, solvers or horizons in one run; resource sharing in the MVP.

Requirements: [Scenarios](domains/scenarios.md).

### 6.5 Wildcards and planning horizons
*Intent:* Two wildcards, `{run}` and `{horizon}`; no new wildcards ([F-WF-01](FEATURE-MAP.md#f-wf-01)).
The transmission limit is a configuration value of EG §4.2. The default run solves
2025 to 2050 in five-year steps; the horizons belong to SP ([F-SP-11](FEATURE-MAP.md#f-sp-11)); all scenarios of a run share the planning horizons,
2025 first ([F-SN-07-REQ-03](domains/scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)).

*Non-goals:* the PyPSA-DE `build_scenarios` mechanism (unused).

Requirements: [Workflow and configuration](domains/workflow.md) ([F-WF-01](FEATURE-MAP.md#f-wf-01), [F-WF-02](FEATURE-MAP.md#f-wf-02), [F-WF-05](FEATURE-MAP.md#f-wf-05),
[F-WF-08](FEATURE-MAP.md#f-wf-08)); [Scenarios](domains/scenarios.md) ([F-SN-07](FEATURE-MAP.md#f-sn-07)).

## 7. Workflow and orchestration

### 7.1 DAG phases
*Intent:* retrieve → build_electricity → build_sector → compose → solve → statistics store and
validation report, with the AT rules per phase in `rules/pypsa-at/<upstream-name>.smk`; `all_at` is
the default target and excludes the upstream `rules/postprocess.smk` targets ([F-WF-06](FEATURE-MAP.md#f-wf-06)). Regular runs on `main`
use `1460seg` and 3H, and 1H after the MVP; AGGM decides when they start ([F-WF-10](FEATURE-MAP.md#f-wf-10)).

### 7.2 Rule ↔ script mapping
*Intent:* One rule per AT script; upstream rules intercepted by `use rule … as …_at` with
`ruleorder`; every AT rule ends in `_at`; every `_at` override that an enabled feature needs is
in the DAG, verified by an automated test ([F-WF-03](FEATURE-MAP.md#f-wf-03)). Every rule declares the
AT code its script loads, directly or transitively, and AT code reads configuration only
through rule params ([F-WF-07](FEATURE-MAP.md#f-wf-07)).

### 7.3 Hook points into upstream
*Intent:* H1–H4 as the entry points. Design rule: modify components as late as possible;
the trade-off between duplicating upstream logic with a late attribute replacement and
reusing upstream logic with an early hook is decided case by case, a simple attribute
update in `modify_prenetwork` just before `solve_network` being often preferable
([F-WF-04](FEATURE-MAP.md#f-wf-04)). Small edits inside upstream files are allowed where vendoring would require
major AT changes; each is wrapped in a `Block Maintained by PyPSA-AT` comment block
([F-EQ-08](FEATURE-MAP.md#f-eq-08)). Of the existing edits, the solar land-use constraint ([F-RE-02](FEATURE-MAP.md#f-re-02)) and
the regional car stock ([F-TR-01](FEATURE-MAP.md#f-tr-01)) are features kept this way; the p_set aggregation hotfix
and the vendored `_tyndp_helpers.py` go upstream or away.

### 7.4 Solve variants and resources
*Intent:* Only the myopic solve is supported; the overnight and perfect-foresight variants are
dropped. The solved network carries its
AT inputs and the pypsa-at git SHA with a dirty flag in `n.meta` ([F-SC-08](FEATURE-MAP.md#f-sc-08)). Rerun
triggers on code change ([F-WF-07](FEATURE-MAP.md#f-wf-07)). Solve jobs with a licensed solver claim a licence resource
whose limit is set in config and on the CLI ([F-WF-13](FEATURE-MAP.md#f-wf-13)). Run naming: the prefix
follows the branch and never changes behaviour ([F-WF-12](FEATURE-MAP.md#f-wf-12)).

*Non-goals:* upstream DAG internals; cluster (SLURM) scheduling.

### 7.5 Run outputs: statistics store, NetCDF store and validation report
*Intent:* A run ends with three outputs and nothing else: the statistics store, the NetCDF
store and the AT validation report ([F-WF-06](FEATURE-MAP.md#f-wf-06), [F-WF-15](FEATURE-MAP.md#f-wf-15), [F-WF-16](FEATURE-MAP.md#f-wf-16)). PyPSA-AT computes
every statistic once, in its statistics package: `pypsa.statistics` with AT extensions, per
region and with raw carrier names ([F-WF-15](FEATURE-MAP.md#f-wf-15)). Views, plots and maps are not
run outputs (§1.3).

- **Statistics store**: parquet tables with a manifest, written after solving. Its content is the
  list of [F-WF-15-REQ-01](domains/workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds); its layout, manifest and equality with the networks are
  [F-WF-16-REQ-04](domains/workflow.md#f-wf-16-req-04--the-statistics-store-has-one-versioned-layout) to [F-WF-16-REQ-06](domains/workflow.md#f-wf-16-req-06--a-statistic-from-the-store-equals-the-one-from-the-network).
- **NetCDF store**: the archived solved networks behind each statistics store
  ([F-WF-16-REQ-07](domains/workflow.md#f-wf-16-req-07--the-solved-networks-of-a-store-are-archived)).
- **AT validation report**: the AT integration tests run on every solved run and publish an
  HTML report ([F-WF-06](FEATURE-MAP.md#f-wf-06), [F-EQ-01](FEATURE-MAP.md#f-eq-01)).

*Non-goals:* views, plots, maps and their rendering (§1.3); the comparison of several scenarios, which
`pypsa-at-views` makes from several stores.

Requirements: [Workflow and configuration](domains/workflow.md) ([F-WF-03](FEATURE-MAP.md#f-wf-03), [F-WF-04](FEATURE-MAP.md#f-wf-04), [F-WF-06](FEATURE-MAP.md#f-wf-06),
[F-WF-07](FEATURE-MAP.md#f-wf-07), [F-WF-09](FEATURE-MAP.md#f-wf-09), [F-WF-10](FEATURE-MAP.md#f-wf-10), [F-WF-12](FEATURE-MAP.md#f-wf-12), [F-WF-13](FEATURE-MAP.md#f-wf-13), [F-WF-15](FEATURE-MAP.md#f-wf-15), [F-WF-16](FEATURE-MAP.md#f-wf-16)); non-goals in
[Solve and constraints wiring](domains/solve-constraints.md); [F-SC-08](FEATURE-MAP.md#f-sc-08) is written with §4.18.

## 8. Presentation of results

*Intent:* Not part of this specification (§1.3). PyPSA-AT ends at the run outputs of §7.5.

## 9. Validation and calibration

### 9.1 Base year
*Intent:* 2025 is a historical year within tolerances. The base year counts as validated when a
run with weather year 2025 passes every validation check of every domain ([F-VC-01](FEATURE-MAP.md#f-vc-01)). It may be solved with any weather year that has a cutout: weather-independent checks
apply to every weather year; generation is checked by full-load hours and shares; cross-border
trade, final energy and emissions are checked strictly only with weather year 2025, where all
tolerances are tighter ([F-VC-03](FEATURE-MAP.md#f-vc-03), [F-VC-07](FEATURE-MAP.md#f-vc-07)). Nothing expands
in Austria in the base year; outside Austria and Germany the base year may expand up to the
upper TYNDP corridor of the first TYNDP year, never with a technology before its first year, and
the expansion is reported; a counterfactual run decides whether this rule stays ([F-VC-08](FEATURE-MAP.md#f-vc-08),
[F-TC-10](FEATURE-MAP.md#f-tc-10), [F-TC-13](FEATURE-MAP.md#f-tc-13)).

### 9.2 Calibration and reference datasets
*Intent:* Calibration acts on inputs; validation compares results with independent historical
statistics; comparisons with plans are plausibility checks (`GLOSSARY.md`). One table lists every calibration target with its source, owning domain and tests;
each target is tested against its source and in the solved network, exactly unless several
sources are reconciled ([F-VC-02](FEATURE-MAP.md#f-vc-02)). References: E-Control, Statistik
Austria NEA and Energiebilanz, Eurostat balances, UBA inventory and projections, ENTSOG, ÖNIP,
NEP, KNEP, TYNDP and the AGGM estimates ([F-IN-14](FEATURE-MAP.md#f-in-14)), each with source, version and retrieval date
in one shared test module, pinned per spec version ([F-VC-05](FEATURE-MAP.md#f-vc-05)).

### 9.3 Checks, plausibility bands and the validation report
*Intent:* Sector domains own their checks; this domain owns the cross-domain ones. Every total
is checked through its parts, and a total only where it adds information ([F-VC-05](FEATURE-MAP.md#f-vc-05)). The total future Austrian electricity demand is shown against a plausibility band of
ÖNIP and UBA and never fails a run; exogenous future demand is a calibration target ([F-VC-09](FEATURE-MAP.md#f-vc-09)). Corridors are checked by SC after every solve, not by VC.
The base year is validated at 3H and `1460seg` ([F-VC-03](FEATURE-MAP.md#f-vc-03)). The
validation report is the pytest HTML report of the AT tests, always kept in the result folder;
a failed check flags the run, a failed exact input check stops it; checks skip themselves with a
reason when a run cannot carry them ([F-VC-03](FEATURE-MAP.md#f-vc-03)).

### 9.4 Acceptance thresholds
*Intent:* Per quantity, set before looking. Defaults: exact 1e-6 for inputs passed through;
1 % for optimised aggregates; the historical full-load-hour band for weather-dependent dispatch;
±10 % with weather year 2025. A failed threshold is a finding, not a re-tuning, and blocks neither the MVP nor a
release ([F-VC-05](FEATURE-MAP.md#f-vc-05)).

### 9.5 Numerical accuracy across node sizes
*Intent:* Large one-node countries (FR) and small NUTS3 regions (AT121) sit in one LP. A solve
with default and one with tightened solver tolerances are compared on the Austrian regional
results once per release, and so are the Austrian results of a 3H and a `1460seg` run ([F-VC-06](FEATURE-MAP.md#f-vc-06)).

*Non-goals:* Austrian-style calibration of other countries (changes outside Austria need a
documented reason, [F-VC-10](FEATURE-MAP.md#f-vc-10)); hard checks of future horizons against plans; full-load-hour
paths over the horizons; reviving the archived validator bot (a successor is a candidate).

Requirements: see [Validation and calibration](domains/validation-calibration.md).

## 10. Non-functional requirements

### 10.1 Runtime and memory budgets per resolution
*Intent:* 365H on a 4-CPU / 31 GB workstation (review verification plan), 3H on the
production machine ([F-WF-10](FEATURE-MAP.md#f-wf-10)). Time and
memory are measured by the benchmark record of every run ([F-PF-01](FEATURE-MAP.md#f-pf-01)); there are no fixed budgets
per resolution: productive runs run one at a time on the same machine, and the AGGM-internal
collector outside PyPSA-AT flags slowdowns against earlier pipeline runs.
Resource requests per resolution and versioned machine profiles: [F-WF-10-REQ-02](domains/workflow.md#f-wf-10-req-02--resources-sized-for-supported-machines) in [Workflow and configuration](domains/workflow.md).

### 10.2 Determinism and reproducibility
*Intent:* Solver seeds in the benchmark record, pinned data versions checked in CI ([F-DA-06](FEATURE-MAP.md#f-da-06)), archived inputs
([F-DA-02](FEATURE-MAP.md#f-da-02)), embedded resources, resolved data versions in every result ([F-DA-05](FEATURE-MAP.md#f-da-05)) and the git SHA
with a dirty flag in `n.meta` ([F-SC-08](FEATURE-MAP.md#f-sc-08)); the terms of use ask published results to
cite the commit ([F-EQ-10-REQ-02](domains/engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)).

### 10.3 Platform support
*Intent:* Linux only; pixi environment; devcontainer ([F-EQ-07](FEATURE-MAP.md#f-eq-07)).

### 10.4 Benchmarks and sensitivity
*Intent:* Every model run writes a benchmark record per planning horizon into the solved network
and into a small machine-readable file next to the results: run identity and effective
configuration, solver and machine, solver time, wall time, peak memory, problem size, passes,
status and numerical quality; failed solves leave a record too ([F-PF-01](FEATURE-MAP.md#f-pf-01)). PyPSA-AT ends at the record: collecting records across runs, viewing them and
alerting on slowdowns are specified with the AGGM-internal pipeline. A
horizon counts as solved only with an optimal solver status; every AT solver profile (HiGHS and
Gurobi) reports optimal for a converged solve, other statuses are flagged, a horizon without
solution fails the run ([F-PF-03](FEATURE-MAP.md#f-pf-03)). The default and CI runs solve with HiGHS; the
pipeline's run helper picks Gurobi for runs finer than 24 h, the workflow refuses no combination
([F-PF-04](FEATURE-MAP.md#f-pf-04)). Crossover stays upstream configuration, off in production and recorded. After the MVP, a one-time analysis: the country-scope sensitivity runs of [F-SP-08](FEATURE-MAP.md#f-sp-08)
report the time and memory each country group saves ([F-PF-02](FEATURE-MAP.md#f-pf-02), [F-SP-08](FEATURE-MAP.md#f-sp-08)). The node-size
check of §9.5 uses the numerical-quality figures ([F-VC-06](FEATURE-MAP.md#f-vc-06)).

*Non-goals:* analysis of the irreducible infeasible subset (IIS) beyond the solver, a pre-solve
degeneracy check, export of the linear programme (LP) for agent review, absolute solve-time
tests, fixed budgets per resolution, the collector, a small-model crossover measurement.

Requirements: see [Performance and solvability](domains/performance.md); platform and
reproducibility in [Engineering quality](domains/engineering.md) ([F-EQ-07](FEATURE-MAP.md#f-eq-07), [F-EQ-15](FEATURE-MAP.md#f-eq-15)).

## 11. Engineering

### 11.1 Testing strategy
*Intent:* Unit tests without a run, AT-marked integration tests that report their result folder,
reference-value tests with hard-coded sourced numbers ([F-VC-05](FEATURE-MAP.md#f-vc-05)), and
AT integration tests that name their requirement ([F-EQ-01](FEATURE-MAP.md#f-eq-01)). A fixed test
matrix (pre-commit, every pull request and daily, locally, before a release) with the AT10 test
configuration in CI and the default configuration at 365H for local checks. Known defects fail CI until fixed and become version-bound expected failures at a
release, before the first release for the development version; unit-test coverage is reported. Every PyPSA-AT
constraint has its shadow prices in the network ([F-EQ-21](FEATURE-MAP.md#f-eq-21)). The AT10 CI run and the regular runs
on `main` pin the objective per horizon to reveal result changes and drift ([F-EQ-17](FEATURE-MAP.md#f-eq-17)).

### 11.2 Continuous integration
*Intent:* The checks that the test matrix of [F-EQ-01-REQ-01](domains/engineering.md#f-eq-01-req-01--which-tests-run-when) lists for
pull requests are required ([F-EQ-02](FEATURE-MAP.md#f-eq-02), [F-EQ-18](FEATURE-MAP.md#f-eq-18), [F-EQ-20](FEATURE-MAP.md#f-eq-20)); CodeQL, zizmor and the security scan stay. For untrusted contributors the
integration run starts after a trusted member approves it; pull requests are squash-merged
automatically after green checks, resolved Sourcery threads and one trusted approval; upstream
merges keep their history. The validator bot is a candidate.

### 11.3 Documentation
*Intent:* Documentation 1.0 is human-written once, at MVP readiness, on Read the Docs
with one version per release, in one site with a user section for readers without programming
knowledge and a developer section; it says what PyPSA-AT can and cannot do, which data it uses,
how the workflow runs and how to read results, with worked examples, example results, a model
limitations section, terms of use and the PyPSA-AT logo; defaults
are explained in the configuration schema ([F-EQ-10](FEATURE-MAP.md#f-eq-10), [F-EQ-03](FEATURE-MAP.md#f-eq-03)). Great Docs is a candidate after the MVP. An agent skill for the
`pypsa` statistics API is a candidate after the MVP.

### 11.4 Changelog, pull requests and releases
*Intent:* User-visible changes are logged per release in `CHANGELOG.AT.md`; pull requests tick the
runs done, state what changed in the results and disclose AI use; the reviewer checks them
against the requirements ([F-EQ-04](FEATURE-MAP.md#f-eq-04), [F-EQ-16](FEATURE-MAP.md#f-eq-16), [F-EQ-19](FEATURE-MAP.md#f-eq-19)). One `main` branch, release tags
`vYYYY.0M.MICRO`, patch branches from tags, short Conventional Commits; a release passes all
software tests and exact input checks, lists its failed validation checks, is published on GitHub and carries changelog, citation, documentation version and a 3H reference run ([F-EQ-15](FEATURE-MAP.md#f-eq-15)). The terms of use ask published results to cite the commit
([F-EQ-10-REQ-02](domains/engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)).

### 11.5 Upstream merges
*Intent:* Contract-ledger review and a recorded upstream commit at every merge ([F-EQ-05](FEATURE-MAP.md#f-eq-05)).
Every PyPSA-Eur release is merged; the PyPSA-DE layer is imported from a named commit on demand
and before each release, with both commits recorded ([F-EQ-11](FEATURE-MAP.md#f-eq-11)). Marked
`Block Maintained by PyPSA-AT` comments make AT edits inside upstream files re-appliable, and an
automated check finds unmarked edits ([F-EQ-08](FEATURE-MAP.md#f-eq-08)). AT-triggered deprecation warnings
fail CI; upstream-triggered ones are ignored ([F-EQ-18](FEATURE-MAP.md#f-eq-18)).

### 11.6 Review criteria, conventions and naming
*Intent:* `REVIEW.md` plus the spec checklist; `CLAUDE.md`, `REVIEW.md` and the specifications skill are the only agent
instructions ([F-EQ-19](FEATURE-MAP.md#f-eq-19)); coding conventions: comments state why, `DataFrame.query`, the `pypsa`
statistics API, the expressions API for constraints, fail-loud configuration access, low
complexity, imports from `mods` only through `mods.__all__` ([F-EQ-20](FEATURE-MAP.md#f-eq-20)); dedup targets ([F-EQ-06](FEATURE-MAP.md#f-eq-06));
a glossary of common variable names (description, canonical name, expected type: `pyear`,
`cyear`, `byear`, …) in the developer documentation and a glossary of project terms in the user
documentation ([F-EQ-09](FEATURE-MAP.md#f-eq-09)).

Requirements: [Engineering quality](domains/engineering.md).

## 12. Phasing

*Intent:* The implementation has one milestone. The MVP is ready when every feature of
`FEATURE-MAP.md` that is neither `retired` nor a `candidate` has the status `implemented`, so
that every MUST of its requirements is met. The validation checks exist and run; a failed
validation check does not block the MVP or a release. It is a finding and can start a calibration
or research task ([F-VC-05](FEATURE-MAP.md#f-vc-05)). Software tests and exact input checks pass. Progress is tracked through the feature status
(`GLOSSARY.md`, *Feature status*). Research checks are part of the implementation and are done
before the code they decide.

| Delivery | Date | Scope |
|---|---|---|
| BOKU coupling | 2027-04-01 | IAMC export for BOKU as specified in [F-MC-01](FEATURE-MAP.md#f-mc-01); BOKU couples on its side and proposes further needs by pull request; the IIASA Scenario Explorer upload follows |
| MVP ready | 2027-06-30 | all features |

Requirements: none (this section is a plan).
