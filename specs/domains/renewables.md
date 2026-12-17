# §4.3 Renewable potentials and existing RES capacities

## Requirements index

| ID | Description |
|---|---|
| [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data) | KLIEN data is prepared consistently and reproducibly. |
| [F-RE-01-REQ-02](#f-re-01-req-02--austrian-solar-thermal-expansion-limits) | KLIEN potentials limit Austrian solar thermal expansion. |
| [F-RE-01-REQ-03](#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits) | Austrian heat-pump expansion is limited by its heat sources. |
| [F-RE-01-REQ-04](#f-re-01-req-04--austrian-deep-geothermal-expansion-limits) | KLIEN potentials limit Austrian deep geothermal expansion. |
| [F-RE-01-REQ-05](#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits) | KLIEN potentials limit Austrian excess and waste-heat recovery. |
| [F-RE-01-REQ-06](#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) | KLIEN potentials limit Austrian bioenergy resources and expansion. |
| [F-RE-01-REQ-07](#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits) | Waste supply limits Austrian waste-to-energy resources and expansion. |
| [F-RE-02-REQ-01](#f-re-02-req-01--austrian-onshore-wind-expansion-limits) | KLIEN potentials limit Austrian onshore wind expansion. |
| [F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget) | KLIEN potentials limit Austrian solar PV expansion, with a shared land budget for ground-mounted PV. |
| [F-RE-03-REQ-01](#f-re-03-req-01--existing-austrian-pv-and-wind-sit-where-the-plants-are) | Existing PV and wind capacity comes from the register and sits in the region of the plants; turbine coordinates locate wind. |
| [F-RE-04-REQ-01](#f-re-04-req-01--existing-austrian-wind-enters-as-build-year-vintages) | Existing wind enters as build-year vintages from the IG Windkraft turbine map, checked against the annual additions. |
| [F-RE-05-REQ-01](#f-re-05-req-01--wind-profiles-of-aggregated-austrian-regions-are-weighted-by-the-klien-potential) | Wind profiles of aggregated regions are weighted by the KLIEN potential. |
| [F-RE-08-REQ-01](#f-re-08-req-01--austrian-wind-yields-match-the-klien-study-in-every-bundesland) | Austrian wind yields match the full-load hours of the KLIEN study in every Bundesland. |

## Introduction

RE owns the Austrian renewable potentials and how existing capacity counts against them, for every technology field of the KLIEN study: solar PV, onshore wind, solar thermal, heat-pump heat sources, deep geothermal, excess and waste heat, bioenergy, and waste-to-energy. Hydropower potentials are HY's; RE supplies the shared KLIEN data preparation. The mechanisms that use the bioenergy potentials are BM's.

For Austria, the model uses the KLIEN realisable potential instead of PyPSA-Eur's land-eligibility estimates, which overstate what can be built. The KLIEN estimates distinguish regions (AT10 and AT35), planning horizons, KLIEN storylines and KLIEN climate scenarios. Existing plants stay at their locations, and their capacity counts towards the potential. Countries other than Austria, Germany included, keep PyPSA-Eur's land-based potentials together with the TYNDP/PEMMDB corridors ([F-OT-01](../FEATURE-MAP.md#f-ot-01)).

Today KLIEN data limits only Austrian solar PV and onshore wind capacity, with a single scenario column for all planning horizons. Research check: the Main sources marked — get a URL and retrieval date before implementation.

## Non-functional Requirements

### F-RE-01-REQ-01 — Consistent and reproducible preparation of KLIEN data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-RE-01](../FEATURE-MAP.md#f-re-01), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As a model developer, I want KLIEN data prepared and stored consistently, so that I can reproduce and check the model inputs easily and to avoid bloated code.

**Description.** All KLIEN data must follow one documented workflow from source files to model-ready inputs. Data versions, processing steps and configuration settings must remain traceable and duplicates should be avoided. The goals are reproducible and traceable KLIEN inputs, one KLIEN data workflow without redundant code snippets, better data quality through unified tests, and energy totals that are preserved when data is aggregated and energy is converted to capacity.

**Acceptance criteria.**
1. Every KLIEN dataset is versioned and archived. Source files, processed inputs and the settings used to produce them are version controlled. [I]
2. The potential of a model region equals the sum of the potentials of its municipalities; the Austrian total is unchanged by aggregation. [T]
3. One KLIEN storyline key (default High) and one KLIEN climate scenario key (default `wocc`) apply to all KLIEN potentials, and the configuration allows technical potential to be selected instead of realisable potential. Hydro is the one exception: KLIEN publishes no `wocc` for hydro, so `wocc` resolves to `mocc` there ([F-HY-08-REQ-02](hydropower.md#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor)). [T] [I]
4. The workflow selects the matching KLIEN columns for 2030 and 2040. For horizons between these years, it interpolates with the default rule of [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps) (linear; a missing value fails). Horizons after 2040 (2045, 2050) keep the 2040 potential; there is no extrapolation. Hydro is the exception, because KLIEN also publishes 2070 ([F-HY-08-REQ-01](hydropower.md#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor)). [T]
5. Unit tests cover the collection and aggregation of KLIEN data for all technologies. [T]
6. The comment at the storyline key says that Low and Medium do not reach the Austrian targets for 2030 ([F-RG-19-REQ-02](regulatory-constraints.md#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030), [F-RG-02-REQ-01](regulatory-constraints.md#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets)); both stay available as sensitivities. [I]

**Rationale and sources.** A shared workflow prevents inconsistent inputs and makes results reproducible. Based on the KLIEN study and [F-RE-01](../FEATURE-MAP.md#f-re-01) and [F-SP-11](../FEATURE-MAP.md#f-sp-11).

**External dependencies and stakeholders.** gtif-austria.info (https://gtif-austria.info) as a data source.

**Benefit / effort.** High: horizon-specific potentials replace one column for all horizons and correct the Austrian bounds per horizon. Medium: one workflow for seven technology fields, with archiving and tests.

## Functional Requirements

### F-RE-01-REQ-02 — Austrian solar thermal expansion limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want solar thermal expansion limited by KLIEN potentials, so that heat production reflects realistically available collector space.

**Description.** The selected KLIEN realisable potentials limit Austrian solar thermal expansion by region. The limits account for existing installations and distinguish rooftop and ground-mounted systems where the source data supports this distinction. The goals are to keep solar thermal expansion within regional potentials and to prevent available collector space from being counted more than once.

**Acceptance criteria.**
1. Solar thermal installations are mapped to the relevant KLIEN regions and potential categories using the inputs prepared under [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data). [T]
2. Regional limits apply collectively across model buses and installations. [T]
3. Where solar thermal and PV use the same underlying surface potential, a shared constraint prevents double-counting that surface. [T]
4. Automated small-network tests cover regional aggregation, existing installations, exhausted potentials and shared surfaces where applicable. [T]
5. Regional potentials and remaining allowances are recorded. [D]

**Rationale and sources.** KLIEN provides realisable solar thermal potentials. Consistent allocation is needed to avoid duplicating these potentials across installations or competing technologies.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); existing solar thermal asset data; PV constraints where surfaces are shared ([F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget)).

**External dependencies and stakeholders.** KLIEN data providers, solar thermal asset-data providers.

**Benefit / effort.** Medium: improves the accuracy of Austrian solar thermal in the heat sector. Medium: regional mapping and a surface constraint shared with PV.

### F-RE-01-REQ-03 — Austrian heat-pump expansion and heat-source limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want heat-pump expansion linked to the available heat sources, so that the model does not assume unlimited access to constrained resources.

**Description.** All modelled Austrian heat-pump types must be mapped to their heat sources and applicable KLIEN potentials. This includes air-, ground- and water-source systems. The systems should be attached to the appropriate electricity buses. The goals are to apply the correct potential to each heat-pump type and to prevent multiple installations from claiming the same heat resource.

**Acceptance criteria.**
1. Each heat-pump type has a documented source category and regional mapping. [I]
2. Each limit is applied on the basis specified by the source data: installed capacity, useful heat or recoverable source heat. [T]
3. Automated small-network tests cover different source types, varying coefficients of performance, existing installations and competition for a shared resource. [T]

**Rationale and sources.** KLIEN provides ambient- and waste-heat potentials. These cannot be treated interchangeably with heat-pump output or electrical capacity.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); heat-pump performance assumptions; heat-network representation; [F-RE-01-REQ-05](#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits) where waste heat is used.

**External dependencies and stakeholders.** KLIEN data providers, heat-source and existing-asset data providers.

**Benefit / effort.** Medium: limits ground- and water-source heat pumps to their sources and improves the heat-pump mix. High: mapping of every heat-pump type to its source and basis, with existing installations and shared resources.

### F-RE-01-REQ-04 — Austrian deep geothermal expansion limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want deep geothermal development limited by regional KLIEN potentials, so that the model only expands where a suitable resource is available.

**Description.** The selected KLIEN realisable potentials limit Austrian deep geothermal development by region. The goal is to keep geothermal development within regional resource limits.

**Acceptance criteria.**
1. Geothermal installations are mapped to the relevant KLIEN regions. Potential categories are assigned only to production pathways supported by the source data. [T]
2. The regional limit of a horizon is the KLIEN potential of the configured storyline minus the existing installations of the region. [T]

**Rationale and sources.** KLIEN provides realisable deep geothermal potentials.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); existing geothermal asset data; geothermal conversion assumptions. Research check: how the KLIEN potentials compare to the PyPSA-Eur implementation and its configuration settings for `district heating`, done before implementation.

**External dependencies and stakeholders.** KLIEN data providers, geothermal asset-data providers.

**Benefit / effort.** Medium: improves the accuracy of geothermal district heat in Austria. Medium: regional mapping and the comparison with the PyPSA-Eur geothermal settings.

### F-RE-01-REQ-05 — Austrian excess and waste-heat recovery limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want the model to consider industrial waste-heat recovery and the capacities to be limited by accessible sources, so that the model does not create heat that is unavailable or already allocated elsewhere.

**Description.** The selected KLIEN realisable potentials limit Austrian waste-heat recovery by region and source category where available. Direct recovery and heat-pump-assisted recovery share the same underlying source budget. Availability and temperature determine how the heat can be used. The goals are to model industrial excess heat recovery, to limit recovery to available and accessible waste heat, and to prevent double-counting between recovery pathways and existing uses. RE owns the potential and the mapping of sources to regions; HT owns the rule that each source enters the DH bus only once ([F-HT-08-REQ-03](heat.md#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion)).

**Acceptance criteria.**
1. Waste-heat sources are mapped to their regions and modelled heat connections. Their energy basis, availability profile and usable temperature are specified or covered by documented assumptions. [T] [D]
2. Direct recovery and heat-pump-assisted recovery jointly respect the source budget. [T]
3. Existing recovery is accounted for according to the dataset’s definition. [T]
4. Automated small-network tests cover shared recovery pathways, source availability, existing use and inaccessible heat sources. [T]

**Rationale and sources.** KLIEN provides waste-heat potentials. Recoverable source heat is distinct from delivered heat, and its availability depends on the source and the connection to heat demand.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); heat-network representation; [F-RE-01-REQ-03](#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits) for heat-pump-assisted recovery; [F-HT-08-REQ-03](heat.md#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion) for counting each source once. Research check: whether dedicated on-site heat pumps that supply `low temperature heat for industry` are needed, done before implementation.

**External dependencies and stakeholders.** KLIEN data providers, waste-heat source operators, DH operators.

**Benefit / effort.** Medium: improves the accuracy of waste heat in Austrian district heat. Medium: source mapping, availability profiles and a shared source budget.

### F-RE-01-REQ-06 — Austrian bioenergy resource and expansion limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want bioenergy technologies to compete for a consistent biomass supply, so that the same domestic resource cannot support several independent buildout paths.

**Description.** The selected KLIEN realisable bioenergy potentials constrain Austrian domestic resource availability. The goals are to keep domestic bioenergy supply within the available resource and to account consistently for competing uses, conversion losses and imports. Upstream PyPSA-Eur introduces solid biomass into the system through the unsustainable solid biomass Generator with a must-run configuration (`e_nom_min == e_nom_max`) and an exogenous fade-out. This mechanism stays and BM owns it ([F-BM-03-REQ-03](biomass.md#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate)); RE sets the values of `share_unsustainable_use_retained` and `share_sustainable_potential_available`. For solid biomass, BM owns the regional supply mechanism ([F-BM-03-REQ-02](biomass.md#f-bm-03-req-02--the-solid-biomass-generator-stands-in-for-storage)) and the cross-border trade bounds ([F-BM-05-REQ-01](biomass.md#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border)); RE supplies the potentials.

Black liquor is demand and supply at once ([F-IN-12-REQ-03](industry.md#f-in-12-req-03--solid-biomass-for-industry-contains-no-waste-the-co2-of-waste-is-booked)). If the KLIEN potentials do
not contain it, it is added to the sustainable potential of solid biomass as a constant amount.

**Acceptance criteria.**
1. KLIEN bioenergy categories are mapped to modelled feedstocks, regions and units. [T]
2. All pathways consuming the same feedstock share its supply budget. The potentials are limited by KLIEN data. [T]
3. Automated small-network tests cover competing conversion pathways, existing plants, conversion losses and separation of domestic supply from imports; the trade bounds of solid biomass are BM's ([F-BM-05-REQ-01](biomass.md#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border)). [T]
4. The Austrian solid biomass supply contains black liquor exactly once in every horizon. [T]

**Rationale and sources.** KLIEN provides realisable bioenergy potentials. Fuel availability limits annual production but does not, by itself, define a unique installed-capacity limit.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); [F-BM-03-REQ-03](biomass.md#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate) for the forced-use mechanism; existing bioenergy asset data; biomass conversion, trade and competing-use assumptions. Research check: whether the KLIEN bioenergy potentials contain black liquor, done before implementation.

**External dependencies and stakeholders.** KLIEN data providers, biomass supply-data providers, bioenergy operators.

**Benefit / effort.** High: the KLIEN potentials set the Austrian domestic biomass supply from 2030. Medium: mapping of the KLIEN categories to feedstocks and the share paths.

### F-RE-01-REQ-07 — Austrian waste-to-energy resource and expansion limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RE-01](../FEATURE-MAP.md#f-re-01) |

**User story.** As a modeller, I want waste-to-energy development modeled and linked to available waste resources, so that expansion remains realistic and only the biogenic share is counted as renewable energy.

**Description.** Austrian waste-to-energy plants must share documented waste-supply budgets across electricity, heat and combined production. The goals are to find data for the waste-to-energy potential, to limit waste-to-energy production to waste available for energy recovery, to prevent double-counting of waste resources, and to distinguish renewable from fossil-derived energy.

**Acceptance criteria.**
1. Waste streams are mapped to modelled fuels and supply regions. Available quantities, energy content and biogenic shares are documented, accounting for waste reserved for reuse, recycling or other treatment. [T] [D]
2. Biogenic and fossil-derived shares are accounted for separately in renewable-energy reporting and emissions calculations. [T]
3. Automated small-network tests cover competing plants, existing capacity, combined production, overlapping bioenergy resources and mixed biogenic/fossil waste. [T]

**Rationale and sources.** Waste availability limits annual energy production but does not directly determine plant capacity. KLIEN provides relevant biogenic potentials where covered; independent waste statistics are needed for other streams. Fossil-derived waste is not a renewable resource.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data) where KLIEN data applies; [F-RE-01-REQ-06](#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) for shared bioenergy resources; existing plant data and waste-supply assumptions. Research check: whether an appropriate waste-to-energy dataset exists for Austria and whether the upstream potentials are sufficient, done before implementation.

**External dependencies and stakeholders.** KLIEN data providers, Austrian waste-statistics providers, waste-management authorities, waste-to-energy operators.

**Benefit / effort.** Medium: improves waste-to-energy supply and the split of its emissions into biogenic and fossil. Medium: a waste dataset still to be found, stream mapping and a shared supply budget.

### F-RE-02-REQ-01 — Austrian onshore wind expansion limits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RE-02](../FEATURE-MAP.md#f-re-02), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As a modeller, I want Austrian onshore wind expansion limited by KLIEN potentials, so that the model only builds capacity where potential remains.

**Description.** The selected KLIEN realisable potentials replace PyPSA-Eur’s upstream potential estimates for Austrian onshore wind. Limits apply to the combined capacity of all wind generators within each KLIEN region, with existing capacity counted towards the limit. The goals are to keep wind expansion within each region’s realisable potential and to make the limits traceable and verifiable in the PyPSA-Eur workflow.

**Acceptance criteria.**
1. Each Austrian onshore wind generator is assigned to a KLIEN region and uses the potential selected through [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data). [T]
2. The optimisation limits total new wind capacity in each region to its potential minus existing capacity. The regional allowance is not duplicated across generators or buses. [T]
3. Existing capacity remains unchanged. If it exceeds the regional potential, the discrepancy is reported and no additional capacity is allowed. [T]
4. Automated small-network tests cover multiple generators per region, existing capacity, exhausted potential and attempted expansion beyond the limit. They also confirm that non-Austrian limits remain unchanged. [T]
5. The workflow records each region’s potential, existing capacity and remaining allowance. [D]

**Rationale and sources.** KLIEN provides realisable Austrian wind potentials; E-Control provides existing capacity. Regional limits prevent the same potential from being used more than once.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); existing-capacity inputs under [F-PP-01](../FEATURE-MAP.md#f-pp-01).

**External dependencies and stakeholders.** KLIEN data providers, E-Control.

**Benefit / effort.** High: sets the bound on Austrian onshore wind capacity. Medium: the limit exists today; joint regional limits, existing capacity and tests are added.

### F-RE-02-REQ-02 — Austrian solar PV expansion limits and shared land budget

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RE-02](../FEATURE-MAP.md#f-re-02), [F-RE-06](../FEATURE-MAP.md#f-re-06), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As a modeller, I want Austrian PV expansion limited by KLIEN potentials, so that rooftop and ground-mounted installations do not exceed the available space.

**Description.** The selected KLIEN realisable potentials replace PyPSA-Eur’s upstream potential estimates for Austrian rooftop and ground-mounted PV. Rooftop PV has a separate regional limit: the whole KLIEN building potential, which covers roofs and façades of residential, commercial and industrial buildings and is not split further in the study. All of it connects to the low-voltage grid. Fixed-tilt and tracking ground-mounted PV share one regional land budget derived from KLIEN’s sealed and unsealed ground potentials. Existing installations count towards the relevant limits. The goals are to keep PV expansion within each region’s realisable potential, to prevent fixed-tilt and tracking PV from using the same land twice, and to make the limits traceable and verifiable in the PyPSA-Eur workflow.

**Acceptance criteria.**
1. Each Austrian PV generator is assigned to a KLIEN region and identified as rooftop, fixed-tilt ground-mounted or tracking ground-mounted PV. Potentials are selected through [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data). [T]
2. Total rooftop PV capacity in each region is limited by its KLIEN building potential, accounting for existing capacity, and connects to the low-voltage bus. [T]
3. Fixed-tilt and tracking PV jointly use the regional ground budget. The constraint accounts for their respective land requirements and existing installations; neither technology receives the full budget independently. [T]
4. Existing capacity remains unchanged. Where it exceeds a limit, the discrepancy is reported and no further expansion against that budget is allowed. [T]
5. Automated small-network tests cover regional aggregation, rooftop/ground separation, competing fixed-tilt and tracking builds, existing installations and exhausted budgets. They also confirm that non-Austrian limits remain unchanged. [T]
6. The workflow records the source potentials, existing use and remaining allowances. [D]

**Rationale and sources.** KLIEN provides realisable rooftop and ground PV potentials. A shared ground budget prevents double-counting land when both fixed-tilt and tracking PV are available.

**Depends on.** [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data); existing-capacity inputs under [F-PP-01](../FEATURE-MAP.md#f-pp-01).

**External dependencies and stakeholders.** KLIEN data providers, E-Control.

**Benefit / effort.** High: sets the bounds on Austrian rooftop and ground-mounted PV capacity. Medium: separate rooftop and ground limits and a land budget shared by fixed-tilt and tracking PV.

### F-RE-03-REQ-01 — Existing Austrian PV and wind sit where the plants are

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-RE-03](../FEATURE-MAP.md#f-re-03), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As an AGGM modeller, I want existing PV and wind capacity in the region where the plants stand, so that regional yields and the room left under the KLIEN potential are real.

**Description.** Existing Austrian PV and wind capacity of the base year comes from the E-Control Anlagenregister ([F-PP-01](../FEATURE-MAP.md#f-pp-01)) and is placed where the plants stand, not spread by land availability. The register locates a plant by a postal code, which for some wind plants is that of the owner. Each register wind plant is therefore matched to the IG Windkraft turbine map (https://www.wind.at/aktuelles/windrad-karte), which gives the coordinates of every turbine; where the two differ, the turbine coordinates decide the region. Rooftop PV includes plants that consume their own generation. The capacity counts against the KLIEN potential of its region ([F-RE-02-REQ-01](#f-re-02-req-01--austrian-onshore-wind-expansion-limits), [F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget)).

**Acceptance criteria.**
1. Base-year PV and wind capacity per model region equals the register capacity of the plants located in it. [T]
2. A register wind plant matched to the turbine map sits in the region of its turbine coordinates; a test covers a plant whose register postal code lies in another region. [T]
3. Wind capacity per Bundesland from the register is reported next to the total of the turbine map and the IG Windkraft annual figures; register plants and map turbines without a match are listed. [M]
4. No existing capacity is placed in a region without a plant of that technology. [T]
5. The base-year fleet passes the check of [F-VC-05-REQ-09](validation-calibration.md#f-vc-05-req-09--the-2025-austrian-wind-and-pv-fleet-matches-e-control). [T]

**Depends on.** Research check: permission and licence of IG Windkraft for the turbine map, and an archived snapshot with retrieval date in the dataset registry, done before implementation.

**Benefit / effort.** High: the placement decides how much the existing Austrian wind fleet generates. Low: placement by the register.

### F-RE-04-REQ-01 — Existing Austrian wind enters as build-year vintages

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-RE-04](../FEATURE-MAP.md#f-re-04), [F-PP-10](../FEATURE-MAP.md#f-pp-10) |

**User story.** As an AGGM modeller, I want the existing wind fleet as vintages by build year, so that retirement and repowering follow the age of the plants.

**Description.** Existing Austrian onshore wind is fixed capacity per Bundesland and build year. The build year of each turbine comes from the IG Windkraft turbine map ([F-RE-03-REQ-01](#f-re-03-req-01--existing-austrian-pv-and-wind-sit-where-the-plants-are)); the annual capacity additions per Bundesland published by IG Windkraft (https://www.wind.at/aktuelles/windkraft-in-oesterreich) are the check. A vintage retires at its build year plus the lifetime of [F-PP-10-REQ-03](powerplants.md#f-pp-10-req-03--existing-plants-retire-at-build-year-plus-vintage-lifetime-unless-a-sourced-date-applies); the freed potential is available for new wind.

**Acceptance criteria.**
1. Every existing wind vintage carries the build year of its turbines from the turbine map. [T]
2. The wind capacity per Bundesland and build year is reported next to the IG Windkraft addition of that year, net of dismantled capacity. [M]
3. The sum of the vintages operating in the base year equals the base-year fleet of [F-RE-03-REQ-01](#f-re-03-req-01--existing-austrian-pv-and-wind-sit-where-the-plants-are) per Bundesland. [T]
4. Both IG Windkraft datasets are pinned in the dataset registry with their retrieval date. [I]

**Benefit / effort.** Medium: sets when existing wind capacity leaves the fleet. Low: one sourced table.

### F-RE-05-REQ-01 — Wind profiles of aggregated Austrian regions are weighted by the KLIEN potential

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RE-05](../FEATURE-MAP.md#f-re-05), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-RG-19](../FEATURE-MAP.md#f-rg-19) |

**User story.** As an AGGM modeller, I want the wind yield of an aggregated region to reflect where wind can be built, so that alpine area without potential does not dilute it.

**Description.** When Austrian regions are aggregated (AT10), the wind capacity factor of a region is the mean of its NUTS3 capacity factors weighted by their KLIEN wind potential, not by area.

**Acceptance criteria.**
1. The hourly capacity factor of an aggregated Austrian region equals the KLIEN-potential-weighted mean of the capacity factors of its NUTS3 regions. [T]
2. The total Austrian wind potential at AT10 equals that at AT35. With the full potential built, the annual Austrian wind generation at AT10 equals that at AT35. [T]

**Benefit / effort.** High: without the weighting the EAG wind floor is infeasible at AT10. Low: one weighting step.

### F-RE-08-REQ-01 — Austrian wind yields match the KLIEN study in every Bundesland

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-RE-08](../FEATURE-MAP.md#f-re-08), [F-RE-02](../FEATURE-MAP.md#f-re-02), [F-RG-19-REQ-02](regulatory-constraints.md#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030) |

**User story.** As an AGGM modeller, I want wind plants in the Alps to yield what the potential study expects, so that the model can build them and the targets per Bundesland can be met.

**Description.** The weather data (ERA5) understate wind in mountains. The wind speed is corrected before it is converted to power, so that the full-load hours per Bundesland equal those of the KLIEN study, separately for existing and for new plants:

| Bundesland | Existing plants (h/a) | New plants (h/a) |
|---|---|---|
| Burgenland | 2370 | 2640 |
| Kärnten | 1040 | 2410 |
| Niederösterreich | 2330 | 2550 |
| Oberösterreich | 1500 | 2110 |
| Salzburg | — | 2160 |
| Steiermark | 1620 | 2440 |
| Tirol | — | 2250 |
| Vorarlberg | — | 1870 |
| Wien | 1140 | 2630 |

The values are annual yield divided by capacity: the fleet of 2024 for existing plants, the High storyline for 2040 for new ones. They describe a mean weather year. The correction is the same in every weather year, so that windy and calm years stay different.

**Acceptance criteria.**
1. Over the reference period, the full-load hours of existing and of new wind plants in each Bundesland equal the table within 1 %, with AT10 and with AT35 regions. [T]
2. No hourly capacity factor is above 1. [T]
3. The same correction applies to every weather year. [T]
4. Profiles outside Austria are unchanged. [T]
5. The values of the table are stored with their source. [I]

**Rationale and sources.** The KLIEN study calculates yields from the Austrian wind atlas (AuWiPot) and, in Vorarlberg, the wind atlas of 2023. Correcting the wind speed instead of the power keeps the hours plausible where the correction is large. The values of Vorarlberg and Wien rest on one to three turbines and are rough.

**Depends on.** [F-RE-05-REQ-01](#f-re-05-req-01--wind-profiles-of-aggregated-austrian-regions-are-weighted-by-the-klien-potential). Research check: the weather years that stand for the mean, done before implementation.

**Benefit / effort.** High: without it the model builds almost no wind in the Alps, and most wind targets per Bundesland are out of reach. Medium: one correction step for the Austrian wind profiles.

## Relevant related domains and requirements

| Item | Owner | RE role |
|---|---|---|
| Investment costs, operating costs and technology performance ([F-TC-01-REQ-01](technology-costs.md#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology)) | TC §4.16 | Renewable potentials define how much capacity can be built; technology costs help determine how much the model chooses to build. Cost assumptions and potential limits refer to compatible technologies and planning horizons. |
| Independent checks of renewable potentials and existing capacities ([F-VC-05-REQ-09](validation-calibration.md#f-vc-05-req-09--the-2025-austrian-wind-and-pv-fleet-matches-e-control)) | VC §9 | For the 2025 base year, installed capacity and generation are compared with historical data from sources such as the responsible ministry, E-Control or Statistik Austria; the checks distinguish input-data errors from differences caused by model assumptions. For future years, an agreed set of external scenarios gives plausibility benchmarks, not observed outcomes. |
| Capacity limits for countries outside Austria from TYNDP/PEMMDB ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) | OT §4.17 | None; PyPSA-Eur land-based potentials still apply to these countries. |
| Existing installed capacity from the E-Control Anlagenregister ([F-PP-01](../FEATURE-MAP.md#f-pp-01)) | PP §4.5 | Counts existing capacity towards the KLIEN limits ([F-RE-02-REQ-01](#f-re-02-req-01--austrian-onshore-wind-expansion-limits), [F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget)). |
| Austrian hydropower expansion limits ([F-HY-08-REQ-01](hydropower.md#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor), [F-HY-08-REQ-02](hydropower.md#f-hy-08-req-02--climate-scenario-and-storyline-of-the-hydro-corridor)) | HY §4.4 | Supplies the shared KLIEN data preparation ([F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data)). |
| Forced use of unsustainable solid biomass ([F-BM-03-REQ-03](biomass.md#f-bm-03-req-03--sustainable-and-unsustainable-supply-stay-separate)) | BM §4.12 | Sets the values of `share_unsustainable_use_retained` and `share_sustainable_potential_available` ([F-RE-01-REQ-06](#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits)). |
| Each waste-heat source enters the DH bus once ([F-HT-08-REQ-03](heat.md#f-ht-08-req-03--heat-is-counted-once-across-buildings-industry-and-conversion)) | HT §4.7 | Supplies the waste-heat potential and the mapping of sources to regions ([F-RE-01-REQ-05](#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits)). |

## Non-goals

None.

## Known shortcomings

- **All building PV connects to the low-voltage grid.** Large commercial and industrial roofs connect at a higher voltage level in reality, so the need for distribution grid may be overstated ([F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget)). A KLIEN potential split by building type would remove it.
- **KLIEN potentials end in 2040.** The 2045 and 2050 horizons keep the 2040 potential, so late-horizon potentials may be understated ([F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data) criterion 4). A sourced Austrian potential for 2045 and 2050 would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| PECD profiles of ENTSO-E for wind and solar instead of ERA5 | — | RE |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| KLIEN, *Erneuerbare Energiepotenziale in Österreich für 2030 und 2040*, final report, AIT, UBA, TU Wien, AEE INTEC and Energiewerkstatt, March 2026. Municipality-level estimates for seven technology fields: solar PV, hydropower, wind, deep geothermal energy, bioenergy, solar thermal energy, and ambient and waste heat. Data published on gtif-austria.info (https://gtif-austria.info) and data.gv.at. | [F-RE-01-REQ-01](#f-re-01-req-01--consistent-and-reproducible-preparation-of-klien-data), [F-RE-01-REQ-02](#f-re-01-req-02--austrian-solar-thermal-expansion-limits), [F-RE-01-REQ-03](#f-re-01-req-03--austrian-heat-pump-expansion-and-heat-source-limits), [F-RE-01-REQ-04](#f-re-01-req-04--austrian-deep-geothermal-expansion-limits), [F-RE-01-REQ-05](#f-re-01-req-05--austrian-excess-and-waste-heat-recovery-limits), [F-RE-01-REQ-06](#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits), [F-RE-01-REQ-07](#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits), [F-RE-02-REQ-01](#f-re-02-req-01--austrian-onshore-wind-expansion-limits), [F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget) | — |
| KLIEN, the same study, Langfassung, Endbericht 2026-03-25, realisable wind potential per Bundesland as capacity and annual yield (Tabelle 34), https://www.klimafonds.gv.at/wp-content/uploads/2026/04/KLIEN-Erneuerbare-Energiepotenziale-Langfassung_Endbericht.pdf; the same tables on slides 13 and 14 of https://www.tugraz.at/fileadmin/user_upload/Events/Eninnov/EnInnov2026/files/pr/413_PR_Stoekl.pdf | [F-RE-08-REQ-01](#f-re-08-req-01--austrian-wind-yields-match-the-klien-study-in-every-bundesland) | 2026-12-15 |
| E-Control, Anlagenregister: existing installed capacity ([F-PP-01](../FEATURE-MAP.md#f-pp-01)). | [F-RE-02-REQ-01](#f-re-02-req-01--austrian-onshore-wind-expansion-limits), [F-RE-02-REQ-02](#f-re-02-req-02--austrian-solar-pv-expansion-limits-and-shared-land-budget) | — |
| TYNDP 2024 / PEMMDB (capacity limits for countries outside Austria, [F-OT-01](../FEATURE-MAP.md#f-ot-01)) and PyPSA-Eur (land-eligibility estimates). | Introduction | — |
| IG Windkraft, *Windrad-Landkarte* (https://www.wind.at/aktuelles/windrad-karte): per turbine coordinates, wind park, capacity, build year, type, hub height and rotor diameter; embedded in the page, no download, version or licence stated | Location and build year of existing wind ([F-RE-03-REQ-01](#f-re-03-req-01--existing-austrian-pv-and-wind-sit-where-the-plants-are), [F-RE-04-REQ-01](#f-re-04-req-01--existing-austrian-wind-enters-as-build-year-vintages)) | 2026-12-15 |
