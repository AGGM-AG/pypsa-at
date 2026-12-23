# §4.15 Regulatory constraints

## Requirements index

| ID | Description |
|---|---|
| [F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030) | Austrian renewable generation covers Austrian electricity consumption over the year from 2030. |
| [F-RG-01-REQ-02](#f-rg-01-req-02--fuel-for-renewable-electricity-comes-from-austrian-renewable-production) | Gas, hydrogen and methanol for electricity are covered by Austrian renewable production. |
| [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets) | PV, wind, hydro and biomass reach 13.0, 16.8, 47.0 and 5.3 TWh from 2030. |
| [F-RG-02-REQ-02](#f-rg-02-req-02--the-targets-are-hard-with-one-exception-for-hydro-in-dry-years) | The technology targets are hard; only hydro may fall short in a dry year, at a penalty. |
| [F-RG-03-REQ-01](#f-rg-03-req-01--austria-has-at-least-1-gw-of-electrolysis-from-2030) | Electrolysis has at least 1 GW of electric input from 2030. |
| [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | One CSV register lists every relevant provision with source, value, treatment and reason. |
| [F-RG-08-REQ-01](#f-rg-08-req-01--every-constraint-has-its-own-switch) | Each constraint can be switched off and its value and start year changed in the configuration. |
| [F-RG-08-REQ-03](#f-rg-08-req-03--no-target-is-weakened-silently) | Contradictory targets stop the run; only the hydro target and the EABG targets may be missed, and every gap is reported. |
| [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year) | A target applies from the first horizon at or after its legal year and stays in force. |
| [F-RG-10-REQ-01](#f-rg-10-req-01--austria-produces-at-least-5-twh-of-renewable-gas-from-2030) | Austria produces at least 5 TWh/a of renewable gas from 2030. |
| [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035) | Renewable generation reaches 85.1 TWh in 2030 and 95.1 TWh in 2035, as far as weather and potential allow. |
| [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030) | Every Bundesland reaches its EABG values for total, PV, wind and hydro generation from 2030, as far as weather and potential allow. |
| [F-RG-20-REQ-01](#f-rg-20-req-01--austria-has-at-least-5-gw-of-grid-scale-batteries-from-2030) | Grid-scale batteries have at least 5 GW and 3 hours of storage from 2030. |

## Introduction

RG turns Austrian energy targets into constraints of the model and records every relevant law in
one register. A target becomes a hard constraint, on by default, when it applies to Austria and
the model can count its quantity. Every other target is a candidate. Sector domains own the
quantities the constraints use.

The constraints, all for Austria and per year:

| Constraint | Value | From horizon | Source |
|---|---|---|---|
| Renewable electricity balance ([F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030)) | 100 % of consumption | 2030 | EAG § 4 (2) |
| Domestic renewable fuel for electricity ([F-RG-01-REQ-02](#f-rg-01-req-02--fuel-for-renewable-electricity-comes-from-austrian-renewable-production)) | 100 % of the fuel | 2030 | AGGM assumption |
| Renewable generation per technology ([F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets)) | PV 13.0, wind 16.8, hydro 47.0, biomass 5.3 TWh | 2030 | EAG § 4 (4) |
| Renewable generation in total ([F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035)) | 85.1 TWh; 95.1 TWh | 2030; 2035 | EABG § 53 (1a) |
| Renewable generation per Bundesland ([F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030)) | 27 TWh more than in 2020, split by Bundesland | 2030 | EABG Anhang 3 |
| Electrolysis ([F-RG-03-REQ-01](#f-rg-03-req-01--austria-has-at-least-1-gw-of-electrolysis-from-2030)) | 1 GW | 2030 | Wasserstoffstrategie |
| Grid-scale batteries ([F-RG-20-REQ-01](#f-rg-20-req-01--austria-has-at-least-5-gw-of-grid-scale-batteries-from-2030)) | 5 GW | 2030 | EABG § 53 (1) |
| Renewable gas production ([F-RG-10-REQ-01](#f-rg-10-req-01--austria-produces-at-least-5-twh-of-renewable-gas-from-2030)) | 5 TWh | 2030 | EAG § 4 (1) Z 7 |

Climate law sets no constraint here: CA owns budgets, caps, prices and emissions accounting. The
EWG binds new buildings only and is documented by HT as not represented
([F-HT-05-REQ-01](heat.md#f-ht-05-req-01--building-law-sets-no-bound-in-the-baseline)).

## Non-functional Requirements

### F-RG-07-REQ-01 — One register lists every relevant provision with its source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU / neighbours | MUST | [T] [I] | [F-RG-07](../FEATURE-MAP.md#f-rg-07), [F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want one list of all relevant laws and
targets, so that I see which ones the model applies, which it does not, and why.

**Description.** The register is one CSV file in `data/pypsa-at/` of the model repository with one
row per provision. It covers Austrian and EU law, strategies and national plans, whether the model
applies them or not. The columns are:

| Column | Content |
|---|---|
| Instrument, provision | law or strategy with paragraph and link |
| Jurisdiction | country or EU |
| Status | in force, adopted for later, draft, strategy, indicative target |
| Version, retrieved | consolidated version or gazette number, date read |
| Value, unit, legal year, base year | as in the text; a derived value with its derivation |
| Treatment | constraint, candidate, excluded, or owned by another domain, with the reason |
| Requirement, configuration key | for constraints |

Climate law (KSG, KliG bill, European Climate Law, ETS, Effort Sharing Regulation) is
registered here; its budgets and prices belong to CA ([F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-05](../FEATURE-MAP.md#f-ca-05), [F-CA-06](../FEATURE-MAP.md#f-ca-06)).

These provisions are registered as excluded:

| Provision | Reason |
|---|---|
| CBAM | The EU cap of the model covers all modelled countries; trade in goods is not modelled. |
| AFIR | Sets the number of public charging and refuelling points, which the model does not represent. |
| Net-Zero Industry Act | Concerns manufacturing and an EU-wide CO2 injection capacity for 2030; the model uses storage potentials per site. |
| EU Methane Regulation | Concerns leaks and their reporting; the model counts CO2 only. |
| NEKP | A plan; the model applies the laws that implement it. |
| Carbon Management Strategie | A strategy; the model applies the storage bill that follows it ([F-CA-02-REQ-01](carbon-accounting.md#f-ca-02-req-01--geological-co2-storage-in-austria)). |

**Acceptance criteria.**
1. Every constraint of this domain and every regulatory candidate has a row with all columns
   filled. [T]
2. Value, unit and start year of a constraint in the default configuration equal those of its
   row. [T]
3. A draft, a strategy or an indicative target is never labelled as law in force. [I]
4. A scenario that changes a legal value names the original value and the reason in its
   configuration comment. [I]
5. The documentation of each constraint names functions, tests and limits that exist in the code. [I]
6. The register holds each excluded provision of the table above with its reason. [T]

**Benefit / effort.** Medium: wrong or outdated legal values are found before they shape results.
Medium: one row per provision for every instrument in scope.

### F-RG-08-REQ-01 — Every constraint has its own switch

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-08](../FEATURE-MAP.md#f-rg-08), [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature), [F-EQ-12-REQ-01](engineering.md#f-eq-12-req-01--a-switched-off-feature-leaves-no-trace-in-the-network) |

**User story.** As an AGGM modeller, I want to switch each regulatory constraint and change its
value in the configuration, so that I can test other targets without changing code.

**Description.** Each constraint of this domain has its own `enable` key, value and start year,
and is on by default.

**Acceptance criteria.**
1. Switching one constraint off removes it from the solved problem and leaves every other
   constraint unchanged. [T]
2. Value and start year can be changed in the configuration and arrive unchanged in the
   constraint. [T]
3. An enabled constraint that finds no model component to act on stops the run with an error that
   names it. [T]

**Benefit / effort.** Low: scenario levers, the default does not change. Low: existing constraints
get one common form.

### F-RG-08-REQ-03 — No target is weakened silently

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-08](../FEATURE-MAP.md#f-rg-08), [F-SC-02-REQ-02](solve-constraints.md#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) |

**User story.** As an AGGM modeller, I want contradictory targets to stop the run, so that no
target is lowered to make a scenario solve.

**Description.** A target can contradict a resource potential, a fleet limit or another target.
The model then reports the contradiction. There are two exceptions, both reported: the national
hydro target in a dry year ([F-RG-02-REQ-02](#f-rg-02-req-02--the-targets-are-hard-with-one-exception-for-hydro-in-dry-years)) and the
EABG targets above what Austria or a Bundesland can generate in the weather year
([F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035), [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030)).

**Acceptance criteria.**
1. Apart from the two exceptions, a target above the upper bound of the same quantity stops
   the run before the solve; the error names both values and their configuration keys. [T]
2. Apart from the two exceptions, no code lowers, clips or drops a target. [T]

**Benefit / effort.** Medium: a silently lowered target would change results without notice. Low:
one check on the bounds.

### F-RG-08-REQ-04 — A target applies from the first horizon at or after its legal year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-08](../FEATURE-MAP.md#f-rg-08), [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps) |

**User story.** As an AGGM modeller, I want one rule for the start of a target, so that every
domain treats legal years the same way.

**Description.** The start year is inclusive: a law that starts on 1 January 2030 applies in
horizon 2030. If the legal year is not a horizon of the run, the target applies from the next
later horizon, never earlier. It then stays in force in all later horizons. A newer target is
added to the older ones and does not replace them. No horizon is added for a law.

**Acceptance criteria.**
1. A target with start year 2030 applies in horizon 2030 and in every later horizon, and in no
   earlier one. [T]
2. In a run with horizons 2030 and 2040, a target for 2035 applies in 2040 and not in 2030. [T]
3. When several targets for one quantity apply in a horizon, all of them are in the solved
   problem. [T]

**Benefit / effort.** High: the 2030 targets keep binding Austrian results in 2040 and 2050. Low:
one function used by every constraint.

## Functional Requirements

### F-RG-01-REQ-01 — Renewable electricity covers Austrian consumption from 2030

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-01](../FEATURE-MAP.md#f-rg-01), [F-ED-06](../FEATURE-MAP.md#f-ed-06), [F-HY-10](../FEATURE-MAP.md#f-hy-10), [F-HT-08](../FEATURE-MAP.md#f-ht-08), [F-GG-07](../FEATURE-MAP.md#f-gg-07) |

**User story.** As an AGGM stakeholder (management), I want the 100 % renewable electricity
target in the model, so that scenarios show what it means for power plants, storage and gas.

**Description.** From 2030 the renewable electricity generated in Austria in a year is at least as
high as the electricity consumed in Austria in that year. In single hours, imports and gas-fired
plants are possible; over the year, Austrian renewable production covers the fuel of these plants
([F-RG-01-REQ-02](#f-rg-01-req-02--fuel-for-renewable-electricity-comes-from-austrian-renewable-production)).

| Side | Counted |
|---|---|
| Generation | PV, wind, run-of-river; reservoir and pumped-storage output; electricity from the fuels of the configured list |
| Consumption | all electricity loads; heat pumps and resistive heaters; vehicle charging; electrolysis and other conversion; compression in gas, hydrogen and CO2 pipelines; CO2 capture; distribution and transmission losses; charging of batteries and pumping |

Storage output counts as generation and charging or pumping as consumption, so a storage adds only
its losses to consumption, and natural inflow counts once. The fuel list is by default solid
biomass, biogas, gas, hydrogen and methanol. Electricity from a listed fuel counts in full, because
[F-RG-01-REQ-02](#f-rg-01-req-02--fuel-for-renewable-electricity-comes-from-austrian-renewable-production) covers its fuel. Electricity from a fuel that is not on the list does not count,
and the other technologies have to close the gap. Electricity from waste is not counted.
Electricity exports are not deducted.

**Acceptance criteria.**
1. In every horizon from 2030, Austrian generation is at least Austrian consumption, both as in
   the table. [T]
2. On a small test network with one plant, storage and consumer of every kind, each term enters
   with the value and sign of the table; a battery and a pumped-storage plant add exactly their
   losses. [T]
3. Every Austrian component with an electricity port enters the balance or is on a list of
   exceptions with a reason; a new carrier that is in neither stops the run. [T]
4. With hydrogen removed from the fuel list, electricity from hydrogen plants does not count, and
   the consumption side is unchanged. [T]

**Rationale and sources.** S1, EAG § 4 (2): total electricity consumption is covered "ab dem Jahr
2030 zu 100% national bilanziell aus erneuerbaren Energiequellen". The law gives no calculation
method.

**Depends on.** [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year).

**Benefit / effort.** High: the balance shapes Austrian generation from 2040 on. Low: the
constraint exists; biogas and the check for new carriers are added.

### F-RG-01-REQ-02 — Fuel for renewable electricity comes from Austrian renewable production

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-01](../FEATURE-MAP.md#f-rg-01), [F-H2-05](../FEATURE-MAP.md#f-h2-05), [F-H2-09](../FEATURE-MAP.md#f-h2-09), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM modeller, I want gas and hydrogen power to count as renewable only with
domestic renewable fuel, so that fossil gas or hydrogen of unknown origin cannot meet the target.

**Description.** For each fuel of the list, Austrian renewable production in a year is at least as
high as the fuel used for Austrian electricity. All Austrian renewable production of the fuel
counts, wherever it is used, and it may exceed this need:

| Fuel | Renewable production in Austria | Use to be covered |
|---|---|---|
| Gas | biomethane, methane from biomass gasification, synthetic methane | gas for electricity |
| Hydrogen | electrolysis, hydrogen from biomass | hydrogen for electricity and for synthetic methane and methanol |
| Methanol | methanol from biomass and from covered hydrogen, at Austrian buses | methanol for electricity |

A CHP counts with the share of electricity in its output. Imported hydrogen, hydrogen from natural
gas and fuel from the EU liquid pools never count as renewable. The rule is stricter than the
EAG, which does not mention the origin of fuels; it is an AGGM assumption.

Electricity from the listed fuels counts as renewable, toward
[F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030) and
the biomass target of
[F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), only
in a horizon in which this cover applies to the whole use. Before the cover starts, or while it
covers only a part of the use, that electricity does not count.

**Acceptance criteria.**
1. In every horizon from 2030 and for every listed fuel, production is at least the use of the
   table. [T]
2. Imported hydrogen and hydrogen from natural gas do not enter the production side. [T]
3. Hydrogen used for synthetic methane that fuels a power plant is itself covered by Austrian
   renewable hydrogen. [T]
4. With a fuel removed from the list, its use for electricity needs no cover. [T]
5. Electricity from the listed fuels counts toward the renewable balance and the biomass target
   only in horizons in which the cover of the whole use applies; in every other horizon it does
   not count. [T]

**Depends on.** [F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030).

**Benefit / effort.** High: the rule decides how much renewable gas and hydrogen Austria produces.
Low: the constraints exist.

### F-RG-02-REQ-01 — PV, wind, hydro and biomass reach the EAG expansion targets

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-RG-02](../FEATURE-MAP.md#f-rg-02), [F-RE-01](../FEATURE-MAP.md#f-re-01), [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories), [F-BM-04](../FEATURE-MAP.md#f-bm-04) |

**User story.** As an AGGM modeller, I want the legal increase added to the real generation of
2020, so that the floors in the model equal the targets of the law.

**Description.** From 2030 Austrian generation per technology is at least the generation of 2020
plus the increase of EAG § 4 (4):

| Technology | 2020 | Increase | Floor from 2030 | Counted in the model |
|---|---|---|---|---|
| PV | 2.0 TWh | 11 TWh | 13.0 TWh | all ground-mounted and rooftop PV |
| Wind | 6.8 TWh | 10 TWh | 16.8 TWh | onshore wind |
| Hydro | 42.0 TWh | 5 TWh | 47.0 TWh | natural-inflow generation of [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) |
| Biomass | 4.3 TWh | 1 TWh | 5.3 TWh | electricity from solid biomass and biogas plants |

Electricity from gas plants counts as biomass only as far as Austrian biomethane or methane from
biomass gasification covers their fuel; synthetic methane never counts. Electricity from waste
(0.33 TWh in 2020) is left out of baseline and generation, as in [F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030).

The model leaves out some plants that the statistic of 2020 contains: industrial thermal
autoproducers and ÖBB's 16.7 Hz hydropower. Their generation of 2020 is deducted from the 2020 value
and so from the floor; the increase stays as in the law. The values of the table are before this
deduction.

**Acceptance criteria.**
1. In every horizon from 2030, Austrian generation per technology is at least the floor of the
   table, apart from the exception of [F-RG-02-REQ-02](#f-rg-02-req-02--the-targets-are-hard-with-one-exception-for-hydro-in-dry-years). [T]
2. The configuration holds baseline, deduction and increase as separate values with their
   sources. [I]
3. On a small test network, electricity from fossil gas and from synthetic methane does not count
   as biomass. [T]

**Rationale and sources.** S1, EAG § 4 (4); S15, Eurostat `nrg_bal_peh`, gross generation 2020:
hydro 41,998 GWh without pumped water, wind 6,792 GWh, PV 2,043 GWh, primary solid biofuels
3,634 GWh, biogas 629 GWh.

**Depends on.** [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories); [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year).
Research check: the 2020 generation of the plants the model leaves out, per technology and
Bundesland, done before implementation.

**Benefit / effort.** High: the floors set the least Austrian PV, wind, hydro and biomass
generation from 2030. Low: the constraint exists; PV, wind and biomass values and the biomass
definition change.

### F-RG-02-REQ-02 — The targets are hard, with one exception for hydro in dry years

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-RG-02](../FEATURE-MAP.md#f-rg-02), [F-RG-08](../FEATURE-MAP.md#f-rg-08), [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) |

**User story.** As an AGGM modeller, I want dry weather years to solve and every other missed
target to fail, so that only the weather can excuse a shortfall.

**Description.** PV, wind and biomass targets are hard. The national hydro target may fall short at a
configurable penalty, because inflow limits hydro generation in a dry year. The penalty is high
enough that the model uses the exception only when the target cannot be reached. The EABG targets
follow their own rule ([F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035)).

**Acceptance criteria.**
1. A PV, wind or biomass target that cannot be reached makes the run fail. [T]
2. A dry weather year in which the hydro target cannot be reached solves and reports target,
   generation and shortfall in TWh. [D]
3. In a weather year in which the hydro target can be reached, the shortfall is zero. [D]

**Benefit / effort.** High: dry weather years stay solvable and all other targets stay hard.
Low: one penalised variable and its report.

### F-RG-03-REQ-01 — Austria has at least 1 GW of electrolysis from 2030

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-RG-03](../FEATURE-MAP.md#f-rg-03), [F-H2-05-REQ-01](h2.md#f-h2-05-req-01--electrolysis-siting-free-in-austria-with-the-1-gw-floor-banded-in-europe) |

**User story.** As an AGGM modeller, I want the target of the hydrogen strategy as a capacity
floor with its correct source, so that nobody reads it as a legal duty to produce hydrogen.

**Description.** From 2030 the electrolysis capacity in Austria, measured as electric input, is at
least 1 GW. The source is the Wasserstoffstrategie für Österreich, not the EAG. The strategy names
2030; keeping the floor in later horizons is the convention of [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year).

**Acceptance criteria.**
1. Austrian electrolysis capacity is at least 1 GW of electric input in every horizon from
   2030. [T]
2. The floor sets no annual hydrogen production and no full-load hours. [T]
3. Configuration and register cite the strategy. [I]

**Rationale and sources.** S3.

**Benefit / effort.** High: the floor sets the minimum biomass power generation from 2030. Low:
the floor exists; its source is corrected.

### F-RG-10-REQ-01 — Austria produces at least 5 TWh of renewable gas from 2030

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-10](../FEATURE-MAP.md#f-rg-10), [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-H2-05](../FEATURE-MAP.md#f-h2-05), S1 |

**User story.** As an AGGM stakeholder (management), I want the renewable gas target in the
model, so that gas scenarios show the domestic production it requires.

**Description.** From 2030 Austrian production of renewable gas is at least 5 TWh/a. Counted are
biomethane, methane from biomass gasification, synthetic methane from renewable hydrogen, and
renewable hydrogen from electrolysis or biomass. Hydrogen that is turned into methane counts once,
as methane. Imports, hydrogen from natural gas and biogas burned at its source do not count. The
constraint can be switched off.

**Acceptance criteria.**
1. With the constraint on, the counted production is at least 5 TWh in every horizon from
   2030. [T]
2. On a small test network, hydrogen that is turned into methane counts once, and imported gas and
   hydrogen count zero. [T]
3. With the constraint off, no floor on renewable gas production is in the solved problem. [T]

**Rationale and sources.** S1, EAG § 4 (1) Z 7: "den Anteil von national produziertem erneuerbarem
Gas am österreichischen Gasabsatz bis 2030 auf 5 TWh zu erhöhen". Energy is the lower heating
value, the basis of the model.

**Depends on.** [F-RG-08-REQ-01](#f-rg-08-req-01--every-constraint-has-its-own-switch); [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year).

**Benefit / effort.** High: 5 TWh of domestic renewable gas production is guaranteed. Low: one
constraint on existing quantities.

### F-RG-19-REQ-01 — Renewable generation reaches the EABG totals in 2030 and 2035

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-19](../FEATURE-MAP.md#f-rg-19), [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) |

**User story.** As an AGGM stakeholder (management), I want the newer total targets next to the
EAG, so that scenarios do not stop at the targets of 2021.

**Description.** The sum of the four quantities of [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets) is at least the generation of
2020, 55.1 TWh, plus 30 TWh from 2030 and plus 40 TWh from 2035: 85.1 TWh and 95.1 TWh. The model
decides which technology delivers more than its own floor.

Generation depends on the weather, so a target can be out of reach in a year with little wind, sun
or inflow. Before the solve the model calculates the **attainable generation** of the horizon: what
existing plants, projects and the remaining KLIEN potential yield in the weather year of the run.

- **PV and wind:** capacity times full-load hours ([F-RE-08-REQ-01](renewables.md#f-re-08-req-01--austrian-wind-yields-match-the-klien-study-in-every-bundesland) for wind).
- **Hydro:** natural-inflow generation of existing plants and projects, plus the yield of the KLIEN
  corridor ([F-HY-08-REQ-01](hydropower.md#f-hy-08-req-01--austrian-run-of-river-expansion-within-the-klien-catchment-corridor)).
- **Biomass:** what the existing plants generate at their yearly availability.

The constraint uses the smaller of the legal value and 95 % of the attainable generation. The
remaining 5 %, a configuration value, allow for curtailment, so that the target never makes the run
infeasible. There is no slack and no penalty. The gap to the legal value is reported.

**Acceptance criteria.**
1. The sum is at least 85.1 TWh in horizon 2030 and at least 95.1 TWh in every horizon from
   2035, or at least 95 % of the attainable generation where that is lower. [T]
2. The sum uses the same generation, baseline and deduction as the floors per technology. [T]
3. A small test network whose attainable generation is below the target solves and reports legal
   value, applied value, generation and gap in TWh. [T]
4. A target below 95 % of the attainable generation is never reduced. [T]

**Rationale and sources.** S14, EABG § 53 (1a): increase "bis 2030 um 3 TWh auf insgesamt zumindest
30 TWh und bis zum Jahr 2035 um 13 TWh auf insgesamt zumindest 40 TWh"; § 54 (1) counts the
difference to 2020. The law also counts approved projects; the model counts generation only.

**Depends on.** [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets); [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year).

**Benefit / effort.** High: a legal floor on Austrian renewable generation that rises after 2030.
Medium: one sum over existing quantities, and the attainable generation with its report.

### F-RG-19-REQ-02 — Every Bundesland reaches its EABG generation targets from 2030

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT, per Bundesland | MUST | [T] | [F-RG-19](../FEATURE-MAP.md#f-rg-19), [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories), [F-RE-02-REQ-01](renewables.md#f-re-02-req-01--austrian-onshore-wind-expansion-limits), S14, S18 |

**User story.** As an AGGM stakeholder (management), I want each Bundesland to meet its legal
share, so that the model does not place all new plants where they are cheapest.

**Description.** From 2030 the renewable generation in each Bundesland is at least its generation
of 2020 plus the increase of EABG Anhang 3. This holds for the total and for PV, wind and hydro
separately. All values are in TWh:

| Bundesland | Total 2020 | Increase | Total from 2030 | PV 2020 | PV from 2030 | Wind 2020 | Wind from 2030 | Hydro 2020 | Hydro from 2030 |
|---|---|---|---|---|---|---|---|---|---|
| Burgenland | 2.58 | 4.46 | 7.04 | 0.08 | 1.23 | 2.29 | 4.26 | 0.01 | 0.01 |
| Kärnten | 6.99 | 2.25 | 9.24 | 0.16 | 0.79 | 0.00 | 0.56 | 6.15 | 6.35 |
| Niederösterreich | 12.19 | 6.14 | 18.33 | 0.49 | 2.99 | 3.90 | 6.70 | 6.96 | 7.01 |
| Oberösterreich | 11.21 | 4.50 | 15.71 | 0.46 | 1.96 | 0.09 | 0.59 | 9.66 | 9.91 |
| Salzburg | 4.93 | 1.10 | 6.03 | 0.09 | 0.64 | 0.00 | 0.18 | 4.53 | 4.63 |
| Steiermark | 6.37 | 4.10 | 10.47 | 0.47 | 2.67 | 0.51 | 1.21 | 4.47 | 5.17 |
| Tirol | 7.11 | 2.94 | 10.04 | 0.12 | 1.32 | 0.00 | 0.09 | 6.78 | 8.28 |
| Vorarlberg | 2.48 | 0.74 | 3.23 | 0.12 | 0.52 | 0.00 | 0.06 | 2.35 | 2.47 |
| Wien | 1.30 | 0.77 | 2.07 | 0.05 | 0.42 | 0.01 | 0.05 | 1.09 | 1.09 |
| Sum | 55.17 | 27.00 | 82.17 | 2.04 | 12.54 | 6.79 | 13.69 | 42.00 | 44.92 |

The quantities are those of [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets); the total also counts biomass, which has no
value of its own. Each Bundesland may choose how it delivers the rest of its total. A model region
counts for the Bundesland it lies in, East Tyrol for Tirol. The values stay in force after 2030;
the larger Austrian totals of [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035) apply next to them.

The rule for targets out of reach is that of [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035),
applied per Bundesland to the total and to each technology: the constraint uses the smaller of the
legal value and 95 % of the attainable generation of the Bundesland, and the gap is reported.

**Acceptance criteria.**
1. In every horizon from 2030, total, PV, wind and hydro generation in each Bundesland are at
   least the values of the table, or at least 95 % of the attainable generation where that is lower,
   with AT10 and with AT35 regions. [T]
2. A small test network with a wind target above the potential of one region solves, builds there up to
   the applied value and reports the gap. [T]
3. The configuration holds baseline, deduction ([F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets)) and increase per Bundesland and
   technology as separate values with their sources. [T]
4. Every reduced value is reported per Bundesland, horizon and technology with legal value, applied
   value and gap in TWh; a value below 95 % of the attainable generation is never reduced. [T]

**Rationale and sources.** S14, EABG § 53 (1) and Anhang 3: the Länder increase renewable
generation by 2030 against 2020 by 27 TWh in total, of which PV 10.5, wind 6.895 and hydro
2.92 TWh at least. S18 gives the generation of 2020 per Bundesland, without electricity from waste.
The Länder add up to 55.2 TWh, Eurostat (S15) to 55.1 TWh.

**Depends on.** [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035) (rule for targets out of reach); [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets); [F-RG-08-REQ-03](#f-rg-08-req-03--no-target-is-weakened-silently); [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year); [F-RE-08-REQ-01](renewables.md#f-re-08-req-01--austrian-wind-yields-match-the-klien-study-in-every-bundesland) (wind
yields in the Alps).

**Benefit / effort.** High: the targets decide in which Bundesland new plants stand. Medium: one
sum per Bundesland and technology, and the attainable generation with its report.

### F-RG-20-REQ-01 — Austria has at least 5 GW of grid-scale batteries from 2030

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-RG-20](../FEATURE-MAP.md#f-rg-20), [F-PP-13-REQ-01](powerplants.md#f-pp-13-req-01--existing-batteries-are-in-the-base-year), S14, S16, S17 |

**User story.** As an AGGM stakeholder (management), I want the battery target in the model, so
that scenarios include the flexibility the law asks for.

**Description.** From 2030 the grid-scale batteries in Austria together have at least 5 GW of
discharge power and store at least 3 hours of it, 15 GWh. The floor is one sum over all Austrian
regions; the model decides where the batteries stand. Home batteries do not count, because they
run behind the meter and not for the grid. Vehicle batteries and pumped storage do not count
either.

The law says "Batteriekapazität" and gives it in GW, so AGGM reads it as power. The law names no
duration. Without one, the model would meet the floor with inverters and almost no storage. The
3 hours are an AGGM assumption from Austrian studies and can be changed in the configuration.

**Acceptance criteria.**
1. In every horizon from 2030, grid-scale batteries in Austria have at least 5 GW of discharge
   power in total. [T]
2. Their storage capacity is at least the configured duration times the required power, by default
   15 GWh. [T]
3. Home batteries, vehicle batteries and pumped storage do not count towards the floor. [T]
4. The floor sets no value per region; the statistics store reports power and storage capacity per
   region. [T]

**Rationale and sources.** S14, EABG § 53 (1): the Länder are obliged "bundesländerübergreifend bis
zum Jahr 2030 fünf GW kumulierte Batteriekapazität zu erreichen".
Duration: SpeicherPot (S16) assumes 3 hours for large batteries, both stand-alone and next to wind
and PV parks. The BMWET storage study (S17), modelled by Montanuniversität Leoben, calculates
grid-scale batteries with 2 hours and with 4 hours as separate variants; 3 hours is their mean.

**Depends on.** [F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year); [F-PP-13-REQ-01](powerplants.md#f-pp-13-req-01--existing-batteries-are-in-the-base-year) (existing batteries count).

**Benefit / effort.** High: 5 GW of batteries change Austrian storage and dispatch. Low: two
constraints on existing components.

## Relevant related domains and requirements

| Item | Owner | RG role |
|---|---|---|
| Emissions accounting, budgets, caps and prices ([F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-05](../FEATURE-MAP.md#f-ca-05), [F-CA-06](../FEATURE-MAP.md#f-ca-06)) | CA §4.14 | registers the laws ([F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source)) |
| Building law, not represented in the model ([F-HT-05-REQ-01](heat.md#f-ht-05-req-01--building-law-sets-no-bound-in-the-baseline)) | HT §4.7 | registers the EWG |
| The `enable` key and its effect ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature), [F-EQ-12-REQ-01](engineering.md#f-eq-12-req-01--a-switched-off-feature-leaves-no-trace-in-the-network)) | WF §7, EQ §11 | one switch per constraint ([F-RG-08-REQ-01](#f-rg-08-req-01--every-constraint-has-its-own-switch)) |
| Natural-inflow generation ([F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories)) | HY §4.4 | uses it in the hydro floor and the total |
| Components of Austrian electricity consumption ([F-ED-08-REQ-01](electricity-demand.md#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip)) | ED §4.6 | uses them in the balance ([F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030)) |
| Electrolysis siting and hydrogen plants ([F-H2-05-REQ-01](h2.md#f-h2-05-req-01--electrolysis-siting-free-in-austria-with-the-1-gw-floor-banded-in-europe), [F-H2-09-REQ-01](h2.md#f-h2-09-req-01--endogenous-hydrogen-power-plants)) | H2 §4.11 | floor of 1 GW; cover of hydrogen for electricity |
| Bioenergy plants and biomethane ([F-BM-04](../FEATURE-MAP.md#f-bm-04)) | BM §4.12 | counts their electricity and gas |
| Existing batteries ([F-PP-13-REQ-01](powerplants.md#f-pp-13-req-01--existing-batteries-are-in-the-base-year)) | PP §4.5 | counts them towards the floor |
| Fuel use per purpose as energy shares ([F-SF-02-REQ-02](synthetic-fuels.md#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose)) | SF §4.13 | none while the fuel quotas are candidates |
| Storage obligations and gas import restrictions ([F-GG-14-REQ-01](gasgrid.md#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve)) | GG §4.10 | registers them |
| NTC and line limits at the DE–AT border ([F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)) | EG §4.2 | registers the legal background |
| Constraint wiring and corridors ([F-SC-01-REQ-01](solve-constraints.md#f-sc-01-req-01--single-austrian-constraint-entry-point), [F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register)) | SC §4.18 | sets values and quantities |
| Shadow prices of the constraints ([F-EQ-21-REQ-01](engineering.md#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network), [F-WF-15-REQ-01](workflow.md#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds)) | EQ §11, WF §7 | none |

## Non-goals

- **A second DE–AT import limit.** Reason: EG owns NTC and line limits.
- **A second emissions budget, cap or price.** Reason: CA owns them.
- **Legal procedures.** Reason: permits, certificates, audits, allowance accounts and subsidies have
  no counterpart in the model.
- **Planning horizons added for a law.** Reason: a target applies from the next horizon of the run
  ([F-RG-08-REQ-04](#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)).
- **Proof of legal compliance.** Reason: the model shows the effect of a target on the energy
  system; it does not replace the official accounting.

## Known shortcomings

- **EU fuel and sector targets are not applied.** The RED targets for industry, heating and
  transport, the Austrian fuel quotas (KVO), ReFuelEU Aviation and FuelEU Maritime are candidates,
  so results may miss them. The main reason is that liquid fuels are pooled across the EU, so that
  an Austrian share cannot be counted. Fuel balances per country would remove it.
- **The targets for 2030 need the High storyline.** KLIEN Medium is incompatible with them: it allows
  45.6 TWh of hydro against the EAG target of 47.0 ([F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets)), and less wind than the EABG asks for in
  Burgenland (3.65 of 4.26 TWh) and Steiermark (1.17 of 1.21). High assumes fast permitting and
  broad support, so potentials after 2030 may be too optimistic. Medium runs show the difference.
- **The EABG targets are missed where weather or potential do not allow them.** Even with High, wind in
  Wien reaches 0.01 of 0.05 TWh and in Vorarlberg 0.02 of 0.06 in 2030, hydro in Tirol about 7.7 of
  8.3 TWh, and the total of Burgenland about 5.7 of 7.0 TWh; in a dry year the Austrian total stays
  below 85.1 TWh as well. The model applies the lower value and reports the gap
  ([F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035), [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030)). A higher potential would remove part of it.
- **The additional 3 and 13 TWh are not split by Bundesland.** They apply to Austria as a whole
  ([F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035)) until the regulation sets the split. The candidate removes it.
- **No geothermal target.** The 1 TWh of the EABG is a candidate, so geothermal heat may stay below
  it.
- **Renewable electricity from waste is left out.** The EAG counts the biogenic part of waste; the
  model does not, which makes the balance stricter by a few tenths of a TWh. The biogenic share of
  [F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits) would remove it.
- **No renewable methanol from the EU pool.** Electricity from pooled methanol never counts as
  renewable, which may understate Austrian renewable electricity. A justified rule for the origin
  would remove it.
- **Targets start late in runs with few horizons.** A target for 2035 applies only from 2040 when
  2035 is not a horizon of the run. The default five-year steps avoid it.
- **No national sector targets for emissions.** Austria has no KSG targets after 2020, so only the effort-sharing
  budget of CA limits Austrian emissions. A new climate law would remove it.
- **EED targets are not applied.** District heat may come from a mix that EED Art. 26 does not call
  efficient, and demand paths do not prove the savings of Arts 4 and 8. The candidates remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Industrial hydrogen: 80 % of fossil hydrogen in energy-intensive industry replaceable by climate-neutral hydrogen by 2030 (strategy) | S3 | RG / IN / H2 |
| Industrial RFNBO share: 42 % by 2030, 60 % by 2035 of hydrogen use, with the exclusions of the directive | S7 (Arts 22a, 22b), S8 | RG / IN / H2 |
| Renewable share in heating and cooling: annual increase against 2020 | S7 (Art. 23) | RG / HT |
| Indicative targets: buildings 49 % in 2030 (EU), industry +1.6 percentage points a year, district heating and cooling +2.2 percentage points a year | S7 (Arts 15a, 22a, 24) | RG / HT / IN |
| Austrian fuel quotas: 3.4 % petrol and 6.3 % diesel; advanced fuels 1 % from 2025 and 3.5 % from 2030; lifecycle intensity | S6 (§§ 5, 6) | RG / TR / SF |
| RED in transport: 29 % renewable energy or 14.5 % lower intensity by 2030; advanced fuels and RFNBO 5.5 % in 2030, of which 1 % RFNBO | S7 (Arts 25–27) | RG / TR / SF |
| ReFuelEU Aviation: sustainable fuels 2 / 6 / 20 / 34 / 42 / 70 % in 2025 to 2050, synthetic fuels 5 / 10 / 15 / 35 % from 2035 and averages before | S9 (Annex I) | RG / TR / SF |
| FuelEU Maritime: intensity −2 / −6 / −14.5 / −31 / −62 / −80 % in 2025 to 2050 against 91.16 gCO2e/MJ; conditional 2 % RFNBO from 2034 | S13 (Arts 4, 5) | RG / TR / SF |
| Split of the additional 3 TWh (2030) and 13 TWh (2035) by Bundesland and technology, which a regulation sets by the end of 2029 | S14 (§ 53 (5)) | RG / RE / HY |
| Geothermal: 1 TWh more developed heat-generation potential, split per Bundesland (Wien 0.5, Niederösterreich and Steiermark 0.2 each, Oberösterreich 0.08, Salzburg 0.02 TWh). Missing: base year and a clear target year | S14 (§ 53 (1), Anhang 6) | RG / HT / RE |
| Targets of neighbour countries from their laws and national plans; outside Germany the TYNDP corridors ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)) apply today | national laws and plans | RG / OT |
| EED Art. 26: efficient district heat by legal period | S12 | RG / HT |
| EED Arts 4 and 8: a step before the solve scales Austrian final demand down to the EED path where the demand lies above it, and changes nothing below it | S12 | RG / ED |
| A new Austrian climate law with sector targets | S4, S5 | RG / CA |
| Subsidies and other economic support | TC | RG |
| Balancing services and the flexibility targets of the EAG | S1 (§ 4 (3)) | EG / SC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| S1: Erneuerbaren-Ausbau-Gesetz (EAG), BGBl. I 150/2021 as amended by BGBl. I 47/2026, §§ 4, 5, https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20011619 | [F-RG-01-REQ-01](#f-rg-01-req-01--renewable-electricity-covers-austrian-consumption-from-2030), [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), [F-RG-10-REQ-01](#f-rg-10-req-01--austria-produces-at-least-5-twh-of-renewable-gas-from-2030) | 2026-12-15 |
| S2: Erneuerbare-Wärme-Gesetz (EWG), BGBl. I 8/2024, §§ 2, 3, https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20012541; Umweltförderungsgesetz (UFG) § 25 | Introduction, [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | 2026-12-15 |
| S3: Wasserstoffstrategie für Österreich | [F-RG-03-REQ-01](#f-rg-03-req-01--austria-has-at-least-1-gw-of-electrolysis-from-2030); candidate | — |
| S4: Klimaschutzgesetz (KSG) | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | — |
| S5: Klimagesetz – KliG, government bill 803 d.B. (XXVIII. GP), received by the Nationalrat on 2026-12-02, amended on 2026-12-10, not yet passed, https://www.parlament.gv.at/gegenstand/XXVIII/I/803; consultation draft 137/ME | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | 2026-12-15 |
| S6: Kraftstoffverordnung (KVO) §§ 5, 6 | candidate | — |
| S7: Renewable Energy Directive (RED), as amended by Directive (EU) 2023/2413 | candidates | — |
| S8: Delegated Regulations (EU) 2023/1184 and 2023/1185 | candidate | — |
| S9: ReFuelEU Aviation, Regulation (EU) 2023/2405 | candidate | — |
| S10: European Climate Law, Regulation (EU) 2021/1119, as amended by Regulation (EU) 2026/667; Effort Sharing Regulation (EU) 2018/842, as amended by Regulation (EU) 2023/857 | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | — |
| S11: ETS Directive 2003/87/EC, as amended, including ETS2 | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | — |
| S12: Energy Efficiency Directive (EED), Directive (EU) 2023/1791 | candidates | — |
| S13: FuelEU Maritime, Regulation (EU) 2023/1805 | candidate | — |
| S14: Erneuerbaren-Ausbau-Beschleunigungsgesetz (EABG), BGBl. I 47/2026, §§ 53, 54, https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20013209, Anhang 3 and 6; the version of § 53 in force from 2027-01-01 has the same targets | [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035), [F-RG-20-REQ-01](#f-rg-20-req-01--austria-has-at-least-5-gw-of-grid-scale-batteries-from-2030), [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030); candidates | 2026-12-15 |
| S15: Eurostat `nrg_bal_peh`, gross electricity production, Austria 2020, https://ec.europa.eu/eurostat/databrowser/view/nrg_bal_peh | [F-RG-02-REQ-01](#f-rg-02-req-01--pv-wind-hydro-and-biomass-reach-the-eag-expansion-targets), [F-RG-19-REQ-01](#f-rg-19-req-01--renewable-generation-reaches-the-eabg-totals-in-2030-and-2035), [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030) | 2026-12-15 |
| S16: Ortmann, Fischer et al. (AIT), *SpeicherPot – Erhebung der Speicherpotenziale nach Technologien*, EnInnov 2026, slides 10 and 13, preliminary results, https://www.tugraz.at/fileadmin/user_upload/Events/Eninnov/EnInnov2026/files/pr/741_PR_Ortmann.pdf | [F-RG-20-REQ-01](#f-rg-20-req-01--austria-has-at-least-5-gw-of-grid-scale-batteries-from-2030) | 2026-12-15 |
| S17: AIT, Montanuniversität Leoben et al. for BMWET, *Analyse zur Weiterentwicklung der Stromspeicherlandschaft*, August 2026, pp. 36, 62, https://www.bmwet.gv.at/dam/jcr:8d8b9d85-0105-4994-8b22-43fdb81bf674/Endbericht_Analyse_zur_Weiterentwicklung_der_Stromspeicherlandschaft.pdf | [F-RG-20-REQ-01](#f-rg-20-req-01--austria-has-at-least-5-gw-of-grid-scale-batteries-from-2030) | 2026-12-15 |
| S18: Statistik Austria, *Energiebilanzen der Bundesländer*, sheet *Elektrische Energie*, year 2020, `<Bundesland>DatenPublikation.ods`, https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen | [F-RG-19-REQ-02](#f-rg-19-req-02--every-bundesland-reaches-its-eabg-generation-targets-from-2030) | 2026-12-15 |
| S19: KLIEN, *Erneuerbare Energiepotenziale in Österreich 2030 und 2040*, Langfassung, Endbericht 2026-03-25, Tabellen 22 (hydro) and 34 (wind), https://www.klimafonds.gv.at/wp-content/uploads/2026/04/KLIEN-Erneuerbare-Energiepotenziale-Langfassung_Endbericht.pdf | Known shortcomings | 2026-12-15 |
| S20: CBAM, Regulation (EU) 2023/956; AFIR, Regulation (EU) 2023/1804; Net-Zero Industry Act, Regulation (EU) 2024/1735; EU Methane Regulation, Regulation (EU) 2024/1787 | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | — |
| S21: Integrierter nationaler Energie- und Klimaplan für Österreich (NEKP); Österreichische Carbon Management Strategie, adopted by the Ministerrat in June 2024, https://www.bmf.gv.at/themen/klimapolitik/carbon_management.html | [F-RG-07-REQ-01](#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source) | 2026-12-16 (CMS) |
