# §4.9 Transport demand

## Requirements index

| ID | Description |
|---|---|
| [F-TR-01-REQ-01](#f-tr-01-req-01--regional-stock-sizes-the-bev-subsystem) | Regional passenger-car stock and its electric share size the BEV charger and battery; stock never sets energy demand. |
| [F-TR-01-REQ-02](#f-tr-01-req-02--true-observation-dates) | The stock baseline is the latest observation on or before 31 December of the base year and keeps its true date. |
| [F-TR-01-REQ-03](#f-tr-01-req-03--future-electric-car-stock) | Future electric car stock follows from the electric kilometre share and a relative-mileage factor, not from activity scaling. |
| [F-TR-02-REQ-01](#f-tr-02-req-01--explicit-transport-quantity-boundaries) | Transport quantities have explicit statistical, geographic and energy boundaries and documented upstream contracts. |
| [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback) | Austrian road activity uses suitable regional kilometres, with mass-class allocation and a documented NEA fallback that preserves regional totals. |
| [F-TR-02-REQ-03](#f-tr-02-req-03--consumption-from-fixed-activity) | Class-specific technology consumption converts fixed road activity into fuel and electricity without changing kilometres. |
| [F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration) | Base-year road energy is reconciled per class, carrier and Bundesland to the chosen statistical boundary. |
| [F-TR-02-REQ-05](#f-tr-02-req-05--independent-road-activity-paths) | Road activity follows independent class-specific paths relative to the 2025 baseline. |
| [F-TR-03-REQ-01](#f-tr-03-req-01--austrian-regional-and-temporal-traffic-information) | Austrian road profiles combine ASFINAG regional, monthly and weekday information with German intraday profiles. |
| [F-TR-03-REQ-02](#f-tr-03-req-02--german-default-profiles-outside-austria) | Foreign road profiles retain the German default without introducing an Austrian data replacement. |
| [F-TR-03-REQ-03](#f-tr-03-req-03--calendar-alignment-and-profile-conservation) | Road profiles conserve activity and energy under the shared calendar and snapshot-duration contract. |
| [F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage) | Two mass groups cover road vehicles without silently omitting vans, buses or two-wheelers. |
| [F-TR-04-REQ-02](#f-tr-04-req-02--exogenous-kilometre-shares) | Exogenous ICE, EV and H2 shares partition each road class's kilometres independently of energy and stock shares. |
| [F-TR-04-REQ-03](#f-tr-04-req-03--hybrid-activity-and-stock-mapping) | Hybrid vehicles contribute fuel and electric activity without duplicate vehicle stock or missing electricity. |
| [F-TR-05-REQ-01](#f-tr-05-req-01--one-bev-subsystem-for-both-road-classes) | Electric road demand of both classes attaches through one upstream BEV subsystem on the low-voltage bus. |
| [F-TR-05-REQ-02](#f-tr-05-req-02--charger-and-battery-sized-from-electric-car-stock) | Charger power and usable battery energy follow the regional electric passenger-car stock with upstream parameters. |
| [F-TR-05-REQ-03](#f-tr-05-req-03--charging-flexibility-preserves-mobility) | Charging flexibility uses the upstream constraints and preserves mobility needs and energy balance. |
| [F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage) | Rail is electric only, separate from road, includes urban rail and has no passenger/freight split. |
| [F-TR-06-REQ-02](#f-tr-06-req-02--rail-public-grid-demand) | The rail Load is urban rail plus NEA mainline rail times a configurable public-grid share. |
| [F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model) | ÖBB's own and partner 16.7 Hz plants and the demand they supply both stay outside the model. |
| [F-TR-06-REQ-04](#f-tr-06-req-04--railway-temporal-source-hierarchy) | Railway profiles use timetable data with a documented manual capacity-model fallback. |
| [F-TR-06-REQ-05](#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities) | Mainline public-grid rail demand sits at the ÖBB frequency converters; urban rail in its city regions. |
| [F-TR-06-REQ-06](#f-tr-06-req-06--rails-own-activity-path) | Rail demand has its own 2025-relative path and is not also scaled by ED's base-load factor. |
| [F-TR-06-REQ-07](#f-tr-06-req-07--railway-outside-austria) | Foreign rail keeps the inherited contract, documented. |
| [F-TR-07-REQ-01](#f-tr-07-req-01--physical-airport-eligibility) | Austrian aviation demand is located only in regions containing the six in-scope airports. |
| [F-TR-07-REQ-02](#f-tr-07-req-02--nea-aviation-baseline-and-redistribution) | NEA aviation energy is redistributed with the airport-region baseline weights and conserved nationally. |
| [F-TR-07-REQ-03](#f-tr-07-req-03--regional-aviation-activity-paths) | Aviation activity has exogenous regional paths relative to its redistributed 2025 baseline. |
| [F-TR-07-REQ-04](#f-tr-07-req-04--foreign-aviation-contract) | The Austrian aviation override preserves the inherited foreign demand and technology contract. |
| [F-TR-08-REQ-01](#f-tr-08-req-01--austrian-nea-inland-navigation-energy) | Austrian annual inland-shipping demand uses NEA Bundesland energy and its carrier definitions. |
| [F-TR-08-REQ-02](#f-tr-08-req-02--allocation-to-regions-on-navigable-water) | Each Bundesland's shipping energy is allocated to its regions on navigable water. |
| [F-TR-08-REQ-03](#f-tr-08-req-03--national-shipping-activity-path) | Austrian shipping activity follows a national path relative to 2025, independently of fuel switching. |
| [F-TR-08-REQ-04](#f-tr-08-req-04--inherited-shipping-demand-and-technology-contract) | The shipping override preserves inherited foreign demand and the existing shipping technology contract. |

## Introduction

Transport demand determines the electricity, hydrogen, methane and liquid fuels needed for
Austrian mobility in its European context. TR separates activity from technology switching
and defines sector-specific demand, allocation and consumption without owning fuel supply.

TR covers Austrian road, rail, aviation and inland-shipping demand through 2050, and inherited
foreign transport at the Austrian override boundary.

Aviation and Austrian inland-shipping fuel are constant Loads: they draw from a copper-plated
oil bus with unlimited storage, so a temporal profile changes nothing.

Research check: fill URL and retrieval date for the Main sources marked —, done before
implementation.

## Non-functional Requirements

### F-TR-02-REQ-01 — Explicit transport quantity boundaries

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / modelled foreign countries | MUST | [I] [T] | [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-04](../FEATURE-MAP.md#f-da-04), [F-SC-08](../FEATURE-MAP.md#f-sc-08) |

**User story.** As an external researcher, I want transport quantities defined consistently,
so that I can distinguish a demand change from a change of statistical boundary.

**Description.** Each transport input and derived quantity states its sector, vehicle or
technology coverage, geography, source year, units and energy/activity basis. TR supplies
these definitions to the common provenance and validation contracts rather than creating
another registry or reporting mechanism. For *upstream contract*, see GLOSSARY.md. The
Austrian override may change this contract only where a TR requirement says so;
everything else stays as inherited.

**Acceptance criteria.**
1. Definitions distinguish final energy, traction electricity, battery-side energy, useful
   propulsion energy, vehicle-kilometres, vehicle stock and technology-specific consumption. [I]
2. Transport provenance identifies the selected NEA presentation, source years, regional keys,
   profiles, conversions, activity paths, technology shares and any proxy or exclusion. [T]
3. The upstream contract identifies foreign road aggregation and German mobility overrides,
   aviation domestic/international coverage, shipping coverage of domestic navigation versus
   international maritime bunkers (fuel sold to ships for international voyages) and technology
   conversion bases. The Austrian override's effect on each contract is explicit. [I]

**Rationale and sources.** [NEA][S1] describes final energy by use; the NEA
functional, energy-balance-compatible transport presentation is the selected one. Upstream
transport definitions are evidenced by `build_energy_totals.py`, `build_transport_demand.py`,
`build_shipping_demand.py` and transport network preparation.

**Benefit / effort.** Medium: makes validation on a matching statistical boundary possible.
Medium: definitions, provenance and upstream contracts for road, rail, aviation and shipping.

## Functional Requirements

### F-TR-01-REQ-01 — Regional stock sizes the BEV subsystem

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-TR-01](../FEATURE-MAP.md#f-tr-01), [F-TR-05](../FEATURE-MAP.md#f-tr-05) |

**User story.** As an AGGM modeller, I want the relevant vehicle stock in its Austrian model
region, so that local charging and flexibility do not depend on a national population proxy.

**Description.** Regional stock comes from Statistik Austria's Kfz-Bestand and municipality
register. Stock is used only to size the BEV subsystem of [F-TR-05](../FEATURE-MAP.md#f-tr-05): charger power and usable
battery energy per region. As upstream, the sizing uses passenger-car stock. Stock never sets
energy demand; that follows from activity and consumption ([F-TR-02](../FEATURE-MAP.md#f-tr-02)).

**Acceptance criteria.**
1. Every included vehicle category has an explicit class and regional mapping. An unmatched
   category or region stops the workflow with an error that lists it; only categories on an
   explicit, documented exclusion list are skipped. Nothing is dropped silently. [T]
2. Regional counts conserve the source totals after documented redistribution of
   non-geographic registration categories, including at the Osttirol boundary. [T]
3. Electric passenger-car stock used for sizing is distinguished from total passenger-car
   stock; estimated regional splits are labelled and checked against available official
   national and Bundesland counts using VC's tolerance. [V]
4. Changing stock alone changes charger power and battery energy, never energy demand. [T]

**Rationale and sources.** [Kfz-Bestand][S2] and [municipality register][S3]. Upstream
`add_EVs` sizes the charger as cars × `bev_charge_rate` × electric share and the battery as
cars × `bev_energy` × `bev_dsm_availability` × electric share. The regional car stock is an
AT feature inside a marked block of upstream `build_transport_demand.py`, specified with an
upstream-contract note.

**Benefit / effort.** Medium: places charging capacity and flexibility in the right Austrian
regions. Low: passenger-car stock only, as upstream.

### F-TR-01-REQ-02 — True observation dates

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-TR-01](../FEATURE-MAP.md#f-tr-01) |

**User story.** As an AGGM stakeholder, I want the stock's true observation date, so that a
lookup year cannot be mistaken for a measured baseline.

**Description.** The stock baseline is the latest Kfz-Bestand observation on or before
31 December of the base year; for the 2025 base year that is 31 December 2025. A base year
without a census of its own uses the latest earlier observation, labelled with its true
date. The observation date remains distinct from the model horizon, annual-average stock,
energy source year and any inherited lookup year.

**Acceptance criteria.**
1. The baseline identifies its source observation date (31 December 2025 for the 2025 base
   year), not an annual average or a count observed in the NEA source year. [I]
2. Any year used only to align an inherited input retains a separate true source-date field
   or equivalent provenance. It does not relabel the observation. [T]

**Rationale and sources.** [Statistik Austria Kfz-Bestand][S2]. The rule keeps every base
year valid, including one after the latest census.

**Benefit / effort.** Low: traceability of the stock baseline. Low: preserve existing dates.

### F-TR-01-REQ-03 — Future electric car stock

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-TR-05](../FEATURE-MAP.md#f-tr-05) |

**User story.** As an AGGM modeller, I want kilometres and vehicle stock to be independent,
so that changing mobility does not manufacture charging capacity.

**Description.** Electric passenger-car stock in a horizon is passenger-car stock × electric
kilometre share ÷ a relative-mileage factor (electric car mileage relative to the class
average). The factor is configurable per horizon and defaults to 1, which reproduces the
upstream behaviour (stock share = kilometre share).

**Acceptance criteria.**
1. Changing an activity factor alone does not automatically scale vehicle count, charger
   capacity or available battery energy. [T]
2. With the default factor 1 the electric stock share equals the electric kilometre share;
   a configured factor is finite and positive, and the electric stock never exceeds the
   class stock. [T] [I]
3. VC can compare annual kilometres and energy per vehicle separately for each class and
   technology, without using passenger-car stock as the denominator for all road transport. [I]

**Rationale and sources.** [Private Pkw activity][S4] and [UBA operating references][S7]
distinguish stock, mileage and consumption.

**Benefit / effort.** Low: no behaviour change against upstream with the default factor.
Low: one configurable factor.

### F-TR-02-REQ-02 — Regional activity sources, allocation and NEA fallback

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [V] | [F-SP-06](../FEATURE-MAP.md#f-sp-06), [F-SP-09](../FEATURE-MAP.md#f-sp-09) |

**User story.** As an AGGM modeller, I want annual road activity based on suitable
vehicle-kilometres, so that technology switching serves mobility rather than an unexplained
energy proxy.

**Description.** In TR, road *activity* means the annual vehicle-kilometres (vkm) driven by a
road class; it is not energy and not passenger- or tonne-kilometres. Research and use suitable
Austrian regional vehicle-kilometres for the adopted road coverage. Here, class means the
vehicle-mass group defined by [F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage): passenger cars below 3.5 t and trucks at or
above 3.5 t. Allocate suitable class activity by region first. Where class activity is
unavailable, use class stock weighted by sourced annual mileage; use population only as a
labelled last resort. Where a quantity has no suitable activity source, derive it from
corresponding NEA final energy using sourced class/technology consumption. SP owns the shared
allocation mechanism.

**Acceptance criteria.**
1. Source selection states road coverage, vehicle classes and whether kilometres are driven
   in a region or attributed to vehicles/households registered there. A partial source is
   not presented as complete territorial road traffic. [I]
2. Every fallback identifies the uncovered activity, NEA sector/carrier/year and conversion;
   its units produce vehicle-kilometres, not useful energy labelled as kilometres. [T] [I]
3. Within each statistical Bundesland, regional allocations sum to applicable annual class
   totals at every supported Austrian clustering; Osttirol remains in Tirol's statistical
   total without double counting. [T]
4. Class activity or stock/mileage keys replace inherited population shares. A population
   fallback records its source, missing class data and limitations. [T] [I]
5. Regional activity and stock relationships are compared with available Austrian references;
   transit and foreign-vehicle coverage of a proxy is stated, not assumed. [V]

**Rationale and sources.** [Kfz-Bestand][S2], [regional register][S3] and
[private Pkw kilometres][S4]. ASFINAG station counts are not automatically regional
vehicle-kilometres. [NEA][S1] and [UBA consumption references][S7] support the fallback.

**Benefit / effort.** Medium: improves the regional split of Austrian road demand. Medium:
research of regional keys and coverage.

### F-TR-02-REQ-03 — Consumption from fixed activity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] [I] | [F-TR-04](../FEATURE-MAP.md#f-tr-04), [F-TC-01](../FEATURE-MAP.md#f-tc-01), [F-TC-03](../FEATURE-MAP.md#f-tc-03) |

**User story.** As an AGGM modeller, I want technology-specific energy for the same
kilometres, so that efficiency and fuel-switching scenarios remain comparable.

**Description.** Convert each class's technology activity to consumption using sourced
specific energy consumption or a dimensionally equivalent conversion. Distinguish fuel
final energy, battery-side demand, charging losses and distribution losses.

**Acceptance criteria.**
1. Each adopted class/technology has a positive, finite, sourced conversion with a stated
   consumption boundary. The consumption boundary is the point where energy per kilometre
   is measured, and so which losses it contains: fuel at the tank, electricity at the battery,
   at the charging point (including charging losses) or at the grid connection (including
   distribution losses). Liquid-volume conversions also identify the energy-content basis. [T] [I]
2. A change of conversion efficiency or weather-related consumption leaves demanded
   kilometres unchanged. Deriving baseline activity does not depend on the subsequently
   selected scenario weather year. [T]
3. Converting base-year reference energy to vehicle-kilometres and back with the same
   conversion and boundary returns the reference energy; the conversion neither creates nor
   loses energy. Separately, the implied energy per kilometre is compared with external
   operating references using VC's class-specific definitions and tolerances. [T] [V]

**Rationale and sources.** [UBA operating references][S7]. TC owns parameter values.
Manufacturing/lifecycle energy is not driving consumption.

**Benefit / effort.** High: sets Austrian road fuel and electricity demand from kilometres.
Medium: class-specific conversions and energy-boundary checks.

### F-TR-02-REQ-04 — Base-year road calibration

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-VC-02](../FEATURE-MAP.md#f-vc-02); [F-ED-01-REQ-04](electricity-demand.md#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem) |

**User story.** As an AGGM stakeholder, I want a statistically reconciled road baseline,
so that future oil, methane, hydrogen and electricity paths start from the same real system.

**Description.** Reconcile 2025 road final energy per carrier and Bundesland, class
allocation and technology activity with the NEA functional transport boundary.
Source years are recorded through [F-TR-02-REQ-01](#f-tr-02-req-01--explicit-transport-quantity-boundaries).

**Acceptance criteria.**
1. Base-year carrier and Bundesland totals reconcile with the selected NEA road-only
   boundary within VC's tolerance; class estimates, source discrepancies and excluded
   categories are explicit. Offsetting carrier errors do not count as a successful check. [V]
2. Only battery-road activity enters battery-EV consumption; urban rail has its own
   treatment ([F-TR-06](../FEATURE-MAP.md#f-tr-06)), with ED's duplicate-removal contract applied to the same scope. [T]

**Rationale and sources.** [NEA][S1]; [Energiebilanz][S12] and Eurostat provide independent
checks on the same functional boundary. Sales-versus-territorial differences remain a
limitation note.

**Benefit / effort.** High: sets the base-year road oil and electricity demand. Medium:
reconcile carriers, class estimates and the shared electricity boundary.

### F-TR-02-REQ-05 — Independent road activity paths

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SN-01](../FEATURE-MAP.md#f-sn-01); [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want a separate activity path for each road class,
so that I can compare mobility changes independently of technology switching.

**Description.** Configure annual activity by road class and planning year relative to
the 2025 class baseline. The factor is always 1 in 2025. If the scenario configures no path
for a class, its factor is 1 in every horizon (activity stays at the 2025 baseline); an
explicitly configured path follows criterion 2. SN owns scenario values; SP owns horizon
interpolation.

**Acceptance criteria.**
1. Each class has its own 2025-relative activity factor; neutral factors reproduce the
   baseline kilometres, and an activity change scales only the intended class's activity. [T]
2. Factors are finite and non-negative. Explicit paths have a defined value at every
   configured horizon under [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps); an unresolved required value is not silently
   replaced by a nearest year. [T]

**Rationale and sources.** [Mobilitätsmasterplan][S13], UBA Transition and ÖNIP are scenario
references, not automatic transport targets.

**Benefit / effort.** Medium: lets scenarios vary road mobility per class. Low: a class-specific
scenario contract.

### F-TR-03-REQ-01 — Austrian regional and temporal traffic information

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] [V] | [F-TR-03](../FEATURE-MAP.md#f-tr-03) |

**User story.** As an AGGM modeller, I want Austrian regional and seasonal traffic patterns,
so that transport peaks do not rely on an unqualified national foreign profile.

**Description.** Use ASFINAG Verkehrsstatistik for applicable regional, monthly and
weekday information and BASt-based German statistics for intraday patterns. Differences
between road classes and regions follow source-supported patterns, not invented region types.

**Acceptance criteria.**
1. The profile identifies ASFINAG's motorway/expressway coverage, station/vehicle-group
   mapping, source year and available monthly/day-type variables. Grouped weekdays are
   not presented as individually observed days. [I]
2. The selected German intraday source is named and versioned; applying either source to
   wider all-road activity identifies the representativeness assumptions and fallback. [I]
3. At a resolution that retains the source's pattern, normalized profiles reproduce its
   adopted monthly and weekday distributions within VC's tolerance while retaining the
   annual class activity target. [T] [V]

**Rationale and sources.** [ASFINAG][S5] and [BASt mobility profiles][S6].
ASFINAG publishes its Verkehrsstatistik as monthly files with monthly and day-type values;
no public hourly Austrian series was found (checked 2026-11-17). The German intraday
profile therefore fills the intraday gap. Hourly ASFINAG counts on request
(verkehrsstatistik@asfinag.at) remain a research item that could replace it.
Source licensing is DA's; unavailable coverage is a research gap, not an invented statistic.

**Benefit / effort.** Medium: improves the regional and seasonal shape of Austrian road demand.
Medium: station coverage, class mapping and source licensing.

### F-TR-03-REQ-02 — German default profiles outside Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| Modelled foreign countries | MUST | [I] [T] | [F-TR-03](../FEATURE-MAP.md#f-tr-03) |

**User story.** As an AGGM modeller, I want a defined foreign profile default, so that
Austrian refinements do not silently replace European transport inputs.

**Description.** Retain the BASt-based German default road profiles outside Austria.
Road classes and paths outside Austria stay as inherited; extending them abroad is a
candidate.

**Acceptance criteria.**
1. Foreign default road demand and charging-availability profiles identify the German
   dataset, vehicle coverage and calendar adaptation; they are not called national measurements. [I]
2. Enabling the Austrian profile refinement does not apply ASFINAG-derived regional or
   seasonal weights to foreign demand. [T]

**Rationale and sources.** [BASt archive][S6]. This is the inherited PyPSA-Eur default:
upstream `build_transport_demand.py` applies the BASt-based German weekly traffic profile
(`mobility_profiles` dataset, `kfz.csv`/`pkw.csv`) to every node in every country. TR keeps
it abroad rather than introducing a new foreign dataset.

**Benefit / effort.** Low: foreign profiles stay as inherited; results do not change. Low:
preserve a documented inherited profile contract.

### F-TR-03-REQ-03 — Calendar alignment and profile conservation

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / modelled foreign countries | MUST | [T] [I] | [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-05](../FEATURE-MAP.md#f-sp-05), [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-SP-10](../FEATURE-MAP.md#f-sp-10); [F-TR-05](../FEATURE-MAP.md#f-tr-05) |

**User story.** As an AGGM modeller, I want transport profiles aligned and energy-conserving,
so that changing temporal resolution does not change annual mobility.

**Description.** Road profiles use SP's declared calendar, time zone and snapshot-duration
contract. Source-calendar patterns are transferred deliberately; aggregation does not imply
that an intraday or charging peak remains resolved.

**Acceptance criteria.**
1. Monthly, weekday, holiday/day-type and intraday alignment is documented for the weather
   year's profile calendar. PyPSA-AT models neither leap days nor daylight-saving time (SP
   non-goal; upstream `drop_leap_day: true`): if the weather year is a leap year, 29 February
   is removed from the profile, and snapshots carry no daylight-saving shift. [I]
2. Activity and each carrier's consumption conserve the applicable full-year or represented
   partial-year quantity under equal and unequal snapshot durations. [T]
3. The profile's time resolution and unresolved charging/traffic patterns are identified;
   VC's resolution comparison receives the transport peaks and charging quantities rather
   than treating coarse snapshots as an intraday reference. [I]

**Rationale and sources.** [ASFINAG][S5], [BASt][S6]; [F-SP-09](../FEATURE-MAP.md#f-sp-09)/10 provide the common mechanism.

**Benefit / effort.** Medium: keeps annual transport demand independent of the temporal
resolution. Medium: transport checks across supported resolutions.

### F-TR-04-REQ-01 — Complete two-class road coverage

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-TR-01](../FEATURE-MAP.md#f-tr-01), [F-TR-02](../FEATURE-MAP.md#f-tr-02) |

**User story.** As an AGGM stakeholder, I want light and heavy road demand distinguished,
so that truck and passenger-vehicle technology paths can be compared without lost demand.

**Description.** Retain the model labels **passenger cars (<3.5 t)** and **trucks (≥3.5 t)**
as two model groups. Their documented statistical coverage includes vans and two-wheelers
in the corresponding lower-mass group and buses/goods vehicles in the higher-mass group.
These labels are not a claim that every member is literally a passenger car or a truck.

**Acceptance criteria.**
1. Every included road category maps to exactly one mass group; buses, vans, motorcycles
   and other source categories are not silently omitted. Off-road machinery and rail are separate. [T]
2. The mapping preserves the model thresholds. Where source bins use ≤3.5 t / >3.5 t or
   cannot resolve exactly 3.5 t, the approximation and its coverage are explicit. [I]
3. Trolleybus electricity (Salzburg and Linz) is a documented, negligible exclusion: it
   creates no battery-EV fleet and does not enter rail electricity. [I]

**Rationale and sources.** [ASFINAG category definitions][S5], [Kfz-Bestand][S2],
[UBA vehicle references][S7].

**Benefit / effort.** High: no road demand of vans, buses or trucks is lost. Medium: reconcile
statistical vehicle categories and threshold conventions.

### F-TR-04-REQ-02 — Exogenous kilometre shares

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] [I] | [F-SN-01](../FEATURE-MAP.md#f-sn-01); [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want explicit class-specific ICE, EV and H2 paths,
so that scenarios compare the same mobility with different propulsion choices.

**Description.** Configure ICE, EV and H2 shares by road class and planning year on a
vehicle-kilometre basis. H2 denotes the adopted fuel-cell pathway. The default path per class and
horizon is the PyPSA-DE assumption, named as such. It is a scenario setting that users may change.

**Acceptance criteria.**
1. Shares partition each class's demanded kilometres; changing the mix leaves its total
   kilometres unchanged. Stock and final-energy shares are not substituted for activity shares. [T]
2. Each share is finite and in [0,1]; a complete share vector sums to 1 within the stated
   numerical precision. Missing or inconsistent shares fail rather than rescale activity silently. [T]
3. Between supplied complete share vectors, [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps)'s interpolation applies.
   Every active horizon has a defined mix; scenario values and their Austrian source or
   explicit assumption are inspectable, including any deliberate foreign-source proxy. [I] [T]
4. A modeller can vary each class's mix independently of the other class and the activity path. [D]

**Rationale and sources.** [Kfz-Bestand][S2] is stock, not kilometre shares;
[Mobilitätsmasterplan][S13] and UBA scenarios are possible sources of an alternative path.

**Benefit / effort.** High: the shares set Austrian road electricity, H2 and oil demand in every
horizon. Medium: map the PyPSA-DE shares to the two classes and keep scenario inputs consistent.

### F-TR-04-REQ-03 — Hybrid activity and stock mapping

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-TR-05](../FEATURE-MAP.md#f-tr-05) |

**User story.** As an AGGM modeller, I want hybrids counted consistently, so that plug-in
electricity is not lost and one vehicle does not become two batteries or two vehicles.

**Description.** Conventional hybrids belong to ICE. Plug-in hybrids contribute their
sourced electric-driven kilometres to EV and remaining fuel-driven kilometres to ICE,
without introducing another propulsion-share class.

**Acceptance criteria.**
1. A plug-in vehicle's electric and fuel activity sum to its total kilometres; its
   electric-driving fraction has a stated source or scenario assumption. [T] [I]
2. Each physical vehicle is counted once in total stock. Its eligible plug-in battery and
   charging contribution is identified separately from its ICE activity contribution. [T]
3. Non-plug-in hybrids do not create plug-in battery capacity or V2G availability. [T]

**Rationale and sources.** [Kfz-Bestand][S2], [Pkw activity][S4] and JRC-IDEES
vehicle/road-electricity definitions.

**Benefit / effort.** Medium: plug-in electricity is neither lost nor doubled. Medium:
electric-driving fractions and eligible stock need evidence.

### F-TR-05-REQ-01 — One BEV subsystem for both road classes

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-ED-01-REQ-04](electricity-demand.md#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem); EG §4.2 |

**User story.** As an AGGM modeller, I want electric road demand on the upstream charging
interface, so that grid loading, charging losses and flexibility use the intended boundary.

**Description.** Electric road demand of both classes uses the upstream BEV subsystem per
region: low-voltage bus → BEV charger → EV battery bus → driving Load, with the EV battery
store for flexibility. Passenger cars and trucks share one subsystem; heavy vehicles have
battery flexibility like light vehicles. The driving Load is the sum of both classes.

**Acceptance criteria.**
1. Each region has one BEV charger, one EV battery bus and one driving Load carrying the
   electric demand of both classes; the charger draws from the low-voltage bus. [T]
2. The same mobility electricity is counted once across driving demand and charging; its
   exclusion from ED's base load is [F-ED-01-REQ-04](electricity-demand.md#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem). The interface does not add or remove
   energy without a stated conversion. [T]

**Rationale and sources.** Upstream PyPSA-Eur `add_EVs`. Heavy vehicles are expected to
electrify at least as fast as light vehicles; a class-specific charging subsystem is not
needed in the MVP.

**Benefit / effort.** Medium: electric road demand of both classes reaches the grid on one
boundary. Low: upstream behaviour.

### F-TR-05-REQ-02 — Charger and battery sized from electric car stock

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-TR-01](../FEATURE-MAP.md#f-tr-01) |

**User story.** As an AGGM modeller, I want charging and usable storage bounded by real
eligible vehicles, so that flexibility is not unlimited or sized from the wrong fleet.

**Description.** As upstream, charger power is electric passenger-car stock ([F-TR-01-REQ-03](#f-tr-01-req-03--future-electric-car-stock))
× `bev_charge_rate`, and usable battery energy is electric passenger-car stock × `bev_energy`
× `bev_dsm_availability`. The charger is not extendable. No truck-specific charge rate or
battery size is added.

**Acceptance criteria.**
1. Charger power and battery energy per region follow the regional electric passenger-car
   stock and the upstream parameters; road activity is not their vehicle-count proxy. [I] [T]
2. A region without electric passenger cars has no BEV charger capacity and no battery
   flexibility. [T]

**Rationale and sources.** Upstream PyPSA-Eur `add_EVs`; [Kfz-Bestand][S2].

**Benefit / effort.** Medium: bounds charging flexibility per region. Low: upstream parameters.

### F-TR-05-REQ-03 — Charging flexibility preserves mobility

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-TR-05](../FEATURE-MAP.md#f-tr-05); [F-SP-10](../FEATURE-MAP.md#f-sp-10); [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM modeller, I want to compare inflexible and flexible charging,
so that transport's effect on electricity peaks is a stated scenario assumption.

**Description.** Charging flexibility uses the upstream constraints: the fixed charger power
of [F-TR-05-REQ-02](#f-tr-05-req-02--charger-and-battery-sized-from-electric-car-stock), limited per snapshot by the plug-in availability profile (`p_max_pu`), and
the EV battery store with a minimum state of charge each morning (`e_min_pu` from the DSM
profile). No further simultaneity limit is added. Flexibility is switched on from the
inherited `bev_dsm` year; no Austrian source sets it. Vehicle-to-grid stays off
(`sector.v2g: false`).

**Acceptance criteria.**
1. Enabling flexibility changes permissible charging timing, not demanded kilometres or
   driving energy. Charging and storage losses remain on the declared energy boundary. [T]
2. Charging cannot exceed the represented available power or usable energy, and the
   adopted minimum-energy/mobility condition is met under SP's snapshot-duration contract. [T]
3. A scenario can disable flexibility without retaining its storage availability or
   enabling V2G. Coarse-resolution limitations are identified. [D]

**Rationale and sources.** Upstream `add_EVs` with the [BASt availability source][S6].

**Benefit / effort.** Medium: charging sensitivities keep mobility and the energy balance. Low:
upstream constraints.

### F-TR-06-REQ-01 — Separate rail and urban-rail coverage

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-06](../FEATURE-MAP.md#f-ed-06) |

**User story.** As an AGGM stakeholder, I want railway demand separate from road,
so that rail and road paths do not duplicate or omit urban transport electricity.

**Description.** TR owns railway demand without a passenger/freight split. Austrian rail is
electric only. Include the applicable tram and U-Bahn electricity from NEA's
other-land category in rail, not battery-road demand. Non-electric (diesel) rail is a
documented demand gap: it is neither modelled as rail nor counted in Austrian road demand.
Diesel lines are expected to electrify.

**Acceptance criteria.**
1. Railway electricity is identifiable separately from road; neither national rail nor
   urban rail creates BEV activity, charging capacity, DSM or V2G. [T]
2. The statistical mapping covers `Eisenbahn` and the adopted urban-rail portion of
   `Sonstiger Landverkehr` once. Any operator/category ambiguity is documented, not
   filled by an unsourced historical subtraction. [I] [T]
3. Non-electric rail energy is reported as a demand gap of the model and validation
   boundary; it is not converted to road activity. Upstream counts non-electric rail in land
   transport demand; the Austrian override removes it there. [I] [T]

**Rationale and sources.** [NEA][S1] and [sector definitions][S14].

**Benefit / effort.** Medium: urban-rail electricity is neither doubled nor lost. Medium:
operator electricity and statistical-category reconciliation.

### F-TR-06-REQ-02 — Rail public-grid demand

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-PP-08](../FEATURE-MAP.md#f-pp-08), [F-HY-04](../FEATURE-MAP.md#f-hy-04) |

**User story.** As an AGGM modeller, I want only the rail electricity the public grid
supplies, so that Austria is treated like the countries whose load comes from ENTSO-E.

**Description.** The Austrian rail Load is the public-grid share of railway electricity:
urban rail (tram, U-Bahn; 50 Hz) at 100 % plus NEA mainline rail electricity × a public-grid
share. The share is configurable per horizon. Its default is 0.4 until 2029 (ÖBB: about 60 %
of Austrian traction current is own and partner supply) and 0.2 from 2030 onwards (ÖBB's
target of 80 % self-supply). The rest of mainline traction is supplied by ÖBB's own and partner
16.7 Hz plants and stays outside the model ([F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)).

**Acceptance criteria.**
1. The rail Load equals urban-rail electricity plus NEA mainline rail electricity × the
   configured share of the horizon; with no configuration the defaults apply. [T]
2. The share is finite and in [0, 1]; each active horizon has a defined value. [T]
3. Base-year mainline traction and its own/bought split are checked against the ÖBB report
   with source years explicit and VC's tolerance applied. [V]

**Rationale and sources.** ENTSO-E load, used for all other countries, does not see 16.7 Hz
supply either. [NEA][S1]; [ÖBB annual report 2025][S8]: Austrian traction current 1.70 TWh
in 2025 (0.87 TWh self-generated, 0.83 TWh purchased) and 1.66 TWh in 2024 (1.08 / 0.58 TWh);
about 60 % self-supply including long-term partner plants, whose supply ÖBB reports as
purchased; 80 % self-supply targeted from
2030. No public source measures the converter flow from the 50 Hz grid, so the share is a
configured assumption.

**Benefit / effort.** Medium: about 1 TWh of rail electricity on the right side of the public-grid
boundary. Low: one configurable share.

### F-TR-06-REQ-03 — ÖBB 16.7 Hz supply outside the model

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet), [F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance), [F-EG-11](../FEATURE-MAP.md#f-eg-11) |

**User story.** As an AGGM stakeholder, I want railway generation and demand to use the
same boundary, so that neither hidden supply nor unsupported demand distorts Austrian balances.

**Description.** Railway demand and railway generation use the same boundary. PP excludes
ÖBB's own and partner plants that feed the 16.7 Hz grid directly from the plant inventory
([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)); TR excludes the traction demand they supply from the rail Load. Only the
public-grid share of [F-TR-06-REQ-02](#f-tr-06-req-02--rail-public-grid-demand) is modelled. TR does not specify a plant fleet,
technology or physical traction grid.

**Acceptance criteria.**
1. Each included/excluded supply category has the corresponding included/excluded demand
   and loss treatment. Own/partner supply and public-grid purchases are distinguished. [I] [T]
2. Railway generation, demand and urban-rail/road electricity are not counted twice
   across the plant inventory, transport and ED base load; unexplained omissions are identified. [T]
3. The same boundary applies to every horizon. A change of plant or demand scope requires
   a corresponding reconciliation with PP/HY/ED, not an isolated demand adjustment. [I]

**Rationale and sources.** This keeps the existing PP/HY exclusion of direct traction
generation. [ÖBB][S8] supports the classification.

**Benefit / effort.** High: railway supply and demand share one boundary in the Austrian
balance (about 1–2 TWh). Medium: shared classification and matching-demand checks.

### F-TR-06-REQ-04 — Railway temporal source hierarchy

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] [V] | [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-SP-10](../FEATURE-MAP.md#f-sp-10) |

**User story.** As an AGGM modeller, I want a railway-specific temporal profile,
so that railway electricity does not inherit an unrelated household/industry pattern.

**Description.** Railway electricity is part of the modelled Austrian electricity demand
on the grid: today it enters the Austrian base load, and TR owns its definition. Its hourly
shape therefore affects grid loading, peaks and flexibility needs. Derive a combined railway
profile from suitable ÖBB and other-operator timetable data. Where usable timetable coverage
is unavailable, use a documented manual profile informed by ÖBB's capacity model. A measured
traction profile may validate the proxy; it does not prevent use of the adopted fallback
hierarchy. ED keeps no competing rail profile hierarchy.

**Acceptance criteria.**
1. The adopted timetable source identifies operator/mode coverage, licence, calendar and
   data year; passenger-only services are not presented as measured total rail energy. [I]
2. Assumptions connecting services, train-km or capacity to combined railway energy are
   explicit, including freight and operators absent from the timetable source, without
   introducing a passenger/freight demand split. [I]
3. Where the primary source is unusable, the manual capacity-model fallback and its
   assumptions are identified. Either profile preserves the applicable annual/partial-year
   electricity and uses SP's calendar and duration contract. [T]
4. Adopted monthly/weekday/intraday patterns can be checked against a compatible external
   traction reference when available; the deviation and source gaps are reported and never fail. [V]

**Rationale and sources.** [MVO timetables][S9], [ÖBB GTFS][S10] and [capacity model][S11].

**Benefit / effort.** Medium: a rail-specific shape for a small Load. Medium: source coverage
and energy-weighting assumptions, with a manual fallback.

### F-TR-06-REQ-05 — Rail Load at the converters and in urban-rail cities

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-SP-09](../FEATURE-MAP.md#f-sp-09) |

**User story.** As an AGGM stakeholder, I want rail demand where the public grid supplies it,
so that regional grid loading reflects the rail interface.

**Description.** The mainline public-grid share enters the 50 Hz grid at ÖBB's frequency
converter stations; allocate it to their model regions, weighted by converter capacity.
Allocate urban-rail electricity to the regions of the cities with tram or U-Bahn, weighted by
population within those cities. The national profile ([F-TR-06-REQ-04](#f-tr-06-req-04--railway-temporal-source-hierarchy)) shapes the total; the key
only distributes it. TR owns this rail allocation; ED's sector keys do not apply to rail.

**Acceptance criteria.**
1. The converter list states location, capacity, source and data year; the urban-rail
   city list states its source. [I]
2. Regional allocation preserves the national totals at every supported clustering; regions
   without a converter or an urban-rail city receive no rail demand. A positive total
   without an eligible destination stops the workflow with an error. [T]

**Rationale and sources.** ÖBB-Infrastruktur lists seven frequency converters from the 50 Hz
grid, for example Kledering (2 × 45 MW) ([ÖBB traction current][S20]);
[municipality population][S3]. ÖBB's *Zahlen Daten Fakten 2025/26* counts eight converter stations
(4 rotary, 4 static); the converter list explains the difference.

**Benefit / effort.** Medium: places the rail Load in the regions of its grid interface. Low: a
short converter list and a city list.

### F-TR-06-REQ-06 — Rail's own activity path

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-ED-02-REQ-05](electricity-demand.md#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total) |

**User story.** As an AGGM modeller, I want a separate rail path, so that road-to-rail
scenarios do not depend on the household/services calibration factor.

**Description.** Configure an Austrian rail-demand factor by horizon relative to the 2025
rail baseline. It is always 1 in 2025. If the scenario configures no path, the factor is 1
in every horizon (demand stays at the 2025 baseline). ED's uniform base-load factor does not
also multiply this demand.

**Acceptance criteria.**
1. Neutral factors reproduce the baseline rail quantity; configured factors are finite,
   non-negative and defined for active horizons under [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps). [T]
2. Changing ED's base-load factor alone does not change TR's rail demand, and changing
   the rail factor alone does not scale residential, services or agriculture demand. [T]
3. A modeller can vary road and rail paths independently; the scenario states their
   mobility interpretation without claiming an endogenous modal-shift calculation. [D]

**Benefit / effort.** Medium: rail demand is not scaled twice. Low: a sector-specific path and ED
pointer.

### F-TR-06-REQ-07 — Railway outside Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| Modelled foreign countries | MUST | [I] [T] | [F-ED-01](../FEATURE-MAP.md#f-ed-01), [F-ED-09](../FEATURE-MAP.md#f-ed-09) |

**User story.** As an AGGM modeller, I want foreign rail coverage stated explicitly,
so that Austria's separate rail sector is not mistaken for a European rail representation.

**Description.** Foreign rail keeps the inherited contract: electric rail stays in the
inherited electricity demand, and non-electric rail stays merged into land transport,
including Germany's aggregate mobility overwrite. The contract documents both.

**Acceptance criteria.**
1. The adopted scope identifies which foreign electric/non-electric railway demand is
   explicit, inherited within ED or merged with road; the three are not claimed equivalent. [I]
2. The Austrian rail override does not alter foreign demand. [T]

**Rationale and sources.** JRC-IDEES and the inherited German mobility contract.

**Benefit / effort.** Low: documents the inherited foreign rail; results do not change. Low:
inherited boundary.

### F-TR-07-REQ-01 — Physical airport eligibility

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-09](../FEATURE-MAP.md#f-sp-09) |

**User story.** As an AGGM stakeholder, I want aviation demand at the airport,
so that a city's name does not place fuel or future electricity in the wrong model region.

**Description.** In-scope airports are Wien, Salzburg, Graz, Linz, Klagenfurt and Innsbruck.
Their physical locations determine eligible model regions, independently of named cities
or passenger residence.

**Acceptance criteria.**
1. Each airport maps from its physical location to the model polygons in every supported
   Austrian clustering; Wien airport maps to the Schwechat location, not the Wien city region. [T] [I]
2. Aviation demand is zero in Austrian regions without an in-scope airport. Multiple
   airports in a clustered region aggregate without duplicate demand. [T]
3. Location data and the statistical-to-model-region mapping state their version and
   licence under DA/SP; a restricted chart is not silently used as a redistributable dataset. [I]

**Rationale and sources.** [Official airport statistics][S16],
[Austro Control location reference][S17] and [regional register][S3].

**Benefit / effort.** Low: aviation draws from a copper-plated oil bus, so placement affects
regional balances only. Low: six verified locations and clustering mappings.

### F-TR-07-REQ-02 — NEA aviation baseline and redistribution

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-VC-02](../FEATURE-MAP.md#f-vc-02); [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04) |

**User story.** As an AGGM modeller, I want the Austrian aviation baseline conserved,
so that airport eligibility does not remove energy assigned to other Bundesländer.

**Description.** Aviation covers passenger and freight flights (dedicated cargo flights and
belly freight), domestic and international, as covered by the NEA aviation category: fuel for
flights departing from the six in-scope Austrian airports. This matches the upstream contract,
which combines domestic and international aviation fuel demand; the domestic/international
split stays identifiable for CA. Use NEA aviation final energy as the statistical 2025
baseline, retaining its actual source year. Place energy of airport Bundesländer in their eligible airport
regions and redistribute the residual in proportion to those pre-redistribution NEA baselines.

**Acceptance criteria.**
1. The redistributed regional sum equals the Austrian NEA aviation total on the selected
   carrier/source-year boundary; zero-demand non-airport regions do not reduce it. [T]
2. Residual weights are the normalized pre-redistribution NEA airport-region energies;
   the original Bundesland values and redistributed quantities remain distinguishable. [T]
3. A positive residual with no positive eligible weighting basis is raised for reconciliation
   rather than dropped or allocated to a non-airport region. [T]
4. Base-year validation distinguishes the NEA data year from the 2025 horizon, retains
   domestic/international information needed by CA, and uses compatible references and VC tolerances. [V]

**Rationale and sources.** [NEA][S1], [airport statistics][S16].
Passenger counts are not the chosen redistribution basis.

**Benefit / effort.** Medium: the Austrian aviation total stays exact after redistribution.
Low: source-based redistribution and its reconciliation.

### F-TR-07-REQ-03 — Regional aviation activity paths

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want airport-region demand paths,
so that Austrian aviation growth is not silently inherited from a German scenario.

**Description.** Configure factors by eligible region and year relative to the redistributed
2025 regional baseline. The factor is always 1 in 2025. If the scenario configures no path
for a region, its factor is 1 in every horizon (demand stays at the 2025 baseline).
Synthetic-fuel supply remains SF's; new aircraft technologies remain candidates.

**Acceptance criteria.**
1. Each eligible region's factor acts on its own redistributed baseline, not an
   unredistributed Bundesland or pre-2025 foreign-scenario quantity. [T]
2. Factors are finite, non-negative and defined for active horizons under
   [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps). [T]
3. Austrian activity changes are inspectable scenario inputs, separate from aircraft
   technology switching or SF's synthetic-fuel production. [D]

**Benefit / effort.** Medium: Austrian aviation growth becomes a scenario setting instead of an
inherited German path. Low: regional scenario factors.

### F-TR-07-REQ-04 — Foreign aviation contract

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| Modelled foreign countries | MUST | [T] [I] | [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-SF-08](../FEATURE-MAP.md#f-sf-08), [F-CA-01](../FEATURE-MAP.md#f-ca-01); [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want the Austrian aviation override bounded,
so that foreign data and technology pathways are not replaced unnoticed.

**Description.** Foreign aviation retains its inherited upstream sources, domestic/international
energy coverage, temporal assumptions and fuel-supply pathways. Its demand path is the German one of PyPSA-DE (KN2045_Mix): relative
to the inherited demand 1.10 in 2025, 1.18 in 2030, 1.23 in 2040 and 1.02 in 2050. The contract records these
assumptions and their pinned source versions through DA/EQ.

**Acceptance criteria.**
1. The Austrian annual, spatial, temporal and activity-path overrides leave foreign
   aviation demand unchanged relative to the inherited contract. [T]
2. The contract identifies JRC-IDEES/Eurostat and applicable fallback sources, combined
   domestic/international fuel demand, inherited synthetic-fuel supply, and the German demand path used for all foreign
   countries; CA owns emissions scope. [I]

**Rationale and sources.** [JRC-IDEES][S18] and Eurostat `nrg_bal_c`.

**Benefit / effort.** Low: foreign aviation stays as inherited; results do not change. Low:
retain and document the upstream boundary.

### F-TR-08-REQ-01 — Austrian NEA inland-navigation energy

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] [I] | [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-SF-10](../FEATURE-MAP.md#f-sf-10) |

**User story.** As an AGGM stakeholder, I want Austrian inland-navigation demand from
official statistics, so that a small sector is not replaced by an unsourced approximate total.

**Description.** Use NEA `Binnenschiffahrt` annual final energy by Bundesland and carrier
as the statistical basis. Keep inland shipping distinct from foreign ocean-maritime
bunkers and from any domestic/international accounting used by CA.

**Acceptance criteria.**
1. Austrian baseline energy and carrier totals identify the NEA category and actual source
   year; model horizon 2025 does not relabel older statistical observations. [I]
2. Diesel, petrol and other reported carriers have an explicit supply mapping. [T]
3. Validation compares matching NEA and independent statistical boundaries with VC's
   tolerance; an approximate estimate is not the acceptance target. [V]

**Rationale and sources.** [NEA][S1].

**Benefit / effort.** Medium: a sourced baseline for a small sector. Low: NEA sector selection
and carrier reconciliation.

### F-TR-08-REQ-02 — Allocation to regions on navigable water

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-09](../FEATURE-MAP.md#f-sp-09) |

**User story.** As an AGGM modeller, I want shipping demand on navigable water,
so that regional balances show inland-navigation demand where ships operate.

**Description.** Keep each Bundesland's NEA shipping energy in that Bundesland. Within it,
allocate to the model regions on navigable water: the Danube, the lower Inn, Lake Constance
and lakes with scheduled passenger shipping. Weight by the length of OSM navigable waterways
and ferry routes in each region. Placement only matters for regional balances; the demand
draws from the copper-plated oil bus either way.

**Acceptance criteria.**
1. Eligible regions are derived from the waterway/ferry-route and model-region geometry for
   each supported clustering; other regions receive zero demand. Shared-boundary segments do
   not create duplicate allocation weight. [T]
2. Within each Bundesland the weights sum to 1 and the allocated total equals its NEA energy;
   the Austrian total is conserved. [T]
3. A Bundesland with positive NEA shipping energy but no eligible region stops the workflow
   with an error that names it. [T]

**Rationale and sources.** [NEA][S1] and [OSM][S15].

**Benefit / effort.** Low: a small sector, relevant only to regional balances. Low: OSM length
keys.

### F-TR-08-REQ-03 — National shipping activity path

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an AGGM modeller, I want a separate Austrian shipping path,
so that shipping development is not hidden inside a technology-share change.

**Description.** Configure one Austrian factor per horizon relative to the reconciled
2025 shipping baseline. The factor is always 1 in 2025. If the scenario configures no path,
the factor is 1 in every horizon (activity stays at the 2025 baseline). Fuel conversion and
technology shares remain independent.

**Acceptance criteria.**
1. The national factor scales the reconciled baseline without changing its regional
   weights. [T]
2. Factors are finite, non-negative and defined for active horizons under [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps). [T]
3. Technology efficiency/share changes do not alter the demanded shipping activity or
   propulsion-service equivalent; its energy basis is stated with the inherited technology contract. [D]

**Benefit / effort.** Low: a sensitivity for a small sector. Low: one national path.

### F-TR-08-REQ-04 — Inherited shipping demand and technology contract

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / modelled foreign countries | MUST | [I] [T] | SF §4.13, H2 §4.11, CA §4.14; [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want shipping inheritance stated,
so that the Austrian inland override does not silently replace foreign maritime demand or fuel pathways.

**Description.** Foreign shipping retains upstream domestic-navigation and international-bunker
sources, regional allocation, constant profiles and oil/methanol/H2 pathways. The Austrian
override changes its baseline, eligibility and activity path, not the existing supply-domain
ownership or the technology-conversion basis.

**Acceptance criteria.**
1. Austrian changes leave foreign shipping energy, port-based international allocation
   and technology assumptions unchanged relative to the documented inherited contract. [T]
2. The contract distinguishes population-based domestic navigation from port-outflow-based
   international bunkers and identifies source versions and missing-country handling. [I]
3. Technology shares and consumption conversions state their propulsion-service/energy
   basis; final fuel energy is not assumed invariant when efficiency changes. TR adds no
   fuel-production requirement or new shipping technology. [I]

**Rationale and sources.** [JRC-IDEES][S18], Eurostat `nrg_bal_c` and the registry's
World Bank attributed-port source. SF/H2 own supply and conversion.

**Benefit / effort.** Low: foreign shipping stays as inherited; results do not change. Low:
contract documentation and Austrian-override checks.

## Relevant related domains and requirements

| Item | Owner | TR role |
|---|---|---|
| Electricity base-load interface and removal of duplicate transport electricity | ED §4.6 ([F-ED-01-REQ-04](electricity-demand.md#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem), [F-ED-02-REQ-04](electricity-demand.md#f-ed-02-req-04--the-2025-austrian-base-load-equals-the-nea-per-carrier-and-bundesland), [F-ED-02-REQ-05](electricity-demand.md#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total), [F-ED-03-REQ-01](electricity-demand.md#f-ed-03-req-01--the-sub-nuts2-split-uses-austrian-sector-data-never-fixed-ratio-heuristics), [F-ED-06-REQ-01](electricity-demand.md#f-ed-06-req-01--sectoral-profiles-replace-the-residual-entso-e-shape-in-austria)) | Road/rail/urban-rail demand definitions; rail allocation, profile and path. ED's rail criteria are pointers to TR. |
| Austrian road electricity counted once: excluded from the base load next to the BEV subsystem | ED §4.6 ([F-ED-01-REQ-04](electricity-demand.md#f-ed-01-req-04--no-road-electricity-in-the-base-load-next-to-the-ev-subsystem)) | Supplies the BEV subsystem ([F-TR-05-REQ-01](#f-tr-05-req-01--one-bev-subsystem-for-both-road-classes)) and the road/urban-rail boundary ([F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration), [F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage)). |
| Shared plant inventory, grid-fed classification, hydro generation and the physical grid boundary | PP §4.5 ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)); HY §4.4 ([F-HY-04-REQ-04](hydropower.md#f-hy-04-req-04--öbb-167-hz-plants-and-the-50-hz-balance)); EG §4.2 ([F-EG-11-REQ-01](electricitygrid.md#f-eg-11-req-01--model-boundary-50-hz-grid-and-hvdc-links-inside-the-country-list)) | Railway public-grid demand; ÖBB's own and partner 16.7 Hz plants and the demand they supply stay outside the model. No physical traction-grid specification. |
| ÖBB 16.7 Hz plants outside the Austrian 50 Hz fleet | PP §4.5 ([F-PP-08-REQ-01](powerplants.md#f-pp-08-req-01--no-traction-grid-plant-in-the-50-hz-fleet)) | Excludes the matching traction demand ([F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)). |
| Supported clusterings, allocation machinery, calendars, snapshot durations and horizon interpolation | SP §4.1 ([F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-09](../FEATURE-MAP.md#f-sp-09), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-SP-11](../FEATURE-MAP.md#f-sp-11)) | Sector data, eligibility rules, distribution weights and transport conservation checks. |
| Shared NEA preparation, source registry, archives, provenance and licensing | IN §4.8; DA §5 | Transport category mappings, coverage and required input definitions. |
| Fuel supply, networks, conversion and blending | GG §4.10; H2 §4.11; SF §4.13; BM §4.12 | Transport activity, exogenous shares and consumption on a stated energy basis. |
| Scenario values, common configuration/constraint machinery and technology costs/parameters | SN §6; SC §4.18; TC §4.16 | Required transport settings and their meaning; consumption conversions cite TC's sourced parameters without redefining cost values. |
| Emissions attribution, inventory/ETS scope and legal mechanisms | CA §4.14; RG §4.15 | Carrier consumption and the domestic/international or sales/territorial distinctions those owners need. |
| Validation thresholds, reports and the statistics store, common testing and reproducibility | VC §9; WF §7.5; EQ §11 | Transport quantities, reference-category bridges and sector-specific acceptance checks. No model-run value is a target here. |
| Exchange formats and coupling protocol | MC §4.19 | Representation of supplied transport activity and technology paths without a competing coupling interface. |

## Non-goals

- **Fuel production, independent plant inventories, physical traction-grid expansion and
  legal/emissions mechanisms in TR.** Reason: these belong to the domains named in *Relevant
  related domains and requirements*. The plant and demand boundary of [F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model) does
  not change EG's physical-grid scope.
- **An endogenous road technology choice in place of the adopted paths.** Reason: [F-TR-02-REQ-05](#f-tr-02-req-05--independent-road-activity-paths)
  and [F-TR-04-REQ-02](#f-tr-04-req-02--exogenous-kilometre-shares) require exogenous activity and shares; additional optimisation is not
  part of those requirements.
- **Agricultural machinery.** Reason: ED owns the Austrian machinery energy, oil and electricity
  ([F-ED-10-REQ-01](electricity-demand.md#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths)); it is not part of road.
- **A separate net tank-fuel trade path.** Reason: not modelled. The difference between
  sales-based NEA quantities and territorial road activity is a documented limitation; no net
  residual becomes a separate Austrian road activity, EV/H2 path or demand.

- **Passenger versus freight railway demand.** Reason: rail is one combined sector without a
  passenger/freight split ([F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage)).
- **Non-electric Austrian rail.** Reason: a documented demand gap; diesel lines are expected to
  electrify ([F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage) criterion 3).
- **ÖBB 16.7 Hz supply.** Reason: ÖBB's own and partner traction plants and the demand they
  supply stay outside the model ([F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model)).
- **Trolleybus electricity.** Reason: negligible and excluded ([F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage) criterion 3).
- **Class-specific BEV subsystems.** Reason: both road classes share the upstream BEV
  subsystem ([F-TR-05-REQ-01](#f-tr-05-req-01--one-bev-subsystem-for-both-road-classes)).

## Known shortcomings

- **No Austrian start year for smart charging.** Charging flexibility starts in the inherited
  `bev_dsm` year ([F-TR-05-REQ-03](#f-tr-05-req-03--charging-flexibility-preserves-mobility)), so its effect on Austrian electricity peaks in the early
  horizons rests on a foreign default. A sourced start year per scenario would remove it.
- **German intraday road profile in Austria.** Austrian road profiles take their intraday shape
  from BASt-based German data ([F-TR-03-REQ-01](#f-tr-03-req-01--austrian-regional-and-temporal-traffic-information)), so Austrian intraday traffic and charging
  peaks may be misplaced. Hourly ASFINAG counts would remove it.
- **Assumed public-grid share of mainline rail.** No public source measures the converter flow
  from the 50 Hz grid, so the rail Load rests on a configured share ([F-TR-06-REQ-02](#f-tr-06-req-02--rail-public-grid-demand)) and may
  be off in either direction. A measured converter flow would remove it.
- **Non-electric rail not modelled.** Austrian diesel rail fuel is missing from transport demand
  ([F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage) criterion 3). Electrification of the remaining diesel lines, or a diesel
  rail Load, would remove it.
- **Sales-based road fuel.** NEA road fuel is sold in Austria, not used on Austrian roads
  ([F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration)), so fuel exported in vehicle tanks counts as Austrian road demand.
  The EV and H2 shares apply to this part too, so later horizons contain Austrian electricity and
  hydrogen demand for kilometres driven abroad. A territorial road activity source would remove it.
- **Inherited foreign road and rail.** Outside Austria, road keeps the inherited model with
  German mobility data and non-electric rail stays merged into land transport
  ([F-TR-03-REQ-02](#f-tr-03-req-02--german-default-profiles-outside-austria), [F-TR-06-REQ-07](#f-tr-06-req-07--railway-outside-austria)), so foreign transport demand and its timing are
  less detailed than in Austria. The foreign road and rail candidates would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| New exogenous aviation technology pathways for synthetic-fuel aircraft, H2 and battery aircraft. Agree share/activity bases and consumption conversions before adoption. Existing synthetic-fuel supply through SF remains in scope. | TR domain analysis | TR |
| Explicit road-class/path representation outside Austria. Until then foreign road keeps the inherited model and German mobility data. | TR domain analysis | TR |
| Explicit foreign rail, separated from land transport. Until then foreign rail keeps the inherited contract. | TR domain analysis | TR |
| Temporal aviation profile, only if H2 or battery aircraft are adopted; an oil Load needs no profile. | TR domain analysis | TR |
| Explicit modal-shift service-transfer calculation. Independent road/rail activity paths already allow scenarios; an explicit passenger/freight transfer or MC coupling is not adopted here. | — | TR, MC |
| Sourced smart-charging and vehicle-to-grid start years per scenario: SN sets the years with a source, TR owns the mechanism ([F-TR-05-REQ-03](#f-tr-05-req-03--charging-flexibility-preserves-mobility)). | TR domain analysis | TR, SN |
| Vehicle-to-grid (V2G). Inherited capability; upstream PyPSA-Eur now handles V2G separately from the BEV DSM subsystem. Any future requirement needs eligible-stock bounds, plug-in availability, losses and SN-owned scenario timing. | TR domain analysis | TR |
| European source for the aviation demand path outside Austria, instead of the German KN2045_Mix path | [F-TR-07-REQ-04](#f-tr-07-req-04--foreign-aviation-contract) | TR |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria, Nutzenergieanalyse (NEA), 2005–2024 current release; final energy by Bundesland, sector and carrier, https://www.statistik.at/statistiken/energie-und-umwelt/energie/nutzenergieanalyse | [F-TR-02-REQ-01](#f-tr-02-req-01--explicit-transport-quantity-boundaries), [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback), [F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration), [F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage), [F-TR-06-REQ-02](#f-tr-06-req-02--rail-public-grid-demand), [F-TR-07-REQ-02](#f-tr-07-req-02--nea-aviation-baseline-and-redistribution), [F-TR-08-REQ-01](#f-tr-08-req-01--austrian-nea-inland-navigation-energy), [F-TR-08-REQ-02](#f-tr-08-req-02--allocation-to-regions-on-navigable-water) | 2026-11-09 |
| Statistik Austria, Kfz-Bestand, 31.12.2025, https://www.statistik.at/statistiken/tourismus-und-verkehr/fahrzeuge/kfz-bestand | [F-TR-01-REQ-01](#f-tr-01-req-01--regional-stock-sizes-the-bev-subsystem), [F-TR-01-REQ-02](#f-tr-01-req-02--true-observation-dates), [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback), [F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage), [F-TR-04-REQ-02](#f-tr-04-req-02--exogenous-kilometre-shares), [F-TR-04-REQ-03](#f-tr-04-req-03--hybrid-activity-and-stock-mapping), [F-TR-05-REQ-02](#f-tr-05-req-02--charger-and-battery-sized-from-electric-car-stock) | 2026-11-09 |
| Statistik Austria, municipality register 2025, https://www.statistik.at/fileadmin/pages/453/RegGemVz2025.ods | [F-TR-01-REQ-01](#f-tr-01-req-01--regional-stock-sizes-the-bev-subsystem), [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback), [F-TR-06-REQ-05](#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities), [F-TR-07-REQ-01](#f-tr-07-req-01--physical-airport-eligibility) | 2026-11-09 |
| Statistik Austria, private-household Pkw mileage and consumption, latest 2023/2024, https://www.statistik.at/fileadmin/pages/100/09FahrleistungenTreibstoffeinsatzPkwNachBundeslaender1999Bis2024p.ods | [F-TR-01-REQ-03](#f-tr-01-req-03--future-electric-car-stock), [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback), [F-TR-04-REQ-03](#f-tr-04-req-03--hybrid-activity-and-stock-mapping) | 2026-11-09 |
| ASFINAG, Verkehrsstatistik; motorway/expressway counts, 2025 annual/monthly reference, https://www.asfinag.at/verkehr-sicherheit/verkehrszaehlung/ | [F-TR-03-REQ-01](#f-tr-03-req-01--austrian-regional-and-temporal-traffic-information), [F-TR-03-REQ-03](#f-tr-03-req-03--calendar-alignment-and-profile-conservation), [F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage) | 2026-11-09 |
| BASt-derived German weekday/hour vehicle profiles; archive 2025-08-27; CC BY 4.0, https://zenodo.org/records/16965042 | [F-TR-03-REQ-01](#f-tr-03-req-01--austrian-regional-and-temporal-traffic-information), [F-TR-03-REQ-02](#f-tr-03-req-02--german-default-profiles-outside-austria), [F-TR-03-REQ-03](#f-tr-03-req-03--calendar-alignment-and-profile-conservation), [F-TR-05-REQ-03](#f-tr-05-req-03--charging-flexibility-preserves-mobility) | 2026-11-09 |
| Umweltbundesamt, Verkehrsmittel Österreich operating references 2024, https://www.umweltbundesamt.at/fileadmin/site/themen/mobilitaet/daten/ekz_doku_verkehrsmittel.pdf | [F-TR-01-REQ-03](#f-tr-01-req-03--future-electric-car-stock), [F-TR-02-REQ-02](#f-tr-02-req-02--regional-activity-sources-allocation-and-nea-fallback), [F-TR-02-REQ-03](#f-tr-02-req-03--consumption-from-fixed-activity), [F-TR-04-REQ-01](#f-tr-04-req-01--complete-two-class-road-coverage) | 2026-11-09 |
| ÖBB annual report 2025, energy table and self-supply share (p. 115–116), https://static.web.oebb.at/bericht/2025/annual-report/115/ | [F-TR-06-REQ-02](#f-tr-06-req-02--rail-public-grid-demand), [F-TR-06-REQ-03](#f-tr-06-req-03--öbb-167-hz-supply-outside-the-model) | 2026-11-25 |
| ÖBB-Infrastruktur, Zahlen Daten Fakten 2025/26 (status 2025-12-31) and traction-current overview | [F-TR-06-REQ-05](#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities) | 2026-10-23 |
| Mobilitätsverbünde Österreich (MVO), passenger timetable feeds; current/reference 2026; custom MVO data licence, https://data.mobilitaetsverbuende.at/de/data-sets | [F-TR-06-REQ-04](#f-tr-06-req-04--railway-temporal-source-hierarchy) | 2026-11-09 |
| ÖBB GTFS, timetable period 2025/2026; CC BY 4.0, https://data.oebb.at/de/datensaetze~soll-fahrplan-gtfs~ | [F-TR-06-REQ-04](#f-tr-06-req-04--railway-temporal-source-hierarchy) | 2026-11-09 |
| ÖBB-Infrastruktur, SNNB capacity model 2026, dated 2025-02-13; reuse licence unresolved, https://infrastruktur.oebb.at/geschaeftspartner/schienennetz/snnb/snnb-2026/snnb-2026-anhaenge/kapazitaetsmodell | [F-TR-06-REQ-04](#f-tr-06-req-04--railway-temporal-source-hierarchy) | 2026-11-09 |
| Statistik Austria, Energiebilanzen through 2025, release 2026-10-30, https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen | [F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration) | 2026-11-09 |
| BMIMI, Mobilitätsmasterplan 2030, Austrian policy/scenario reference, https://www.bmimi.gv.at/themen/mobilitaet/mobilitaetsmasterplan/mmp2030.html | [F-TR-02-REQ-05](#f-tr-02-req-05--independent-road-activity-paths), [F-TR-04-REQ-02](#f-tr-04-req-02--exogenous-kilometre-shares) | 2026-11-09 |
| Statistik Austria, functional energy-sector correspondence, with ÖNACE definitions, https://www.statistik.at/stddoku/subdokumente/r_energiebilanzen_wirtschaftssektoren.pdf | [F-TR-06-REQ-01](#f-tr-06-req-01--separate-rail-and-urban-rail-coverage) | 2026-11-09 |
| OpenStreetMap, geometry licence ODbL; extract version remains to be selected, https://www.openstreetmap.org/copyright | [F-TR-08-REQ-02](#f-tr-08-req-02--allocation-to-regions-on-navigable-water) | 2026-11-09 |
| Statistik Austria, airport annual/monthly activity; 2025 baseline reference, https://www.statistik.at/statistiken/tourismus-und-verkehr/personenverkehr/personenverkehr-luftfahrt | [F-TR-07-REQ-01](#f-tr-07-req-01--physical-airport-eligibility), [F-TR-07-REQ-02](#f-tr-07-req-02--nea-aviation-baseline-and-redistribution) | 2026-11-09 |
| Austro Control, AIP location reference, current 30.10.2026–25.11.2026; commercial reuse restricted, https://eaip.austrocontrol.at/ | [F-TR-07-REQ-01](#f-tr-07-req-01--physical-airport-eligibility) | 2026-11-09 |
| JRC-IDEES-2023, registry version 2023-v1, EU sector activity and energy; CC BY 4.0, https://data.jrc.ec.europa.eu/dataset/1f0b480c-6d21-4d95-897d-20c7ca33df6f | [F-TR-04-REQ-03](#f-tr-04-req-03--hybrid-activity-and-stock-mapping), [F-TR-06-REQ-07](#f-tr-06-req-07--railway-outside-austria), [F-TR-07-REQ-04](#f-tr-07-req-04--foreign-aviation-contract), [F-TR-08-REQ-04](#f-tr-08-req-04--inherited-shipping-demand-and-technology-contract) | 2026-11-09 |
| Umweltbundesamt, National Inventory Document 2026, net fuel-export method and 2024 inventory, https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep1031.pdf | Non-goal *A separate net tank-fuel trade path* | 2026-11-09 |
| ÖBB-Infrastruktur, traction current: hydro plants and frequency converters, https://infrastruktur.oebb.at/en/projects-for-austria/traction-current/electricity-for-railway | [F-TR-06-REQ-05](#f-tr-06-req-05--rail-load-at-the-converters-and-in-urban-rail-cities) | 2026-11-25 |
| Eurostat, complete energy balances `nrg_bal_c` | [F-TR-02-REQ-04](#f-tr-02-req-04--base-year-road-calibration), [F-TR-07-REQ-04](#f-tr-07-req-04--foreign-aviation-contract), [F-TR-08-REQ-04](#f-tr-08-req-04--inherited-shipping-demand-and-technology-contract) | — |
| World Bank attributed-port source (dataset registry, inherited upstream) | [F-TR-08-REQ-04](#f-tr-08-req-04--inherited-shipping-demand-and-technology-contract) | — |
| Umweltbundesamt, *Energie- und Treibhausgasszenarien 2025*, REP-0995 (WEM 2025, WAM 2025) | [F-TR-04-REQ-02](#f-tr-04-req-02--exogenous-kilometre-shares) | — |
| BMK, *Integrierter österreichischer Netzinfrastrukturplan* (ÖNIP, April 2024) | [F-TR-02-REQ-05](#f-tr-02-req-05--independent-road-activity-paths) | — |
| Umweltbundesamt, Transition scenario report (REP-0880) | [F-TR-02-REQ-05](#f-tr-02-req-05--independent-road-activity-paths) | — |

[S1]: https://www.statistik.at/statistiken/energie-und-umwelt/energie/nutzenergieanalyse "Statistik Austria NEA; 2005–2024 current release; final energy by Bundesland, sector and carrier; retrieved 2026-11-09"
[S2]: https://www.statistik.at/statistiken/tourismus-und-verkehr/fahrzeuge/kfz-bestand "Statistik Austria Kfz-Bestand, 31.12.2025; retrieved 2026-11-09"
[S3]: https://www.statistik.at/fileadmin/pages/453/RegGemVz2025.ods "Statistik Austria municipality register 2025; retrieved 2026-11-09"
[S4]: https://www.statistik.at/fileadmin/pages/100/09FahrleistungenTreibstoffeinsatzPkwNachBundeslaender1999Bis2024p.ods "Private-household Pkw mileage and consumption, latest 2023/2024; retrieved 2026-11-09"
[S5]: https://www.asfinag.at/verkehr-sicherheit/verkehrszaehlung/ "ASFINAG Verkehrsstatistik; motorway/expressway counts, 2025 annual/monthly reference; retrieved 2026-11-09"
[S6]: https://zenodo.org/records/16965042 "BASt-derived German weekday/hour vehicle profiles; archive 2025-08-27; CC BY 4.0; retrieved 2026-11-09"
[S7]: https://www.umweltbundesamt.at/fileadmin/site/themen/mobilitaet/daten/ekz_doku_verkehrsmittel.pdf "UBA 2024 Verkehrsmittel Österreich operating references; retrieved 2026-11-09"
[S8]: https://static.web.oebb.at/bericht/2025/annual-report/115/ "ÖBB annual report 2025, energy table and self-supply share (p. 115–116); retrieved 2026-11-25"
[S9]: https://data.mobilitaetsverbuende.at/de/data-sets "MVO passenger timetable feeds; current/reference 2026; custom MVO data licence; retrieved 2026-11-09"
[S10]: https://data.oebb.at/de/datensaetze~soll-fahrplan-gtfs~ "ÖBB GTFS, timetable period 2025/2026; CC BY 4.0; retrieved 2026-11-09"
[S11]: https://infrastruktur.oebb.at/geschaeftspartner/schienennetz/snnb/snnb-2026/snnb-2026-anhaenge/kapazitaetsmodell "SNNB capacity model 2026, dated 2025-02-13; reuse licence unresolved; retrieved 2026-11-09"
[S12]: https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen "Statistik Austria Energiebilanzen through 2025, release 2026-10-30; retrieved 2026-11-09"
[S13]: https://www.bmimi.gv.at/themen/mobilitaet/mobilitaetsmasterplan/mmp2030.html "Mobilitätsmasterplan 2030, Austrian policy/scenario reference; retrieved 2026-11-09"
[S14]: https://www.statistik.at/stddoku/subdokumente/r_energiebilanzen_wirtschaftssektoren.pdf "Statistik Austria functional energy-sector correspondence, with ÖNACE definitions; retrieved 2026-11-09"
[S15]: https://www.openstreetmap.org/copyright "OSM geometry licence ODbL; extract version remains to be selected; retrieved 2026-11-09"
[S16]: https://www.statistik.at/statistiken/tourismus-und-verkehr/personenverkehr/personenverkehr-luftfahrt "Statistik Austria airport annual/monthly activity; 2025 baseline reference; retrieved 2026-11-09"
[S17]: https://eaip.austrocontrol.at/ "Austro Control AIP location reference, current 30.10.2026–25.11.2026; commercial reuse restricted; retrieved 2026-11-09"
[S18]: https://data.jrc.ec.europa.eu/dataset/1f0b480c-6d21-4d95-897d-20c7ca33df6f "JRC-IDEES-2023, registry version 2023-v1, EU sector activity and energy; CC BY 4.0; retrieved 2026-11-09"
[S20]: https://infrastruktur.oebb.at/en/projects-for-austria/traction-current/electricity-for-railway "ÖBB-Infrastruktur traction current: hydro plants and frequency converters; retrieved 2026-11-25"
