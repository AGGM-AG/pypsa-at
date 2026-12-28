# §4.2 Electricity grid

## Requirements index

| ID | Description |
|---|---|
| [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive) | The Austrian OSM archive has a stated content contract, is pinned and reproducible. |
| [F-EG-01-REQ-02](#f-eg-01-req-02--voltage-levels-per-country-and-hvdc-links) | Austria carries 110 kV, elsewhere ≥ 220 kV; every HVDC link of the modelled area is present. |
| [F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason) | Every Austrian line is kept or dropped by a documented rule or a sourced override; gaps fail loudly. |
| [F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation) | Regions without a ≥ 220 kV substation are fed by exactly one 110 kV corridor. |
| [F-EG-03-REQ-01](#f-eg-03-req-01--austrian-base-network-routing-honours-the-grid-source) | The filtered Austrian grid replaces the upstream inputs; an unsupported grid source fails. |
| [F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) | TYNDP interconnector projects at Austrian borders are components of the register from their commissioning year. |
| [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans) | APG and DSO projects are grid projects of the register with their own year and capacity. |
| [F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot) | The NTC is the border limit: per zone pair, direction and snapshot, in every horizon. |
| [F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border) | Every AC line is rated at 70 % of thermal capacity in both directions; the NTC applies in tandem. |
| [F-EG-06-REQ-03](#f-eg-06-req-03--transmission-losses-are-part-of-every-run) | Transmission losses are on in every run, with the inherited setting. |
| [F-EG-10-REQ-01](#f-eg-10-req-01--dc-links-are-bidirectional-with-the-ntc-per-direction) | DC links carry flow in both directions, each bounded by its own NTC. |
| [F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list) | Only the 50 Hz grid and HVDC links inside `countries`; nothing crosses the boundary. |
| [F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after) | Up to the last restricted year the grid is brownfield plus projects; after it, cost-optimal expansion. |

## Introduction

The electricity grid decides where electrolysers, heat pumps and gas-fired plants can sit,
how much Austria imports and exports per border, and whether the European market around
Austria behaves as the transmission system operators plan it (`SPECIFICATION.md` §2.2). The
domain makes four things trustworthy: the Austrian transmission grid per voltage level, the
cross-border capacities per border and horizon, the rule by which the grid may grow, and the
boundary of the modelled system.

The grid is not AGGM's research object; it is the context in which the gas questions are
answered. Its accuracy is judged by what reaches the gas results: the exchange per border, the
domestic congestion that decides where gas-fired plants and electrolysers run, and the rule by
which the grid grows. Every requirement of this domain serves one of these three; grid detail
beyond them is a candidate or a non-goal.

Upstream PyPSA-Eur builds the European grid from a published OpenStreetMap extract of lines at
220 kV and above, clusters it to the configured regions and lets the optimiser expand it at
cost. PyPSA-AT adds the Austrian 110 kV level through its own OSM archive, selects the 110 kV
lines that form transmission corridors by documented rules, applies the TYNDP net transfer
capacities (NTC) as flow limits per border, lets cross-border capacity grow through TYNDP and
APG projects up to a last restricted year, and keeps the grid outside Austria OSM-based.

The domain must support these sensitivities:

- grid expansion: frozen, projects only, cost-optimal after the last restricted year, last restricted year
  moved;
- NTC level per border (TYNDP scenario and year) and interconnector project timing;
- the border limit itself: NTC per border for the baseline, flow-based coupling as a
  candidate;
- spatial resolution (AT10 / AT35) and reduced country scope ([F-SP-08](../FEATURE-MAP.md#f-sp-08)).

## Non-functional Requirements

### F-EG-01-REQ-01 — Pinned and reproducible OSM-AT archive

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an external researcher, I want to know exactly what the Austrian OSM
archive contains and to rebuild it from the published workflow, so that I can reproduce the
grid of a run and judge every filter applied to the raw OpenStreetMap data.

**Description.** The `osm-at` archive is the single source of the electricity grid of a run,
for Austria and for every other country. Its content is a contract: it is the prebuilt PyPSA-Eur
OSM network of a named version for the countries of the run (buses, lines, links, converters and
transformers), plus the Austrian domestic lines below 220 kV down to the 110 kV level with their
substations and transformers. Every HVDC link keeps both endpoints, also where an endpoint is a
DC bus below 220 kV outside Austria. Railway traction assets and dangling elements are not in the
Austrian grid below 220 kV; lines below 220 kV outside Austria and across the Austrian border are
not in the archive. Austrian lines and buses carry the operator and the frequency as columns, so
the selection rules of [F-EG-02](../FEATURE-MAP.md#f-eg-02) and the traction exclusion are
checkable from the archive alone. The archive is versioned, published under the OpenStreetMap
licence (ODbL 1.0), pinned in the version registry and rebuilt by the build rules of the workflow
from the raw OSM files published with it; no run uses `latest`. The extract date is late enough to
contain the 380-kV-Salzburgleitung (in operation 2025-04-09) and the 220 kV Reschenpass line (in
operation 2023-12). The content contract is stated in the documentation, not inferred from the
build script.

**Acceptance criteria.**
1. The archive documentation lists what is in (component files, voltage levels per country,
   operator and frequency columns, PyPSA-Eur version, OSM extract date) and what is out (traction
   assets, dangling elements, sub-220 kV lines outside Austria), and the archive matches that list.
   [I] [T]
2. No line, link, converter or transformer of the archive has an endpoint that is missing
   from the archive's buses. [T]
3. Every HVDC link of the prebuilt PyPSA-Eur OSM network between two countries of the run is
   present in the archive with both endpoints. [T]
4. No Austrian asset of the archive is a traction asset: a frequency tag with a value between 10
   and 25 Hz and no 50 Hz, or the traction operator without a frequency tag. Exception: a
   substation where a 50 Hz line of the archive ends. Assets outside Austria are as published by
   PyPSA-Eur. [T]
5. Rebuilding the archive from the raw OSM files published with it and the named PyPSA-Eur version
   reproduces the published files. The OSM extract date is the timestamp of the raw files. This is a
   stricter exception to the same-structure rule of [F-DA-07-REQ-01](data.md#f-da-07-req-01--every-archive-has-a-build-path) criterion 3. [T]
6. Repository assets that describe a superseded archive version are removed or regenerated
   when the archive version changes. [I]
7. The documented OSM extract date is 2025-04-09 or later, and the archive contains the
   380-kV-Salzburgleitung and the 220 kV Reschenpass line. [T]

**Rationale and sources.** Austria is resolved at NUTS3, and several NUTS3 regions have no
substation at 220 kV or above, so the 110 kV level is needed to connect them ([F-SP-01](../FEATURE-MAP.md#f-sp-01), the
AT10 / AT35 clustering; [F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation)). The grid outside Austria stays OSM-based, and the
`osm-at` archive is the filtered source for both. The upstream base network drops any branch
whose bus is missing, so a DC bus lost at archive build silently removes the interconnector.
Taking the grid from 220 kV up unchanged from PyPSA-Eur rules this out. A line on shared towers can
carry 50 Hz and 16.7 Hz circuits in one OSM object, so only a tag without 50 Hz marks traction. ODbL 1.0 requires attribution and share-alike for the published derivative
(OpenStreetMap Foundation copyright page, retrieved 2026-10-23). Republishing ([F-DA-02](../FEATURE-MAP.md#f-da-02),
Zenodo archiving) and the registry row ([F-DA-01](../FEATURE-MAP.md#f-da-01), dataset version registry) are DA's.

**Depends on.** [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned).

**External dependencies and stakeholders.** OpenStreetMap contributors (ODbL); PyPSA-Eur
maintainers (prebuilt network releases); Zenodo.

**Benefit / effort.** High: the content contract catches the HVDC links the archive drops today; a missing 380 kV line or HVDC endpoint changes Austrian flows and imports. Medium:
content contract, end-to-end rebuild test and one archive release.

### F-EG-02-REQ-01 — Every Austrian line kept or dropped for a documented reason

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EG-02](../FEATURE-MAP.md#f-eg-02), [F-EQ-12](../FEATURE-MAP.md#f-eq-12) |

**User story.** As an AGGM modeller, I want every Austrian line of the archive to carry the
rule or the override that kept or dropped it, so that I can explain the Austrian grid of a run
line by line and change a decision by editing data, not code.

**Description.** The Austrian lines of the archive pass an ordered rule set that decides for
each line whether it is part of the transmission model: traction assets and sub-220 kV lines
crossing the border are out; lines at 220 kV and above are in; TSO-operated lines are in;
110 kV lines inside one region are in; the designated feed corridor of a region without a
≥ 220 kV substation is in; every other sub-220 kV line crossing a region border is out. A
mixed-operator line that includes the TSO counts as TSO-operated and is kept. The
run writes a report with one row per Austrian line, the rule applied, the reason and whether
the line is active. Where the rules alone cannot name the feed corridor of a region, a curated
override table names the line, the substation it feeds and the evidence (grid operator plan,
operator statement or OSM topology). A region without a ≥ 220 kV substation that has neither
a unique rule result nor an override row fails the build; an override row whose line is
missing, does not touch its region or is intra-regional fails the build.

**Acceptance criteria.**
1. The line report of a run lists every Austrian line of the archive exactly once with rule,
   reason and active flag, and the sum of active lines equals the lines in the base network.
   [T]
2. Every override row names the region, the line, the fed substation and its evidence with
   source and edition; a row without evidence fails the build. [T] [I]
3. An override row that references a missing line, a line not touching its region, or an
   intra-regional line fails the build with a message naming the row. [T]
4. A region without a ≥ 220 kV substation that has neither a unique rule result nor an override row
   fails the build with a message naming the region and the candidate lines; no heuristic choice is made silently.
   [T]
5. Mixed-operator lines are classified by a documented rule, and the classification appears in
   the report. [I]
6. The rules are tested against the real archive and the real override table, not only
   against synthetic fixtures. [T]

**Rationale and sources.** The rule set and the override table exist ([F-EG-02](../FEATURE-MAP.md#f-eg-02)); the
override rows cite the Netz Oberösterreich and Salzburg Netz network development plans 2024
and the OSM topology. Contested choices (Lungau, Außerfern, a mixed-operator APG line) are
data questions with evidence, not code behaviour. The documented rules plus the override table
select the corridors, and a region that neither of them settles fails the build instead of a
heuristic pick.

**Depends on.** [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive); [F-SP-01](../FEATURE-MAP.md#f-sp-01) (regions). Research check: URL and retrieval date of the
Netz Oberösterreich and Salzburg Netz network development plans 2024.

**External dependencies and stakeholders.** Austrian distribution system operators at
110 kV (Netz NÖ, Netz OÖ, Wiener Netze, Salzburg Netz, KNG-Kärnten Netz, Energienetze
Steiermark, TINETZ, Vorarlberg Netz, Netz Burgenland, Linz Netz); APG.

**Benefit / effort.** Medium: a wrong or silent 110 kV corridor choice distorts regional
AT35 results. Low: evidence columns, loud failure and a test on the real data.

## Functional Requirements

### F-EG-01-REQ-02 — Voltage levels per country and HVDC links

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] | [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03) |

**User story.** As an AGGM modeller, I want Austria represented down to 110 kV and the rest
of Europe at 220 kV and above with every HVDC link in place, so that Austrian NUTS3 regions
are connected as in reality while the European grid stays at the resolution the TSOs plan it.

**Description.** Austria carries the 380, 220 and selected 110 kV lines ([F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation));
every other country carries the lines at 220 kV and above of the OSM archive. HVDC links
between countries of the run are present with their rated capacity, including links whose
far endpoint is a DC bus below 220 kV. Countries clustered to one node keep their
interconnectors to neighbours; their internal lines are aggregated by the clustering (SP).

**Acceptance criteria.**
1. The base network contains Austrian lines at 110 kV and no line below 220 kV outside
   Austria. [T]
2. Every HVDC interconnector between two countries of the run shown on the ENTSO-E grid map
   (edition pinned in the documentation) is present as a DC link with its rated capacity
   within the tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
3. A run with a different `electricity.voltages` list that omits 110 kV fails with a message
   naming the Austrian 110 kV requirement. [T]

**Rationale and sources.** Austria carries the 110 kV level, outside Austria only ≥ 220 kV;
the grid outside Austria stays OSM-based. The prebuilt PyPSA-Eur OSM
network covers 220–750 kV (PyPSA-Eur documentation *Prebuilt Electricity Network*, retrieved
2026-10-23).

**Depends on.** [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive); [F-SP-01](../FEATURE-MAP.md#f-sp-01); [F-SP-03](../FEATURE-MAP.md#f-sp-03) (island and mainland splits).

**External dependencies and stakeholders.** ENTSO-E (grid map); PyPSA-Eur maintainers.

**Benefit / effort.** High: missing HVDC links or a missing 110 kV level change European
flows and Austrian imports. Low: a voltage check and an interconnector test on the archive.

### F-EG-02-REQ-02 — One 110 kV corridor per region without a ≥ 220 kV substation

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EG-02](../FEATURE-MAP.md#f-eg-02), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-GG-10](../FEATURE-MAP.md#f-gg-10) |

**User story.** As an AGGM modeller, I want every Austrian NUTS3 region connected to the
transmission grid by the corridor that supplies it in reality, so that regional results at
AT35 are not driven by 110 kV transit paths that do not exist.

**Description.** A region has access to the transmission grid if it has a substation at 220 kV or
above, or if a transformer from such a substation ends at one of its 110 kV substations: Mellach
(AT221) feeds AT225 through its transformer in Werndorf. Every other NUTS3 region, called a region
without a ≥ 220 kV substation in this requirement, is connected to the
transmission grid by exactly one 110 kV corridor: the lines from the region to the one
substation that feeds it in the distribution system operator's plan. A corridor may consist of
several parallel lines or circuits into that substation. All 110 kV lines inside a region
stay; 110 kV lines operated by the transmission system operator are transmission and stay;
every other sub-220 kV line crossing a region border is excluded, because it would form a
transmission path that the real grid does not operate as such. TSO-operated 110 kV lines
across the Austrian border are excluded; these are the four APG-operated 110 kV lines across
the AT–DE border. A project that gives a region a ≥ 220 kV substation (for example the 220 kV ring
of the Zentralraum Oberösterreich) changes the region's status from its commissioning year
([F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans)).

**Acceptance criteria.**
1. Every Austrian NUTS3 region of the run is connected to the transmission grid. [T]
2. For every region without a ≥ 220 kV substation, all active inter-regional sub-220 kV lines
   of the region that are not operated by the TSO end in one and the same neighbouring region
   and substation, named in the override table or the rule report. [T]
3. 110 kV lines with both ends in the same region are active; sub-220 kV lines between two
   regions that are neither the designated corridor nor TSO-operated are inactive. [T]
4. TSO-operated 110 kV lines across the Austrian border are inactive. [T]

**Rationale and sources.** Regions without ≥ 220 kV substations are fed by exactly one 110 kV
corridor, selected by the documented rules and the override table. The Lambach case (two Netz
Oberösterreich lines, one substation, NEP 2024 projects NOÖ-24-05 and NOÖ-24-06 in the
override table) is one corridor with two lines. The 110 kV AT–DE lines operated by APG are
excluded; the effect on the AT–DE transfer capacity is a known shortcoming. The gas grid reuses the electricity bus location as the region
point ([F-GG-10-REQ-01](gasgrid.md#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates), routed pipeline lengths and line shapes).

**Depends on.** [F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason); [F-SP-01](../FEATURE-MAP.md#f-sp-01).

**External dependencies and stakeholders.** Distribution system operators (network
development plans); APG (110 kV lines operated by the TSO); TIWAG and Salzburg Netz for the
Außerfern and Lungau feeds.

**Benefit / effort.** Medium: AT35 regional results rest on real feeds instead of
non-existent 110 kV transit paths. Low: implemented; evidence and tests remain.

### F-EG-03-REQ-01 — Austrian base network routing honours the grid source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-EG-03](../FEATURE-MAP.md#f-eg-03), [F-WF-03](../FEATURE-MAP.md#f-wf-03) |

**User story.** As an AGGM modeller, I want the filtered Austrian lines and buses to replace
the upstream inputs of the base network and any other grid source to be rejected explicitly,
so that a configuration never silently produces a different grid than it declares.

**Description.** The base network of a PyPSA-AT run is built from the filtered Austrian lines
and buses ([F-EG-02](../FEATURE-MAP.md#f-eg-02)) and the remaining components of the `osm-at` archive. The only supported
grid source is the OSM archive. A configuration that selects another base-network source
fails at configuration validation with a message naming the supported source, instead of
being overridden silently.

**Acceptance criteria.**
1. The buses and lines of the base network inside Austria equal the filtered files of
   [F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason); every other component equals the archive. [T]
2. A configuration with `electricity.base_network` other than the OSM source fails before any
   rule runs, naming the supported source. [T]

**Rationale and sources.** There is exactly one supported source. The rule interception pattern is
[F-WF-03](../FEATURE-MAP.md#f-wf-03) (upstream rule interception by `use rule … as …_at`).

**Depends on.** [F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason); [F-WF-03](../FEATURE-MAP.md#f-wf-03).

**Benefit / effort.** Low: guards against a silent configuration mismatch; a correct
configuration gives the same grid. Low: one validation check.

### F-EG-05-REQ-01 — TYNDP interconnector projects as components by commissioning year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-SC-06](../FEATURE-MAP.md#f-sc-06), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-OT-02](../FEATURE-MAP.md#f-ot-02) |

**User story.** As an AGGM stakeholder (APG), I want the interconnector projects of the
TYNDP at Austria's borders in the model as named components from their commissioning year, so
that the capacity around Austria grows as the TSOs plan it, not earlier, and every result can
name the project behind it.

**Description.** The projects of the project list of the pinned TYNDP edition that cross the
Austrian border are grid projects of the register ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register);
[F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), grid
projects in merged corridor assets): each project enters the `Line` (or the `Link` for a DC project)
of its bus pair with its capacity, its cost, its
commissioning year as `build_year` and the normalized status mapped from the TYNDP status
("Under Construction" to `FID`, "In Permitting" and "Planned But Not Yet Permitting" to `planned`, "Under
Consideration" to `under_discussion`, present only when the sector includes them). The list gives the
NTC increase per market node and direction. The capacity of a line is the larger directional increase
divided by the line rating of 70 % ([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)), so the line can carry the NTC it adds. A
project lies between the regions of its own substations; without an AC line between them it is a new
fixed line.

The NTC of an Austrian border rises by the increase of every project of the list whose border entry
names that border, from the commissioning year of the project on and only with an included status
([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)). This holds also for projects without a component in the model, such as
domestic lines inside one region or lines inside Germany. One status filter drives the wire and the
flow limit. Projects inside Austria come from the plans of [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans).
Every corridor has one source of projects: corridors touching Austria, domestic and at the
Austrian border, take theirs from the register only; storage and transmission projects of
corridors outside Austria and Germany come from the TYNDP project list ([F-OT-05-REQ-01](opentyndp.md#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany));
German projects stay with PyPSA-DE and its NEP lists, so the German grid plan stays in the
model as PyPSA-DE carries it.
EG names the source, its edition and the status classes; SC owns the register and the
component mechanism.

**Acceptance criteria.**
1. Every TYNDP project that crosses the Austrian border is a grid project of the register with
   identity, cost, `build_year` equal to its commissioning year and normalized status; the capacity of
   a line is the larger directional NTC increase divided by the line rating of 70 %; it
   exists only in horizons at or after its commissioning year. [T]
2. An `FID` project is fixed capacity of the asset of its bus pair; a `planned` project is extendable
   between zero and its capacity, or fixed if it is an AC project between buses without a line; an `under_discussion` project exists only
   when the sector includes `under_discussion` projects ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)). [T]
3. A project lies between the regions of its own substations, documented with the substation names
   per project; a project without documented regions fails the build naming it. [T] [I]
4. The NTC of an Austrian border rises per direction by the increase of every project of the list
   whose border entry names that border, only in horizons at or after its commissioning year,
   whether the project has a component in the model or not; a project excluded by status raises
   neither the NTC nor a capacity. [T]
5. No project of an upstream PyPSA-Eur list (`tyndp2020`, `nep`, or `manual` rows that are
   not the register's) touches Austria, per [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register) criterion 7 and [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets);
   projects of corridors outside Austria and Germany follow [F-OT-05-REQ-01](opentyndp.md#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany). [T]
6. The source rows are read with every column and a row with a missing value, a missing
   commissioning year included, fails the build before the solve naming the row; a sourced
   override row in the AT project data fixes it; no row is dropped silently. [T]
7. The feature works for every planning horizon of [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps). [T]
8. Tests assert values of real rows of the pinned TYNDP edition. [T]

**Rationale and sources.** TYNDP grid-expansion projects are power lines of the projects
register. They enter as components, not as per-border capacity bounds, because [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)
allows one expansion path per asset class and the APG projects are components already. Each
corridor has one project source. Domestic projects count for the NTC because the clustering hides
lines that are built in reality and allow more exchange: Lienz–Malta–Obersielach (2034, Slovenia
1,000 / 450 MW, Italy 500 MW), Westtirol–Zell/Ziller (2032, Germany 750 / 250 MW) and, under
consideration, St. Peter–Dürnrohr (2039, Germany 500 / 600 MW). The same holds for the German
SuedOstLink (2027, Czechia 50 / 400 MW) and SuedLink (2028, Germany 0 / 200 MW). APG reports
Isar–St. Peter as an implementation project, for which the construction decision is taken
(Netzentwicklungsplan 2025, project 11-7, table 2, retrieved 2026-12-28); the TYNDP list still shows it
in permitting, so a sourced override sets it to `FID`. The German NEP corridors stay with PyPSA-DE because they
have no other way into the model. TYNDP 2026 has no investment
datasets; its project list (Open-TYNDP data store, version 2026-11-11) gives status, year, cost and capacity increase per
direction. Projects across the Austrian border: to Germany Isar–St. Peter (2027, 1,400 MW), St. Peter–Pleinting
(2030, 2,500 MW) and Westtirol–Vöhringen (2030, 750 / 250 MW); to Italy Würmlach–Somplago (2029, 150 MW) and
Lienz–Veneto (2036, 500 MW); to Slovenia Obersielach–Podlog (2044, 1,000 / 450 MW). The
status model is [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register). PyPSA-Eur
adds its project lists as components with a status filter and `build_year`
(`transmission_projects`, v2026.09.0, retrieved 2026-10-23); the register reuses that
mechanism ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)).

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets); [F-OT-02](../FEATURE-MAP.md#f-ot-02); [F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table).

**External dependencies and stakeholders.** ENTSO-E (TYNDP project portfolio); APG.

**Benefit / effort.** High: no premature, missing or double-counted interconnector capacity.
Medium: status mapping, project locations, the compose guard against upstream duplicates.

### F-EG-05-REQ-02 — Austrian domestic grid projects from the APG and DSO network development plans

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [I] | [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-SC-06](../FEATURE-MAP.md#f-sc-06) |

**User story.** As an AGGM stakeholder (APG), I want the Austrian grid projects of the
network development plans in the model as named projects with their year, so that the
domestic grid of 2030 and 2040 is the planned one and results can be read per project.

**Description.** Austrian transmission projects of the APG Netzentwicklungsplan 2025 are grid
projects of the project register ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)): each is a separate line with endpoints,
capacity, cost and its commissioning year, with the NEP status mapped to the normalized
statuses. In scope are the 380 kV and 220 kV projects of the plan and the 110 kV projects of
the APG NEP and of the distribution system operators' network development plans (VNEP) on
lines the selection rules of [F-EG-02](../FEATURE-MAP.md#f-eg-02) keep: TSO-operated 110 kV lines and the designated feed
corridor of a region without a ≥ 220 kV substation. A 110 kV project on a line the rules
would drop is out of scope and documented, so that a project never adds a corridor whose
brownfield twin the model excludes. Among the 380 and 220 kV projects are the
380-kV-Deutschlandleitung St. Peter–Staatsgrenze DE (commissioning 2027), the 220 kV ring of
the Zentralraum Oberösterreich (full commissioning 2030), the renewal of the Südverbindung
Lienz–Staatsgrenze IT (220 kV, 2031), the 380 kV ring closure Netzraum Kärnten (2034/35) and
the 380 kV ÖNIP axes planned for 2034–2040 (NEP 2025, retrieved 2026-10-23). Projects already
in operation at the base year are brownfield ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)): the 380-kV-Weinviertelleitung
(2022), the 220 kV Reschenpass interconnector Nauders–Glorenza (2023) and the
380-kV-Salzburgleitung (2025) belong to the archive, and their absence from the archive is an
archive defect found by the APG grid check of VC ([F-VC-03](../FEATURE-MAP.md#f-vc-03)). A project the archive lacks is added as a project and
never dropped as a duplicate of an unrelated existing line. Cross-border APG projects that are
also TYNDP candidates, and 110 kV projects named in both the APG NEP and a VNEP, are recorded
once with both source references. Upstream project lists add no project touching Austria
([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 5).

**Acceptance criteria.**
1. Every APG NEP project at 220 kV or above, and every APG NEP or VNEP project at 110 kV on
   a line the selection rules keep, is in the project register with endpoints, capacity,
   commissioning year, cost, source edition and status, or is documented as brownfield
   (already in the archive) or as out of scope with a reason. [I]
2. A project exists in the model only from its commissioning year, following
   [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) for committed and planned projects; a project without a commissioning
   year fails the build before the solve until a sourced override row in the AT project data
   sets it. [T]
3. No project of the register is dropped as a duplicate of an existing line with a different
   voltage level or route; the duplicate check names the archive line it matched. [T]
4. A project that is both an APG NEP and a TYNDP candidate, or both an APG NEP and a VNEP
   project, appears once with both source references. [T]
5. A 110 kV project enters only where [F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation) keeps the line it upgrades or replaces;
   a 110 kV project on a line the rules would drop is listed as out of scope. [T] [I]

**Rationale and sources.** The project register replaces the interim percentage cap as the
only bound on transmission up to the last restricted year; grid projects are separate components
([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)). The NEP 2025 contains no new AT–CZ interconnector: the existing 380 kV
Dürnrohr–Slavětice and 220 kV Zaya–CZ lines get weather-dependent ratings and a new
380/110 kV substation Eggenburg taps the Dürnrohr–Slavětice line (NEP 2025 §4.2.2, retrieved
2026-10-23), so the upstream `tyndp2020` AT–CZ project is excluded by [F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 5 and is a
case of the APG validation. TSO and DSO 110 kV projects enter alike, bounded by
the selection rules and deduplicated between NEP and VNEP. The NEP edition is pinned in the
register.

**Depends on.** [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets); [F-VC-03](../FEATURE-MAP.md#f-vc-03) (APG grid check).

**External dependencies and stakeholders.** APG (Netzentwicklungsplan, project pages);
Austrian distribution system operators (VNEP); E-Control (NEP approval).

**Benefit / effort.** High: Austrian grid build-out follows the approved plans. High:
project research in the APG NEP and about ten VNEPs and register rows; the component mechanism
is SC's.

### F-EG-06-REQ-01 — One border limit: the NTC flow limit per zone pair, direction and snapshot

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-SC-01](../FEATURE-MAP.md#f-sc-01), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-EQ-12](../FEATURE-MAP.md#f-eq-12), [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature) |

**User story.** As an AGGM stakeholder (APG), I want Austria's exchange with each neighbour
bounded by the net transfer capacity the TSOs publish for that border and year, so that the
modelled imports and exports stay within market-coupling reality in every horizon.

**Description.** The limit on the exchange between two market zones is the NTC of the
border, applied per direction as an upper bound on the summed flow over all lines and links
between the two zones in every snapshot of every horizon. Each line keeps its thermal rating
([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)); no other border-specific limit exists. The base year uses the 2025 values of the
reference grid of the pinned TYNDP edition. From 2030 each TYNDP project raises the 2025 value of its
border from its commissioning year on, if its status is included, also without a component in the
model ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 4). The reference grid does not contain
every project, so the project list takes precedence over it, also where the projects add up to a
higher capacity; the 2030 value of the reference grid is the minimum from 2030 on. No other source
changes the NTC ([F-SC-02](../FEATURE-MAP.md#f-sc-02), the corridor
register; [F-SP-11](../FEATURE-MAP.md#f-sp-11), any planning horizon), so wire and flow
limit follow one status filter ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)). The NTC rows are rows of the corridor
register at snapshot scope, so the limit is visible in the solved network with its shadow
price. The feature has an `enable` switch that is read ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature)); disabling it removes
the flow limits and nothing else.

**Acceptance criteria.**
1. In every horizon and snapshot, the net flow from zone A to zone B over all lines and links
   between the two zones does not exceed the NTC of that border and direction; the check is
   the post-solve verification of [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 6, which evaluates the same
   quantity, the flow at the sending bus, and the register tolerance;
   the limit exists for every horizon of the run, including horizons without a TYNDP source
   year. [T] [M]
2. The NTC of the base year equals the 2025 value of the reference grid of the pinned TYNDP edition
   for the border and direction. From 2030 the NTC is the larger of two values: the 2030 value of the
   reference grid, and the 2025 value plus the NTC increase of every project that counts in the
   horizon ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) criterion 4); no project is counted twice ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)). [T]
3. Each applied limit is a directed row `A->B` of the corridor register at snapshot scope
   with `accessor=transmission` and `bus_carrier=AC`, one row per border and direction, and
   yields a named constraint with the NTC as constant and a readable dual in the solved network
   ([F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3). [T]
4. The `enable` switch of the feature is read; with the switch off no flow limit exists. [T]
5. A zero NTC row on a zone pair with lines or links in the model fails the build before the
   solve as a data conflict naming the border, until a sourced override row sets the NTC
   ([F-EQ-12](../FEATURE-MAP.md#f-eq-12), loud failure); a zero row for a zone pair without lines or links is
   skipped. [T]
6. The bounded quantity is the flow at the sending bus, for lines and links alike; the
   constraint and the post-solve check use it. [T]
7. At 3H, the hours per horizon and border in which the limit binds are reported per direction
   (statistics store, [F-WF-16](../FEATURE-MAP.md#f-wf-16)). [M]
8. The AT–DE NTC applied in the direction DE→AT is at least 4.9 GW in every horizon, the
   long-term capacity agreed for the bidding-zone border (BNetzA / E-Control 2017-05-15, TSO
   declaration 2017-12-01). [T]

**Rationale and sources.** Cross-border exchange is bounded by TYNDP/PEMMDB NTCs and their
projections. The NTC flow limit is the border limit, applied in tandem with the thermal rating
of each line, and the PyPSA-DE cross-border utilisation factor is retired for AT runs. NTCs between multi-node
countries bound the sum over all lines of the zone pair. TYNDP 2026 reference grid for the
Austrian borders (retrieved 2026-12-16), 2030: AT–CH 1,200 / 1,200 MW, AT–CZ 900 / 900 MW,
AT–DE 7,300 / 7,300 MW, AT–HU 800 / 800 MW, AT–ITN1 835 / 415 MW, AT–SI 950 / 950 MW, AT–SK
0 / 0 MW. The 2025 values are the same except AT–DE 4,900 / 4,900 MW and AT–ITN1 685 / 265 MW. With the projects
that raise the border to Germany the AT–DE NTC can reach about 10.3 GW, above the 7.3 GW of the reference grid. The flow at the sending bus is the bounded quantity. The TYNDP 2024 Implementation Guidelines
define the NTC as the maximum admissible generation power shift between two market areas
respecting the security criteria of the physical assets, a market-simulation quantity
distinct from the physical grid transfer capacity (§3.2.3, retrieved 2026-10-23). The AT–DE
minimum of 4.9 GW is a check, not an own constraint. RG records the legal and policy context
but adds no independent DE–AT import maximum.

**Depends on.** [F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table) (zone table); [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) (register and
constraints); [F-OT-02](../FEATURE-MAP.md#f-ot-02) (Open-TYNDP data retrieval and node mapping).

**External dependencies and stakeholders.** ENTSO-E (TYNDP NTC tables); APG (Austrian
borders); Open Energy Transition (open-tyndp data store).

**Benefit / effort.** High: trade results become defensible against the TSOs' own numbers.
Medium: migration of the constraint into the register, interpolation, toggle, zero-NTC check.

### F-EG-06-REQ-02 — Line rating 70 % on every AC line, NTC in tandem at the border

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-EG-08](../FEATURE-MAP.md#f-eg-08) |

**User story.** As an AGGM modeller, I want every AC line rated at the same documented share
of its thermal capacity and every border limited by its NTC on top of that, so that congestion
inside Austria and at its borders follows one rule and no hidden factor overrides the TSOs'
transfer capacities.

**Description.** Every AC line of the network, domestic and cross-border, may carry 70 % of
its thermal capacity in either direction, the PyPSA-Eur proxy for n-1 security and
reactive-power reserve. At a border the NTC per direction ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) applies in
addition, on the sum of the border's lines and links; the two limits coexist and the lower one
binds. No further factor is applied to cross-border lines: the PyPSA-DE reduction of
cross-border line ratings to 0.40–0.49 is not used in PyPSA-AT runs, because it duplicates the
NTC and, where it is the lower limit, overrides it. The PyPSA-DE volume cap on German
electricity imports (`limits_volume_max.electricity_import`) and the PyPSA-DE cap on the total
power Germany imports or exports per snapshot (`limits_power_max`) are lifted as well, while the
PyPSA-DE capacity and production limits for Germany stay and the H2 import limit is H2's ([F-H2-01-REQ-04](h2.md#f-h2-01-req-04--no-upstream-hydrogen-import-and-no-national-import-limit)).
Where an NTC exceeds 70 % of a border's thermal capacity, the NTC is unreachable and the
border is a data finding of the NTC-versus-OSM check of VC ([F-VC-03](../FEATURE-MAP.md#f-vc-03)), repaired in the archive or in the projects
register; the model adds no capacity to reach an NTC. The 70 % rule of Regulation (EU)
2019/943 Art. 16(8) is a market-coupling rule on the cross-zonal capacity offered; it is
contained in the NTC values, not in the line rating.

**Acceptance criteria.**
1. Every AC line of the network has `s_max_pu` 0.7 in every horizon, including cross-border
   lines. [T]
2. The PyPSA-DE cross-border rating factor is not applied in PyPSA-AT runs. [T]
3. The PyPSA-DE volume cap on German electricity imports
   (`limits_volume_max.electricity_import`) and the power cap on German imports and exports
   (`limits_power_max`) are not applied in PyPSA-AT runs; the PyPSA-DE capacity and production
   limits for Germany stay. [T]

**Rationale and sources.** `lines.s_max_pu` 0.7 is the PyPSA-Eur default, documented as a
"correction factor for line capacities to approximate N-1 security and reserve capacity for
reactive power flows" (PyPSA-Eur v2026.09.0 configuration reference, retrieved 2026-10-23).
PyPSA-DE sets cross-border AC lines to 0.40 (2020, 2025), 0.45 (2030) and 0.49 (2035 on),
justified in its configuration as 0.7 × 0.7, security margin times the Clean Energy Package
70 % target (pypsa-de `config.de.yaml`, retrieved 2026-10-23); it is a national-node
simplification that duplicates the NTC. The power cap does the same for the sum of all German
borders. The 70 % rating stays on every line in both
directions and the NTC applies in tandem; the NTC is the TSOs' secure transfer capacity and
does not replace the rating of a single wire, and the rating does not replace the market
limit. There is no solver-side NTC floor: a capacity bound on a
corridor that also receives project components would be a second expansion path
([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register), the shared project register).

**Depends on.** [F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot); [F-VC-03](../FEATURE-MAP.md#f-vc-03).

**Benefit / effort.** High: the PyPSA-DE factor of 0.40–0.49 caps cross-border flows below the
NTC and moves Austrian imports. Low: one configuration override.

### F-EG-06-REQ-03 — Transmission losses are part of every run

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an AGGM modeller, I want electricity transport to lose energy in every run, so
that long-distance imports are not valued as if they arrived in full.

**Description.** AC lines lose energy as a function of their flow. The model approximates the loss with
straight-line segments, in the PyPSA-DE setting of `solving.options.transmission_losses`
(`mode: secants`, `atol: 10`, `rtol: 0.2`). The losses are on by default in every country and horizon.
The Austrian distribution grid has its own sourced loss rate; other countries keep the upstream
rate of 3 %. The rate is checked against the E-Control grid losses
([F-VC-03-REQ-06](validation-calibration.md#f-vc-03-req-06--austrian-electricity-grid-losses-match-e-control-in-the-base-year)).

**Acceptance criteria.**
1. In the default configuration the solved network contains line losses, and the annual loss of the
   Austrian AC lines is above zero. [T]
2. The contract ledger ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) holds a row with the
   setting. [I]
3. The Austrian distribution loss rate is one configuration value with its source and changes no
   other country. [T] [I]

**Benefit / effort.** Medium: losses enter the Austrian electricity balance and the import need. Low:
inherited setting, one ledger row and one test.

### F-EG-10-REQ-01 — DC links are bidirectional with the NTC per direction

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-EG-10](../FEATURE-MAP.md#f-eg-10), [F-EG-06](../FEATURE-MAP.md#f-eg-06), [F-SC-02](../FEATURE-MAP.md#f-sc-02) |

**User story.** As an AGGM modeller, I want every HVDC link to carry power in both directions
with the NTC of each direction as its limit, so that a direction-specific NTC never collapses
to one symmetric value and shadow prices stay interpretable.

**Description.** HVDC links are bidirectional; each direction is bounded by its own NTC
([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)).

**Acceptance criteria.**
1. Every DC link can carry flow in both directions, and the flow in each direction is bounded
   by the NTC of that direction of its zone pair. [T]

**Rationale and sources.** GG specifies the gas consequences of forward and reverse legs, and EG the DC links.

**Depends on.** [F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot).

**Benefit / effort.** Medium: direction-specific NTCs on the DC links of non-Austrian
borders. Low: one bound per direction.

### F-EG-11-REQ-01 — Model boundary: 50 Hz grid and HVDC links inside the country list

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-EG-11](../FEATURE-MAP.md#f-eg-11), [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-PP-08](../FEATURE-MAP.md#f-pp-08), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand) |

**User story.** As an AGGM stakeholder (management), I want the model to represent exactly
the 50 Hz grid of the listed countries and nothing beyond it, so that I know which exchanges
the results contain and which they do not.

**Description.** The electricity grid consists of the 50 Hz AC grid and the HVDC links
between buses of the countries in `countries`. No line or link connects to a bus outside that
list, and exchange with countries beyond the boundary (for example Ukraine, Moldova, Turkey,
Morocco, Russia, Belarus) is neither represented nor substituted by a load or generator. The
ÖBB 16.7 Hz traction grid, its converter stations and its own lines are not part of the model;
the converter-fed share of the traction demand is an Austrian 50 Hz load (TR, [F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)),
and the plants
feeding the 16.7 Hz grid are outside the 50 Hz fleet (PP, [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)). Where a reduced
country scope replaces a country by boundary conditions, that is [F-SP-08](../FEATURE-MAP.md#f-sp-08) (reduced country
scope with boundary conditions).

**Acceptance criteria.**
1. Every line, link, converter and transformer of the base network has both endpoints in a
   country of `countries`. [T]
2. No Austrian bus, line, link, converter or transformer of the network is a traction asset as
   defined in [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive) criterion 4; the fleet side of the exclusion is [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet). [T]
3. No load, generator or link represents exchange with a country outside `countries`. [T]

**Rationale and sources.** Only the 50 Hz grid and HVDC links are modelled, no power line
connects to a country outside `countries`, and exchange beyond the boundary is not
represented. The 16.7 Hz exclusion is consistent with PP ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet), the rule for plants
of every technology), HY ([F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)) and TR ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand)). TR owns the share of
traction electricity that the 50 Hz grid supplies. The upstream base network keeps
only buses inside the configured countries and drops dangling branches, so criterion 1 is the
upstream behaviour to pin in the contract ledger.

**Depends on.** [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive).

**External dependencies and stakeholders.** ÖBB-Infrastruktur (traction grid scope); ENTSO-E
(interconnections to non-modelled countries).

**Benefit / effort.** Medium: a guard that pins the upstream model boundary and makes the scope of every
result explicit. Low: tests on the base network.

### F-EG-12-REQ-01 — Brownfield plus projects up to the last restricted year, free expansion after

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-EG-12](../FEATURE-MAP.md#f-eg-12), [F-GG-02](../FEATURE-MAP.md#f-gg-02), [F-SC-06](../FEATURE-MAP.md#f-sc-06) |

**User story.** As an AGGM stakeholder (management), I want grid capacity fixed at today's
grid plus known projects up to a last restricted year and cost-optimal afterwards, so that results
respect the regulated planning framework of APG and the TSOs and show endogenous grid
build-out only where the plans end.

**Description.** Up to the last restricted year no AC line or DC link is expanded endogenously:
capacity is the brownfield grid plus the projects of [F-EG-05](../FEATURE-MAP.md#f-eg-05) in their commissioning year. After the last restricted year, expansion is cost-optimal at the technology cost within the upstream
expansion caps per line and link, without a volume cap. The last restricted year is the key shared with the methane and hydrogen grids
([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5). The interim
percentage volume cap is retired.

**Acceptance criteria.**
1. In every horizon up to the last restricted year, the capacity of every AC line and DC link equals
   its brownfield capacity plus committed and chosen planned projects; no other capacity is
   added. [T]
2. After the last restricted year, lines and links are extendable at the technology cost within
   the configured per-component expansion caps; no transmission volume or cost cap applies.
   [T]
3. The last restricted year is the shared key of [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5. [D]
4. The PyPSA-DE early-expansion deactivation is not used in PyPSA-AT runs; the freeze comes
   from this rule. [T]

**Rationale and sources.** Free cost-optimal grid expansion starts after the same last restricted year
as the gas grid; up to it the grid is brownfield plus projects. The
project register replaces a percentage volume cap, and the key is shared with the gas grid.
The gas pattern is [F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year). Upstream PyPSA-Eur's volume cap compounds per
horizon in myopic runs (`add_brownfield`, PyPSA-Eur v2026.09.0, retrieved 2026-10-23), so a
fixed `v` factor is not used. A common terrain model for the cost of free expansion
of all carriers is a TC candidate.

**Depends on.** [F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans); [F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors);
[F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year).

**External dependencies and stakeholders.** APG and E-Control (NEP framework); AGGM
(shared last restricted year with the gas grid).

**Benefit / effort.** High: the base year and 2030 stop building unplanned lines. Low: the
freeze mechanism exists for gas and upstream; one key and one guard.

## Relevant related domains and requirements

| Item | Owner | EG role |
|---|---|---|
| Corridor register and its constraints from the statistics accessor | SC §4.18 ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints), [F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)) | NTC flow limits as directed snapshot-scope rows `A->B`, built and verified by SC's expression builder ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) |
| Shared project register; one project source per corridor and one expansion path per asset class | SC §4.18 ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)) | EG names the sources (TYNDP 2026 project list, APG Netzentwicklungsplan, DSO VNEPs), the asset class (power lines) and the semantics: TYNDP interconnector projects and Austrian domestic projects as components by commissioning year ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans)) |
| A project in operation at the base year is brownfield | SC §4.18 ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)) | EG names the Austrian lines concerned ([F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans)) |
| Grid-project table in the upstream transmission-projects format | SC §4.18 ([F-SC-06-REQ-02](solve-constraints.md#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)) | EG fills it with TYNDP and APG projects ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans)) |
| Last restricted year of a sector | SC §4.18 ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors)) | the shared key of the electricity sector ([F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) |
| Retrieval and node mapping of the TYNDP data (`ReferenceGrid_Electricity.xlsx`, `GRID.xlsx`, node list) and the data licence | OT §4.17 ([F-OT-02](../FEATURE-MAP.md#f-ot-02)) | EG states what the values mean in the model: NTC as flow limit per zone pair and direction ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)), capacity increases as project components ([F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)) |
| Market node ↔ model regions zone table | OT §4.17 ([F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)) | EG reads it for the NTC borders ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) |
| TYNDP edition | OT §4.17 ([F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) | EG uses the pinned TYNDP edition |
| German electricity import volume cap (`limits_volume_max.electricity_import`) and power cap (`limits_power_max`) lifted with the AC cross-border factor; PyPSA-DE capacity and production limits stay | EG §4.2 ([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)); OT §4.17 ([F-OT-02-REQ-05](opentyndp.md#f-ot-02-req-05--country-scope-of-tyndp-data)) | EG owns the requirement |
| Transmission and storage projects of non-AT corridors from TYNDP | OT §4.17 ([F-OT-05-REQ-01](opentyndp.md#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany)) | criterion 5 of [F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year) points to it |
| Regions, region points and island splits | SP §4.1 ([F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-03](../FEATURE-MAP.md#f-sp-03)) | the regions without ≥ 220 kV substations are a consequence of AT35 and are fed per [F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation) |
| Reduced country scope with boundary conditions | SP §4.1 ([F-SP-08](../FEATURE-MAP.md#f-sp-08)) | outside the EG model boundary ([F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)) |
| Last restricted year and its scenario lever | GG §4.10 ([F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year)) | shared as one key ([F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) |
| Region point of the gas grid | GG §4.10 ([F-GG-10-REQ-01](gasgrid.md#f-gg-10-req-01--routed-corridor-lengths-line-shapes-and-node-coordinates)) | gas reuses the electricity bus location |
| Gas stores marketed in a neighbouring market area as a volume split without dedicated links | GG §4.10 ([F-GG-06-REQ-01](gasgrid.md#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node)) | no electricity analogue; plants and lines stay where they are (Non-goals) |
| Line and link costs; the distribution grid as a cost | TC §4.16 ([F-TC-05](../FEATURE-MAP.md#f-tc-05)) | none |
| A common terrain model for the cost of free grid expansion of all carriers, electricity included, after the last restricted year (candidate); CO2 and hydrogen keep their carrier-specific terrain and detour factors ([F-CC-05-REQ-02](co2-infrastructure.md#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor), [F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)) | TC §4.16 | none; EG uses the technology cost ([F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) |
| Austrian grid check per voltage level against APG grid data and the ENTSO-E grid map 2024; OSM rated capacity × 0.7 against the TYNDP NTC per Austrian border and horizon; their tolerances | VC §9 ([F-VC-03](../FEATURE-MAP.md#f-vc-03)) | EG supplies the archive and the NTCs; a finding is repaired in the archive or the register ([F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive), [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans), [F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)) |
| Base-year cross-border trade plausibility | VC §9 ([F-VC-07](../FEATURE-MAP.md#f-vc-07)) | none; the trade and loss check is a VC candidate, the loss setting is [F-EG-06-REQ-03](#f-eg-06-req-03--transmission-losses-are-part-of-every-run) |
| Plants feeding the 16.7 Hz traction grid are outside the 50 Hz fleet regardless of technology | PP §4.5 ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)) | EG excludes the grid assets ([F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)) |
| Traction-grid exclusion applied to the hydro fleet | HY §4.4 ([F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)) | none |
| Rail demand and public-grid purchases | TR §4.9 ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)) | none |
| Base-load interface | ED §4.6 | none |
| Toggles read | WF §7 ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature)) | the NTC switch ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) |
| Loud failure on missing data, resolution coverage | EQ §11 ([F-EQ-12](../FEATURE-MAP.md#f-eq-12)) | tests of the grid chain |
| Archive publishing, the build path, the registry and pinned datasets | DA §5 ([F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-DA-07-REQ-01](data.md#f-da-07-req-01--every-archive-has-a-build-path)) | EG states the archive content contract ([F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive)) |
| AT statistics extensions and the statistics store | WF §7.5 ([F-WF-15](../FEATURE-MAP.md#f-wf-15), [F-WF-16](../FEATURE-MAP.md#f-wf-16)) | binding hours per border ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) |
| Keep-or-drop records of PyPSA-DE features | EQ §11 ([F-EQ-11-REQ-02](engineering.md#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record)) | the PyPSA-DE cross-border rating factor and the early-expansion deactivation are not used in AT runs ([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border), [F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) |
| Legal and policy context of the DE–AT border | RG §4.15 | the NTC of [F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot) is the only border limit; RG adds no DE–AT import maximum |

## Non-goals

- **The ÖBB 16.7 Hz traction grid, its converter stations and its own lines.** Reason: the
  model represents only the 50 Hz grid ([F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)). The matching public-grid traction
  demand is defined by TR ([F-TR-06-REQ-02](transport.md#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](transport.md#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)), with ED's base-load interface; the
  plants feeding the 16.7 Hz grid are outside the 50 Hz fleet (PP, [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet); HY,
  [F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)).
- **Relocation of plants or lines across the border.** Reason: Austrian plants and the lines
  that connect them stay where they are. Pumped storage marketed abroad is Austrian capacity
  on the meshed grid and counts against the AT–DE NTC; the gas-storage volume split of
  [F-GG-06-REQ-01](gasgrid.md#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node) has no electricity analogue.
- **A solver-side NTC floor on border capacity.** Reason: a corridor that receives project
  components carries no project-derived capacity bound ([F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)); a border whose rated
  capacity at 70 % is below its NTC is a data finding ([F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)).
- **Electricity exchange with countries outside `countries`** (Ukraine, Moldova, Turkey,
  Morocco, Russia, Belarus, the Baltic area beyond the list), neither as lines nor as
  substitute loads or generators. Reason: the model boundary of [F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list). A reduced
  scope with boundary conditions is [F-SP-08](../FEATURE-MAP.md#f-sp-08).
- **A percentage volume cap on transmission expansion.** Reason: the project register and
  the last restricted year bound expansion ([F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)).
- **Dynamic line rating.** Reason: the upstream option stays off; the 70 % static rating is
  the security proxy. APG's weather-dependent rating of single lines is a capacity detail
  below the model's resolution.
- **Load-flow feasibility, n-1 contingency analysis and reactive power** beyond the 70 %
  rating proxy. Reason: outside the model scope (`SPECIFICATION.md` §1.3).
- **Flow-based market coupling and the 70 % rule of Regulation (EU) 2019/943 Art. 16(8) as
  explicit constraints** for the baseline. Reason: the NTC per border is the market-coupling
  representation of the MVP; flow-based coupling is a candidate.

## Known shortcomings

- **The four APG-operated 110 kV lines across the AT–DE border are excluded.** The AT–DE
  transfer capacity may be understated ([F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation) criterion 4). Confirmation that the
  lines operate as transmission corridors, and their inclusion at their rating, would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Domestic transfer limits and flow-based market coupling (Core region, JAO parameters) instead of NTC per border; APG redispatch cost and days (87.2 M€, 215 days in 2025; APG Strombilanz 2025) as the [V] reference | [F-EG-08](../FEATURE-MAP.md#f-eg-08) | EG ([F-EG-08](../FEATURE-MAP.md#f-eg-08)) |
| Transformer capacities (380/220/110 kV; APG 108 transformers, 38,000 MVA) as limits on the exchange between voltage levels and regions | APG, *Power grid Austria* page | EG |
| Distribution grid capacity and expansion per NUTS3 from the DSO network development plans (DSOs as stakeholders); today the distribution grid is a cost only ([F-TC-05](../FEATURE-MAP.md#f-tc-05)) | — | EG (TC supplies the costs) |
| Post-discretization unit size per voltage level (one unit for 380 kV, a smaller one for 110 kV) | — | EG / SC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| OpenStreetMap (ODbL 1.0); `osm` dataset, Austrian archive `osm-at`; PyPSA-Eur prebuilt network 0.8 on Zenodo record 23896564 | Buses, lines, links, converters and transformers of the European grid; the Austrian archive adds the 110 kV level with operator and frequency columns ([F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive), [F-EG-01-REQ-02](#f-eg-01-req-02--voltage-levels-per-country-and-hvdc-links), [F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason); the NTC-versus-OSM check of [F-VC-03](../FEATURE-MAP.md#f-vc-03)) | 2026-10-23 |
| OpenStreetMap Foundation, copyright and licence page (ODbL 1.0 attribution and share-alike) | [F-EG-01-REQ-01](#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive) | 2026-10-23 |
| ENTSO-E, TYNDP 2026: `ReferenceGrid_Electricity.xlsx`, 2025 values and sheets 2030 to 2050 (CC BY 4.0); transmission project list (no open licence found) | NTC per border and direction; projects with status, commissioning year, capacity increase per direction and cost | 2026-12-16 |
| ENTSO-E, TYNDP 2024 Implementation Guidelines (2024-03-04), §3.2.3 | NTC and reference-grid definitions ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) | 2026-10-23 |
| APG, Netzentwicklungsplan 2025 (Einreichversion August 2025, planning period 2026–2035 with outlook to 2040, approved by E-Control on 2026-02-05 according to APG) | Austrian domestic projects with commissioning years ([F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation), [F-EG-05-REQ-02](#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans)) | 2026-10-23 |
| APG, *Power grid Austria* page (about 3,500 route-km and about 7,000 system-km at 380, 220 and 110 kV, 67 substations, 108 transformers with 38,000 MVA) | Validation reference of the Austrian transmission grid ([F-VC-03](../FEATURE-MAP.md#f-vc-03)); transformer candidate | 2026-10-23 |
| ENTSO-E grid map, edition 2024 (downloads updated 2024-11-20) | Validation of the European interconnector set and the Austrian 380 and 220 kV lines ([F-EG-01-REQ-02](#f-eg-01-req-02--voltage-levels-per-country-and-hvdc-links); the APG grid check of [F-VC-03](../FEATURE-MAP.md#f-vc-03)) | 2026-10-23 |
| APG, Strombilanz 2025 (press release 2026-03-11) | Redispatch cost 87.2 M€ on 215 days in 2025: the reference of the domestic-congestion candidate | 2026-10-23 |
| Regulation (EU) 2019/943, Art. 16(8) (OJ L 158, 14.6.2019) | 70 % minimum cross-zonal capacity ([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border), Non-goals) | 2026-10-23 |
| BNetzA / E-Control agreement of 2017-05-15 and the TSO congestion declaration of 2017-12-01 on the AT–DE bidding-zone border | Congestion management from 2018-10-01, at least 4.9 GW of long-term capacity DE→AT ([F-EG-06-REQ-01](#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) | 2026-10-23 |
| ElWG § 106 (in force 2025-12-24) | Netzebenen 1–7: Netzebene 1 is 380 and 220 kV, Netzebene 3 is 110 kV; the boundary between the transmission grid of this domain and the distribution grid cost of TC | 2026-10-23 |
| PyPSA-Eur v2026.09.0 configuration reference and documentation (incl. *Prebuilt Electricity Network*) | `lines.s_max_pu` 0.7 (n-1 proxy), `transmission_limit`, `transmission_projects` (lists `tyndp2020`, `nep`, `manual`; status filter; `build_year`), `transmission_losses`, `post_discretization`, `lines.dynamic_line_rating`, `add_brownfield` ([F-EG-01-REQ-02](#f-eg-01-req-02--voltage-levels-per-country-and-hvdc-links), [F-EG-05-REQ-01](#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border), [F-EG-12-REQ-01](#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) | 2026-10-23 |
| PyPSA-DE, `config.de.yaml` | Cross-border AC line ratings 0.40–0.49 ([F-EG-06-REQ-02](#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)) | 2026-10-23 |
| ÖBB-Infrastruktur, Zahlen Daten Fakten 2025/26 (status 2025-12-31) and traction-current overview | The 16.7 Hz grid that stays outside the model ([F-EG-11-REQ-01](#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)); the plants feeding it are PP's ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)) | 2026-10-23 |
| Netz Oberösterreich and Salzburg Netz, network development plans 2024 | Evidence of the override rows ([F-EG-02-REQ-01](#f-eg-02-req-01--every-austrian-line-kept-or-dropped-for-a-documented-reason), [F-EG-02-REQ-02](#f-eg-02-req-02--one-110-kv-corridor-per-region-without-a--220-kv-substation)) | — |
