# §4.14 Carbon accounting

## Requirements index

| ID | Description |
|---|---|
| [F-CA-01-REQ-01](#f-ca-01-req-01--sourced-budget-values-and-documentation-that-matches-the-model) | Budget values have sources and the documentation matches the model. |
| [F-CA-01-REQ-02](#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger) | Upstream carbon behaviour is pinned in the contract ledger. |
| [F-CA-01-REQ-03](#f-ca-01-req-03--carbon-features-are-toggleable-and-work-across-resolutions) | Carbon features are toggleable and work across resolutions. |
| [F-CA-01-REQ-04](#f-ca-01-req-04--tests-check-the-intended-scope-not-a-replica-of-the-code) | Tests check the intended scope, not a replica of the code. |
| [F-CA-01-REQ-05](#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon) | A national effort-sharing constraint applies per country and horizon. |
| [F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories) | Budget and emissions cover the same categories. |
| [F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year) | 2025 has no national constraint; its emissions are tested against the inventory. |
| [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) | The Austrian effort-sharing budget comes from a UBA scenario. |
| [F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap) | ETS emissions are capped by the EU cap. |
| [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) | Germany and the other countries get effort-sharing constraints. |
| [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) | A country may transfer its own ETS removals to its effort-sharing balance. |
| [F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector) | Agricultural emissions match the UBA agriculture sector. |
| [F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria) | Geological CO2 storage in Austria opens in 2032 within the annual cap of the KSp-G bill; the ban is a sensitivity. |
| [F-CA-02-REQ-02](#f-ca-02-req-02--cdr-options-outside-austria) | CDR options outside Austria follow sourced technology data; CA owns DAC. |
| [F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps) | The baseline is driven by caps; exogenous CO2 prices are scenario levers that add to the duals. |
| [F-CA-03-REQ-02](#f-ca-03-req-02--co2-price-seen-by-consumers) | The CO2 price seen by consumers is reported. |
| [F-CA-04-REQ-01](#f-ca-04-req-01--comparison-with-the-uba-inventory-and-scenarios) | Modelled emissions are compared with the UBA inventory and scenarios. |
| [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing) | Every emission has a scope: ETS or effort sharing. |
| [F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping) | Configurable effort-sharing shares exist for energy, industry, domestic aviation and domestic shipping. |
| [F-CA-06-REQ-01](#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal) | One booking rule applies to every emission and removal. |
| [F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) | Biogenic fuels, BECCS, DAC and CCU enter the effort-sharing balance by stated rules. |
| [F-CA-06-REQ-03](#f-ca-06-req-03--imported-and-exported-e-fuels) | Imported and exported e-fuels have a default rule and a sensitivity. |
| [F-CA-06-REQ-04](#f-ca-06-req-04--booking-of-pyrolysis-carbon) | Pyrolysis carbon leaves the model without cost or bound in the MVP, and it is reported as a documented limitation. |
| [F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit) | Cross-border CO2 transport (export, import and transit) is possible only from a configured year. |
| [F-CA-07-REQ-02](#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2) | Imported, exported and transit CO2 is booked by a stated rule. |
| [F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting) | The run reports the Austrian carbon balance. |

## Introduction

CA owns how Austrian and European CO2 is counted, capped and priced: national budgets for
effort-sharing emissions, ETS emissions under the EU cap, the permission for CO2 storage in
Austria and for cross-border CO2 transport, the booking of every emission and removal, and the
comparison with the Umweltbundesamt inventory. CO2 infrastructure is CC (§4.20), CCU plants are
SF (§4.13), the legal register is RG (§4.15) and the validation procedure is VC (§9).

National budgets cover only effort-sharing emissions, as the national targets do: the ESR (Reg.
(EU) 2023/857) and the draft Klimagesetz (§1(6), Anlage 1, Anlage 2) leave the ETS sectors to the
EU emissions trading system, and the UBA reports the effort-sharing total without emissions
trading and without national aviation CO2 (REP-0995, Table 7). ETS emitters therefore see the EU
cap price and effort-sharing emitters the national dual; no ETS emitter is capped twice. ETS and
effort-sharing emissions are tracked and compared with the UBA reports separately.

For each country c with a budget and each horizon y the constraint reads:

**E(c, y) − T(c, y) − S(c, y) ≤ B(c, y), 0 ≤ T(c, y) ≤ negative_ETS(c, y), S(c, y) ≥ 0, with
cost p_pen · S(c, y) in the objective.**

| Term | Contents | Requirement |
|---|---|---|
| E | Flows at `co2 atmosphere` of the country's components in effort-sharing scope: transport (without aviation and shipping), buildings and decentral heat, agricultural machinery and heat, waste incineration (fossil share) | [F-CA-01-REQ-05](#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon), [F-CA-06-REQ-01](#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing) |
| | plus the flows of urban central waste and solid biomass CHP CC | [F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) |
| | plus a configured share s of the gross energy and industry emissions, a share a of domestic aviation and a share n of domestic shipping (all 0 by default) | [F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping) |
| | plus the agriculture term, a constant fixed before the solve: the UBA agriculture value minus the modelled agricultural machinery and heat of 2025 (Austria) | [F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector) |
| B | Austria: sum of the UBA scenario values of the sectors in E per horizon, reduced to CO2 except for agriculture, without domestic aviation and shipping while their keys are 0; Germany: −50 % (2005) in 2030, then linear to net zero in 2045; other EU states: each state's own ESR target (2005) in 2030 to −90 % (1990) in 2040, then linear to net zero in 2050; Switzerland: buildings and transport per KlG Art. 4 | [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario), [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) |
| T | Transfer of the country's own stored ETS removals (negative_ETS) to the effort-sharing balance; no cost term, the price is the dual of the constraint | [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) |
| S | Fallback slack above B at the penalty price p_pen; zero in every run that is feasible without it | [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) |

The EU cap stays as it is and caps all European emissions, ETS and effort sharing together
([F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap)). The transfer T does not enter it: every tonne is counted once with its
physical sign ([F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)).

Austria is climate neutral in a horizon when E − T ≤ 0 and S = 0. The definition follows the
draft Klimagesetz, which commits to climate neutrality 2040 (§1(4)) for the effort-sharing
sectors only (§1(6)); the EU cap covers the ETS sectors. A scenario imposes neutrality by
setting B to 0 ([F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario)); the baseline does not.

The legal and policy facts L1 to L16 that requirements cite are listed with their sources in
*Main sources*. Research check: fill URL and retrieval date for the Main sources marked —, done
before implementation.

## Non-functional Requirements

### F-CA-01-REQ-01 — Sourced budget values and documentation that matches the model

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE | MUST | [I] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04) |

**User story.** As an external researcher, I want every budget value and scope rule of the
national effort-sharing constraints to have a source and a matching description, so that I
can reproduce and judge the Austrian climate constraint.

**Description.**
Each budget value, its UBA scenario or legal source, the categories in E and B and the
reference inventory carry a source and a version. The documentation states that national
budgets cover only effort-sharing emissions, the configured values, the counted scope,
where each share comes from, how the national constraints relate to the EU cap and every
difference to PyPSA-DE. Documentation and model agree.

**Acceptance criteria.**
1. Each budget value per country and horizon names its source (UBA scenario and table, legal
   text, or EEA data); the comment "non CO2 emissions from the REMIND model"
   (`config/config.at.yaml:261`) is either explained with a source or removed. [I]
2. The CO2 documentation shows the configured pathway, not an example that differs from it. [I]
3. The documentation states the effort-sharing rule and design (see the Introduction), the
   counted scope of each national constraint (categories in E and B, share keys, navigation
   share and their sources) and every difference to PyPSA-DE. [I]
4. The documentation names the EU cap key that the run actually uses (`co2_budget`) and no
   removed key. [I]

**Benefit / effort.** Low: traceability of budget values; the values themselves are set by
[F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) and [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries). Low: documentation and configuration comments.

### F-CA-01-REQ-02 — Upstream carbon behaviour is pinned in the contract ledger

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU / AT | MUST | [I] [T] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-02](../FEATURE-MAP.md#f-ca-02), [F-CA-03](../FEATURE-MAP.md#f-ca-03), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As an upstream contributor, I want every upstream carbon behaviour that the
AT accounting relies on to be listed with its status, so that an upstream merge cannot change
the Austrian budget silently.

**Description.**
The AT accounting depends on upstream behaviour it does not own. Each such behaviour is a row
in the contract ledger. The upstream merge walks these rows ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)). A row that
changes either gets an AT adaptation or an issue.

**Acceptance criteria.**
1. The ledger holds a row, with status, for each of: the EU cap `co2_budget` and its
   `relative`/`upper` semantics; `emissions_scope: CO2`; `co2_totals.csv` and the
   `industrial non-elec` residual; `determine_emission_sectors`; CO2 booked
   at `co2 atmosphere` via `efficiency{port}`, aviation at `bus2`; component names start
   with the region code; PyPSA-DE's `add_national_co2_budgets` not called; `co2_spatial`;
   `co2_network`; `co2_network_liquefaction` (on in AT; compression cost from the AT cost file
   until [F-TC-06](../FEATURE-MAP.md#f-tc-06)); `co2_sequestration_potential`,
   `regional_co2_sequestration_potential`, `co2_sequestration_cost`; `cc_fraction`;
   `biogas_upgrading_cc`; `HVC_environment_sequestration_fraction`; `costs.emission_prices`;
   refining as one `EU oil refining` Link; import credits on EU-named Links;
   the aviation scope of `energy_totals` (intra- and extra-EEA
   international aviation, [F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap)). [I]
2. The rows on the booking at `co2 atmosphere`, aviation included, and on the region code in
   component names are checked by a test on a synthetic network. [T]
3. The change of the EU cap (`co2_budget` → `relative`/`upper`, constraint `CO2Limit-upper`)
   is recorded in the ledger as `changed`, with the AT adaptation. [I]

**Benefit / effort.** Medium: an upstream merge cannot silently change the Austrian budget.
Medium: about 20 ledger rows and one synthetic test.

### F-CA-01-REQ-03 — Carbon features are toggleable and work across resolutions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CA-01](../FEATURE-MAP.md#f-ca-01)…[F-CA-08](../FEATURE-MAP.md#f-ca-08), [F-SC-01](../FEATURE-MAP.md#f-sc-01) |

**User story.** As an AGGM modeller, I want every carbon accounting feature to have its own
switch and to run at every resolution with myopic foresight, so that I can build
sensitivities without editing code.

**Description.**
Each AT carbon feature has an `enable` key as its first entry. Switching it off removes its
effect and nothing else. The features run at AT10 and AT35, at 365H and 3H, with myopic
foresight.

**Acceptance criteria.**
1. Each AT carbon block in `config.at.yaml` has a schema entry; the `enable` layout follows
   [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature). [T]
2. The automated tests of this file pass at AT10 and AT35. [T]

**Benefit / effort.** Low: convenience for sensitivity runs; default results do not change.
Low: follows the general toggle pattern.

### F-CA-01-REQ-04 — Tests check the intended scope, not a replica of the code

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE | MUST | [T] | [F-CA-01](../FEATURE-MAP.md#f-ca-01) |

**User story.** As an AGGM modeller, I want the CO2 budget tests to state the intended scope
independently of the code, so that a scope error makes them fail.

**Description.**
Tests compute the expected cap from the intended base and scope, not from the function under
test. Unit tests on a small synthetic network check how each kind of flow enters the
balance. Each test names the requirement it checks ([F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--every-t-requirement-maps-to-a-test-and-back)).

**Acceptance criteria.**
1. The budget test takes B from the UBA scenario table ([F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario)) and the scope of E
   from the documented table of [F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories), not from the code under test; it fails on
   the current code. [T]
2. A synthetic-network test checks the terms of E: scope tags, share keys, aviation at
   `bus2` and shipping at their share keys, urban central heat CHP CC, the agriculture term,
   the transfer T and the fallback slack. [T]
3. A test checks that the constraint carries the `GlobalConstraint-` prefix and receives a
   dual. [T]

**Benefit / effort.** Medium: a scope error in the national budget becomes visible; today's
test passes by construction. Medium: a synthetic network with every term of E.

## Functional Requirements

### F-CA-01-REQ-05 — National effort-sharing constraint per country and horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [M] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-05](../FEATURE-MAP.md#f-ca-05) |

**User story.** As an AGGM stakeholder (management), I want each country's effort-sharing
emissions to be capped per horizon by its effort-sharing budget, so that scenarios respect
the national targets where national law applies and leave ETS emissions to the EU cap.

**Description.**
For each country with a national budget and each horizon from 2030 the constraint is E − T − S ≤ B. E
is the country's effort-sharing emissions, booked at the atmosphere bus; B is its
effort-sharing budget ([F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) for Austria, [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) for the other countries);
T is the transfer of own ETS removals and S the fallback slack ([F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)). ETS
emissions (energy, industry and all aviation) are not in E; only the EU cap limits them.
Domestic shipping, like domestic aviation, enters E only through its share key
(default 0); international shipping and aviation never do. The same rule applies in every
country, Germany included.

**Acceptance criteria.**
1. Per horizon from 2030, E − T − S ≤ B holds for each budget country; B, E, T, S and the dual are in
   the solved network. [M]
2. E contains exactly the components and shares of the effort-sharing scope
   ([F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing)); an ETS component enters E only through a configured share
   ([F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping)). [T]
3. Shipping is outside E by default; domestic shipping enters only through the shipping
   share ([F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping)), in every country, Germany included. [T]
4. A country without a configured budget gets no national constraint. [T]
5. The constraint code references no PyPSA-DE correction links such as `EU renewable oil ->
   AT oil` or `EU methanol -> AT methanol`; `EU renewable oil` is a PyPSA-DE remnant that
   PyPSA-AT does not use, and any occurrence is a defect. [T]

**Benefit / effort.** High: the national constraint drives Austrian gas demand and
emissions. High: one constraint per country with T and S on top of the scope tags of
[F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing).

### F-CA-01-REQ-06 — Budget and emissions cover the same categories

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [I] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04) |

**User story.** As an AGGM modeller, I want the effort-sharing budget to contain only the
categories that the emission term also contains, so that the cap is neither looser nor
tighter than the emissions it limits.

**Description.**
B and E are built from one list of KliG sectors and CRF categories. Transport (without
aviation CO2), buildings, waste incineration and agriculture are in both. F-gases, landfill
and wastewater (waste without incineration) and fugitive emissions (1.B) are in neither.
Pipeline compressors (1.A.3.e.i) are part of energy and industry: outside E and B while the
share key s is 0, inside both through s. The non-ETS part of
energy and industry is in B only when its share key is above 0 ([F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping)). The
budget does not use the 1990 base, and refining is ETS, outside E and B.

B and E also count the same gases. E counts only CO2, so every sector value in B is reduced to its
CO2 part; agriculture is the exception, because its constant term covers all gases
([F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector)). The
same table governs the other countries ([F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries)).

**Acceptance criteria.**
1. A documented table states, per KliG sector (Anlage 1) and CRF category, whether it is in
   E, in B, in both or in neither; a category in only one of them fails a test. [T] [I]
2. When the industry-and-energy share is above 0, B contains the UBA value for energy and
   industry outside emissions trading (WAM 2025: 4.7 / 4.2 / 3.8 Mt CO2e in 2030 / 2040 / 2050,
   REP-0995 Table A2); when it is 0, B does not. [T]
3. Waste incineration enters B with its share of the UBA waste sector (UBA inventory, CRF
   1.A.1.a other fossil fuels). [I]
4. The table of criterion 1 also states the gases per sector: CO2 only in E and B, all greenhouse
   gases for agriculture. [T] [I]
5. The table of criterion 1 maps the KSG sectors, in which the UBA scenarios report their values
   (L12), to the KliG sectors. [I]

**Depends on.** Research check: the waste-incineration share of the UBA waste sector (CRF
1.A.1.a other fossil fuels) per scenario year, done before implementation.

**Benefit / effort.** High: a budget on a different scope than E caps Austrian emissions
too loosely or too tightly. Medium: one mapping table, a test and the
waste-incineration research check.

### F-CA-01-REQ-07 — 2025 is a calibrated base year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] [V] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04), [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-SF-05-REQ-02](synthetic-fuels.md#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the 2025 horizon to reproduce the
emissions Austria actually had, so that later horizons start from a real base and not from a
policy scenario.

**Description.**
2025 is a calibrated base year. No national effort-sharing constraint applies before 2030, in any country; the inventory of
the base year is a test value, not a limit. Transport and heat demand, the heating stock and the
operation of existing boilers are inputs in 2025, so the model can hardly reduce these emissions. A
limit would either change nothing or, in a cold weather year, be met only through the fallback
slack at its penalty price, which distorts the dispatch of the base year; it could also hide that one
sector is too high by reducing another. If 2025
emissions miss the inventory, that is a calibration finding for the emitting sector, not a
reason to re-tune B ([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)): a deviation goes to HT for buildings and to IN
for industry.

**Acceptance criteria.**
1. No horizon before 2030 has a national effort-sharing constraint, in any country; the 0.52 factor is
   gone. [T]
2. Austrian effort-sharing emissions and Austrian ETS emissions in 2025 are each compared with
   the inventory and match within the tolerance of [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check) (reference year: the latest final UBA inventory
   year, 2024 today); the effort-sharing scope is that of [F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories). The docstring of the test explains briefly
   why the inventory is a test value and not a constraint. [V] [I]
3. Austrian CO2 capture in 2025 is at most 0.5 Mt (the real value is the CCU
   use of about 0.25–0.35 Mt, urea and recovered beverage CO2, [F-SF-05-REQ-02](synthetic-fuels.md#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality)). CA owns this
   total; SF owns the CCU breakdown. [V]
4. Austrian cross-border CO2 pipeline flow in 2025 is zero ([F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit)). [M]
5. In 2025, capture into `co2 stored` per country is bounded by the statistical captured CO2
   of the latest available year, EU-wide, as a calibration bound; without a
   sink (no cross-border CO2 up to the last restricted year for CO2, [F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit); no Austrian storage,
   [F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria); no new CCU plants, [F-SF-05-REQ-01](synthetic-fuels.md#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones)) capture would otherwise collapse by
   topology and about 12 Mt of avoided Austrian emissions would move under the EU cap. [T] [V]

**Depends on.** Research check: statistical captured CO2 per country for the latest available
year, EU-wide (criterion 5), done before implementation.

**Benefit / effort.** High: later horizons start from real 2025 emissions and capture.
Medium: sourced
inventory values and a capture bound per country.

### F-CA-01-REQ-08 — Austrian effort-sharing budget from a UBA scenario

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), L4, L11, L12 |

**User story.** As an AGGM stakeholder (management), I want the Austrian effort-sharing
budget to follow a published UBA scenario that I can choose, so that results are tied to the
official national projections.

**Description.**
B for Austria in each horizon is the sum of the UBA scenario values of the effort-sharing
sectors that E covers ([F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories)), from a configured UBA scenario (WEM 2025 or WAM
2025, REP-0995 Annex 2). The table values cover all greenhouse gases. Except for agriculture,
each is multiplied by the CO2 share of its sector in the latest greenhouse gas inventory, because
E counts only CO2 ([F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories)). Explicit values per scenario are used as given. A horizon between two table
years is interpolated linearly. The values for 2040 and 2050 are not zero, so the remaining
effort-sharing emissions of the scenario are allowed. Only the sum enters the constraint;
sectoral ceilings are not needed. The scenario is a sensitivity; the default is WAM 2025. A
scenario may give B as explicit values per horizon instead; B = 0 in a horizon imposes
Austrian climate neutrality in that horizon. B
covers the non-ETS (effort-sharing) scope of the draft Klimagesetz. Sectoral governance stays
with RG.

**Acceptance criteria.**
1. B per horizon equals the sum of the configured scenario's values for the sectors in B
   ([F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories)), each except agriculture times its CO2 share (2024: transport 0.98, buildings
   0.93, Eurostat `env_air_gge`). Evidence with WAM 2025 and the share key at 0, before the CO2 share: Verkehr 15.0 / 6.4 /
   2.1, Gebäude 4.2 / 1.3 / 0.2, Landwirtschaft 7.1 / 6.9 / 6.3 Mt CO2e in 2030 / 2040 /
   2050 (REP-0995 Table A2), plus waste incineration as in [F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories) criterion 3. [T]
   [I]
2. The UBA Verkehr value contains domestic aviation CO2 (about 25 kt in 2023, REP-0995 Table
   7 footnote **) and domestic shipping (UBA inventory, CRF 1.A.3.d); B subtracts each while
   its share key is 0. [I]
3. A horizon between two table years gets the linear interpolation of its neighbours; a
   horizon outside the table range stops the workflow with an error. [T]
4. WEM 2025 and WAM 2025 can both be selected by configuration. [T]
5. The run reports B before the CO2 share next to the KliG Anlage 2 cap for 2030 (29.64 Mt CO2e, all
   effort-sharing gases, L11) and the gap between them. [I]
6. Explicit values per horizon can replace the UBA values by configuration, for example a
   neutrality path with B = 0 from 2040 or the indicative sector paths of a Klimafahrplan
   (KliG §8, due end of 2027). A test shows a run with B = 0 in one horizon. [T]
7. WAM 2025 is the default scenario. [T]

**Depends on.** Research check: Austrian domestic shipping CO2 (UBA inventory, CRF 1.A.3.d)
per scenario year, done before implementation.

**Benefit / effort.** High: B sets the Austrian emission path. Low: table values from
REP-0995, CO2 shares, interpolation and a scenario switch.

### F-CA-01-REQ-09 — ETS emissions under the EU cap

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU / AT | MUST | [T] [M] [I] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-03](../FEATURE-MAP.md#f-ca-03) |

**User story.** As an AGGM modeller, I want to know how the EU cap and the national
effort-sharing constraints act together, so that I can explain the CO2 prices that ETS and
effort-sharing emitters see.

**Description.**
ETS emissions are capped only by the EU cap; effort-sharing emissions are capped by the
national constraints and, together with all other emissions, by the EU cap. The EU cap
pathway is upstream configuration that the AT layer pins ([F-CA-01-REQ-02](#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger)). In myopic foresight
there is no banking: each horizon is capped on its own. The aviation in the EU cap comes from
`energy_totals`, whose "total international aviation" includes flights to non-EEA
destinations, while the EU ETS covers flights within the EEA.

The baseline pathway is that of PyPSA-DE, net CO2 of all modelled countries relative to 1990:

| | 2025 | 2030 | 2035 | 2040 | 2045 | 2050 |
|---|---|---|---|---|---|---|
| EU cap, % of 1990 CO2 emissions | 62.7 | 46.7 | 28.5 | 14.2 | 3.0 | −2.4 |

**Acceptance criteria.**
1. The documentation states the EU cap pathway, its source and derivation, and how a cap on CO2 alone
   relates to the EU 2040 target of −90 % net for all greenhouse gases (L5). [I]
2. Per horizon, the run reports the dual of the EU cap and of each national constraint, and
   the effective CO2 price for ETS and for effort-sharing emitters ([F-CA-03-REQ-02](#f-ca-03-req-02--co2-price-seen-by-consumers)). [M]
3. The EU cap pathway is a sensitivity by configuration. [T]
4. In the default configuration the EU cap of each horizon equals the table above. [T]

**Rationale and sources.** `config.de.yaml`, key `co2_budget`: derived from the EU targets minus non-CO2
gases and land use, after https://www.nature.com/articles/s41467-025-66682-z.

**Benefit / effort.** High: the EU cap drives gas use and capture in every country. Low:
documentation and reporting.

### F-CA-01-REQ-10 — Effort-sharing constraints for Germany and the other countries

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| DE / EU / CH | MUST | [T] [M] [I] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), L5, L6, L13, L14, L15 |

**User story.** As an AGGM modeller, I want every EU member state to follow its own
effort-sharing path, so that Austrian results are not skewed by a CO2 price wedge that only
Austria and Germany face.

**Description.**
Every EU member state in the model gets the effort-sharing constraint of [F-CA-01-REQ-05](#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon).
Germany reduces its effort-sharing emissions by 50 % against its 2005 level by 2030 (Reg. (EU)
2023/857 amending Reg. (EU) 2018/842, Annex I, L6), then linearly to net zero in 2045 (KSG
§3(2), L14). Each other member state reduces its effort-sharing emissions by 2030 by its own target
against its own 2005 level (ESR Annex I, L6), then linearly to −90 % against their own 1990 level by 2040
(Reg. (EU) 2026/667, L5); note the change of base year from 2005 to 1990. After 2040 their
path runs linearly from −90 % in 2040 to net zero in 2050 (climate neutrality by 2050,
Reg. (EU) 2021/1119 Art. 2(1), L15). Outside Austria, emissions of livestock and soils, F-gases and
landfill are excluded from E and B; agricultural machinery and heat are included. The 2005 and 1990 values are the EEA inventory emissions of exactly the
categories E covers in that country, so no emissions-trading split of 1990 is needed. Switzerland, a border
country of Austria outside the EU, gets an effort-sharing-like constraint for buildings and
transport: −82 % and −57 % against 1990 by 2040 and net zero by 2050 (KlG Art. 4(1), L13),
linear in between; Swiss industry stays
under the EU cap. The other non-EU countries (NO, GB and the Western Balkans) get no national
constraint.

**Acceptance criteria.**
1. Every EU member state in the model has an effort-sharing constraint in every horizon from
   2030; a test fails if one is missing. [T]
2. For member states other than Austria and Germany: B in 2030 is (1 − the state's ESR Annex I target) × their own 2005
   emissions on the categories of E, B in 2040 is 0.1 × their own 1990 emissions on the same scope,
   linear in between, and linear from the 2040 value to 0 in 2050; the 2005 and 1990 values
   per country come from the EEA greenhouse gas inventory data. [T] [I]
3. Germany's B is 0.5 × its 2005 emissions on the categories of E in 2030, linear to 0 in 2045, and 0
   afterwards. [T] [I]
4. E and B cover the same categories and gases in every country ([F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories)); outside Austria,
   emissions of livestock and soils, F-gases and landfill are in neither, while agricultural
   machinery and heat are in both. [T]
5. No country has a national constraint before 2030 ([F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year)). [T]
6. Switzerland has one constraint on its buildings and transport emissions with B in 2040 equal
   to 0.18 × its 1990 buildings emissions plus 0.43 × its 1990 transport emissions, linear to 0
   in 2050 (KlG Art. 4(1)); horizons before 2040 have no Swiss constraint, and Swiss industry
   enters only the EU cap.
   The other non-EU countries have no national
   constraint; their emissions are reported. [T]
7. Per country and horizon, the run reports B, E, T, S and the dual, and whether the EU cap
   still binds. B and E are also reported as a percentage of the country's 1990 inventory
   emissions of the categories its E covers, the one basis for comparing countries, Austria
   included. [M]
8. A comparison run with national constraints for Austria and Germany only shows how the
   effective CO2 price gap between Austria and its neighbours and the Austrian electricity and
   biomass imports change; the result is documented. [M]

**Depends on.** Research check: Swiss 1990 buildings and transport emissions from the Swiss
greenhouse gas inventory (FOEN), and the Austrian 1990 emissions of the categories in E
(UBA inventory), done before implementation.

**Benefit / effort.** High: removes the CO2 price wedge of caps on Austria and Germany only,
which moves Austrian imports. High: sourced 1990 and 2005 values on the effort-sharing scope
for every member state, Swiss values and a comparison run.

### F-CA-01-REQ-11 — Transfer of own ETS removals to the effort-sharing balance

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [M] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), L11, L16 |

**User story.** As an AGGM modeller, I want a country to cover effort-sharing emissions above
its budget with its own negative ETS emissions, so that the model shows how much of a national
target rests on removals that the ETS would otherwise count, and what that transfer is worth.

**Description.**
negative_ETS of a country counts every net-negative flow at `co2 atmosphere` of an ETS-tagged
component of that country ([F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing)), taken by the sign of the port: BECCS and other
biogenic capture, and DAC. The CO2 uptake of biofuel production without capture is not stored
and does not count. Captured fossil and process CO2 does not count either: capture already
lowers the emission of its plant under the EU cap, and every tonne is counted once. negative_ETS is a gross sum of
removals, not netted against the country's positive ETS emissions. Urban central waste CHP CC
and urban central solid biomass CHP CC are tagged effort sharing: they count in E and never in
negative_ETS ([F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance)). Only removals whose CO2 is stored count: T is at most the country's flow
from `co2 stored` into `co2 sequestered`. CCU (Sabatier, methanol,
e-fuels) does not count, because the EU CRCF does not count CO2 in fuels as a permanent
removal (L16).

A country may transfer part of its own removals to its effort-sharing balance, in the way Art. 6 of Reg. (EU) 2018/842 lets a member state use ETS allowances for the
effort-sharing target. The transfer covers hard-to-abate effort-sharing emissions after 2040,
when B is small. The transfer T ≥ 0 per country and horizon enters only the national
constraint, E − T − S ≤ B ([F-CA-01-REQ-05](#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon)), and replaces the priced certificate purchase. T
is limited by the country's own removals, T ≤ negative_ETS; a country cannot buy removals
from another country, and there is no volume limit beyond that bound. A country with net
positive ETS emissions may therefore also transfer. T and S are variables of the constraint,
not PyPSA components.

The EU cap ([F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap)) is the only cap on ETS emissions. It is one constraint for all
countries and sectors, ETS and effort sharing together, and it does not contain T:
Σ all positive emissions − Σ all negative emissions + other emissions ≤ cap. Every tonne is
counted once, at the atmosphere bus, with its physical sign. T moves no CO2: it only
changes how the national effort-sharing balance counts a removal that the EU cap has already
counted. Therefore T has no influence on the EU cap, and the EU cap has no influence on T.

There is no exogenous certificate price and no cost term for T in the objective. Because T
is free and does not touch the EU cap, the optimiser uses T up to negative_ETS whenever the
national constraint would otherwise bind; the value of a transferred tonne is the dual of
the bound T ≤ negative_ETS. All terms are linear; no integer variable is needed.
A fallback slack S ≥ 0 with a prohibitive penalty price stays as a fallback: it is used only
if the constraint cannot be met otherwise. A non-zero S is the uncovered effort-sharing gap of
the horizon: the tonnes the country would have to cover with EU flexibilities or purchased
certificates (KliG §10, §11(3), L11).

Both bounds are linear: T is bounded by the gross removals and by the country's
flow from `co2 stored` into `co2 sequestered`. After solving, T is reported as
clip(E − B, 0, negative_ETS), because the optimiser's T is not unique where the national
constraint does not bind.

**Acceptance criteria.**
1. Each budget country has a transfer variable T ≥ 0 per horizon, and the constraint is
   E − T − S ≤ B ([F-CA-01-REQ-05](#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon)). [T]
2. T ≤ negative_ETS, the gross sum of the net-negative flows at `co2 atmosphere` of ETS-scope
   components of that country (BECCS and other biogenic capture, DAC;
   [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing)), and T is at most the country's flow from `co2 stored` into
   `co2 sequestered`. A test shows T = 0 for a country without removals or without storage,
   and T > 0 possible for a country with stored removals and a positive net ETS balance. [T]
3. Urban central waste CHP CC, urban central solid biomass CHP CC, captured fossil and
   process CO2 and the CO2 uptake of biofuel production without capture never enter
   negative_ETS, and CO2 used in CCU (Sabatier, methanol, e-fuels) never raises T. A test shows
   both. [T]
4. The EU cap constraint ([F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap)) sums all positive emissions, minus all negative
   emissions, plus other emissions, and contains no T variable. A test shows that, for the
   same physical flows, the cap balance is the same with T = 0 and with T > 0. [T]
5. T has no cost term in the objective. The dual of the bound T ≤ negative_ETS and the dual of
   E − T − S ≤ B are reported per country and horizon next to the EU cap dual ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)).
   The national price is not limited by the EU cap price. [T] [M]
6. T per country and horizon is reported as clip(E − B, 0, negative_ETS) from the solved
   network, and the statistics store holds it; reports show the share of B met by transferred
   removals and the balance E − T per country and horizon, the distance to climate
   neutrality. [T] [M]
7. The fallback slack S ≥ 0 per country and horizon has a configurable penalty price that
   exceeds any plausible marginal abatement cost; S is zero in every run that is feasible
   without it. S is reported per country and horizon as the uncovered effort-sharing gap, and a non-zero S raises a warning. [T]
   [M]

**Rationale and sources.** Art. 6 of Reg. (EU) 2018/842 is the legal analogue; the
permanence rule follows the EU CRCF (L16).

**Benefit / effort.** High: keeps the model feasible after 2040 without a fixed certificate
price. Medium: two variables, their bounds and the reporting.

### F-CA-01-REQ-12 — Agricultural emissions match the UBA agriculture sector

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-04](../FEATURE-MAP.md#f-ca-04), L11, L12 |

**User story.** As an AGGM modeller, I want Austrian agricultural emissions to equal the UBA
agriculture sector, so that the budget includes agriculture although the model does not
represent livestock and soils.

**Description.**
Agriculture is agricultural machinery, agricultural heat and agriculture process emissions.
The model represents machinery and heat, but not livestock and soils (CH4, N2O). The
agriculture term closes the gap: per horizon it is the Landwirtschaft value of the configured
UBA scenario (WAM 2025: 7.1 / 6.9 / 6.3 Mt CO2e in 2030 / 2040 / 2050, REP-0995 Table A2)
minus the modelled machinery and heat emissions of 2025. It is computed once, before the
solve, and enters E as a constant of the national constraint. It is not a component at
`co2 atmosphere`: the EU cap is a CO2 cap whose budget is already reduced for non-CO2 gases.
A run can replace or scale the term.

**Acceptance criteria.**
1. Per horizon, the agriculture term equals the configured scenario's Landwirtschaft value
   minus the modelled agricultural machinery and heat emissions of 2025. [T]
2. In 2025, modelled agricultural machinery, agricultural heat and the agriculture term
   together equal the UBA agriculture sector value, within the tolerance of
   [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check). [V]
3. The term is a constant of the Austrian national constraint and counts in E; no component
   emits it to `co2 atmosphere`, so it is outside the EU atmosphere balance. [T]
4. Lower modelled machinery or heat emissions in a horizon lower E by the same amount; the
   term does not change with the solve. [T]
5. A run can scale or replace the term per horizon by configuration. [T]
6. Agricultural emissions are reported per horizon as one sector with its three parts
   ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)). [T]

**Benefit / effort.** Medium: closes the agriculture gap of the effort-sharing balance. Low:
one emitting component per horizon.

### F-CA-02-REQ-01 — Geological CO2 storage in Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CA-02](../FEATURE-MAP.md#f-ca-02), [F-CC-03-REQ-05](co2-infrastructure.md#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped), L1, L2 |

**User story.** As an AGGM stakeholder (management), I want geological CO2 storage in Austria
to open in 2032 within the annual cap of the draft CCS law, with the ban as a sensitivity, so
that scenarios reflect the expected law and can test the ban.

**Description.**
By default geological CO2 storage in Austria is allowed from CC's first year
([F-CC-03-REQ-05](co2-infrastructure.md#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped), default 2032). The baseline thereby anticipates the
Kohlenstoffdioxid-Speicherungsgesetz (KSp-G) bill (L2), which is not yet passed; the ban in
force (L1) is the sensitivity with the toggle off. Austrian geological CO2 injection per year
is capped by the national annual cap of the bill, §19(6) (L2): 3 Mt/a until 2029-12-31 and
7 Mt/a from 2030-01-01 to 2034-12-31. The start year is inclusive
([F-RG-08-REQ-04](regulatory-constraints.md#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)), so the model applies 7 Mt/a from horizon 2030 and 3 Mt/a before; the bill sets no value after 2034 (§19(7) evaluates
the cap by 2033-06-30), so 7 Mt/a after 2034 is a conservative continuation. With the default
first year the cap of the first storage horizon, 2035, is 7 Mt/a. Years and values are
configuration. The cap is an absolute tonnage, not a share of emissions. Austrian storage
potentials come from CC ([F-CC-03-REQ-02](co2-infrastructure.md#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file)).

**Acceptance criteria.**
1. With the default configuration, Austrian `co2 sequestered` stores can take CO2 from the
   first horizon at or after the first year and in no horizon before it. [T]
2. Austrian injection per horizon year is at most the configured annual cap: by default 3 Mt
   in horizons before 2030 and 7 Mt from horizon 2030 (L2). [T]
3. The cap years and values are configuration values; no share-of-emissions cap exists. [T]
4. With the toggle off, no Austrian `co2 sequestered` store can take CO2 in any horizon. [T]

**Depends on.** [F-CC-03-REQ-05](co2-infrastructure.md#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped).

**Benefit / effort.** High: the storage permission decides whether capture is worth building in
Austria and bounds the transfer T. Low: upstream toggle plus an annual cap.

### F-CA-02-REQ-02 — CDR options outside Austria

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [I] | [F-CA-02](../FEATURE-MAP.md#f-ca-02), [F-TC-13](../FEATURE-MAP.md#f-tc-13), [F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu) |

**User story.** As an AGGM modeller, I want the CDR options to be sourced, so that removals in
the model rest on stated technology data.

**Description.**
CDR options (DAC, BECCS) follow upstream technology data. CA owns DAC entirely: its technology
data provenance, its first-appearance year and its booking; SF's carbon-flow table
([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) shows it as CA's technology. Storage potentials and
injection limits abroad belong to CC ([F-CC-03-REQ-07](co2-infrastructure.md#f-cc-03-req-07--potentials-abroad-are-offshore-unless-a-pcipmi-project-validates-an-onshore-site)); storage costs belong to TC.

**Acceptance criteria.**
1. A review of the CDR options is done. [I]
2. CA supplies the DAC year for the first-appearance list of [F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source): 2030. [I]

**Depends on.** Research check: a source for the DAC first year 2030, done before implementation.

**Benefit / effort.** Low: the default values stay; they become sourced sensitivities. Low:
configuration and sources.

### F-CA-03-REQ-01 — CO2 prices per horizon and their interplay with caps

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU / AT | MUST | [T] [I] [M] | [F-CA-03](../FEATURE-MAP.md#f-ca-03), [F-CA-05](../FEATURE-MAP.md#f-ca-05), L5, L7 |

**User story.** As an AGGM modeller, I want to set the CO2 price per horizon and see how it
adds to the duals of the caps, so that I can run price-driven and cap-driven scenarios
without counting the price twice.

**Description.**
The baseline is driven by caps only: the EU cap and the national effort-sharing constraints.
The CO2 price of a scope is the dual of its caps. An exogenous CO2 price per horizon and the
ETS2 price marker are scenario levers, off by default; where a lever is on, its price adds to
the duals of the active caps. The ETS2 start year is a parameter (default 2028, L5). Upstream
offers one EU-wide price on the atmosphere store; a price per scope needs [F-CA-05](../FEATURE-MAP.md#f-ca-05).

**Acceptance criteria.**
1. In the baseline no exogenous CO2 price and no ETS2 price is active. An exogenous CO2
   price per horizon can be set by configuration; the values offered come from the pinned
   TYNDP edition. [T] [I]
2. The run reports the effective CO2 price per scope and horizon: the sum of the duals of the
   active caps and of every active exogenous price. In the baseline it equals the duals. [T]
3. The ETS2 start year is configurable, default 2028 (L5). [T]
4. Prices per scope (ETS, ETS2, effort sharing) can be set, using the tags of
   [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing). [T]
5. The 2025 effective price is compared with real prices (EU ETS 60–84 €/t; NEHG
   55 €/t, L7) within the tolerance of [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check). [M]
6. The fallback penalty price of [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) is set per horizon in the same price
   configuration. [T]

**Depends on.** Research check: the CO2 price values per horizon of the pinned TYNDP edition, done before
implementation. Research check: the NEHG fixed price for 2026 (L7; secondary sources differ),
done before implementation.

**Benefit / effort.** High: the CO2 price is the strongest driver of gas demand. Medium: price
input per scope with sourced TYNDP values.

### F-CA-03-REQ-02 — CO2 price seen by consumers

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [M] | [F-CA-03](../FEATURE-MAP.md#f-ca-03), [F-CA-05](../FEATURE-MAP.md#f-ca-05) |

**User story.** As an AGGM stakeholder (management), I want to read the CO2 cost per MWh of
gas per scope and consumer group, so that I can explain how carbon pricing drives gas demand.

**Description.**
ETS emitters see the exogenous price and the EU cap dual. Effort-sharing emitters see in
addition the national dual, which the transfer T of [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) does not tie to the EU cap
dual, and from its start year the ETS2 price. Per horizon, scope and consumer
group (households and services, industry, power and district heat, transport), the CO2 cost
per MWh of methane is reported.

**Acceptance criteria.**
1. Per horizon, the effective CO2 price for Austrian ETS and effort-sharing emissions is
   reported with its parts. [M]
2. Per horizon, scope and consumer group, the CO2 cost per MWh of methane burned is
   reported. [M]

**Benefit / effort.** Low: reporting that explains the gas consumer price. Low: derived from
duals and flows.

### F-CA-04-REQ-01 — Comparison with the UBA inventory and scenarios

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] [I] [V] | [F-CA-04](../FEATURE-MAP.md#f-ca-04), [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM stakeholder (ÖNIP), I want modelled Austrian ETS and effort-sharing
emissions compared separately with the UBA reports, per sector and Bundesland, so that I can
trust the emission paths behind the gas scenarios.

**Description.**
Modelled Austrian energy-related and process CO2 (CRF 1 and 2, no LULUCF) is compared with the
UBA inventory at national level (required) and per Bundesland (recommended); a NUTS3
comparison is optional. ETS and effort-sharing emissions are compared separately. Categories
the model cannot represent are excluded on both sides ([F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories)). F-gases, landfill and
LULUCF are not modelled and appear as exogenous context. The procedure and tolerances belong
to VC.

**Acceptance criteria.**
1. National CO2 per KliG sector is compared with the reference inventory for the base year,
   separately for ETS and effort sharing; the reference year follows
   [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check). [V]
2. Per Bundesland, CO2 is compared with UBA *THG-Emissionen der Bundesländer* (recommended).
   [V]
3. Per NUTS3, a comparison may be added when a disaggregation exists. [V]
4. Excluded categories are listed with their values on both sides. [I]
5. F-gases, landfill and LULUCF appear as exogenous context with their source, not as model
   results. [I]
6. Fugitive methane is reported as an estimate: modelled Austrian gas throughput times a
   configurable factor, not counted in E (counting it is a candidate). [M]
7. Later horizons are reported per KliG sector next to the configured UBA scenario (REP-0995,
   WEM or WAM 2025); no deviation fails. [V]

**Depends on.** Research check: a sourced fugitive-methane factor per unit of Austrian gas
throughput (UBA inventory, CRF 1.B.2.b), done before implementation.

**Benefit / effort.** Medium: makes the validation of Austrian emissions possible. Medium:
inventory data per sector and Bundesland.

### F-CA-05-REQ-01 — Every emission has a scope: ETS or effort sharing

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [I] | [F-CA-05](../FEATURE-MAP.md#f-ca-05), L4, L5, L6, L7, L11 |

**User story.** As an AGGM stakeholder (management), I want every emission tagged with its EU
regime, so that ETS and effort-sharing emissions are capped, priced and reported the way the
law does.

**Description.**
Each emitting component of a budget country carries one scope: ETS or effort sharing (ESR).
The mapping follows KliG Anlage 1 for Austria and the ESR scope for the other member states:
energy conversion, industry and all aviation are ETS; transport (without aviation), buildings,
agriculture and waste incineration are effort sharing. ETS2 (from 2028, L5) is a price marker
only, off by default: an exogenous EU-wide price on fuels for buildings and road transport, on top of the
national dual, without an own cap; these emissions stay in the effort-sharing scope. The tags drive the national constraint: only effort-sharing emissions count.

**Acceptance criteria.**
1. Every component with a port on `co2 atmosphere` in a budget country has exactly one scope
   from a documented mapping to KliG Anlage 1 and CRF categories. [T] [I]
2. Components in ETS2 scope (fuels for buildings and road transport) are marked from the ETS2
   start year and, where the ETS2 price lever is on, pay it on top of the national dual; no ETS2 cap
   exists ([F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)). [T]
3. Austrian effort-sharing emissions can be compared with the ESR target of −48 % against
   2005 (L6; UBA 2005: 57.6 Mt CO2e, REP-0995 Table 7) and with the KliG Anlage 2 caps
   (L11). [I]

**Benefit / effort.** High: the scope tags decide which emissions the national constraint
caps. High: a scope for every component, mapped to KliG Anlage 1 and CRF categories.

### F-CA-05-REQ-02 — Effort-sharing shares of energy, industry, domestic aviation and domestic shipping

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] | [F-CA-05](../FEATURE-MAP.md#f-ca-05), L11, L12 |

**User story.** As an AGGM modeller, I want to set which share of energy, industry, domestic
aviation and domestic shipping emissions counts as effort sharing, so that I can test small
non-ETS sites and domestic flights without changing the default.

**Description.**
By default all energy and industry emissions are ETS, although small sites are outside the
ETS in reality (UBA: 5.5 Mt CO2e outside emissions trading in 2023, REP-0995 Table 7). A
scenario key sets the share of energy and industry emissions (the whole KliG sector *Energie
und Industrie*) that counts in E; default 0. The default is 0 because a share would let the
model decarbonise any sector, technology or region in effort sharing, while in reality the
non-ETS sites are a fixed mosaic of sectors and regions. A separate key sets the share of
domestic aviation in E, applied to domestic aviation as implemented today (domestic factor
from `energy_totals`); default 0, because aviation CO2 is ETS (KliG Anlage 1: 1.A.3.a
without CO2). A third key sets the share of domestic shipping in E, default 0. Every share
lies between 0 and 1. With s above 0, the urban central CHP CC flows of [F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) are
not counted twice ([F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) criterion 3).

**Acceptance criteria.**
1. Three keys exist, each defaulting to 0. [T]
2. With an industry-and-energy share s above 0, E contains s times the gross emissions of
   the country's energy and industry components, before capture; capture does not lower this
   term ([F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance)). [T]
3. With an aviation share a above 0, E contains a times the domestic aviation emissions. [T]
4. With a shipping share n above 0, E contains n times the domestic shipping emissions, and
   B contains the same share ([F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) criterion 2). [T]
5. Each share lies between 0 and 1; another value stops the workflow when the configuration
   is read. [T]

**Benefit / effort.** Medium: sensitivities for non-ETS industry, domestic aviation and
domestic shipping. Low: three keys with default 0.

### F-CA-06-REQ-01 — One booking rule for every emission and removal

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-CA-01](../FEATURE-MAP.md#f-ca-01), [F-CA-05](../FEATURE-MAP.md#f-ca-05), [F-GG-07-REQ-01](gasgrid.md#f-gg-07-req-01--compression-energy), [F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits) |

**User story.** As an AGGM modeller, I want every flow into or out of the atmosphere to be
booked once, at the Austrian component where it happens, with its scope, so that new
technologies enter the balance without a special rule.

**Description.**
An emission or removal is booked where CO2 enters or leaves the atmosphere bus, at the
component that causes it, in the country of that component. Each component carries one scope,
ETS or effort sharing ([F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing)), which decides whether its flow enters E. This holds for
combustion, process emissions, waste and plastics incineration, gas-driven compression and any
future technology. Fossil and biogenic shares of waste come from RE ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)); CA owns
the booking rule. Waste incineration is effort sharing (KliG
Anlage 1, Abfallwirtschaft).

**Acceptance criteria.**
1. Every Austrian component with a port on `co2 atmosphere` has a scope and enters either E or
   the ETS balance, with the sign of its port; a test fails if one is missing (completeness). [T]
2. Gas burned for gas-driven compression at Austrian buses is booked as Austrian emission in
   ETS scope (KliG Anlage 1: 1.A.3.e.i in *Energie und Industrie*; GG [F-GG-07-REQ-01](gasgrid.md#f-gg-07-req-01--compression-energy)). [T]
3. Waste-to-energy and plastics incineration (waste CHP, HVC to air) count their fossil share
   in E, with the share from RE ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits), criterion 2). [T]
4. CO2 that leaves through the synthetic sink ([F-CC-02-REQ-02](co2-infrastructure.md#f-cc-02-req-02--where-no-co2-pipeline-can-be-built-yet-captured-co2-leaves-through-a-regional-synthetic-sink)) is booked as an ETS emission,
   because the regional `co2 stored` bus mixes the CO2 of all plants. Its origin is only reported. It
   is never storage and never part of the transfer T. [T]

**Benefit / effort.** High: every tonne counted once is the basis of all carbon results.
Medium: a completeness test and the compression and waste rules.

### F-CA-06-REQ-02 — Biogenic fuels, BECCS, DAC and CCU in the effort-sharing balance

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-BM-01](../FEATURE-MAP.md#f-bm-01), L12 |

**User story.** As an AGGM stakeholder (ÖNIP), I want biogenic fuels, capture and removals to
enter the effort-sharing balance by a stated rule, so that I can see how much of the
effort-sharing target rests on biomethane and capture.

**Description.**
Booking stays at the atmosphere bus. For E, three rules apply:

1. The CO2 uptake of Austrian biofuel production (biogas to gas, BioSNG, bioliquids) is an
   energy and industry flow. It is booked in the ETS balance and does not lower E; it reaches
   the effort-sharing balance only where its CO2 is captured and stored, through the transfer T ([F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)).
2. Capture does not lower E, because CCS and CCU are accounted in energy and industry inside
   the ETS (UBA emission report).
3. The exceptions are CC plants that supply urban central heat (urban central waste CHP CC,
   urban central solid biomass CHP CC). Their heat serves the buildings sector, so their
   flows count in E. DAC and all other capture stay outside E.

These rules have side effects:

- Biofuels burned in effort-sharing sectors (transport, buildings) count like fossil fuels in
  E unless the zero-rating sensitivity is on.
- UBA WAM 2025 counts 0.5 Mt CO2e of CCS in the effort sharing in 2030 (REP-0995 p. 43),
  while the model counts capture only at urban central heat plants.

**Acceptance criteria.**
1. The uptake at `co2 atmosphere` of Austrian biofuel production links is booked in the ETS
   balance and does not enter E; flows into `co2 stored` do not either. [T]
2. Urban central waste CHP CC and urban central solid biomass CHP CC count in E with their
   atmosphere flows; no other capture lowers E. [T]
3. When the industry-and-energy share is above 0 ([F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping)), no flow of these CHP CC
   plants counts twice in E. [T]
4. Per horizon, removals and credits are reported per technology and per scope. [M]
5. A sensitivity zero-rates biofuels and biomethane at combustion in effort-sharing sectors;
   the EU balance is the same with and without it. [T]

**Benefit / effort.** High: biomethane and BECCS are central to AGGM's renewable-gas
questions. Medium: three booking rules and a sensitivity.

### F-CA-06-REQ-03 — Imported and exported e-fuels

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-SF-02](../FEATURE-MAP.md#f-sf-02) |

**User story.** As an AGGM modeller, I want a stated default and a sensitivity for how
imported and exported e-fuels count in the Austrian budget, so that I can show how much the
rule matters.

**Description.**
By default, Austrian combustion of oil and methanol from the pooled EU buses counts at full
fossil intensity, also for the imported RFNBO share; the import credit stays on the EU-named
import Links. Austrian bio- and e-fuels sold into the pooled buses keep their credit at
production. A sensitivity zero-rates imported RFNBO by its share of the pooled supply.

**Acceptance criteria.**
1. By default, Austrian combustion of oil and methanol from the pooled EU buses counts in E at
   full fossil intensity, the imported RFNBO share included. [T]
2. A sensitivity zero-rates Austrian combustion of imported RFNBO by the import share of the
   pooled bus per horizon. [T]
3. The run reports the Austrian CO2 counted from imported e-fuels per horizon. [M]

**Depends on.** Research check: whether the ETS zero-rates RFNBO at combustion (L9), done
before implementation.

**Benefit / effort.** Medium: imported e-fuels grow after 2040. Low: default rule plus one
sensitivity.

### F-CA-06-REQ-04 — Booking of pyrolysis carbon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [M] | [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-SF-03](../FEATURE-MAP.md#f-sf-03), [F-CA-06](../FEATURE-MAP.md#f-ca-06), [F-IN-03-REQ-01](industry.md#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply) |

**User story.** As an external researcher, I want the carbon of methane pyrolysis to be
booked by a stated rule, so that turquoise hydrogen does not hide emissions.

**Description.**
SF owns what happens to the carbon black ([F-SF-01-REQ-01](synthetic-fuels.md#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation)). Methane pyrolysis is off by default
([F-IN-03-REQ-01](industry.md#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply)). In the MVP, pyrolysis carbon keeps free, unbounded disposal: it leaves the
model without cost or bound and it is reported. A solid-carbon store with sourced cost and bound is a candidate. The use of
the carbon as a steel feedstock follows with the endogenous steel routes ([F-SF-03](../FEATURE-MAP.md#f-sf-03), [F-IN-04](../FEATURE-MAP.md#f-in-04)).

**Acceptance criteria.**
1. Pyrolysis carbon is reported per country and horizon as carbon disposed of without cost or
   bound ([F-SF-01-REQ-01](synthetic-fuels.md#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation) criterion 2). [M]

**Benefit / effort.** Low: pyrolysis is off by default and a niche pathway. Low: one
reported quantity.

### F-CA-07-REQ-01 — Cross-border CO2 transport: export, import and transit

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-CA-07](../FEATURE-MAP.md#f-ca-07), [F-CA-02](../FEATURE-MAP.md#f-ca-02), [F-CC-02-REQ-03](co2-infrastructure.md#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects), [F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner), L1 |

**User story.** As an AGGM stakeholder (management), I want CO2 to cross the Austrian border
only from a year the scenario allows, so that the model does not rely on CO2 pipelines that
do not exist.

**Description.**
Cross-border CO2 pipelines to and from Austria are possible only after the last
restricted year for CO2; up to it there is no CO2 export, import or transit. The ban covers storage, not
transport (L1), so transit through Austria is allowed once pipelines are allowed. The storage
toggle and the CCS-law cap ([F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria)) apply to storage in Austria only. Capacity, cost
and routing of CO2 pipelines belong to CC (§4.20); CA keeps the permission and the booking. A
bound on cross-border CO2 pipeline flow, including the zero flow of criterion 1, is a directed
row `A->B` of the corridor register with the CO2 carrier as `bus_carrier`
([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3). This flow bound is the only mechanism that closes the border; CC
sets no zero-capacity rule ([F-CC-02-REQ-03](co2-infrastructure.md#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects)). CC reports gross imports, exports and transit per
partner country ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) criterion 3).

**Acceptance criteria.**
1. Up to the last restricted year for CO2 (default 2035, [F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5), every cross-border CO2 pipeline at the Austrian border
   carries zero flow in both directions. [T]
2. After it, export, import and transit are allowed unless a sensitivity
   switches them off. [T]
3. CO2 imported into Austria may be stored in Austria only under [F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria). [T]

**Benefit / effort.** High: CO2 export changes Austrian capture and gas use. Low: the
shared key of the last restricted year and bound rows in the corridor register.

### F-CA-07-REQ-02 — Booking of imported, exported and transit CO2

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-CA-07](../FEATURE-MAP.md#f-ca-07), [F-CA-06](../FEATURE-MAP.md#f-ca-06), L8, L9 |

**User story.** As an external researcher, I want a stated rule for where imported, exported
and transit CO2 is booked, so that I can compare the Austrian balance with the ETS and the
inventory.

**Description.**
CO2 in pipelines is in no country's atmosphere balance. The country that captures it keeps
the credit for capture, DAC or BECCS. CO2 that Austria imports and turns into fuel (Sabatier,
methanol) is counted where the fuel is burned. CO2 in transit is counted nowhere. This rule
stays for the national budgets. The ETS and the inventory book CCU differently (L8, L9);
the difference is reported per horizon.

**Acceptance criteria.**
1. Flows on CO2 pipelines and on `co2 stored` buses do not enter any national budget. [T]
2. A tonne captured in one country and burned as e-fuel in another counts once in the EU
   balance: as avoided emission at the capturer and as emission where it is burned. [T]
3. Per horizon, the run reports the difference between the national booking of CCU and an
   ETS-style booking (L8); the CCU use by origin is SF's column ([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu) criterion 4).
   [M]

**Benefit / effort.** Medium: avoids double counting of traded CO2. Medium: booking rule plus
the ETS-style CCU difference.

### F-CA-08-REQ-01 — Emissions reporting

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-CA-08](../FEATURE-MAP.md#f-ca-08), [F-CA-04](../FEATURE-MAP.md#f-ca-04), [F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner), [F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu), [F-WF-16](../FEATURE-MAP.md#f-wf-16), §7.5 |

**User story.** As an AGGM modeller, I want the run to report Austrian emissions, removals,
transfers and CO2 flows per sector, scope, Bundesland and partner country, so that I can
explain the national constraint without rebuilding it from the network.

**Description.**
The statistics store holds the Austrian carbon balance per horizon. CA defines the booking
quantities; WF and §7.5 define the store. The carbon-flow table is one schema with one owner
per column: CC owns capture, pipeline flows and storage, and its full balance is the identity
of the table ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)); SF owns CCU use by origin and the carbon in synthetic fuels
([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)); CA adds the booking columns (credits, E, T, S). Each quantity appears once.

**Acceptance criteria.**
1. The store holds per horizon, for Austria: [T]
   - emissions per KliG sector and per scope (ETS, effort sharing);
   - industry emissions per sector and region, split into process and combustion emissions
     and into ETS and non-ETS (ESR) emissions, from IN's process emissions per sector
     ([F-IN-09-REQ-01](industry.md#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory));
   - the terms of the national constraint: E, B, the transfer T, the fallback slack S and its
     cost, and the agriculture term;
   - removals and credits per technology;
   - the physical columns of the same schema, read from their owners: capture, pipeline flows
     and storage ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)), CCU use by origin ([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)).
2. Per Bundesland (recommended) the same balance is available. [T]
3. The duals of the national constraints and of the EU cap are in the store. [T]
4. The carbon-sector costs, including fallback slack costs, can be derived from the store. [I]

**Benefit / effort.** Medium: the balance in the store is the input of the inventory
comparison of [F-CA-04-REQ-01](#f-ca-04-req-01--comparison-with-the-uba-inventory-and-scenarios). Medium: new store tables.

## Relevant related domains and requirements

| Item | Owner | CA role |
|---|---|---|
| Climate legislation register (KSG/KliG, Climate Law, ETS and ESR status) and sectoral governance | RG §4.15 ([F-RG-07-REQ-01](regulatory-constraints.md#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source)) | budgets, scope, prices and booking ([F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing)) |
| Fuel quotas and lifecycle intensity targets | RG §4.15 (candidates) | none: CA books combustion ([F-CA-06-REQ-01](#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal)) |
| CO2 transport and storage infrastructure: capacity, cost and routing of CO2 pipelines, storage sites, last restricted year for CO2 | CC §4.20 ([F-CC-02-REQ-03](co2-infrastructure.md#f-cc-02-req-03--up-to-the-last-restricted-year-co2-pipelines-abroad-exist-only-as-pcipmi-projects), [F-CC-02-REQ-04](co2-infrastructure.md#f-cc-02-req-04--after-the-last-restricted-year-the-co2-network-expands-freely-transit-included)) | permission and booking ([F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-07-REQ-02](#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2)) |
| Austrian storage potentials from a sourced site file; first year of Austrian storage when the toggle is on (default 2032) | CC §4.20 ([F-CC-03-REQ-02](co2-infrastructure.md#f-cc-03-req-02--austrian-storage-sites-come-from-a-sourced-site-file), [F-CC-03-REQ-05](co2-infrastructure.md#f-cc-03-req-05--austrian-storage-opens-at-a-configurable-first-year-and-is-capped)) | toggle and legal cap ([F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria)) |
| Capture, pipeline flows per partner and storage columns; the full CO2-chain balance as the identity of the carbon-flow table | CC §4.20 ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)) | booking columns ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)) |
| CCU use by origin and the carbon in synthetic fuels in the carbon-flow table | SF §4.13 ([F-SF-11-REQ-01](synthetic-fuels.md#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) | booking columns ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)); booking difference of CCU ([F-CA-07-REQ-02](#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2)) |
| 2025 CCU breakdown | SF §4.13 ([F-SF-05-REQ-02](synthetic-fuels.md#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality)) | 2025 capture total ([F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year)) |
| Use of pyrolysis carbon | SF §4.13 ([F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-SF-03](../FEATURE-MAP.md#f-sf-03)) | booking ([F-CA-06-REQ-04](#f-ca-06-req-04--booking-of-pyrolysis-carbon)) |
| Imported e-fuel share and price | SF §4.13 ([F-SF-02](../FEATURE-MAP.md#f-sf-02)) | booking ([F-CA-06-REQ-03](#f-ca-06-req-03--imported-and-exported-e-fuels)) |
| Fossil and biogenic shares of waste | RE §4.3 ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)) | booking rule ([F-CA-06-REQ-01](#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal)) |
| Gas-driven compression energy | GG §4.10 ([F-GG-07-REQ-01](gasgrid.md#f-gg-07-req-01--compression-energy)) | ETS booking ([F-CA-06-REQ-01](#f-ca-06-req-01--one-booking-rule-for-every-emission-and-removal)) |
| Biomass and biogas supply | BM §4.12 ([F-BM-01](../FEATURE-MAP.md#f-bm-01)) | biogenic booking ([F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance)) |
| First-appearance years per technology | TC §4.16 ([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)) | DAC year ([F-CA-02-REQ-02](#f-ca-02-req-02--cdr-options-outside-austria)) |
| Austrian process emissions per industry sector | IN §4.8 ([F-IN-09-REQ-01](industry.md#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) | split into process and combustion and into ETS and non-ETS per sector and region ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)) |
| Calibration of building and industry emissions | HT §4.7, IN §4.8 | 2025 deviations are filed there ([F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year)) |
| Validation procedure and tolerances; a failed check is never a reason to retune | VC §9 ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check), [F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)) | comparison quantities ([F-CA-04-REQ-01](#f-ca-04-req-01--comparison-with-the-uba-inventory-and-scenarios), [F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year), [F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)) |
| Bound rows of the corridor register | SC §4.18 ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)) | zero cross-border CO2 flow up to the last restricted year for CO2 ([F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit)) |
| One `enable` toggle per feature | WF §7 ([F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature)) | toggles of the carbon features ([F-CA-01-REQ-03](#f-ca-01-req-03--carbon-features-are-toggleable-and-work-across-resolutions)) |
| Myopic foresight only: another foresight fails before any job starts | WF §7 ([F-WF-04-REQ-01](workflow.md#f-wf-04-req-01--network-changes-at-the-latest-possible-hook) criterion 3) | none: carbon features are specified for myopic foresight |
| Statistics store | WF §7 ([F-WF-16](../FEATURE-MAP.md#f-wf-16), §7.5) | carbon quantities ([F-CA-08-REQ-01](#f-ca-08-req-01--emissions-reporting)) |
| Contract ledger and the upstream merge walk | EQ §11 ([F-EQ-05-REQ-01](engineering.md#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts)) | carbon ledger rows ([F-CA-01-REQ-02](#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger)) |
| A switched-off feature leaves no trace | EQ §11 ([F-EQ-12-REQ-01](engineering.md#f-eq-12-req-01--a-switched-off-feature-leaves-no-trace-in-the-network)) | none: covers the toggles of [F-CA-01-REQ-03](#f-ca-01-req-03--carbon-features-are-toggleable-and-work-across-resolutions) |
| Every test names the requirement it checks | EQ §11 ([F-EQ-01-REQ-04](engineering.md#f-eq-01-req-04--every-t-requirement-maps-to-a-test-and-back)) | none |
| Carbon-cycle coupling | MC §4.19 ([F-MC-03](../FEATURE-MAP.md#f-mc-03)) | none |

## Non-goals

- **A second emissions pathway or cap in RG.** Reason: RG registers the climate laws and their
  status ([F-RG-07-REQ-01](regulatory-constraints.md#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source)); CA owns budgets, scope, prices and booking.
- **Modelling non-CO2 gases** (CH4, N2O, F-gases) in the MVP. Reason: the model has no non-CO2 emitters.
  F-gases and landfill are outside E and B and appear as context in the inventory comparison;
  agriculture process emissions enter E as one constant ([F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector)).
- **Sectoral ceilings in the national constraint.** Reason: sectors only build the sum B; the
  KliG makes sector paths indicative (§8), and one total is enough. Sectoral governance stays
  with RG.
- **A national cap on ETS emissions.** Reason: the draft Klimagesetz covers the effort-sharing
  sectors only (§1(6), L4), so Austrian climate neutrality is defined on the effort-sharing
  balance; ETS emissions are capped only by the EU cap.
- **Modelling LULUCF in the MVP.** Reason: land-use sinks are not part of the energy system model; they
  appear as exogenous context. Carbon-cycle coupling is [F-MC-03](../FEATURE-MAP.md#f-mc-03).
- **Modelling EU ETS trading, banking and the market stability reserve.** Reason: prices come
  as input or as duals of caps per horizon ([F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)).
- **Embodied CO2 of imported electricity in the Austrian budget.** Reason: it is reported as
  context only if VC asks for it; booking stays where emissions occur.
- **Re-describing upstream carbon behaviour** that the layer inherits without change. Reason:
  it is pinned in the ledger ([F-CA-01-REQ-02](#f-ca-01-req-02--upstream-carbon-behaviour-is-pinned-in-the-contract-ledger)), not specified here.

## Known shortcomings

- **The EU cap counts all international aviation.** The cap includes intra- and extra-EEA
  international aviation from upstream `energy_totals`, unlike the EU ETS, so the emissions
  under the EU cap differ from the ETS scope by extra-EEA aviation ([F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap)).
  An intra-EEA option (see Candidates) would remove it.
- **The storage share of the transfer is approximated.** T is bounded by the country's flow
  from `co2 stored` into `co2 sequestered`, not by tracing each removed tonne, so CO2 a
  country exports for storage abroad does not raise its T ([F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)). Tracing
  stored CO2 per origin would remove it.
- **Switzerland is constrained from 2040 only.** KlG Art. 4 gives sector values for 2040 and
  2050; horizons before 2040 carry no Swiss constraint ([F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries)). A sourced Swiss path per
  horizon would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| EU cap with intra-EEA international aviation only (JRC-IDEES split), proposed upstream | [F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap) aviation scope | CA |
| Regional (Bundesland) CO2 budgets | PyPSA-AT feature list "regional CO2 budgets" (national budgets exist) | CA |
| Fugitive methane in the national budget | estimate reported in [F-CA-04-REQ-01](#f-ca-04-req-01--comparison-with-the-uba-inventory-and-scenarios) | CA |
| Cumulative national budgets and banking across horizons | ESR annual allocations; Klimafahrplan due end of 2027 | CA |
| Forestry (LULUCF) sink in effort sharing as a CO2 sink. The effort-sharing budget ([F-CA-01](../FEATURE-MAP.md#f-ca-01)) does not count LULUCF; in EU law LULUCF is a separate pillar with limited flexibility toward the Effort Sharing Regulation, and the Austrian forest sink needs a sourced path | Reg. (EU) 2018/841 (LULUCF) | CA |
| Booking of pyrolysis carbon in a solid-carbon store with sourced cost and bound, instead of the free disposal of the MVP ([F-CA-06-REQ-04](#f-ca-06-req-04--booking-of-pyrolysis-carbon)); the store itself is an SF candidate | — | CA / SF |
| Abatement of agricultural process emissions (CH4, N2O) and manure mitigation. The agriculture term is an input; manure is a biogas feedstock ([F-BM-01](../FEATURE-MAP.md#f-bm-01)) whose avoided methane the model cannot credit | — | CA / BM |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| L1. Bundesgesetz über das Verbot der geologischen Speicherung von Kohlenstoffdioxid, BGBl. I Nr. 144/2011, RIS Gesetzesnummer 20007616, Fassung vom 2026-10-07 | The CCS ban is in force. §2 bans the **exploration and geological storage** of CO2 in Austria; research projects below 100,000 t total are exempt. It does not regulate CO2 transport. [F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria), [F-CA-07-REQ-01](#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit) | 2026-10-07 |
| L2. Bundesministerium für Finanzen, *Bundesgesetz, mit dem das Bundesgesetz über das Verbot der geologischen Speicherung von Kohlenstoffdioxid aufgehoben und das Kohlenstoffdioxid-Speicherungsgesetz – KSp-G erlassen wird*: Ministerialentwurf 139/ME XXVIII. GP, GZ 2026-0.768.531, 2026-09-22, Gesetzestext (https://www.parlament.gv.at/dokument/XXVIII/ME/139/fname_1779478.pdf) and Erläuterungen (https://www.parlament.gv.at/dokument/XXVIII/ME/139/fname_1779480.pdf); Regierungsvorlage 800 d.B. XXVIII. GP, 2026-12-02 (https://www.parlament.gv.at/gegenstand/XXVIII/I/800), §19 unchanged | Art. 2 §19(6) "bundesweite Mengenobergrenze": annual geological CO2 storage at most 3 Mt until 2029-12-31 and 7 Mt from 2030-01-01 to 2034-12-31; §19(7) evaluation of the cap by 2033-06-30; no value after 2034. Erläuterungen to §19(5)–(9) (p. 15): 3 Mt equal about 4.2 % of the mean inventory emissions 2022–2024 (about 70 Mt CO2e); the law states no percentage (the press reported 5 %). Storage needs an exploration permit first; the Montanbehörde regulates; storage serves hard-to-abate residual emissions. [F-CA-02-REQ-01](#f-ca-02-req-01--geological-co2-storage-in-austria) | 2026-12-10 |
| L3. Klimaschutzgesetz (old KSG), RIS 20007500, last amended BGBl. I Nr. 58/2017, Fassung vom 2026-10-07 | The old KSG sets ceilings for 2008–2012 and 2013–2020 only. Introduction context | 2026-10-07 |
| L4. Klimagesetz – KliG, draft 137/ME XXVIII. GP, Gesetzestext (parlament.gv.at/gegenstand/XXVIII/ME/137); BMLUK, *Die Eckpunkte des neuen Klimagesetzes* | The climate law is a government bill (803 d.B., received by the Nationalrat on 2026-12-02, https://www.parlament.gv.at/gegenstand/XXVIII/I/803) after the consultation draft 137/ME; it is not yet passed. Its targets and measures cover only the sectors of Anlage 1 (§1(6)); the federal government commits to climate neutrality 2040 (§1(4)). A Klimafahrplan with **indicative** reduction paths per sector is proposed by 2027-09-30 and adopted by end of 2027 (§8). Binding are only the annual caps of Anlage 2. The old KSG is repealed when the KliG enters into force (§17). [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing) | 2026-10-08 |
| L5. Regulation (EU) 2026/667 of 11 March 2026, OJ 2026-03-18 (eur-lex.europa.eu/eli/reg/2026/667/oj) | EU climate law amended: −90 % net GHG by 2040 against 1990; ETS2 starts in 2028 instead of 2027. In force since 2026-04-07. [F-CA-01-REQ-09](#f-ca-01-req-09--ets-emissions-under-the-eu-cap), [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries), [F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing) | 2026-10-07 or 2026-10-08 |
| L6. Regulation (EU) 2023/857 of 19 April 2023 amending Regulation (EU) 2018/842, Annex I (ESR); European Commission, *Effort sharing 2021–2030: targets and flexibilities* (https://climate.ec.europa.eu/eu-action/effort-sharing-member-states-emission-targets/effort-sharing-2021-2030-targets-and-flexibilities_en) | ESR 2030 targets against 2005: Austria −48 %, Germany −50 %. [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing), Introduction | 2026-12-10 |
| L7. NEHG 2022 §10 and §1, RIS 20011818 | NEHG fixed price 55 €/t in 2025; the national system moves into EU ETS2 from 2028. The 2026 price is a research check ([F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps)). [F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing) | 2026-10-07 or 2026-10-08 |
| L8. Directive 2003/87/EC Art. 12(3b), inserted by Directive (EU) 2023/959; Delegated Regulation (EU) 2024/2620 | ETS: no allowances are due for CO2 that is stored under the CCS Directive or permanently chemically bound in a product; CO2 used in fuels does not qualify. [F-CA-07-REQ-02](#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2) | 2026-10-07 or 2026-10-08 |
| L9. Delegated Regulation (EU) 2023/1185 (recitals; eur-lex.europa.eu/eli/reg_del/2023/1185/oj) | RFNBO accounting counts captured CO2 from non-sustainable fuels as avoided emissions until 2035 (electricity) or 2040 (other uses). Zero-rating of RFNBO at combustion in the ETS is a research check ([F-CA-06-REQ-03](#f-ca-06-req-03--imported-and-exported-e-fuels)). [F-CA-07-REQ-02](#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2) | 2026-10-07 or 2026-10-08 |
| L10. BMLUK, 2026-01-21 | UBA inventory 2024: 66.6 Mt CO2e. Context | 2026-10-07 or 2026-10-08 |
| L11. KliG draft 137/ME, Gesetzestext, Anlage 1, Anlage 2, §10, §11 | KliG Anlage 1 sectors (CRT categories): 1 Energie und Industrie (**Nicht-Emissionshandel**): 1.A.1 without waste incineration, 1.A.2, 1.A.3.e.i, 1.B, 1.C, 2 (CO2, CH4, N2O); 2 Verkehr: 1.A.3.a **without CO2**, 1.A.3.b–d, 1.A.3.e.ii, 1.A.4.c.ii, 1.A.4.c.iii, 1.A.5; 3 Gebäude: 1.A.4.a, 1.A.4.b, 1.A.4.c.i; 4 Landwirtschaft: 3; 5 Abfallwirtschaft: 1.A.1.a other fossil fuels (waste incineration) and 5; 6 F-Gase; 7 Landnutzung: 4. Anlage 2: binding annual caps for national effort-sharing emissions in line with Reg. (EU) 2018/842: 40,632,856 / 37,883,600 / 35,134,344 / 32,385,088 / 29,635,832 t CO2e in 2026–2030. §11(3): an emergency programme may include the purchase of Klimaschutz-Zertifikate; §10: EU flexibilities are used where needed. [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario), [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance), [F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing), [F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping) | 2026-10-08 |
| L12. UBA REP-0995 (UBA scenarios 2025), Table 7 (pp. 46–47), Tables A1, A2 (pp. 90–91), p. 43 | Effort-sharing emissions (KSG sectors without emissions trading and without national aviation CO2) 57.6 Mt CO2e in 2005, 44.3 in 2023; WEM 2025: 38.6 / 26.8 / 19.3 in 2030 / 2040 / 2050; WAM 2025: 34.2 / 21.1 / 14.4 (31.7 / 18.6 / 11.9 including 2.5 Mt of non-modelled measures). Sector values in Annex 2. WAM assumes 0.5 Mt CO2e of CCS effective in the ESR in 2030 (p. 43). National aviation CO2 is about 25 kt (2023). [F-CA-01-REQ-06](#f-ca-01-req-06--budget-and-emissions-cover-the-same-categories), [F-CA-01-REQ-07](#f-ca-01-req-07--2025-is-a-calibrated-base-year), [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario), [F-CA-01-REQ-12](#f-ca-01-req-12--agricultural-emissions-match-the-uba-agriculture-sector), [F-CA-05-REQ-01](#f-ca-05-req-01--every-emission-has-a-scope-ets-or-effort-sharing), [F-CA-05-REQ-02](#f-ca-05-req-02--effort-sharing-shares-of-energy-industry-domestic-aviation-and-domestic-shipping), [F-CA-06-REQ-02](#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) | 2026-10-08 |
| L13. Bundesgesetz über die Ziele im Klimaschutz, die Innovation und die Stärkung der Energiesicherheit (KlG, SR 814.310) of 30 September 2022, AS 2023 655, Art. 4(1) (https://fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/oc/2023/655/de/pdf-a/fedlex-data-admin-ch-eli-oc-2023-655-de-pdf-a.pdf) | Switzerland (not in the EU ESR): the KlG (in force 2025-01-01) sets sector benchmark values (Richtwerte) against 1990, "mindestens": buildings −82 % (2040) and −100 % (2050), transport −57 % and −100 %, industry −50 % and −90 %. [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) | 2026-12-10 |
| L14. Bundes-Klimaschutzgesetz (KSG, Germany), §3(2) (https://www.gesetze-im-internet.de/ksg/__3.html) | Germany reaches net greenhouse gas neutrality by 2045. [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) | 2026-12-10 |
| L15. Regulation (EU) 2021/1119 (European Climate Law), Art. 2(1), consolidated version of 2026-04-07 (https://eur-lex.europa.eu/eli/reg/2021/1119/2026-04-07) | Union-wide climate neutrality (net zero) by 2050 at the latest; with L5, −90 % net in 2040. [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) | 2026-12-10 |
| L16. Regulation (EU) 2024/3012 establishing a Union certification framework for permanent carbon removals, carbon farming and carbon storage in products (CRCF) (https://eur-lex.europa.eu/eli/reg/2024/3012/oj) | Permanent removals are geological storage (DACCS, BioCCS) and biochar; CO2 used in fuels is no permanent removal. [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) | 2026-12-10 |
| Regulation (EU) 2018/842 (Effort Sharing Regulation), Art. 6 | ETS allowances usable for the effort-sharing target: model analogue of the transfer T. [F-CA-01-REQ-11](#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance) | — |
| TYNDP 2024 CO2 price assumptions | Default exogenous CO2 prices. [F-CA-03-REQ-01](#f-ca-03-req-01--co2-prices-per-horizon-and-their-interplay-with-caps) | — |
| UBA, *THG-Emissionen der Bundesländer* | Comparison per Bundesland. [F-CA-04-REQ-01](#f-ca-04-req-01--comparison-with-the-uba-inventory-and-scenarios) | — |
| EEA greenhouse gas inventory data | 2005 and 1990 effort-sharing emissions per member state. [F-CA-01-REQ-01](#f-ca-01-req-01--sourced-budget-values-and-documentation-that-matches-the-model), [F-CA-01-REQ-10](#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries) | — |
| Eurostat, *Greenhouse gas emissions by source sector* (`env_air_gge`), Austria 2024: transport (CRF 1.A.3) 19.07 Mt CO2 of 19.51 Mt CO2e; other combustion (CRF 1.A.4) 6.30 of 6.76; https://ec.europa.eu/eurostat/databrowser/view/env_air_gge/default/table | [F-CA-01-REQ-08](#f-ca-01-req-08--austrian-effort-sharing-budget-from-a-uba-scenario) | 2026-12-15 |
