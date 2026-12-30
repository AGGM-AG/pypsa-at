# §4.1 Spatial and temporal resolution

## Requirements index

| ID | Description |
|---|---|
| [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes) | AT10/AT35 × DE5/DE16 are selected by configuration and build and solve without code changes; every other country is one node. |
| [F-SP-01-REQ-02](#f-sp-01-req-02--tests-and-documentation-of-the-clusterings) | Tests check the region set of each clustering, and the docstring of the clustering script documents its rule. |
| [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run) | Shapes, statistics and codes of a run come from one pinned NUTS edition (2021), recorded in the run metadata; AT333 stays separate. |
| [F-SP-03-REQ-01](#f-sp-03-req-01--island-and-mainland-splits) | Islands with their own synchronous area or bidding zone are separate nodes (DK, GB/NI, IT with Sicily and Sardinia, FR with Corsica), and the meaning of every split code is documented. |
| [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles) | 365H for tests, 3H for the baseline and validation, 1460seg for regular runs, sweeps and validation each build and solve; 1H follows after the MVP. |
| [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) | Every release gets a report that compares the Austrian results of its 3H run with the segmented run of the same commit; `1460seg` is accepted within 5 %. |
| [F-SP-05-REQ-01](#f-sp-05-req-01--any-weather-year-with-a-cutout) | Any weather year with a registered cutout sets all weather inputs and solves; calibrations are not tied to 2013. |
| [F-SP-06-REQ-01](#f-sp-06-req-01--austrian-population-layout-at-nuts3) | The Austrian population layout matches Statistik Austria population per region. |
| [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) | Population and GDP from pinned sources are available for every region as fallback keys. |
| [F-SP-07-REQ-01](#f-sp-07-req-01--collision-free-german-macro-region-codes) | The German macro regions carry the codes DEH, DEJ, DEK, DEL, DEM, which collide with no German NUTS code. |
| [F-SP-08-REQ-01](#f-sp-08-req-01--reduced-country-scope-with-boundary-entries) | A reduced country list solves; gas and hydrogen pipelines from left-out countries become entries with constant delivery, and electricity exchange is dropped. |
| [F-SP-08-REQ-02](#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) | A country leaves the default scope only after a 3H sensitivity report shows the Austrian results within 5 % in every horizon. |
| [F-SP-09-REQ-01](#f-sp-09-req-01--common-disaggregation-library) | One library and format disaggregates totals spatially with keys and temporally with profiles, conserving totals. |
| [F-SP-09-REQ-02](#f-sp-09-req-02--one-table-of-regional-keys) | One documented table lists the distribution key, source and owner of every regionalised Austrian quantity. |
| [F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer) | Every AT modification uses snapshot weightings and is tested with time steps of unequal length. |
| [F-SP-10-REQ-02](#f-sp-10-req-02--austrian-weight-in-the-segmentation-basis) | The segmentation gives Austrian series a weight that does not depend on AT10 or AT35 and includes the AT inputs. |
| [F-SP-11-REQ-01](#f-sp-11-req-01--planning-horizons-in-five-year-steps) | The default run solves every five-year horizon from 2025 to 2050; fewer can be configured, and year-dependent inputs are interpolated. |

## Introduction

This domain covers the regions, the country scope, the regional keys, the time steps, the
weather year and the planning horizons of a PyPSA-AT run.

The spatial and temporal resolution decides whether the Austrian infrastructure questions
(winter peaks, Dunkelflaute, north–south and cross-border transport of electricity and gas)
show up in the results within an affordable run time. This domain answers one question: how
fine must the model be in space and time, and how small can the European context be, so that
the Austrian results stay valid?

Terms used throughout:
- **Clustering.** The administrative clustering configuration of a run: `AT10DE5`, `AT10DE16`,
  `AT35DE5` or `AT35DE16` (GLOSSARY: AT10 / AT35, DE5 / DE16).
- **Temporal resolution.** One of: fixed averaging (365H, 3H, 1H; GLOSSARY) or segmentation
  into a number of time steps of varying length (for example `1460seg`, the number of steps a
  6H averaging would give).
- **Snapshot weighting.** The duration in hours that one time step stands for; equal for
  averaging, unequal for segmentation.
- **Segmentation basis.** The set of time series from which the segmentation chooses the
  boundaries of its time steps.
- **Explicit modelling area.** The countries of the configuration key `countries`; everything
  outside is represented only through boundary components (import entries).
- **Distribution key.** A share per region that splits a total to regions; **profile** a share
  per time step that splits a total to time steps.

Austria has 9 NUTS2 regions plus the Osttirol exclave AT333, which is kept separately (10 model
regions), and 35 NUTS3 regions. Germany has 16 NUTS1 regions.

## Non-functional Requirements

### F-SP-01-REQ-02 — Tests and documentation of the clusterings

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [I] | [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-02](../FEATURE-MAP.md#f-sp-02), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an external researcher, I want the tests of the clusterings to state the
regions the code produces, so that I can trust a regional result and reproduce it.

**Description.** The tests check the region set of each clustering, not only the number of
regions. The module docstring of the clustering script documents the rule, and the reference pages
take it up. There is no separate page about the clustering: it would repeat this domain and
the constants in `mods/clustering/`.

**Acceptance criteria.**
1. For each of the four clusterings a test compares the set of region codes of the clustered
   network with the expected set. [T]
2. The module docstring of the clustering script documents its rule as
   [F-EQ-10-REQ-06](engineering.md#f-eq-10-req-06--the-developer-reference-runs-from-rule-to-script-to-mods-and-evals) demands, and contradicts the code nowhere. [I]

**Rationale and sources.** The node codes of the
Danish split are kept and documented.

**Depends on.** [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-03-REQ-01](#f-sp-03-req-01--island-and-mainland-splits).

**Benefit / effort.** Low: the regional results become auditable; the region sets are right
today. Low: tests and pages exist and need correction.

### F-SP-04-REQ-02 — Comparison of resolutions on every release

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] [I] | [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-VC-06-REQ-02](validation-calibration.md#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-WF-15-REQ-01](workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds), [F-WF-16-REQ-01](workflow.md#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution), [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) |

**User story.** As an AGGM modeller, I want the 3H run of every release compared with the
segmented run of the same commit, so that I know whether the cheaper segmented runs still show
the Austrian results the 3H run shows.

**Description.** For every release, a comparison report sets the Austrian results of the 3H
run of the release commit against those of the segmented run of the same commit. The report
is produced by a notebook (marimo) from the statistics stores of the two runs ([F-WF-16-REQ-01](workflow.md#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution)). It shows the deviations in the Austrian
quantities that the resolution can change: capacities per technology, storage dispatch, net
imports per carrier, system cost, peak load and residual load, and the longest period of low
wind and solar output. SP owns the comparison. Whether `1460seg` is accepted as the resolution
of the regular runs follows from the tolerance VC sets on this report (5 % on the Austrian
capacity per technology, net imports per carrier and system cost in every horizon,
[F-VC-06-REQ-02](validation-calibration.md#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results)).

The same tool can compare any two runs; it then lists the differences in commit and configuration
first ([F-VC-12-REQ-01](validation-calibration.md#f-vc-12-req-01--the-configuration-settings-of-two-runs-can-be-compared))
and does not call the result a resolution comparison. It is started by hand only and is not part
of the workflow, the CI or a pipeline.

The report uses these definitions, all for Austria in total; [F-WF-15-REQ-01](workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds) holds the first three as statistics:
- **Demand** for peak load and residual load: the fixed electricity loads (households, services,
  industry, rail, agriculture) plus the electricity use of heat pumps and resistive heaters. Not
  counted: battery and pumped-storage charging, electric vehicle charging, electrolysis and other
  fuel synthesis. The peak electricity load is the highest value of this demand.
- **Winter residual load:** this demand minus wind, solar and run-of-river generation, from October
  to March; its highest value and its mean.
- **Longest period of low wind and solar output:** the longest period covered by 48-hour windows in
  which the mean available output of wind and solar together, before curtailment, is below 6 % of
  their installed capacity. Time steps are weighted by their duration.
- **System cost:** capital and operating cost at Austrian nodes, labelled provisional, until the
  convention of [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) is available.

**Acceptance criteria.**
1. For every release a comparison report exists that lists, per
   planning horizon, the Austrian capacities per technology, storage dispatch, net imports per
   carrier, system cost, peak electricity load, winter residual load and the longest period of
   low wind and solar output of the 3H and the segmented run of the same commit, and their
   deviation. [M]
2. The report names the commit, the clustering, the weather year and the temporal resolution
   of both runs as recorded in the solved networks. [I]
3. The report is generated by code in the repository from the statistics stores of the two runs
   alone. [I]

**Rationale and sources.** Comparisons between 3H and segmented runs are done in a marimo
notebook. A report on every 3H run is excessive; one report per release suffices. Other 3H
runs may produce the report on demand. The resolution is chosen by comparison, not by
assumption ([F-SP-04](../FEATURE-MAP.md#f-sp-04)). The literature shows that segmentation accuracy depends on
the model structure, in particular on storage (Hoffmann et al. 2021; retrieved 2026-11-03).
The 48-hour mean below 6 % follows Mockert et al. (preprint, retrieved 2026-12-23); a threshold per
time step would depend on the length of the time steps. Electric heating counts as demand although
heat storage can shift it, because it drives the winter peak.

**Depends on.** [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles), [F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer); [F-WF-10](../FEATURE-MAP.md#f-wf-10) (regular runs); [F-WF-15-REQ-01](workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds) and [F-WF-16-REQ-01](workflow.md#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution) (statistics and store); [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) (cost convention); [F-VC-06-REQ-02](validation-calibration.md#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results)
(tolerance).

**Benefit / effort.** Medium: makes the validation of the regular segmented runs possible.
Medium: notebook and statistics extraction.

### F-SP-09-REQ-02 — One table of regional keys

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-TR-01](../FEATURE-MAP.md#f-tr-01), [F-RE-05](../FEATURE-MAP.md#f-re-05), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As an AGGM stakeholder, I want to see in one place which key places each
Austrian quantity in its region, so that I can judge a regional result without reading code.

**Description.** One table in the documentation lists every regionalised Austrian quantity
with its distribution key, the source of the key and the owning domain. Examples of such
quantities (not exhaustive):
- electricity base load per sector (ED),
- space-heating and hot-water demand, DH demand (HT),
- vehicle stock and with it EV charging demand and flexibility (TR),
- renewable potentials for wind and solar (RE),
- existing power-plant capacities (PP),
- industrial demand per sector (IN),
- gas and hydrogen demand at the distribution level (GG, H2).

The owning domain chooses the key; the table only collects them. Where a domain uses a fallback key of
[F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions), the table says so.

**Acceptance criteria.**
1. The key table lists every Austrian quantity that the AT layer distributes to regions, with
   key, source dataset and version, and owning domain. [I]
2. A review finds no AT script that distributes a quantity to regions without a row in the
   table. [I]

**Rationale and sources.** SP owns one key table; each domain chooses its own key. Today
the keys are spread over scripts: Energiemosaik for base load (ED), heat-map rasters (HT),
vehicle stock (TR), KLIEN potentials (RE), Anlagenregister (PP).

**Depends on.** [F-SP-09-REQ-01](#f-sp-09-req-01--common-disaggregation-library).

**Benefit / effort.** Low: regional results become explainable without changing them. Low:
documentation.

## Functional Requirements

### F-SP-01-REQ-01 — Four clustering configurations without code changes

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] | [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-02](../FEATURE-MAP.md#f-sp-02), [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-GG-10](../FEATURE-MAP.md#f-gg-10), [F-RE-05](../FEATURE-MAP.md#f-re-05) |

**User story.** As an AGGM modeller, I want to switch between Austria at 10 or 35 regions and
Germany at 5 or 16 regions with one configuration value, so that I can read results per
Bundesland or per NUTS3 region without changing code.

**Description.** Austria is resolved at NUTS2 with the Osttirol exclave separate (AT10) or at
NUTS3 (AT35), Germany at five macro regions (DE5) or at NUTS1 (DE16). Every other country is
one node, except where island or pipeline infrastructure needs more ([F-SP-03](../FEATURE-MAP.md#f-sp-03)). Only
administrative clustering is supported. The names `AT10DE5`, `AT10DE16`, `AT35DE5` and `AT35DE16` name
the four configurations; they are derived from `clustering.administrative`. Every AT feature works with each of
the four combinations; a feature that cannot must fail the build with a message that names the
clustering. The regular runs belong to WF ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)).

**Acceptance criteria.**
1. Each of `AT10DE5`, `AT10DE16`, `AT35DE5` and `AT35DE16` is selected by `clustering.administrative` and works
   without code changes: a daily pipeline of AGGM composes the networks of all four, and before a
   release all four solve at 365H. [T]
2. A run at AT35 has the 35 Austrian NUTS3 regions of the pinned NUTS edition as Austrian
   nodes; a run at AT10 has the 9 Austrian NUTS2 regions with AT333 Osttirol as a separate
   tenth node; a run at DE16 has the 16 German NUTS1 regions; a run at DE5 the five macro
   regions of [F-SP-07](../FEATURE-MAP.md#f-sp-07). [T]
3. Every country of the explicit modelling area other than Austria and Germany is one node,
   except the island and mainland splits of [F-SP-03-REQ-01](#f-sp-03-req-01--island-and-mainland-splits). [T]
4. An AT input file or step that supports only some clusterings fails the build with a message
   that names the clustering of the run. [T]
5. A region's network node carries the plain region code as its name, without a suffix; a test fails
   when upstream changes this naming. [T]

**Rationale and sources.** Only administrative clustering is supported: AT in 10 or 35
regions, DE in 5 or 16, every other country one node except for pipeline or island
infrastructure. The regular runs belong to WF ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)).
Eurostat NUTS (see *Main sources*). The literature favours finer networks for wind and solar
(Frysztacki et al. 2021); the AT clustering keeps the fine resolution where the Austrian
questions live.

**Depends on.** [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run), [F-SP-03-REQ-01](#f-sp-03-req-01--island-and-mainland-splits), [F-SP-07-REQ-01](#f-sp-07-req-01--collision-free-german-macro-region-codes).

**External dependencies and stakeholders.** Upstream PyPSA-Eur administrative clustering
(contract ledger); AGGM gas data in region codes (GG, [F-GG-10](../FEATURE-MAP.md#f-gg-10)).

**Benefit / effort.** High: one model serves Bundesland and NUTS3 questions. Low: implemented;
gaps are error messages and tests.

### F-SP-02-REQ-01 — One NUTS edition per run

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SP-02](../FEATURE-MAP.md#f-sp-02), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an external researcher, I want shapes, statistics and region codes of a run
to come from one NUTS edition, so that a regional statistic always matches the region it is
compared with.

**Description.** The region shapes, the regional statistics used as keys and the region codes
of a run come from one NUTS edition, which is pinned in the dataset registry and recorded in
the run metadata. NUTS 2021 is pinned. The Osttirol exclave AT333 stays a separate region at
AT10. The NUTS edition moves together with upstream PyPSA-Eur.

**Acceptance criteria.**
1. The NUTS edition of a run is one pinned dataset of the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) and
   is recorded in the metadata of the solved network. [T]
2. Every regional statistic used as a distribution key states the NUTS edition it refers to;
   a statistic of another edition is mapped to the run's edition before use, and the mapping
   is documented. [I]
3. At AT10, AT333 is a separate region and is not merged into Tirol. [T]

**Rationale and sources.** NUTS 2021 stays pinned until upstream PyPSA-Eur moves. NUTS 2024 (Commission Delegated
Regulation (EU) 2023/674, valid 2024–2026) changes no Austrian code and moves only the
boundary between AT224 Oststeiermark and AT225 West- und Südsteiermark (less than 1 % of the
population). NUTS 2027 (Regulation (EU) 2026/195, from 2027-01-01) has no Austrian change
(Eurostat, retrieved 2026-11-03).

**Depends on.** [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) (dataset registry).

**External dependencies and stakeholders.** Eurostat (NUTS); Statistik Austria (register).

**Benefit / effort.** Low: guards against a mismatch between shapes and statistics; one
edition is pinned today. Low: metadata and documentation are missing.

### F-SP-03-REQ-01 — Island and mainland splits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-SP-03](../FEATURE-MAP.md#f-sp-03), [F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table), EG |

**User story.** As an AGGM modeller, I need islands with their own synchronous area or
bidding zone to be separate nodes where the network model requires it, so that cross-border
flows to Austria's neighbours are not distorted by island exchanges the model cannot represent.

**Description.** The splits are a modelling necessity, not a wanted result: PyPSA-AT does not
aim to show countries far from Austria, such as Great Britain, in more detail. A split exists
where one node per country would join networks that are not connected in reality (separate
synchronous area, connection by HVDC or pipeline only), or where it reflects a bidding zone
with limited transfer capacity; it is not extended for its own sake.

The configuration names, per country, the island and mainland nodes. All four splits
stay: Denmark (two synchronous areas), Great Britain (Great Britain and Northern Ireland),
Italy (mainland, Sicily, Sardinia) and France (mainland `FR0`, Corsica `FR1` = NUTS `FRM0`);
a further split (Spain) is possible by configuration. Corsica has no cable to mainland France. It
is connected to mainland Italy and Sardinia by the SACOI link; in one node with mainland France it
would open a path between France and Italy that does not exist.
Each split works with the OT zone table without code changes. The meaning of every node code
is documented, in particular where it differs from a bidding-zone name.

**Acceptance criteria.**
1. Each configured island split yields the configured nodes, and every AT feature and the OT
   zone table ([F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)) work with it without code changes. [T]
2. The documentation states for every split node which NUTS regions it contains and how its
   code relates to the bidding-zone name. [I]

**Rationale and sources.** Countries are split only for island infrastructure (for example
Italy with Sicily). The Danish node codes stay (DK1 = DK01 + DK02 including Bornholm, the
reverse of the bidding-zone names), and their meaning is documented.

**Depends on.** [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes).

**Benefit / effort.** Medium: correct flows between Austria's neighbours and their islands.
Low: implemented; documentation missing.

### F-SP-04-REQ-01 — Temporal resolutions and their roles

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] [V] | [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an AGGM modeller, I want each kind of run to use a resolution that is known
to solve and fit its purpose, so that tests are fast, sensitivities are affordable and
validation shows the winter peaks and Dunkelflaute.

**Description.** Four resolutions are supported, each with a role: 365H for tests and
development, 3H for the baseline and for validation against external references,
segmentation with 1,460 time steps (`1460seg`) for the regular runs, the MVP sweep, every other
sensitivity sweep and also for validation, and 1H as the target after the MVP. Which validation checks run at which resolution
is VC's ([F-VC-03-REQ-03](validation-calibration.md#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)). A sweep whose conclusion rests on a small
difference is confirmed at 3H. The country-scope analysis ([F-SP-08-REQ-02](#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)) runs at 3H.
The resolution is set in one configuration block, `clustering.temporal`, with one active method. The regular runs belong to WF ([F-WF-10](../FEATURE-MAP.md#f-wf-10)); that each solves belongs here; how long a solve may take
belongs to PF ([F-PF-01](../FEATURE-MAP.md#f-pf-01)).

**Acceptance criteria.**
1. The temporal resolution of a run is set by the one active method in `clustering.temporal` and
   recorded in the metadata of the solved network, for averaging and for segmentation alike; a
   configuration with two active methods is rejected. [T]
2. A 365H run of the default configuration builds and solves; it is the basis of the
   checks that [F-EQ-01-REQ-02](engineering.md#f-eq-01-req-02--standard-test-configurations) assigns to it. [T]
3. A 3H run of the default configuration builds and solves for every planning horizon; it is
   the basis of the baseline results and of [V] checks. [D]
4. A `1460seg` run of the default configuration builds and solves for every planning
   horizon; it is the basis of the regular runs, of sweeps and, with 3H, of the [V] checks of
   [F-VC-03-REQ-03](validation-calibration.md#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg). [D]
5. After the MVP, and not part of this MUST, a 1H run of the default configuration builds and solves
   for every planning horizon. [D]

**Rationale and sources.** 3H must solve, 1H is the target after the MVP, and segmentation is
supported. 365H serves tests and development; 3H
serves the baseline and [V]; segmentation serves regular runs, sweeps and, with 3H,
validation. Against the 3H run, `1460seg` needed about 60 % less solve time. At 365H the year
has only 24 snapshots, which average the Austrian winter peak and the Dunkelflaute away. Averaging underestimates system cost and
capacity misallocation is most sensitive to the temporal resolution (Kotzur et al. 2018;
Schyska et al. 2021; retrieved 2026-11-03).

**Depends on.** [F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer).

**Benefit / effort.** High: validation and sensitivities run at resolutions that show the
Austrian winter peaks and Dunkelflaute. Medium: making 3H, `1460seg` and later 1H build and
solve for every horizon, and recording the resolution.

### F-SP-05-REQ-01 — Any weather year with a cutout

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-HY-07](../FEATURE-MAP.md#f-hy-07), HT |

**User story.** As an AGGM modeller, I want to run the model with any historical weather year
for which a cutout exists, so that scenarios can be tested against cold, dry or dark years and
the base year can be validated with its own weather.

**Description.** One weather year per run sets every weather-dependent input: wind and solar
profiles, hydro inflow, heat demand profiles, temperature-dependent efficiencies and the
snapshots. Any year for which a cutout is registered can be chosen;
a missing year is built with atlite and registered. Cutouts rebuilt after an ERA5 or SARAH update are a new
dataset version ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). Calibrations that use a
reference year do not tie the run to 2013: 2013 is the first calibration year of the baseline,
not a representative year. The weather year is SP's; SN may vary it per scenario
([F-SN-03](../FEATURE-MAP.md#f-sn-03)); the 2025 cutout for the base-year validation is a DA dataset ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)). SN records the weather year in the metadata of every solved
network ([F-SN-09-REQ-01](scenarios.md#f-sn-09-req-01--every-result-records-its-scenario)).

**Acceptance criteria.**
1. Every weather-dependent input of a run comes from the one weather year set in the
   configuration. [T]
2. A run with any weather year that has a registered cutout builds and solves without code
   changes. [D]
3. No AT calibration step uses a fixed reference weather year where the run's weather year is
   meant; a step that needs a reference year names it in its configuration. [T]

**Rationale and sources.** The model works with every available weather year; any weather
year from 2010 on can be selected and solves. The PyPSA archive holds 2010, 2012, 2013 and 2019–2025
(https://data.pypsa.org/workflows/cutout/v1.0, retrieved 2026-12-16); AGGM's pipelines read all weather years
from a shared volume. SP requires the capability; SN chooses the
years. Weather moves system cost by about ±10 % (Gøtske et al. 2024; retrieved 2026-11-03).
HT corrects Austrian heat demand for the weather year ([F-HT-02-REQ-06](heat.md#f-ht-02-req-06--the-2025-heat-loads-are-useful-heat-derived-from-the-nea)).

**Depends on.** [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) (cutout registry).

**Benefit / effort.** High: the base year can be validated with its own weather, and weather
sensitivities become possible. Medium: cutout registration and calibrations per year.

### F-SP-06-REQ-01 — Austrian population layout at NUTS3

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions), [F-SP-09-REQ-02](#f-sp-09-req-02--one-table-of-regional-keys), [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-TR-01](../FEATURE-MAP.md#f-tr-01), [F-SC-05](../FEATURE-MAP.md#f-sc-05) |

**User story.** As an AGGM stakeholder, I want population-weighted quantities to sit in the
region where people live, so that Vienna's demand is in Vienna.

**Description.** The population layout that places population-weighted quantities in the
Austrian regions matches the Statistik Austria population per NUTS3 region of the pinned
register year. The upstream raster layout is rescaled to these totals.

Population is the last fallback for distributing a quantity to regions, not the default.
A domain uses real regional data for its quantity wherever it exists (for example
Energiemosaik, the heat map, the vehicle stock) and falls back to population only where no
such data exists, as set out in [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) and recorded in the key table
([F-SP-09-REQ-02](#f-sp-09-req-02--one-table-of-regional-keys)).

**Acceptance criteria.**
1. The Austrian population per model region of the clustered population layout equals the
   Statistik Austria population of that region in the pinned register year within the exact
   tolerance VC sets ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)). [V]
2. The layout is built for AT10 and AT35 alike. [T]

**Rationale and sources.** The upstream 0.3° raster with area
shares misplaces city populations at AT35, and also within NUTS2 at AT10. The fix rescales the
layout to Statistik Austria NUTS3 population. Statistik Austria register (see *Main sources*).
The layout is rescaled to the register, so the check is exact.

**Depends on.** [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run).

**External dependencies and stakeholders.** Statistik Austria.

**Benefit / effort.** High: corrects every population-weighted Austrian quantity. Low:
rescaling with an existing dataset.

### F-SP-06-REQ-02 — Fallback keys for all regions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned) |

**User story.** As an AGGM modeller, I want population and GDP for every region of a run, so
that a quantity without a better key can still be distributed in a documented way.

**Description.** For every region of a run, population and GDP are available as fallback
distribution keys: for Austria from Statistik Austria (population) and Eurostat (GDP), for the
other countries from Eurostat at NUTS3. A domain uses a fallback key only where no better key
exists and says so in the key table ([F-SP-09-REQ-02](#f-sp-09-req-02--one-table-of-regional-keys)).

**Acceptance criteria.**
1. Population and GDP are available for every region of every clustering, from pinned
   datasets, and sum to the national totals of the same source. [T]
2. Each fallback key states its source year. [T]

**Rationale and sources.** SP owns the fallback keys. Eurostat `demo_r_pjanaggr3` (population,
latest 2025) and `nama_10r_3gdp` (GDP, latest complete year 2023), retrieved 2026-11-03.

**Depends on.** [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run).

**External dependencies and stakeholders.** Eurostat, Statistik Austria.

**Benefit / effort.** Medium: a documented fallback instead of ad-hoc heuristics. Low: public
datasets.

### F-SP-07-REQ-01 — Collision-free German macro-region codes

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| DE | MUST | [T] | [F-SP-07](../FEATURE-MAP.md#f-sp-07), [F-GG-10](../FEATURE-MAP.md#f-gg-10) |

**User story.** As an AGGM modeller, I want the German macro regions to carry codes that are
no German NUTS code, so that a region code is never mistaken for a Bundesland.

**Description.** The five macro regions of DE5 carry the codes `DEH` Baden-Württemberg, `DEJ`
Bayern, `DEK` Midwest, `DEL` Mideast, `DEM` North. Midwest is Hessen, Rheinland-Pfalz, Saarland and
Nordrhein-Westfalen; Mideast is Berlin, Brandenburg, Mecklenburg-Vorpommern, Sachsen,
Sachsen-Anhalt and Thüringen; North is Schleswig-Holstein, Hamburg, Bremen and Niedersachsen. The codes appear in the network and
in the results. AT data files keep the NUTS1 codes, so that one file serves DE5 and DE16. The configuration names `AT10DE5` and `AT35DE5` stay.

Today only Germany is split into macro regions, and this requirement is about Germany. If
another country is ever split into macro regions, the same rules apply: codes that collide
with no NUTS code of that country, idempotent combination, and NUTS codes in AT data files.

**Acceptance criteria.**
1. A DE5 run has exactly the nodes `DEH`, `DEJ`, `DEK`, `DEL`, `DEM` for Germany, and no node
   code of the run equals a German NUTS1, NUTS2 or NUTS3 code of the pinned edition other than
   the DE16 regions in a DE16 run. [T]
2. Combining regions to the macro regions is idempotent: applying it to already combined
   regions changes nothing. [T]
3. AT data files name German regions by NUTS1 code; a DE5 run maps them to the macro regions
   when it reads them. [T]
4. Each macro region contains exactly the NUTS1 regions named in the description. [T]

**Rationale and sources.** Only the region codes change; the configuration names and the
`DE5` / `DE16` shorthand count regions and stay. The new codes are single letters after `DEG`,
skipping `I` and `O`. Reusing NUTS1 codes would make the combination not idempotent
and a code in a data file ambiguous. The rule extends to any future macro-region
split.

**Depends on.** [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes).

**External dependencies and stakeholders.** AGGM (gas files with region columns).

**Benefit / effort.** Low: region codes are unambiguous and their combination idempotent;
results do not change. Low: renaming in code.

### F-SP-08-REQ-01 — Reduced country scope with boundary entries

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [D] | [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-EG-11](../FEATURE-MAP.md#f-eg-11), GG, [F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-02](../FEATURE-MAP.md#f-pf-02) |

**User story.** As an AGGM modeller, I want to run the model with fewer countries, so that the
sensitivity analysis is possible and far countries can leave the explicit modelling area when
that does not change the Austrian results.

**Description.** A run can model any subset of the default countries that contains Austria
and its neighbours. When a country is left out, the boundary is handled per carrier:
- **Gas.** A pipeline between a modelled and a left-out country becomes an entry point of the
  modelled country, with the pipeline's capacity towards that country, at the gas fuel price times the
  pipeline factor. A pipeline that only leads out of the modelled country gives no entry.
- **Hydrogen.** The same rule applies to hydrogen pipelines that exist or are projects of the
  register: the pipeline becomes a hydrogen entry of the modelled country with the pipeline's
  capacity, at the LOW band price of the import corridor it belongs to
  ([F-H2-01-REQ-01](h2.md#f-h2-01-req-01--import-bands-per-corridor-with-sourced-prices)).
- **Electricity.** No exchange crosses the boundary, as for every country outside the model
  today ([F-EG-11](../FEATURE-MAP.md#f-eg-11)).
- **Everything else in the left-out country disappears with it:** its production, LNG terminals and import
  generators. They are not moved to a neighbour, because the pipelines at the new boundary already carry
  their supply.

An entry gives the model no flexibility: the optimiser chooses one power level per horizon, up to the
pipeline's capacity, and the entry delivers it in every snapshot (`p_min_pu` = `p_max_pu` = 1), as the
hydrogen import bands do ([F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band)). If electricity exchange over AC lines or DC links with a left-out
country is ever represented by import generators, the same rule applies to them.

**Acceptance criteria.**
1. A run with a reduced country list that contains Austria and its neighbours builds and
   solves without code changes. [D]
2. Every gas and hydrogen pipeline between a modelled and a left-out country becomes an entry
   of the modelled country with the pipeline's capacity towards that country, priced at the gas fuel price times
   the pipeline factor or at the LOW band price of its hydrogen import corridor. [T]
3. No line or link connects a modelled bus with a left-out country; for electricity the rule is
   EG's ([F-EG-11-REQ-01](electricitygrid.md#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)). [T]
4. No import generator, LNG terminal or production of a left-out country exists in the network. [T]
5. Every boundary entry delivers the same power in every snapshot of a horizon (relative deviation
   below 1e-6), at every temporal resolution. [T]
6. For each candidate country group of [F-SP-08-REQ-02](#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis), a test removes the group from the country list and composes the network at the CI resolution without an
   exception. [T]

**Rationale and sources.** Gas keeps today's workflow, hydrogen gets the same workflow, and
electricity exchange across the boundary is dropped. Today the gas entry points are recomputed
from the country list (upstream `build_gas_input_locations`), so a pipeline into a left-out
country becomes an entry. Tests keep the candidate groups removable after the MVP is built, so
the sensitivity analysis of [F-SP-08-REQ-02](#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) does not start with exceptions.

**Depends on.** [F-EG-11](../FEATURE-MAP.md#f-eg-11) (electricity boundary).

**Benefit / effort.** Medium: makes the country-scope sensitivity analysis possible. Medium: the hydrogen entries and the
constant delivery are new.

### F-SP-08-REQ-02 — Default scope changes only after the sensitivity analysis

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] | [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-PF-02](../FEATURE-MAP.md#f-pf-02), VC |

**User story.** As an AGGM stakeholder, I want a country to leave the default scope only when
an analysis shows that the Austrian results do not change, so that efficiency never costs
validity and no political reading is attached to the scope.

**Description.** The default scope is 34 countries: AL, AT, BA, BE, BG, CH, CZ, DE, DK, EE, ES, FI, FR,
GB, GR, HR, HU, IE, IT, LT, LU, LV, ME, MK, NL, NO, PL, PT, RO, RS, SE, SI, SK and XK. Cyprus, Malta,
Iceland and Ukraine are not modelled; Norway stays because of its role for gas supply. A
country or group of countries leaves the default scope only after a sensitivity analysis has
compared the reduced and the full scope on 3H runs of `AT35DE5` with weather year 2013 and the Austrian capacity per
technology, the Austrian net imports per carrier and the Austrian system cost stay within 5 %
of the full-scope run in every horizon; differences below an absolute floor of 0.1 GW for
capacity and 0.1 TWh for net imports count as noise. SP owns these runs and their comparison; PF reports their time and
memory ([F-PF-02](../FEATURE-MAP.md#f-pf-02)). The candidate groups are:

| Group | Countries |
|---|---|
| Baltic states | EE, LV, LT |
| Iberian peninsula | ES, PT |
| Balkans | AL, BA, BG, GR, ME, MK, RS, XK |
| Great Britain and Ireland | GB, IE |

Croatia and Romania stay, because they border Slovenia or Hungary. The order in which the groups are
tested is free.
The documentation states that a country is left out for run time, not for
political reasons.

**Acceptance criteria.**
1. The default scope is the 34 countries listed above. [T]
2. Every removal from the default scope cites a sensitivity report with 3H runs of `AT35DE5` and
   weather year 2013 for the full and the reduced scope that shows, in every horizon, the Austrian capacity per
   technology, the Austrian net imports per carrier and the Austrian system cost within 5 % of
   the full-scope run, or within 0.1 GW and 0.1 TWh where the absolute difference is smaller.
   [M]

**Rationale and sources.** No country leaves the default scope before the analysis; the
order of the tests is free. Removal serves efficiency, not political reasons.

**Depends on.** [F-SP-08-REQ-01](#f-sp-08-req-01--reduced-country-scope-with-boundary-entries); [F-PF-02](../FEATURE-MAP.md#f-pf-02).

**Benefit / effort.** Medium: a scope reduction never silently moves the Austrian results.
Medium: one sensitivity report per tested country group.

### F-SP-09-REQ-01 — Common disaggregation library

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-ED-03](../FEATURE-MAP.md#f-ed-03), [F-HT-01](../FEATURE-MAP.md#f-ht-01), [F-TR-01](../FEATURE-MAP.md#f-tr-01), [F-RE-05](../FEATURE-MAP.md#f-re-05), [F-EQ-06](../FEATURE-MAP.md#f-eq-06) |

**User story.** As an AGGM modeller, I want one library that distributes totals to regions and
to time steps, so that every domain uses the same tested method and a total is never lost on
the way.

**Description.** One data format stores distribution keys (shares per region) and profiles
(shares per time step). One library takes a total at any level (for example per Bundesland or
per month) and a key or profile and returns the disaggregated values (for example per NUTS3
region or per hour). The library conserves totals, rejects keys that do not cover the
target regions or time steps, and is used by the AT scripts that distribute quantities.

**Acceptance criteria.**
1. The library distributes a total spatially with a distribution key and temporally with a
   profile, at any level of the NUTS hierarchy and any time step from a year down to one
   hour, the finest model resolution. [T]
2. The sum of the disaggregated values equals the total for every source region and source
   period. [T]
3. A key or profile that does not cover every target region or time step, or whose shares do
   not sum to one, is rejected with a message that names the gap. [T]
4. Every AT script that distributes a quantity to regions or time steps uses the library. [T]

**Rationale and sources.** A common format and a library or class take profiles and
distribution keys; SP owns them. Today each AT script has its own method
(`build_electricity_base_load_at.build_distribution_keys`,
`build_klien_potentials_at.map_to_nuts3_weighted`, `build_anlagenregister_at.map_plants_to_nuts3`,
`build_industrial_demand_profiles_at`).

**Depends on.** [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run) (regions), [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) (fallback keys).

**Benefit / effort.** Medium: one tested method that conserves totals instead of many.
High: migration of at least four existing scripts across ED, RE, PP and IN.

### F-SP-10-REQ-01 — Time steps of unequal length throughout the AT layer

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-WF-15](../FEATURE-MAP.md#f-wf-15) |

**User story.** As an AGGM modeller, I want every AT modification to be correct when time
steps have different lengths, so that a segmented run gives the same energies as an averaged
run of the same inputs.

**Description.** Every AT model modification that reads or writes time series uses the
snapshot weightings: energies are power times duration, and no step assumes equal durations
or counts time steps as hours. Each such modification is tested with uneven weightings.
Statistics of the store on non-equidistant snapshots belong to WF ([F-WF-16](../FEATURE-MAP.md#f-wf-16)): every
statistic uses snapshot weightings and the store names the resolution.

**Acceptance criteria.**
1. Every AT modification that reads or writes time series has a test with uneven snapshot
   weightings that checks the energies it sets or conserves. [T]
2. The run-of-river peak redistribution conserves the annual inflow energy, weighted by
   snapshot duration, at uneven weightings. [T]
3. No AT modification derives a duration from the number of snapshots or from the spacing of
   snapshot timestamps. [T]

**Rationale and sources.** `_redistribute_peaks` ignores snapshot
weightings. The load clipping is segment-aware.

**Depends on.** [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles).

**Benefit / effort.** High: segmented runs become correct. Medium: tests per modification,
one known fix.

### F-SP-10-REQ-02 — Austrian weight in the segmentation basis

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [M] | [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) |

**User story.** As an AGGM modeller, I want the segmentation to choose its time steps with
enough attention to Austria, so that Austrian peaks and Dunkelflaute stay visible whether
Austria has 10 or 35 regions.

**Description.** The segmentation basis gives the Austrian time series a weight that does not
depend on the Austrian clustering, through per-series weights of the aggregation method, and
contains the Austrian inputs that the AT layer sets (for example the Austrian base load and
heat demand). The default Austrian share is found by comparison:
`1460seg` runs with shares of 25, 50 and 75 % are compared with the 3H run, and the share with the smallest
deviation in the Austrian quantities of [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) becomes the default.

**Acceptance criteria.**
1. The segmentation uses per-series weights, and the Austrian share of the total weight is a
   configuration value that is the same for AT10 and AT35. [T]
2. The Austrian time series that the AT layer sets are part of the segmentation basis. [T]
3. The comparison report of [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) shows the effect of the weights on the Austrian
   peak load, the longest Dunkelflaute and the Austrian capacities against the 3H run, for
   AT10 and AT35. [M]
4. The documentation shows the comparison of the three shares with the 3H run and names the share that
   is the default. [M]

**Rationale and sources.** Austrian series need more weight, and AT10 has fewer Austrian
components than AT35, so the clustering may affect the selected time steps. Today every series
of the basis has equal weight after scaling by its annual maximum, so the share of Austrian
series, and with it the selection of time steps, depends on the clustering. tsam supports
per-series weights that act on segmentation (tsam documentation, retrieved 2026-11-03). The
upstream call passes none; a change needs a marked upstream edit or an upstream contribution
([F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Depends on.** [F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer).

**External dependencies and stakeholders.** Upstream PyPSA-Eur (`time_aggregation`), tsam.

**Benefit / effort.** Medium: the regular segmented runs represent Austria at AT10 too. Medium:
upstream edit and verification.

### F-SP-11-REQ-01 — Planning horizons in five-year steps

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [D] | [F-SP-11](../FEATURE-MAP.md#f-sp-11), [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-RE-01-REQ-01](renewables.md#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data), [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register) |

**User story.** As an AGGM stakeholder, I want results for every five years from 2025 to 2050,
so that paths can be read at the steps used in Austrian planning.

**Description.** The default configuration solves 2025, 2030, 2035, 2040, 2045 and 2050. A run can
also use fewer of these years. Year-dependent inputs (TYNDP, KLIEN, NEA source years, cost years) are interpolated
for horizons between their source years. The fail rule of criterion 3 covers Austrian
year-dependent inputs. Register corridors follow SC's rule instead: before the first and after
the last source year the nearest value holds, as a documented, explicit extrapolation
([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register)). Which horizons a run solves is an SN decision.
One-year steps are a candidate. A horizon stands for the years from its own year up to the
next horizon of the run; the last horizon stands for as many years as the one before it. A
quantity summed over horizons uses these years as weights.

**Acceptance criteria.**
1. Every increasing list of 2025, 2030, 2035, 2040, 2045 and 2050 that starts with 2025
   ([F-SN-07-REQ-03](scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)) can be configured, and the myopic run builds and solves. [D]
2. Every year-dependent AT input has a defined value for every horizon of criterion 1;
   between source years it is interpolated linearly unless the owning domain states another
   rule. [T]
3. No Austrian year-dependent input silently falls back to the nearest source year; a missing
   value fails the build with a message that names the input and the horizon. [T]
4. Each horizon carries the number of years it stands for: the distance to the next horizon,
   and for the last horizon the distance from the one before it; 5 with the default steps. [T]
5. The default configuration lists the horizons 2025, 2030, 2035, 2040, 2045 and 2050. [T]

**Rationale and sources.** Planning horizons from 2025 to 2050 in five-year steps are
required; one-year steps are a candidate. SP owns the horizon requirements, SN owns the
scenario choice.

**Depends on.** [F-OT-01](../FEATURE-MAP.md#f-ot-01), [F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-HT-02](../FEATURE-MAP.md#f-ht-02) (year-dependent inputs).

**Benefit / effort.** High: intermediate horizons get correct inputs and the myopic path is
read at the planning steps. Medium: interpolation in several input chains.

## Relevant related domains and requirements

| Item | Owner | SP role |
|---|---|---|
| Benchmark record of every run; time and memory saved per country group; slowdowns flagged by alerts against earlier pipeline runs, with no fixed solve-time budget per resolution | PF §10.4 ([F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-02](../FEATURE-MAP.md#f-pf-02)) | the resolutions and the reduced scope exist ([F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles), [F-SP-08-REQ-01](#f-sp-08-req-01--reduced-country-scope-with-boundary-entries)) |
| Tolerances of the resolution comparison ([F-VC-06-REQ-02](validation-calibration.md#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results)) and of the AT10 against AT35 comparison, and the explanation of deviations; the base-year weather check ([F-VC-07](../FEATURE-MAP.md#f-vc-07)); node sizes ([F-VC-06](../FEATURE-MAP.md#f-vc-06)) | VC §9 | the configurations exist and are comparable ([F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release)) |
| Weather years each scenario runs and the horizons each run shares ([F-SN-03-REQ-01](scenarios.md#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input), [F-SN-03-REQ-02](scenarios.md#f-sn-03-req-02--the-mvp-weather-years-2010-2013-2019-and-2025-build-and-solve), [F-SN-07-REQ-03](scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)); clusterings of the MVP sweep ([F-SN-08-REQ-01](scenarios.md#f-sn-08-req-01--mvp-sweep-of-four-weather-years-and-three-clusterings)); synthetic extreme years (candidate) | SN §6 | a year or horizon can be chosen ([F-SP-05-REQ-01](#f-sp-05-req-01--any-weather-year-with-a-cutout), [F-SP-11-REQ-01](#f-sp-11-req-01--planning-horizons-in-five-year-steps)) |
| Weather year recorded in the metadata of every solved network | SN §6 ([F-SN-09-REQ-01](scenarios.md#f-sn-09-req-01--every-result-records-its-scenario)) | none: covered there; SP sets the weather inputs ([F-SP-05-REQ-01](#f-sp-05-req-01--any-weather-year-with-a-cutout)) |
| Regular runs on `main` ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)); run configuration helper ([F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay)); shared resources and scenario overrides of the clustering ([F-WF-05-REQ-01](workflow.md#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe)); the key of the regional resolution ([F-WF-08-REQ-03](workflow.md#f-wf-08-req-03--one-key-sets-the-regional-resolution)): `clustering.administrative` is the single source of the regional resolution | WF §6, §7 | names of the four clusterings, derived from it ([F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes)) |
| The statistics of a run ([F-WF-15-REQ-01](workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds)) and the store on non-equidistant snapshots: snapshot weightings in every statistic, resolution named in the store | WF §7.5 ([F-WF-15](../FEATURE-MAP.md#f-wf-15), [F-WF-16](../FEATURE-MAP.md#f-wf-16)) | SP defines peak load, winter residual load and the longest period of low wind and solar output ([F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release)); AT modifications respect uneven weightings ([F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer)) |
| Solve-time tests, composing the four clusterings in a daily pipeline ([F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-02](../FEATURE-MAP.md#f-eq-02)), marked upstream edits ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)) | EQ §11 | the clusterings and resolutions under test ([F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles)) |
| Pinning of cutouts per weather year (the 2025 cutout included), NUTS editions, population and GDP datasets ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned), [F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)) | DA §5 | the datasets SP relies on ([F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run), [F-SP-05-REQ-01](#f-sp-05-req-01--any-weather-year-with-a-cutout), [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions)) |
| Nearest value before the first and after the last source year for register corridors, as a documented extrapolation ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register)) | SC §4.18 | fail rule for Austrian year-dependent inputs ([F-SP-11-REQ-01](#f-sp-11-req-01--planning-horizons-in-five-year-steps)) |
| An infeasible run in a bad weather year fails loudly and names the violated constraints | RG §4.15, SC §4.18 | no pre-emptive check (see Non-goals) |
| Distribution key of each quantity; HT owns the NEA weather normalisation | ED §4.6, HT §4.7, TR §4.9, RE §4.3, PP §4.5 | key table ([F-SP-09-REQ-02](#f-sp-09-req-02--one-table-of-regional-keys)) |
| Inflow per weather year ([F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-HY-07](../FEATURE-MAP.md#f-hy-07)) | HY §4.4 | the run-of-river peak redistribution is a criterion of [F-SP-10-REQ-01](#f-sp-10-req-01--time-steps-of-unequal-length-throughout-the-at-layer) |
| The electricity boundary ([F-EG-11](../FEATURE-MAP.md#f-eg-11)) and regions without ≥ 220 kV substations ([F-EG-01](../FEATURE-MAP.md#f-eg-01)) | EG §4.2 | reduced scope ([F-SP-08-REQ-01](#f-sp-08-req-01--reduced-country-scope-with-boundary-entries)), clusterings ([F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes)) |
| Region codes in AGGM files ([F-GG-10](../FEATURE-MAP.md#f-gg-10)); entries at the boundary of a reduced scope | GG §4.10, H2 §4.11 | region codes ([F-SP-07-REQ-01](#f-sp-07-req-01--collision-free-german-macro-region-codes)), boundary rule ([F-SP-08-REQ-01](#f-sp-08-req-01--reduced-country-scope-with-boundary-entries)) |
| The zone table serves every clustering and island split ([F-OT-02-REQ-01](opentyndp.md#f-ot-02-req-01--tyndp-market-nodes-as-one-zone-table)) | OT §4.17 | island splits ([F-SP-03-REQ-01](#f-sp-03-req-01--island-and-mainland-splits)) |

## Non-goals

- **Handling of leap years.** Reason: the upstream setting drops the leap day.
- **Clustering methods other than administrative clustering (k-means, hierarchical by
  capacity factor).** Reason: region codes must stay administrative so that results map to
  Bundesland and NUTS3 statistics.
- **Representative periods (upstream `clustering.temporal.representative`).** Reason: averaging
  and segmentation cover the needs.
- **A higher-resolution Alpine weather dataset than ERA5 (for example CERRA, COSMO-R6G2,
  INCA).** Reason: KLIEN potentials and the E-Control hydro calibration correct the Austrian
  quantities; the question is revisited when ECMWF's ERA6 is released and atlite supports it.
- **A pre-emptive check for bad weather years before the solve.** Reason: an infeasible run
  fails loudly instead and names the violated constraints.
- **A base year other than 2025.** Reason: the base year is fixed at 2025 for SN, SP and HY;
  planning horizons start there ([F-SP-11-REQ-01](#f-sp-11-req-01--planning-horizons-in-five-year-steps)).
- **Ukraine, Moldova, Türkiye and North Africa as modelled countries.** Reason: they enter only
  through import corridors (OT non-goal *Extra-EU context*).

## Known shortcomings

None.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Grouping several countries into one region by a configuration mapping (Iberia, Baltics, Balkans, Great Britain with Ireland), tested with 3H runs before use | [F-SP-08](../FEATURE-MAP.md#f-sp-08) | SP |
| Italy split along its bidding zones to show north–south transport, tested with 3H runs before adoption; France keeps only the Corsica split | [F-SP-03](../FEATURE-MAP.md#f-sp-03) | SP |
| Every year from 2025 to 2050 as a planning horizon | [F-SP-11](../FEATURE-MAP.md#f-sp-11) | SP ([F-SP-11](../FEATURE-MAP.md#f-sp-11)) |
| Modified weather years for extreme events: each renewable source reduced by a share for a period and set of regions | [F-SP-05](../FEATURE-MAP.md#f-sp-05) | SN / SP |
| Hourly peak quantities (gas hourly capacity, electricity peak load) as acceptance criteria at 1H | MC domain | SP / VC / MC |
| Research topic: historical stress years for Austria and Central Europe (winter 1996/97, November–December 1987, January 2010, January 2017, November–December 2024) as weather-year sensitivities | literature retrieved 2026-11-03 (Kittel & Schill; Grochowicz et al. 2024; BNetzA 2025) | SN |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Eurostat, NUTS history and NUTS2021–NUTS2024 change file, https://ec.europa.eu/eurostat/web/nuts/history; NUTS 2021 is pinned as `eu_nuts2021`; NUTS 2024 by Commission Delegated Regulation (EU) 2023/674, NUTS 2027 by Regulation (EU) 2026/195 | [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes), [F-SP-02-REQ-01](#f-sp-02-req-01--one-nuts-edition-per-run), [F-SP-07-REQ-01](#f-sp-07-req-01--collision-free-german-macro-region-codes) | 2026-11-03 |
| Statistik Austria, regional register `RegGemVz` (municipality, district and NUTS assignment with population; 2,092 municipalities, 94 districts, 9,197,213 inhabitants on 1 January 2025; page updated 2026-10-13), https://www.statistik.at/services/tools/regionale-internationale-daten/regionale-daten-und-gliederungen/regionale-gliederungen; pinned as `statistik-at-regions 2025` | [F-SP-06-REQ-01](#f-sp-06-req-01--austrian-population-layout-at-nuts3), [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) | 2026-11-03 |
| Eurostat `demo_r_pjanaggr3`, population on 1 January by NUTS3, latest year 2025, all 35 Austrian regions (updated 2026-08-28) | [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) | 2026-11-03 |
| Eurostat `nama_10r_3gdp`, GDP by NUTS3, latest complete year 2023 (updated 2026-02-10) | [F-SP-06-REQ-02](#f-sp-06-req-02--fallback-keys-for-all-regions) | 2026-11-03 |
| tsam (Time Series Aggregation Module, FZJ), https://tsam.readthedocs.io/en/latest/ (v4.1.1 of 2026-09-17). Version 2.3.9 is pinned in PyPSA-AT; it supports per-series weights (`weightDict`) that also act on segmentation; from version 4 the API is `tsam.aggregate(...)` with `weights` and `SegmentConfig` | [F-SP-10-REQ-02](#f-sp-10-req-02--austrian-weight-in-the-segmentation-basis) | 2026-11-03 |
| Kotzur et al. 2018, Renewable Energy 117, doi:10.1016/j.renene.2017.10.017: averaged values underestimate system cost | [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles) | 2026-11-03 |
| Hoffmann et al. 2021, Applied Energy 304, 117825: typical time steps beat typical days on clustering indicators but not on optimisation results of storage-rich models | [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) | 2026-11-03 |
| Schyska et al. 2021, Joule 5, 2606–2624: misallocated capacity is most sensitive to the temporal resolution | [F-SP-04-REQ-01](#f-sp-04-req-01--temporal-resolutions-and-their-roles) | 2026-11-03 |
| Hoffmann et al. 2022, Applied Energy 315, 119029: the Pareto-optimal combination of periods and segments reaches 2 % cost deviation at about 100× speed-up | Introduction (temporal resolution) | 2026-11-03 |
| Frysztacki et al. 2021, Applied Energy 291, 116726: higher network resolution raises European system cost by up to 23 %, higher resource resolution lowers it by up to 10 % | [F-SP-01-REQ-01](#f-sp-01-req-01--four-clustering-configurations-without-code-changes) | 2026-11-03 |
| Frysztacki et al. 2022, Energy Informatics 5:4: every tested clustering method beats clustering by country borders | Introduction (spatial resolution) | 2026-11-03 |
| Gøtske et al. 2024, Nature Communications 15, 10680: weather alone moves the cost of a sector-coupled net-zero Europe by about ±10 % over 62 years | [F-SP-05-REQ-01](#f-sp-05-req-01--any-weather-year-with-a-cutout) | 2026-11-03 |
| Grochowicz et al. 2024, Environmental Research Letters 19, 054038: 32 system-defining events in 40 years, all November to February, 2–13 days long | Candidate (stress years) | 2026-11-03 |
| Kittel & Schill, arXiv:2410.00244: the most extreme European renewable drought lasted 55 days in winter 1996/97 | Candidate (stress years) | 2026-11-03 |
| Mockert et al. 2023, Meteorological Applications 30, e2141: Dunkelflauten in Germany last 2–8 days and occur about twice per winter | Introduction (Dunkelflaute) | 2026-11-03 |
| Mockert et al. 2022, preprint of the article above, https://arxiv.org/abs/2212.04870 (v1): Dunkelflaute defined as periods with a 48 h running mean of the combined capacity factor below 0.06 | [F-SP-04-REQ-02](#f-sp-04-req-02--comparison-of-resolutions-on-every-release) | 2026-12-23 |
| BNetzA, press release 2025-10-21: Dunkelflauten of 5–7 November and 11–12 December 2024 | Candidate (stress years) | 2026-11-03 |
