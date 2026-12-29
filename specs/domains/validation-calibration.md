# §9 Validation and calibration

## Requirements index

| ID | Description |
|---|---|
| [F-VC-01-REQ-01](#f-vc-01-req-01--the-base-year-counts-as-credible-only-when-all-its-checks-pass-with-weather-year-2025) | The base year counts as credible only when all its checks pass with weather year 2025. |
| [F-VC-01-REQ-02](#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance) | Austrian base-year final energy per sector and carrier matches the energy balance. |
| [F-VC-02-REQ-01](#f-vc-02-req-01--one-table-lists-every-calibration-target) | One table lists every calibration target. |
| [F-VC-02-REQ-02](#f-vc-02-req-02--every-calibration-target-has-two-tests-exact-by-default) | Every calibration target has two tests, exact by default. |
| [F-VC-03-REQ-01](#f-vc-03-req-01--the-validation-report-is-always-kept-and-a-failure-flags-the-run) | The validation report is always kept and a failure flags the run. |
| [F-VC-03-REQ-02](#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why) | A check skips itself when the run cannot carry it, and says why. |
| [F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg) | Base-year validation runs on any weather year, at 3H and 1460seg. |
| [F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map) | The Austrian transmission grid of the base network matches APG and the ENTSO-E grid map. |
| [F-VC-03-REQ-05](#f-vc-03-req-05--osm-rated-capacity-and-tyndp-ntc-agree-per-austrian-border) | OSM rated capacity and TYNDP NTC agree per Austrian border and horizon, or the deviation is explained. |
| [F-VC-03-REQ-06](#f-vc-03-req-06--austrian-electricity-grid-losses-match-e-control-in-the-base-year) | Austrian electricity grid losses, transmission plus distribution, match E-Control in the base year. |
| [F-VC-05-REQ-01](#f-vc-05-req-01--reference-values-live-in-one-shared-test-module-with-their-sources) | Reference values live in one shared test module with their sources. |
| [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check) | Default tolerances per kind of check. |
| [F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information) | Parts are checked first; a total only where it adds information. |
| [F-VC-05-REQ-04](#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune) | A failed check is a finding, never a reason to retune. |
| [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined) | The tolerance of every sector check is fixed before results are examined. |
| [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control) | The 2025 biogas CHP fleet matches E-Control in capacity, production and full-load hours. |
| [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control) | The 2025 solid biomass CHP fleet matches the E-Control statistics in capacity, production and full-load hours. |
| [F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics) | The wet share of biomass outside Austria is checked against Eurostat. |
| [F-VC-05-REQ-09](#f-vc-05-req-09--the-2025-austrian-wind-and-pv-fleet-matches-e-control) | The 2025 Austrian wind and PV fleet matches the E-Control statistics in capacity and generation. |
| [F-VC-06-REQ-01](#f-vc-06-req-01--small-austrian-region-accuracy-is-checked-once-per-release-against-a-high-accuracy-solve) | Small Austrian region accuracy is checked once per release against a high-accuracy solve. |
| [F-VC-06-REQ-02](#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results) | 1460seg is accepted when three Austrian outputs stay within 5 % of the 3H run in every horizon. |
| [F-VC-07-REQ-01](#f-vc-07-req-01--base-year-electricity-trade-matches-e-control-in-total-and-per-neighbour) | Base-year electricity trade matches E-Control in total and per neighbour. |
| [F-VC-07-REQ-02](#f-vc-07-req-02--base-year-gas-flows-are-reported-next-to-entsog-per-border-point) | Base-year gas flows are reported next to ENTSOG per border point. |
| [F-VC-07-REQ-03](#f-vc-07-req-03--the-2025-austrian-methane-balance-is-reported-next-to-e-control) | The 2025 Austrian methane balance is reported line by line next to the E-Control statistics. |
| [F-VC-07-REQ-04](#f-vc-07-req-04--european-gas-supply-by-origin-is-reported-next-to-eurostat) | European gas production, LNG and pipeline imports per origin are reported next to Eurostat. |
| [F-VC-08-REQ-01](#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year) | Nothing expands in Austria in the base year. |
| [F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) | A counterfactual run decides whether the base-year rule outside Austria stays; afterwards only the countries that change Austrian results are checked. |
| [F-VC-09-REQ-01](#f-vc-09-req-01--future-austrian-electricity-demand-is-shown-against-projected-values) | Future Austrian electricity demand is shown against projected values. |
| [F-VC-09-REQ-02](#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans) | Future Austrian biomethane and solid biomass use are shown against Austrian plans. |
| [F-VC-09-REQ-03](#f-vc-09-req-03--future-austrian-methane-demand-and-transport-are-shown-against-önip-and-lfip) | Future Austrian methane demand and transport are shown against ÖNIP and LFiP. |
| [F-VC-10-REQ-01](#f-vc-10-req-01--every-country-specific-change-outside-austria-has-a-documented-reason) | Every country-specific change outside Austria has a documented reason. |
| [F-VC-12-REQ-01](#f-vc-12-req-01--the-configuration-settings-of-two-runs-can-be-compared) | The configuration settings of two runs can be compared. |

## Introduction

This domain sets the shared rules by which PyPSA-AT shows that its results are credible: what
validation and calibration mean, how the base year is treated, which tolerances apply, how
reference values and the validation report work, and which cross-domain checks and reports
exist. Every sector check stays in its sector domain; this domain lists them (calibration
targets), fixes their tolerances before results are examined
([F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)) and owns the checks and reports that span several domains, the
input checks of the grid and of the bioenergy fleet, and the list of checks that the CI run may relax.

Research checks before implementation:

- Research check: fill URL and retrieval date for the Main sources marked —, done before
  implementation.

## Non-functional Requirements

### F-VC-03-REQ-01 — The validation report is always kept and a failure flags the run

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-WF-06-REQ-01](workflow.md#f-wf-06-req-01--all_at-is-the-one-default-target), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an AGGM modeller, I want the validation report of every run to exist even
when checks fail, so that I can read every finding of a run instead of rerunning the tests.

**Description.** The validation report is the pytest HTML report as is, written into the
result folder by a workflow rule that takes the solved networks as input, so the checks run
again when the results change. A failed validation check or plausibility check does not stop
the workflow and does not delete the report; it marks the run as "validation failed" in a way
that the next steps and a reader can see. A failed exact check of an input passed through the
workflow (a configuration path that does not produce the expected input) stops the workflow,
because the run is then not the run that was configured. WF owns the target `all_at` and the
place of the report in the run outputs (§7.5); EQ owns the test layout.

**Acceptance criteria.**
1. After a run in which at least one validation check fails, the report exists in the result
   folder and lists the failed check. [T]
2. The same run carries a visible "validation failed" status, and the solved networks and the
   statistics store stay in place. [T]
3. A failed exact check of an input passed through stops the workflow with an error that names
   the check. [T]
4. Changing a solved network makes the workflow rebuild the report. [T]

**Rationale and sources.** A finding is a result, not a reason to retune the model
([F-VC-05-REQ-04](#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)).

**Benefit / effort.** Medium: every run can be validated from its own report. Low: one rule and
the exit handling of the test call.

### F-VC-03-REQ-02 — A check skips itself when the run cannot carry it, and says why

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-WF-12](../FEATURE-MAP.md#f-wf-12) |

**User story.** As an AGGM modeller, I want CI to reuse the validation checks where it can and
to show plainly which checks it could not run, so that a green CI run is not mistaken for a
validated model.

**Description.** The same checks run on every result: the slim CI test run, the regular runs on
`main`. Each check decides itself whether the run can carry it (time
resolution, modelled period, enabled features, weather year) and skips with a stated reason
when it cannot. No separate marker splits CI checks from full-run checks. CI may stay a slim
integration test with minimal quality criteria; the regular runs catch the remaining
validation failures. VC lists the checks that the CI run may relax for its reduced test
configuration; WF switches the relaxation on through its explicit CI parameter
([F-WF-12](../FEATURE-MAP.md#f-wf-12)).

**Acceptance criteria.**
1. Every validation check that needs a property of the run states that property in its skip
   condition. [I]
2. A skipped check appears in the report as skipped, with the reason. [T]
3. On the CI test run every check either runs or skips with a reason; none fails because the run
   is too short or too coarse. [T]
4. One list in the shared module of [F-VC-05-REQ-01](#f-vc-05-req-01--reference-values-live-in-one-shared-test-module-with-their-sources) names every check the CI run may relax and
   how; no other check is relaxed in CI. [I]

**Benefit / effort.** Low: transparent CI coverage, no effect on results. Low: skip reasons on
existing checks.

### F-VC-03-REQ-03 — Base-year validation runs on any weather year, at 3H and 1460seg

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-SN-03](../FEATURE-MAP.md#f-sn-03), [F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles), [F-SP-05](../FEATURE-MAP.md#f-sp-05) |

**User story.** As an AGGM modeller, I want to run the base year with any weather year and at
the resolutions used for validation and regular runs and still get the checks that make sense for
it, so that weather-year sensitivities and regular runs are validated as far as possible.

**Description.** The base year may run with any weather year that has a cutout. Checks that do
not depend on the weather (installed capacities, base-year fleet, base-year expansion rule of
[F-VC-08](../FEATURE-MAP.md#f-vc-08)) apply to every weather year. Generation is compared through full-load hours and
shares; weather-driven technologies are compared with the statistic of the weather year where it
exists. Absolute weather-dependent quantities (cross-border trade, final energy, emissions) are
compared strictly only with weather year 2025, and with weather year 2025 every check uses the
tighter tolerance of [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check). The weather year is SP's ([F-SP-05](../FEATURE-MAP.md#f-sp-05)); the 2025 cutout is a
registered dataset of DA ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)).

Dispatch also depends on the time resolution: at a coarse resolution dispatch is smeared over
long time steps (gas plants may not run at all at 365H). The base year is validated at 3H and at
`1460seg` with the default clustering ([F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles)). Both resolutions are expected to give the
same results in principle and use the same checks and tolerances. At a coarser resolution every
dispatch-dependent check (full-load hours, generation, trade, final energy, emissions) skips with
the reason "resolution" ([F-VC-03-REQ-02](#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why)); checks that do not depend on dispatch run at any
resolution.

**Acceptance criteria.**
1. A base-year run with a weather year other than 2025 runs every weather-independent check and
   skips the absolute weather-dependent checks with the reason "weather year". [T]
2. A base-year run with weather year 2025 runs every check with the tolerances for weather year
   2025. [T]
3. Base-year runs at 3H and at `1460seg` run the same checks with the same tolerances. [T]
4. A base-year run at a resolution coarser than 3H and `1460seg` skips every dispatch-dependent
   check with the reason "resolution" and runs the others. [T]

**Rationale and sources.** Every weather year since 2010 is a capability of the model
([F-SN-03](../FEATURE-MAP.md#f-sn-03)).

**Benefit / effort.** Medium: makes validation of weather-year and regular runs possible. Low: a
condition per check.

### F-VC-05-REQ-01 — Reference values live in one shared test module with their sources

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-DA-01](../FEATURE-MAP.md#f-da-01) |

**User story.** As an AGGM stakeholder (management), I want every number a result is checked
against to show where it comes from, so that I can trust or challenge the check.

**Description.** One shared test module holds the reference values of the validation and
plausibility checks: value, unit, source, version, retrieval date and the scenarios the value
applies to. Tests take scenario-dependent expected values through `pytest.mark.parametrize`
from this module, so that one test function serves all scenarios. Large external tables used as
references are registered datasets like any input (DA). Reference versions are pinned per
specification version.

**Acceptance criteria.**
1. Every reference value used by a validation or plausibility check is defined in the shared
   module with value, unit, source, version and retrieval date. [I]
2. No validation check contains a reference number of its own. [I]
3. A check whose expected value depends on the scenario is one parametrised test function. [T]
4. A reference table larger than a few values is read from a registered dataset. [I]

**Benefit / effort.** Low: one place to review when a reference version changes, no effect on
results. Low: values move into one module.

### F-VC-05-REQ-02 — Default tolerances per kind of check

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-PF-03-REQ-04](performance.md#f-pf-03-req-04--numerical-quality-per-horizon) |

**User story.** As an AGGM modeller, I want default tolerances that follow from what a check
compares, so that I do not invent a number per test and every domain uses the same scale.

**Description.** A tolerance is set per quantity before the result is examined. VC owns every
tolerance; these defaults apply unless the assignment of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined) sets another value with its reason:

| Kind of check | Default tolerance |
|---|---|
| Input passed through the workflow, prepared input against its source ([F-VC-02-REQ-02](#f-vc-02-req-02--every-calibration-target-has-two-tests-exact-by-default)) | exact: relative 1e-6 |
| Exogenous value of any horizon against the input dataset it is taken from | exact: relative 1e-6 |
| Optimised result of a horizon after the base year against a plan or projection | none: reported next to the reference, never failing |
| Monthly, daily or hourly pattern of the base year | none: reported with a plot, never failing; hourly series on the 3H basis |
| Optimised national or regional aggregate per carrier or technology against another run or an input target | relative 1 %, not below 0.1 TWh or 0.1 GW |
| Optimised value of a single asset | no default; the owning domain sets one or does not check |
| Weather-dependent dispatch of the existing fleet, any weather year | full-load hours inside the historical minimum–maximum band of the reference statistic |
| National total, trade per neighbour or cell of the energy balance against a statistic, with weather year 2025 | relative ±10 %, not below 0.5 TWh or 0.05 GW |
| Energy of single plants and small technologies, and emissions, against a statistic, with weather year 2025 | relative ±10 % |
| Capacity, length or energy of an input against an independent reference dataset, or an input reconciled from several sources ([F-VC-02-REQ-02](#f-vc-02-req-02--every-calibration-target-has-two-tests-exact-by-default)) | relative ±10 % |

"Not below" means that a check fails only if the deviation exceeds both the percentage and the
absolute value, so that a reference close to zero does not fail on noise. The absolute values are
provisional and are reviewed after the first validated base-year runs.

Both sides of a comparison count the same. Where the reference contains amounts the model leaves
out, such as generation and demand behind the gate, these amounts are deducted from the reference;
the reference module lists each deduction with its source.

Whether a future horizon can fail depends on the quantity: an exogenous input, such as the NEFI
final energy per sector, must equal its source in every horizon; an optimised result is only
reported. Plausibility checks have bands, not tolerances ([F-VC-09](../FEATURE-MAP.md#f-vc-09)).

The reference of a base-year check is the statistic of calendar year 2025. Where none is
published when the check is built, the latest year applies, named in the reference module, with
the same tolerance and without a weather correction, except the heat statistics, which are corrected
by degree days ([F-HT-11-REQ-01](heat.md#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics)). The defaults live in the shared module
of [F-VC-05-REQ-01](#f-vc-05-req-01--reference-values-live-in-one-shared-test-module-with-their-sources).

**Acceptance criteria.**
1. Every validation check uses a default of the table or a value of the assignment with its
   reason; no sector domain writes a tolerance of its own. [I]
2. The defaults are defined once, in the shared module. [I]
3. Before the first base-year result is examined, the defaults are reviewed against the
   uncertainty of the reference datasets, and the review is recorded. [I]
4. Every base-year reference carries its data year; a year other than 2025 is used only where no
   2025 value is published. [I]
5. Every reference that contains amounts the model leaves out is reduced by them, and the reference
   module names each deduction with its source. [I]

**Rationale and sources.** The AT solver
profile stops at a relative optimality gap of 1e-4 without crossover (HiGHS options,
https://ergo-code.github.io/HiGHS/dev/options/definitions/, retrieved 2026-11-30); aggregates are
stable well inside 1 %, single variables of a degenerate LP are not. The ±10 % for weather year
2025 and for inputs against an independent reference is a
starting value; a capacity does not depend on the weather year.
Checks may fail early in the MVP development; the defaults are reviewed once before the MVP
release.

**Benefit / effort.** Medium: makes every sector check decidable with a tolerance. Low: one
table.

### F-VC-05-REQ-03 — Parts are checked first; a total only where it adds information

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [T] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-VC-01](../FEATURE-MAP.md#f-vc-01) |

**User story.** As an AGGM stakeholder (management), I want a matching total never to hide wrong
parts, so that a validated result is right in its composition, not only in its sum.

**Description.** A validation check of a quantity (trade, generation, final energy, emissions)
checks its parts — per neighbour, technology, sector or carrier — wherever the reference gives
the parts. The total is checked as well only where it adds information: the reference gives no
parts, the parts do not cover the total, or the parts have mixed signs (net flows such as net
import per neighbour). Where all parts have one sign and cover the total, passing parts imply a
passing total, and no total check is written. Sector domains write the checks for their
quantities; this rule applies to all of them.

**Acceptance criteria.**
1. For every validated quantity whose reference gives parts, a check of the parts exists. [I]
2. A check of the total exists only where the reference gives no parts, the parts do not cover
   the total, or the parts have mixed signs. [I]
3. A run whose net total passes and one part fails shows the failed part in the report. [T]

**Rationale and sources.** A total of same-signed, complete parts is redundant. A net import within
tolerance can hide a wrong split by neighbour.

**Benefit / effort.** Medium: removes false passes of validation checks. Low: fewer, more
telling checks.

### F-VC-05-REQ-04 — A failed check is a finding, never a reason to retune

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an external researcher, I want the model's inputs to change only for sourced
reasons, so that agreement with statistics is evidence and not the result of tuning.

**Description.** A failed validation check is recorded as a finding with its owning domain.
The only allowed remedy is to correct an input to its source or to change a model assumption by
a documented decision with a source. A finding blocks neither the MVP nor a release; it can start a
calibration or research task. Inputs are never changed to make a check pass, and trade
limits or costs are never tuned to reproduce a reference. Calibration targets are declared
before calibration starts ([F-VC-02](../FEATURE-MAP.md#f-vc-02)).

**Acceptance criteria.**
1. Every change that makes a failed check pass cites the source or decision behind it in its pull
   request. [I]
2. Every open finding names its owning domain. [I]
3. Every release lists its open findings. [I]

**Rationale and sources.** §9.4; glossary entries *validation* and *calibration*.

**Benefit / effort.** Medium: keeps validation meaningful as evidence. Low: a review rule.

### F-VC-05-REQ-05 — The tolerance of every sector check is fixed before results are examined

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-09](../FEATURE-MAP.md#f-in-09), [F-HT-11](../FEATURE-MAP.md#f-ht-11), [F-PP-11](../FEATURE-MAP.md#f-pp-11) |

**User story.** As an external researcher, I want the tolerance of every sector check fixed
before anybody sees the result it applies to, so that no tolerance is widened to let a result
pass.

**Description.** VC fixes the tolerance of every validation check of a sector domain before the
result of the check is examined, by assigning it one kind of check of
[F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check). A sector domain cites this assignment and writes no number of its
own; a domain that needs another tolerance gets a row with the reason. A [V] criterion names its
reference and its kind of check; the edition, data year and value of the reference live in the
reference module ([F-VC-05-REQ-01](#f-vc-05-req-01--reference-values-live-in-one-shared-test-module-with-their-sources)) and are filled in when the check is implemented. A weather-dependent check with a weather year other than 2025 follows
[F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg). The assignment of the checks known today:

| Check | Owner | Kind of check and tolerance |
|---|---|---|
| Austrian industry Loads per carrier and per Bundesland against the NEA plus the Energiebilanz items on the gate boundary ([F-IN-01-REQ-07](industry.md#f-in-01-req-07--the-austrian-base-year-comes-from-the-nea-on-the-gate-boundary)) | IN | input against its source: exact |
| Austrian industry final energy per sector and carrier against the chosen NEFI scenario ([F-IN-05-REQ-01](industry.md#f-in-05-req-01--the-austrian-path-follows-the-nefi-scenario-chosen-in-the-configuration)) | IN | input against its source: exact |
| Austrian industrial electricity against final electricity minus autoproduction of the Energiebilanz ([F-IN-07-REQ-03](industry.md#f-in-07-req-03--industrial-autoproduction-is-behind-the-gate)) | IN | input against its source: exact |
| Austrian process emissions per sector against the UBA inventory ([F-IN-09-REQ-01](industry.md#f-in-09-req-01--austrian-process-emissions-come-from-the-national-inventory)) | IN | input reconciled from several sources: ±10 % |
| NEFI 2025 against the NEA per carrier and sector ([F-IN-01-REQ-09](industry.md#f-in-01-req-09--nefi-2025-is-a-validation-check-of-the-base-year)) | IN | input against an independent reference: ±10 % |
| Base-year production per sector against association statistics ([F-IN-05-REQ-03](industry.md#f-in-05-req-03--association-and-company-data-validate-the-path)) | IN | input against an independent reference: ±10 % |
| Base-year industrial waste heat as district heat against INXS and the autoproducer CHP heat of Eurostat `nrg_bal_peh` ([F-IN-13-REQ-01](industry.md#f-in-13-req-01--industrial-waste-heat-is-tied-to-the-site-and-counted-once)) | IN | energy with weather year 2025: ±10 % |
| 2025 DH supply mix per fuel against Eurostat `nrg_bal_peh` and the FGW CHP share of 58.5 %; DH production per fuel; decentral fuel per carrier against NEA *Raumklima und Warmwasser*; heat-pump heat and electricity against Marktstatistik Tab. 59; solar thermal heat (1.95 TWh) ([F-HT-11](../FEATURE-MAP.md#f-ht-11)) | HT | energy with weather year 2025: ±10 % |
| DH network loss against Eurostat `nrg_bal_c` (13.9 % in 2025) ([F-HT-11](../FEATURE-MAP.md#f-ht-11)) | HT | input against its source: exact |
| DH storage against AEE INTEC (8.4 GWh) ([F-HT-11](../FEATURE-MAP.md#f-ht-11)) | HT | input against an independent reference: ±10 % |
| Fleet capacities against E-Control, Eurostat, IRENA and the Bundesnetzagentur Kraftwerksliste ([F-PP-05-REQ-01](powerplants.md#f-pp-05-req-01--the-austrian-gas-fired-fleet-is-built-plant-by-plant-from-the-inventory), [F-PP-09-REQ-03](powerplants.md#f-pp-09-req-03--the-inventory-is-complete-above-a-stated-capacity), [F-PP-09-REQ-08](powerplants.md#f-pp-09-req-08--every-fleet-input-is-checked-against-a-reference-dataset), [F-PP-11-REQ-02](powerplants.md#f-pp-11-req-02--the-german-base-year-fleet-equals-the-pypsa-de-fleet), [F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics), [F-PP-13-REQ-01](powerplants.md#f-pp-13-req-01--existing-batteries-are-in-the-base-year)) | PP | input against an independent reference: ±10 % |
| Fleet bump test, inventory against model capacity, Austrian capacity after the threshold ([F-PP-09-REQ-05](powerplants.md#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-PP-09-REQ-06](powerplants.md#f-pp-09-req-06--every-inventory-plant-enters-the-model-in-one-documented-way), [F-PP-04-REQ-01](powerplants.md#f-pp-04-req-01--the-aggregation-threshold-drops-no-inventory-capacity-unseen)) | PP | input against its source: exact |
| Generation, full-load hours and CHP heat of the existing fleet ([F-PP-11-REQ-01](powerplants.md#f-pp-11-req-01--the-austrian-base-year-thermal-fleet-reproduces-historical-electricity-heat-and-full-load-hours), [F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics), [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)) | PP, VC | energy with weather year 2025: ±10 %; full-load hours in the historical band otherwise |
| Grid length, NTC against OSM capacity, bioenergy fleet capacity, wet biomass share ([F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map), [F-VC-03-REQ-05](#f-vc-03-req-05--osm-rated-capacity-and-tyndp-ntc-agree-per-austrian-border), [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control), [F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics)) | VC | input against an independent reference: ±10 % |
| Country-scope reduction: Austrian capacity per technology, net imports per carrier and system cost against the full-scope run on AT35DE5 ([F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)) | SP | 5 % in every horizon, with an absolute floor of 0.1 GW and 0.1 TWh against solver noise |
| `1460seg` against 3H: the same three Austrian outputs ([F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release)) | SP | 5 % in every horizon, or 0.1 GW and 0.1 TWh ([F-VC-06-REQ-02](#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results)) |
| Austrian system electricity demand of 2030 and 2040 against the reduced ÖNIP total, in the scenario `baseline` only ([F-ED-08-REQ-01](electricity-demand.md#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip)) | ED | optimised aggregate against an input target: 1 %; it can fail although the horizon is later, because ÖNIP is a calibration target there |
| Every other [V] check of a sector domain | its domain | by the quantity compared: exogenous input against its source: exact; base-year energy, capacity or trade with weather year 2025: ±10 % with the absolute values of [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check); base-year time pattern or optimised result of a later horizon: reported, never failing |

A new sector check gets its row before its first result is examined.

**Acceptance criteria.**
1. Every validation check of a sector domain has a row in the assignment, recorded before its
   first result was examined. [I]
2. No sector check names a tolerance that is not in the assignment. [I]

**Rationale and sources.** Tolerances set after looking invite tuning
([F-VC-05-REQ-04](#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)); §9.4. The reference values of the heat checks are those of
[F-HT-11](../FEATURE-MAP.md#f-ht-11).

**Benefit / effort.** Medium: tolerances cannot be widened to let a result pass. Low: a table.

### F-VC-06-REQ-01 — Small Austrian region accuracy is checked once per release against a high-accuracy solve

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [M] [I] | [F-VC-06](../FEATURE-MAP.md#f-vc-06), [F-PF-03-REQ-04](performance.md#f-pf-03-req-04--numerical-quality-per-horizon), [F-SP-01](../FEATURE-MAP.md#f-sp-01) |

**User story.** As an AGGM modeller, I want to know whether small Austrian regions next to
one-node countries are solved accurately, so that regional results are not numerical noise.

**Description.** The same network is solved once with the default AT solver settings and once
with tightened feasibility and optimality tolerances and crossover. The Austrian results per
region and technology are compared. If they differ by more than the tolerance for optimised
aggregates ([F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check)), the spread of node sizes is a finding and a remedy is chosen
before regional results are used (finer foreign nodes, scaling, solver options). The check runs
once per release, not in every run, because infeasibilities caused by tightened tolerances can
take long to resolve. PF records the solver quality figures ([F-PF-03-REQ-04](performance.md#f-pf-03-req-04--numerical-quality-per-horizon)).

**Acceptance criteria.**
1. For the default clustering, a record compares capacity and energy per technology and
   Austrian region between the default and the tightened solve. [M]
2. Every region and technology whose difference exceeds the tolerance for optimised aggregates
   is listed as a finding. [M]
3. The comparison is made once per release, on the clustering and solver settings of that
   release. [I]

**Rationale and sources.** HiGHS option definitions and Gurobi parameter reference (https://docs.gurobi.com/projects/optimizer/en/current/reference/parameters.html,
retrieved 2026-11-30).

**Benefit / effort.** Medium: confidence in Austrian regional results. Medium: a tightened
solver profile that solves without infeasibilities, and a regional comparison.

### F-VC-06-REQ-02 — 3H and 1460seg runs give the same Austrian results

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] [I] | [F-VC-06](../FEATURE-MAP.md#f-vc-06), [F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg), [F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles), [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release) |

**User story.** As an AGGM modeller, I want to know that the `1460seg` resolution of the regular
runs gives the same Austrian results as the 3H validation resolution, so that their results can
be used like validated ones.

**Description.** Both 3H and `1460seg` are validation resolutions ([F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)) and are
expected to give the same results in principle. SP owns the comparison study of every release
([F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release)); VC owns its tolerance. `1460seg` is accepted when, in every horizon,
three Austrian outputs stay within 5 % of the 3H run: capacity per technology, net imports per carrier and system cost ([F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets)). A difference above 5 % is a finding with the owning domain of the
quantity; until it is resolved, the report of `1460seg` runs names the affected quantities.

**Acceptance criteria.**
1. On the comparison report of [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release), Austrian capacity per technology, Austrian
   net imports per carrier and Austrian system cost of the `1460seg` run stay within 5 % of the 3H run
   in every horizon, or within 0.1 GW and 0.1 TWh. [M]
2. The highest residual load of both runs is reported next to each other; it is no condition for
   acceptance. [M]
3. Every quantity whose relative difference exceeds 5 % is listed as a finding with its owning
   domain. [I]

**Rationale and sources.** Capacity, net imports and system cost are the Austrian results the
stakeholders use; the country-scope reduction applies the same 5 % rule.

**Benefit / effort.** Medium: makes the validation of the 3H run carry over to the `1460seg` runs.
Low: a rule on SP's report.

## Functional Requirements

### F-VC-01-REQ-01 — The base year counts as credible only when all its checks pass with weather year 2025

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [M] | [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-SP-05](../FEATURE-MAP.md#f-sp-05) |

**User story.** As an AGGM stakeholder (management), I want a clear rule for when the 2025 base
year counts as a credible picture of Austria, so that results built on it can be used.

**Description.** The base year counts as validated when a base-year run with weather year 2025,
at 3H or at `1460seg` ([F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)), passes every validation check of every domain. Runs with other weather years can only be
validated for the weather-independent checks ([F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)). A successful solve alone
validates nothing. Each domain owns its checks; this requirement owns the rule and its record.

**Acceptance criteria.**
1. The validation report of a base-year run with weather year 2025 at 3H or `1460seg` lists
   every validation check of every domain with its result. [M]
2. The base year is stated as validated only when none of these checks failed. [V]

**Rationale and sources.** §9.1. This rule decides whether the 2025 base year is acceptable.

**Benefit / effort.** High: the base year is valid only by this rule. Low: aggregates existing
checks.

### F-VC-01-REQ-02 — Austrian base-year final energy per sector and carrier matches the energy balance

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [V] | [F-VC-01](../FEATURE-MAP.md#f-vc-01), [F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-ED-02](../FEATURE-MAP.md#f-ed-02) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the base year's Austrian final energy to
match the official balance per sector and carrier, so that the starting point of every scenario
is the real Austrian energy system.

**Description.** Austrian final energy in the base year is compared per sector and carrier with the Statistik Austria Energiebilanz of 2025. The sector domains own the mapping of
model quantities to balance lines and the energy basis; this check combines their mappings into
one balance comparison.

The Energiebilanz row "Verbrauch des Sektors Energie" is treated by part, for gas and
electricity alike:

| Part of the row | In the model | Comparison |
|---|---|---|
| Pipeline compression | modelled ([F-GG-07-REQ-01](gasgrid.md#f-gg-07-req-01--compression-energy)) | compared with the transport part of the row |
| Power-plant own use | the fleet is net (PP) | subtracted from a gross statistic |
| Pumped-storage and battery losses | modelled (HY, ED) | compared |
| Refinery, oil and gas extraction, gas storage facilities | not modelled | subtracted from the reference |

**Acceptance criteria.**
1. With weather year 2025, Austrian final energy in the base year per sector and carrier matches
   the Statistik Austria Energiebilanz 1970–2025 (published 2026-10-30) within ±10 %
   ([F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check)), on the mapping each sector domain documents. Boundary: final energy,
   Austria, calendar year 2025. [V]
2. Balance lines that no sector mapping covers are listed in the report with their energy; their
   sum is checked as a remainder ([F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information)). [M]
3. Every base-year comparison of Austrian gas or electricity use subtracts from its reference the
   own use of refineries, oil and gas extraction and gas storage facilities, and reports the
   subtracted energy. [T] [M]

**Rationale and sources.** Statistik Austria, Energiebilanzen,
https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen (retrieved
2026-11-30). Sector mappings: IN, HT, TR, ED.

**Benefit / effort.** High: the base-year final energy is the starting point of every Austrian
result. Medium: one mapping per sector.

### F-VC-02-REQ-01 — One table lists every calibration target

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-VC-02](../FEATURE-MAP.md#f-vc-02) |

**User story.** As an AGGM modeller, I want one table of everything the model is calibrated to,
so that I see what is covered, by whom and with which test, and what is missing.

**Description.** One table in the PyPSA-AT documentation lists every calibration target: target
statistic, source, owning domain, the requirement that specifies it, the test of the prepared
input and the test in the solved network. Demand targets are grouped by demand sector
(households, services, industry, transport, agriculture); existing capacities, potentials and
generators are grouped by energy carrier. It covers demand per sector (electricity; industry
energy carriers and feedstock; space heat and district heat; transport), existing capacities
(supply, storage, transmission and use of electricity, gas, biomethane, biomass, heat, hydrogen,
e-fuels, CO2) and potentials and generators (hydro inflow, domestic gas production, unsustainable
biomass and biogas, fuel imports, nuclear, solar, wind and water potentials through the weather
years), and the exogenous future demand of every horizon and scenario (industry from the
configured NEFI or LFiP scenario, the electricity base load scaled to ÖNIP, heat and transport
from their configured paths), which is an input and therefore a calibration target, not a
plausibility check. This domain owns the completeness of the table; each target is specified in its owning
domain, and a target without an owner is a candidate of the domain it belongs to.

**Acceptance criteria.**
1. Every calibration requirement of every domain appears in the table with source, owning domain
   and both tests. [I]
2. Every item of the list in the description appears in the table, with a requirement or marked as
   a gap with its owning domain. [I]
3. Demand targets are grouped by demand sector; capacity, potential and generator targets by
   energy carrier. [I]
4. Austrian datasets appear only as targets for Austria; Germany follows PyPSA-DE; other
   countries follow the PyPSA-Eur standard unless [F-VC-10](../FEATURE-MAP.md#f-vc-10) lists a reason. [I]

**Rationale and sources.** Today's calibrations: [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-HT-02](../FEATURE-MAP.md#f-ht-02), [F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-ED-02](../FEATURE-MAP.md#f-ed-02), [F-HY-02](../FEATURE-MAP.md#f-hy-02), [F-BM-04](../FEATURE-MAP.md#f-bm-04).

**Benefit / effort.** Medium: missing calibrations become visible. Low: a table kept with the
domains.

### F-VC-02-REQ-02 — Every calibration target has two tests, exact by default

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-01-REQ-06](engineering.md#f-eq-01-req-06--what-we-add-we-test), [F-EQ-20-REQ-03](engineering.md#f-eq-20-req-03--network-statistics-through-the-pypsa-statistics-api) |

**User story.** As an AGGM modeller, I want every calibrated input tested against its source and
in the solved network, so that I know where a broken calibration broke.

**Description.** Each calibration target has two tests: (1) the prepared input matches the real
source; (2) the solved network carries exactly the prepared value. Test (2) reads the value from
the solved network with `n.statistics` ([F-EQ-20-REQ-03](engineering.md#f-eq-20-req-03--network-statistics-through-the-pypsa-statistics-api)), so the check uses the same definition as
every result. Test (1) is exact when the input only redistributes a source total or transforms
it in documented steps (year extrapolation, weather normalisation, carrier mapping), each step
named in the test. A tolerance is allowed only where the input reconciles several sources or
targets a statistic that is not the input itself, and the test states why. The calibration
targets travel with the solved network, so that both tests run on any result folder. Unit tests
of the preparing scripts follow [F-EQ-01-REQ-06](engineering.md#f-eq-01-req-06--what-we-add-we-test).

**Acceptance criteria.**
1. Every target of the table of [F-VC-02-REQ-01](#f-vc-02-req-01--one-table-lists-every-calibration-target) has tests (1) and (2). [T]
2. Test (1) is exact unless it states the reason for a tolerance. [T] [I]
3. Test (2) reads the solved value with `n.statistics` wherever a statistics method provides the
   quantity. [I]
4. Both tests run on a result folder without access to the intermediate resources. [T]

**Benefit / effort.** Medium: calibration errors are located. Medium: missing tests for some
targets.

### F-VC-03-REQ-04 — The Austrian transmission grid matches APG and the ENTSO-E grid map

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [I] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-EG-02](../FEATURE-MAP.md#f-eg-02) |

**User story.** As an AGGM stakeholder (APG), I want the modelled Austrian grid compared with
APG's published grid data per voltage level, so that I can see at a glance whether the model
grid is the real one.

**Description.** The Austrian lines of the base network are compared per voltage level (380,
220, 110 kV) with the APG grid data and the ENTSO-E grid map edition 2024: system length, and
where APG publishes them circuit kilometres, number of circuits and thermal capacity (MVA), for
the 110 kV level restricted to the lines the model keeps. EG supplies the archive and the kept
lines ([F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-EG-02](../FEATURE-MAP.md#f-eg-02)). Deviations are explained line by line (archive tagging, project,
clustering) in the validation report, and a deviation is repaired in the archive or the project
register, never by solver-side capacity. The check runs first on every archive update. APG
publishes no circuit length per voltage level; the INSPIRE dataset *Hochspannungsnetz –
Leitungen* is access-restricted.

**Acceptance criteria.**
1. The system length of the Austrian lines operated by APG in the base network (380 kV, 220 kV
   and the kept APG 110 kV lines) is within the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined) of APG's published system
   length of about 7,000 km; where APG's per-voltage line data become available, circuit
   kilometres and thermal capacity are compared per voltage level. [V]
2. Every 380 kV and 220 kV line of the ENTSO-E grid map edition 2024 inside Austria has a
   counterpart in the base network at the same voltage level, or the deviation is documented with
   its reason. [V] [I]
3. The Austrian 110 kV lines kept by [F-EG-02](../FEATURE-MAP.md#f-eg-02) are listed with operator and length in the
   validation report. [I]
4. A change of the archive version triggers the check, and its result is documented with the
   archive version. [I]

**Rationale and sources.** The lines commissioned since the OSM extract (380-kV-Salzburgleitung
2025, 220 kV Reschenpass line 2023) and the AT–CZ border are instances of
criterion 2. APG, *Power grid Austria*; ENTSO-E grid map edition 2024 (see *Main sources*).

**External dependencies and stakeholders.** APG (grid data); ENTSO-E (grid map).

**Benefit / effort.** Medium: makes validation of the Austrian grid possible. Medium: reference
data preparation and a comparison report.

### F-VC-03-REQ-05 — OSM rated capacity and TYNDP NTC agree per Austrian border

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [V] [I] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border) |

**User story.** As an AGGM modeller, I want to know for every Austrian border whether the TYNDP
NTC and the physical OSM capacity agree, so that an NTC above the lines points to a missing line
or project and an NTC far below points to a market constraint.

**Description.** For every Austrian border and horizon, the rated capacity of the OSM lines and
links of the border (thermal capacity × 0.7, the rating of
[F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)) is compared with the TYNDP NTC per direction. Borders within the
tolerance pass; for every other border the deviation is documented with the chosen value and its
reason: a missing line or project in the archive where the NTC exceeds the rated lines, a market
constraint applied as a flow limit where the NTC is far below. The check runs on every archive or
TYNDP update, and its result is part of the validation report.

**Acceptance criteria.**
1. For every Austrian border and horizon, the rated OSM capacity and the NTC per direction are
   reported side by side with their ratio. [V]
2. Every border outside the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined) carries a documented explanation and the chosen
   value. [I]
3. A border whose rated capacity is below its NTC by more than the tolerance is a finding repaired in
   the archive or the project register, never by solver-side capacity. [V]

**Rationale and sources.** The check shows whether the PEMMDB NTCs are consistent with the OSM
data. ENTSO-E TYNDP 2026 reference grid (see *Main sources*).

**External dependencies and stakeholders.** ENTSO-E (TYNDP); OpenStreetMap contributors.

**Benefit / effort.** Medium: separates grid data errors from market constraints. Low: one
table per run.

### F-VC-03-REQ-06 — Austrian electricity grid losses match E-Control in the base year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [T] | [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-VC-02](../FEATURE-MAP.md#f-vc-02), [F-EG-06](../FEATURE-MAP.md#f-eg-06) |

**User story.** As an AGGM stakeholder (management), I want the model's grid losses at their real
level, so that heat pumps and electric vehicles carry the losses of the grid they use.

**Description.** Grid losses are exogenous rates on a known base-year demand. The model has losses
on AC lines and DC links and one constant loss rate on electricity that passes to low voltage
(upstream 3 %). E-Control reports 3.12 TWh of *Netzverluste* for 2025, 4.7 % of final
consumption. The Austrian distribution loss rate is a sourced value that EG owns and may be set to
meet this figure; it is then a calibration target ([F-VC-02-REQ-01](#f-vc-02-req-01--one-table-lists-every-calibration-target)).

**Acceptance criteria.**
1. With weather year 2025, Austrian transmission plus distribution losses match the E-Control
   *Netzverluste* within the tolerance of [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check) (±10 %). [V]
2. Transmission and distribution losses are reported separately in every horizon. [T]
3. The Austrian distribution loss rate is a configuration value with its source; it changes no
   other country. [T]

**Depends on.** Research check: the split of the Austrian grid losses by grid level, done before
implementation.

**Benefit / effort.** High: losses add to every electricity use at low voltage. Low: one rate and
one check on existing components.

### F-VC-05-REQ-06 — Biogas CHP fleet matches E-Control

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-PP-01](../FEATURE-MAP.md#f-pp-01) |

**User story.** As an AGGM modeller, I want the existing biogas CHP fleet to have the size and
output of the real fleet, so that the biogas left for upgrading is right.

**Description.** BM maps the bioenergy plants to carriers and places them by the register
([F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)); this requirement checks the resulting fleet. Sewage gas and landfill gas
count as biogas. The register is messy: it lists 432 biogas units with 309 MW
(`anlagenregister 2026-08`), while E-Control counts 97 MW of biogas, 36 MW of sewage and landfill
gas, and 270 biogas plants under EAG market premiums with 63 MW. The register gives location;
capacity, production and full-load hours are checked against E-Control.

**Acceptance criteria.**
1. The 2025 biogas CHP capacity matches E-Control (biogas 97.0 MW, sewage and landfill gas
   36.5 MW at 31 Dec 2025, EAG-Monitoringbericht 2026, Tab. 13) within the tolerance of
   [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined); the reconciliation with the register is documented. [V]
2. The number of agricultural biogas plants is checked against E-Control (270 under EAG market
   premiums, 39 under ÖSG, 2025) and the AGGM inGRID plant list. [V]
3. 2025 production and full-load hours per carrier match E-Control (biogas 552 GWh, about
   5,690 h, Bestands- und Betriebsstatistik 2025, the base-year statistic of PP; sewage and
   landfill gas 105 GWh, rounded, 2,887 h, EAG-Monitoringbericht 2026, Tab. 1 and 19)
   within the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined); 8,000 h is a hypothesis, not the target. [V]

**Depends on.** [F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers). Research check: the number of agricultural biogas plants in
the AGGM inGRID plant list, done before implementation.

**External dependencies and stakeholders.** E-Control; AGGM inGRID.

**Benefit / effort.** Medium: corrects the biogas sector. Medium: register clean-up and
reconciliation.

### F-VC-05-REQ-07 — Solid biomass CHP fleet matches E-Control

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [I] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-BM-04](../FEATURE-MAP.md#f-bm-04), [F-PP-05](../FEATURE-MAP.md#f-pp-05), [F-PP-11](../FEATURE-MAP.md#f-pp-11), [F-HT-04](../FEATURE-MAP.md#f-ht-04) |

**User story.** As an AGGM modeller, I want the existing solid biomass CHP fleet, including wood
gas CHPs, to have the size and output of the real fleet, so that biomass electricity and district
heat in 2025 are historical.

**Description.** BM maps the plants to carriers
([F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)), PP places them; this requirement checks the resulting fleet. The
reference is PP's E-Control Bestands- und Betriebsstatistik 2025: 429 MW and 2,274 GWh of solid
biomass ([F-PP-11](../FEATURE-MAP.md#f-pp-11)). The register lists 308 "Biomasse fest" units with 1,103 MW and
1,408.6 GWh in 2025; E-Control counts a further 317 MW and 1,476 GWh of "other biogenic fuels"
(waste bio-share, black liquor), which are not part of this fleet.

**Acceptance criteria.**
1. The 2025 solid biomass CHP capacity matches the E-Control Bestandsstatistik 2025 (429 MW)
   within the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined), located by the register and scaled per region. [V]
2. 2025 production and full-load hours match the E-Control Betriebsstatistik 2025 (2,274 GWh)
   within the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined). [V]
3. "Other biogenic fuels" are assigned: waste bio-share to RE
   ([F-RE-01-REQ-07](renewables.md#f-re-01-req-07--austrian-waste-to-energy-resource-and-expansion-limits)), black liquor to IN, and the rest to this fleet or excluded with
   a reason. [I]

**Depends on.** [F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers). Research check: the gap between the E-Control
Bestands- und Betriebsstatistik (2,274 GWh) and the EAG-Monitoringbericht 2026, Tab. 13
(2,585 GWh, 6,022 h) for solid biomass in 2025, for example gross against net or scope, done
before implementation.

**External dependencies and stakeholders.** E-Control.

**Benefit / effort.** Medium: corrects the biomass CHP fleet, the largest renewable source of
district heat. Medium: register import and reconciliation.

### F-VC-05-REQ-08 — Wet versus solid biomass outside Austria is checked against statistics

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [V] [I] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-RE-01-REQ-06](renewables.md#f-re-01-req-06--austrian-bioenergy-resource-and-expansion-limits) |

**User story.** As an external researcher, I want the split between wet and solid biomass in the
European countries to be comparable with statistics, so that the European biogas and biomethane
around Austria is plausible.

**Description.** Upstream counts only manure and sewage sludge as wet biomass (ENSPRESO
classes); real biogas also comes from energy crops, biowaste and landfills. BM defines the
biomass categories ([F-BM-03](../FEATURE-MAP.md#f-bm-03)). The base-year wet share per country is compared with
Eurostat, and a documentation table shows wet and solid potentials side by side. It is an input
check and is not paused by the interim rule of
[F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays).

**Acceptance criteria.**
1. Per country, the base-year wet share (biogas / (biogas + solid biomass), annual potential) is
   compared with Eurostat `nrg_bal_c`, primary production 2024, R5300 against R5110-5150_W6000RI
   (EU27 15.0 %, AT 3.5 %, DE 38.2 %, IT 26.2 %, CZ 15.9 %; data updated 2026-08-27); deviations
   above the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined) are listed with a reason. [V]
2. Switzerland, which Eurostat does not cover, is listed as not checked until a Swiss source is
   found. [I]

**Depends on.** Research check: a Swiss statistic of biogas and solid biomass primary
production, done before implementation.

**Benefit / effort.** Medium: European biogas sets the price of biomethane imports and of the
neighbours' upgrading. Low: one comparison and a table.

### F-VC-05-REQ-09 — The 2025 Austrian wind and PV fleet matches E-Control

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-VC-05](../FEATURE-MAP.md#f-vc-05), [F-RE-03](../FEATURE-MAP.md#f-re-03), [F-RE-04](../FEATURE-MAP.md#f-re-04) |

**User story.** As an AGGM modeller, I want the existing wind and PV fleet to have the size and
output of the real fleet, so that the fastest-growing sources start from history.

**Description.** RE places the fleet ([F-RE-03-REQ-01](renewables.md#f-re-03-req-01--existing-austrian-pv-and-wind-sit-where-the-plants-are)); this requirement checks it against
the E-Control Bestands- und Betriebsstatistik 2025, with weather year 2025.

**Acceptance criteria.**
1. The 2025 Austrian wind capacity and PV capacity each match the E-Control Bestandsstatistik
   2025 within the tolerance of [F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined). [V]
2. With weather year 2025, Austrian wind generation and PV generation each match the E-Control
   Betriebsstatistik 2025 within the same tolerance; self-consumed PV is on both sides or on
   neither. [V]

**Depends on.** Research check: the E-Control 2025 capacity and generation of wind and PV,
with the treatment of self-consumed PV, done before implementation.

**Benefit / effort.** High: closes the only supply carrier without a base-year check. Low: two
comparisons with one statistic.

### F-VC-07-REQ-01 — Base-year electricity trade matches E-Control in total and per neighbour

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information), [F-WF-15](../FEATURE-MAP.md#f-wf-15) |

**User story.** As an AGGM stakeholder (APG), I want Austria's base-year electricity exchange to
match the statistic in total and per neighbour, so that the role of Austria in the European grid
is credible.

**Description.** With weather year 2025, the Austrian net electricity import of the base year is
compared, in total and per neighbour, with the E-Control Betriebsstatistik for 2025 (physical
flows). The reference states its definition, including how exchange with Liechtenstein is
counted, and the model quantity uses the same definition (`trade_*` statistics of [F-WF-15](../FEATURE-MAP.md#f-wf-15)).

**Acceptance criteria.**
1. With weather year 2025, the Austrian net electricity import of the base year matches the
   E-Control Betriebsstatistik 2025 within ±10 % ([F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check)). Boundary: physical cross-border flows, Austria,
   calendar year 2025, Liechtenstein treatment as stated with the reference. [V]
2. With weather year 2025, the net import per neighbour matches the reference within the tolerance
   of [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check); it has the sign of the reference where the reference is above 0.5 TWh. [V]

**Rationale and sources.** Published net-import
figures differ by definition (scheduled against physical flows); one definition is fixed with
the reference. E-Control Betriebsstatistik 2025: dated page missing (see *Main sources*).

**Benefit / effort.** Medium: makes validation of Austrian electricity imports possible. Low: one
reference and one definition.

### F-VC-07-REQ-02 — Base-year gas flows are reported next to ENTSOG per border point

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] | [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-GG-16-REQ-01](gasgrid.md#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output), [F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information) |

**User story.** As an AGGM stakeholder (management), I want the base-year gas flows across each
Austrian border point shown next to the recorded flows, so that the transit and supply role of
Austria is credible.

**Description.** With weather year 2025, the net gas flow of the base year per Austrian border
interconnection point is reported next to the ENTSOG Transparency Platform for 2025. Border flows are
optimisation results and may differ from history; stores are cyclic within a horizon, while the
Austrian stock fell during 2025. GG owns the
border points and their technical-capacity check ([F-GG-16-REQ-01](gasgrid.md#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output)). Hydrogen has no base-year
trade and no check.

**Acceptance criteria.**
1. With weather year 2025, the Austrian net gas import of the base year is reported next to the
   ENTSOG physical flows of 2025 with the deviation. Boundary: physical flows at the Austrian
   interconnection points, calendar year 2025. [M]
2. With weather year 2025, the net flow per interconnection point is reported next to the
   reference with sign and deviation. [M]
3. No deviation aborts a run or fails a test. [T]

**Rationale and sources.** ENTSOG Transparency Platform,
https://transparency.entsog.eu (retrieved 2026-11-30).

**Benefit / effort.** Medium: makes validation of Austrian gas flows possible. Medium: mapping
the ENTSOG interconnection points to the model links.

### F-VC-07-REQ-03 — The 2025 Austrian methane balance is reported next to E-Control

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [V] | [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-GG-16](../FEATURE-MAP.md#f-gg-16) |

**User story.** As an AGGM stakeholder (management), I want the whole Austrian gas balance of 2025
in one table next to the statistics, so that I see whether the checked parts add up to the total.

**Description.** GG owns the mapping of model quantities to the lines of the E-Control gas
statistics. The table holds production, net import, stock change and use per consumer group,
power and heat plants included. Own use of the energy sector that the model does not represent is
subtracted from the reference ([F-VC-01-REQ-02](#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)). Pass or fail stays with the
checks of the parts.

**Acceptance criteria.**
1. With weather year 2025, the report shows every line of the table for the model and the
   reference with its deviation, in lower heating value ([F-GG-01-REQ-04](gasgrid.md#f-gg-01-req-04--gaseous-carriers-are-counted-in-lower-heating-value)). [V] [M]
2. Supply equals use plus stock change on the model side; a remainder on the reference side is
   shown as its own line. [T]
3. No deviation aborts a run or fails a test. [T]

**Benefit / effort.** High: shows gas demand that no part check covers. Low: one table from
existing statistics.

### F-VC-07-REQ-04 — European gas supply by origin is reported next to Eurostat

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] | [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-GG-05](../FEATURE-MAP.md#f-gg-05) |

**User story.** As an AGGM stakeholder (management), I want European gas production, LNG and pipeline
imports shown next to the statistics, so that I see at once when gas comes from the wrong place.

**Description.** The base-year gas supply of the EU countries is reported by source: production, LNG, and
pipeline gas per origin (Norway, Algeria, Libya, Azerbaijan and Turkey, Russia). The reference is
Eurostat `nrg_cb_gas` and `nrg_ti_gas` in lower heating value. Norwegian gas is measured on the pipelines
out of Norway.

**Acceptance criteria.**
1. The report of a base-year run shows EU production, EU LNG imports and the pipeline imports per origin
   and entry country for the model and for Eurostat, with the deviation. Imports without a named origin
   are a line of their own. [M]
2. No deviation aborts a run or fails a test. [T]

**Rationale and sources.** The EU produced 325 TWh of gas in 2024 (Eurostat, retrieved
2026-12-16).

**Benefit / effort.** High: finds wrong supply capacities before they reach Austrian results. Low: one
table from existing statistics.

### F-VC-08-REQ-01 — Nothing expands in Austria in the base year

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [M] [I] | [F-VC-08](../FEATURE-MAP.md#f-vc-08), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-HT-09](../FEATURE-MAP.md#f-ht-09) |

**User story.** As an AGGM modeller, I want the Austrian base year to contain only the real
fleet, so that every later horizon starts from reality.

**Description.** In the base year no Austrian asset is built by the optimisation; the existing
fleet is dispatched and covers demand without slack, in every weather year of the MVP. A gap makes
the run infeasible and is a calibration error of the owning domain; the diagnostic slack
([F-SC-09-REQ-01](solve-constraints.md#f-sc-09-req-01--a-diagnostic-slack-is-available-and-off-by-default)) helps to find it. The one
exception is the electricity distribution grid, whose base-year size is a model result. TC owns the rule ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)); this requirement is its check. The
Austrian existing fleet comes from the calibrations of the sector domains (for district heat,
[F-HT-09](../FEATURE-MAP.md#f-ht-09)). The named exceptions of [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) (synthetic fuels, carbon capture, heat) apply.
The base year is always fixed: every Austrian brownfield capacity has one value, never a band. Where no exact statistic exists, the owning domain sets one sourced estimate and documents
it.

**Acceptance criteria.**
1. In the base year, the optimised capacity of every Austrian asset except the electricity
   distribution grid equals its existing capacity. [T]
2. The base year of the default scenario solves with the slack switched off, in every weather year of the
   MVP. [M]
3. Every Austrian base-year capacity without an exact statistic names its estimate and source in
   its owning domain; no Austrian base-year capacity is bounded by a band. [I]

**Benefit / effort.** Medium: detects assets the optimisation invents in Austria. Low: one
check.

### F-VC-08-REQ-02 — A counterfactual run decides whether the base-year rule outside Austria stays

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [T] [M] [I] | [F-VC-08](../FEATURE-MAP.md#f-vc-08), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon), [F-PP-11](../FEATURE-MAP.md#f-pp-11) |

**User story.** As an AGGM stakeholder (management), I want to know how much the base-year fleet
of other countries changes Austrian results, so that the team spends calibration effort where it
matters.

**Description.** Outside Austria and Germany the base year may expand from the existing fleet up
to the upper TYNDP corridor of the first TYNDP year ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)). Once
before the MVP release, the default scenario is solved twice: with this base-year expansion
outside Austria, and without any base-year expansion outside Austria (with the diagnostic slack on,
[F-SC-09-REQ-01](solve-constraints.md#f-sc-09-req-01--a-diagnostic-slack-is-available-and-off-by-default)). The difference in Austrian results over all horizons decides whether the base-year rule
outside Austria changes. Fixing foreign capacities in the base year mainly shortens the
base-year solve; the comparison shows whether it changes Austrian results. The base-year rule
stands until this comparison is made.

PP's input data checks of the European base-year fleet stay active
([F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-11-REQ-03](powerplants.md#f-pp-11-req-03--the-european-base-year-fleet-matches-national-statistics)); beyond them and the PyPSA-Eur standard, VC does not validate foreign
results before this run exists. Afterwards VC checks only the countries that change Austrian results: if
an Austrian headline result differs between both runs by more than its tolerance
([F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check)), these are the countries whose base-year capacity differs between the runs. For them,
fleet totals, generation per technology and the sign of the border flow with Austria are compared with
statistics and reported.

**Acceptance criteria.**
1. Before the MVP release, a record compares both runs for Austrian net import per neighbour,
   Austrian generation per technology and Austrian capacity built per horizon. [M]
2. After the record exists, the base-year rule of TC is reviewed and the decision is
   recorded. [I]
3. If an Austrian headline result differs beyond its tolerance, the checks above run for every country
   whose base-year capacity differs between both runs; otherwise no foreign country is checked. [T]

**Rationale and sources.** Mertens et al. 2020
(Applied Energy) show that the representation of neighbours biases national technology choices;
no study isolates the effect of a foreign base-year fleet.

**Benefit / effort.** Medium: measures how foreign base-year fleets move Austrian results.
Medium: the analysis of two
runs and checks for the countries that matter.

### F-VC-09-REQ-01 — Future Austrian electricity demand is shown against projected values

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [D] | [F-VC-09](../FEATURE-MAP.md#f-vc-09), [F-ED-08-REQ-01](electricity-demand.md#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip), [F-ED-02-REQ-05](electricity-demand.md#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total) |

**User story.** As an AGGM stakeholder (ÖNIP), I want to see the future Austrian electricity
demand next to the projections I work with, so that I can judge where the model departs from them
and why.

**Description.** Austrian electricity demand of the future horizons contains exogenous parts and
an endogenous part from many technologies (heat pumps, electric vehicles, electrolysis, direct
air capture and others). Only the total is compared, because it is what stakeholders compare.
For every horizon after the base year, the total Austrian electricity demand (the ÖNIP
definition of [F-ED-08-REQ-01](electricity-demand.md#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip)) is reported and plotted against a plausibility band spanned by
ÖNIP and the Umweltbundesamt projections (WEM and WAM). A result outside the band is reported,
not failed. In the scenario `baseline` ÖNIP is a calibration target of ED and its guard is a
test that can fail ([F-ED-02-REQ-05](electricity-demand.md#f-ed-02-req-05--one-factor-per-horizon-on-the-austrian-base-load-brings-the-system-demand-to-the-önip-total), [F-ED-08-REQ-01](electricity-demand.md#f-ed-08-req-01--the-austrian-system-demand-follows-the-önip-definition-and-is-tested-against-önip)). Exogenous future demand of the other
sectors is an input and a calibration target ([F-VC-02-REQ-01](#f-vc-02-req-01--one-table-lists-every-calibration-target)).

**Acceptance criteria.**
1. Plausibility check: for every horizon after the base year, the report shows the total
   Austrian electricity demand in the ÖNIP definition next to the band spanned by ÖNIP (April 2024)
   and UBA REP-0995 WEM/WAM 2025. [V] [D]
2. A value outside its band is marked in the report and does not fail the run. [D]

**Rationale and sources.** Comparisons with plans are plausibility bands, not validation
checks. ÖNIP,
https://www.bmwet.gv.at/Services/Publikationen/publikationen-energie/netzinfrastrukturplan.html;
UBA REP-0995, https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0995.pdf (both
retrieved 2026-11-30).

**Benefit / effort.** Medium: makes the plausibility of Austrian electricity demand checkable.
Low: report table and plot.

### F-VC-09-REQ-02 — Future biomethane and solid biomass use are shown against Austrian plans

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [M] [V] [D] | [F-VC-09](../FEATURE-MAP.md#f-vc-09), [F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-RG-01](../FEATURE-MAP.md#f-rg-01) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the modelled biomethane and the uses of
solid biomass per horizon next to the Austrian plans, so that I can tell whether a result is a
plan, a model artefact or a finding.

**Description.** The plans are plausibility bands, not targets: a deviation is reported and
explained, not tuned away. BM supplies the biomass-use categories ([F-BM-03](../FEATURE-MAP.md#f-bm-03)); legal targets
are RG's.

**Acceptance criteria.**
1. Plausibility check: per horizon, biomethane from upgrading and from BioSNG is reported next to
   ÖNIP (6.8 TWh injection in 2030, 10.7 TWh in 2040; pp. 65, 97). [V] [D]
2. Per horizon, Austrian solid biomass use is reported per BM use category (boilers, district
   heat, industry, CHP, bioH2, BioSNG, liquids) next to the supply and net imports. [M]
3. Plausibility check: total Austrian bioenergy use per horizon is reported next to the KLIEN
   study (bioenergy 59–72 TWh/a in 2040, Kurzfassung March 2026). [V] [D]
4. A value outside its band is marked in the report and does not fail the run. [D]

**Benefit / effort.** Medium: makes the plausibility of Austrian bioenergy use checkable. Low:
reporting.

### F-VC-09-REQ-03 — Future Austrian methane demand and transport are shown against ÖNIP and LFiP

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] [D] | [F-VC-09](../FEATURE-MAP.md#f-vc-09), [F-GG-16](../FEATURE-MAP.md#f-gg-16) |

**User story.** As an AGGM stakeholder (management, ÖNIP), I want the Austrian methane demand and the
transported volumes of 2030 and 2040 next to the national plans, so that I can explain where the model
departs from them.

**Description.** The plans are plausibility bands, not targets. Compared are the total Austrian methane
demand and the transport volumes, transit included, on the definitions of each plan and in lower
heating value.

**Acceptance criteria.**
1. Plausibility check: for 2030 and 2040 the report shows Austrian methane demand and transport volumes
   next to ÖNIP (April 2024) and the LFiP scenarios of the latest edition, each named with edition and
   page. [V] [D]
2. A value outside its band is marked in the report and does not fail the run. [D]

**Depends on.** [F-GG-16-REQ-01](gasgrid.md#f-gg-16-req-01--transit-and-border-flows-as-a-reported-output). Research check: methane demand and transport volumes of
ÖNIP and LFiP for 2030 and 2040 with their definitions, done before implementation.

**Benefit / effort.** High: methane is AGGM's main quantity and has no such comparison yet. Low: one table
once the plan values are collected.

### F-VC-10-REQ-01 — Every country-specific change outside Austria has a documented reason

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [I] | [F-VC-10](../FEATURE-MAP.md#f-vc-10), [F-OT-02-REQ-05](opentyndp.md#f-ot-02-req-05--country-scope-of-tyndp-data) |

**User story.** As an external researcher, I want to know where PyPSA-AT departs from the
PyPSA-Eur standard outside Austria, so that I can judge the European context of its results.

**Description.** Austrian datasets apply only to Austria, Germany follows PyPSA-DE, and every
other country follows the PyPSA-Eur standard unless there is a reason. Any country-specific
change by the AT layer or by PyPSA-DE — data or parameters applied to a named country other than
Austria, or to Germany beyond PyPSA-DE — is allowed when its reason and source are documented in
its owning domain. Settings that act on every country alike (cost assumptions, topology, solver
settings) are not country-specific and are out of scope. One documentation page lists these
changes: change, countries, reason, source, owning domain. A change without a documented reason
is a finding of its owning domain.

**Acceptance criteria.**
1. The table lists every country-specific change outside Austria with countries,
   reason, source and owning domain. [I]
2. Every change in the table points to the requirement of its owning domain. [I]

**Benefit / effort.** Low: transparent European context, no effect on results. Low: a table.

### F-VC-12-REQ-01 — The configuration settings of two runs can be compared

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [D] | [F-VC-12](../FEATURE-MAP.md#f-vc-12) |

**User story.** As an AGGM modeller, I want to see every setting in which two runs differ, so that
I can explain why their results differ.

**Description.** Given two result folders, a pixi task runs a Python script that writes a file
listing every configuration setting whose effective value differs between the two runs, with both
values. The script reads the effective configuration from the solved networks of each result
folder. The names of the runs (`run.prefix`, `run.name`) are not compared, because two result
folders always differ in them; the file names both folders instead.

**Acceptance criteria.**
1. For two result folders, the pixi task writes a file that lists every differing setting of the effective configuration,
   except `run.prefix` and `run.name`, with both values and no equal setting. [D]
2. Two runs of the same configuration produce an empty list, also when their names differ. [D]

**Rationale and sources.** WF hands the configuration comparison to VC (WF non-goal
"configuration-diff tool").

**Benefit / effort.** Low: explains run differences, no effect on results. Low: a diff of two
files.

## Relevant related domains and requirements

| Item | Owner | VC role |
|---|---|---|
| Calibration and validation checks of each sector (demand, fleet, hydro, gas, biomass, renewables, heat, transport, industry, CO2) | sector domains | calibration target table ([F-VC-02-REQ-01](#f-vc-02-req-01--one-table-lists-every-calibration-target)), default tolerances ([F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check)), parts rule ([F-VC-05-REQ-03](#f-vc-05-req-03--parts-are-checked-first-a-total-only-where-it-adds-information)) |
| Electricity-demand checks: regional base load, 2025 E-Control bridge, PEMMDB, base-year hourly profile | ED §4.6 | tolerances only |
| Pump full-load hours, reservoir level path and PHS cycles | HY §4.4 ([F-HY-10-REQ-02](hydropower.md#f-hy-10-req-02--pumping-full-load-hours-plausible-against-the-e-control-history), [F-HY-01-REQ-04](hydropower.md#f-hy-01-req-04--storage-operation-conventions)) | tolerances only |
| Heat validation, 2025 DH supply mix, plausibility of gas-fired heat after 2030 | HT §4.7 ([F-HT-11](../FEATURE-MAP.md#f-ht-11)) | tolerances fixed before looking ([F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)), plausibility-band format |
| Industry base-year checks (Loads on the gate boundary, process emissions, NEFI 2025, production, waste heat) | IN §4.8 ([F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-09](../FEATURE-MAP.md#f-in-09)) | tolerances fixed before looking ([F-VC-05-REQ-05](#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)) |
| The Austrian archive, the kept lines, the NTCs and the loss model of the electricity grid | EG §4.2 ([F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-EG-02](../FEATURE-MAP.md#f-eg-02), [F-EG-06](../FEATURE-MAP.md#f-eg-06)) | grid and NTC checks ([F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map), [F-VC-03-REQ-05](#f-vc-03-req-05--osm-rated-capacity-and-tyndp-ntc-agree-per-austrian-border)) |
| Bioenergy plant mapping, biomass categories and use categories | BM §4.12 ([F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-BM-04-REQ-01](biomass.md#f-bm-04-req-01--a-documented-rule-maps-bioenergy-plants-to-carriers)) | bioenergy fleet checks ([F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)), wet share ([F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics)), future use ([F-VC-09-REQ-02](#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans)) |
| Base-year buildout rule; first-appearance list and its test | TC §4.16 ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source) criterion 2) | Austrian check [F-VC-08-REQ-01](#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year); counterfactual [F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) |
| TYNDP corridors, also in the base year, and their check and table of bound, value, slack and dual after every solve | OT §4.17 ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)), SC ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 6) | none: covered there |
| Austrian non-grid projects as corridors up to the last restricted year; grid projects | SC ([F-SC-06-REQ-03](solve-constraints.md#f-sc-06-req-03--non-grid-projects-as-technology-corridors), [F-SC-06-REQ-01](solve-constraints.md#f-sc-06-req-01--shared-infrastructure-project-register)) | none: covered there |
| Cross-border solid biomass trade against Comext, Energiebilanz and Biomasseverband | BM §4.12 ([F-BM-05-REQ-01](biomass.md#f-bm-05-req-01--cross-border-solid-biomass-trade-is-bounded-per-border)) | tolerances only |
| European base-year fleet, deduplication and completeness checks; the 2025 E-Control fleet references | PP §4.5 ([F-PP-09](../FEATURE-MAP.md#f-pp-09), [F-PP-11](../FEATURE-MAP.md#f-pp-11)) | tolerances; PP's input data checks stay active during the interim rule of [F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) |
| Validation report as a run output, target `all_at`, regular runs; the CI parameter that switches relaxed checks on | WF §7 ([F-WF-06](../FEATURE-MAP.md#f-wf-06), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-WF-12](../FEATURE-MAP.md#f-wf-12), §7.5) | failure handling ([F-VC-03-REQ-01](#f-vc-03-req-01--the-validation-report-is-always-kept-and-a-failure-flags-the-run)); list of checks relaxed in CI ([F-VC-03-REQ-02](#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why)) |
| Test layout, CI, result-change statement, objective drift pin | EQ §11 ([F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-16](../FEATURE-MAP.md#f-eq-16), [F-EQ-17](../FEATURE-MAP.md#f-eq-17)) | reference values ([F-VC-05](../FEATURE-MAP.md#f-vc-05)) |
| Solver quality figures and tolerances | PF §10 ([F-PF-03](../FEATURE-MAP.md#f-pf-03)), SC | node-size check ([F-VC-06](../FEATURE-MAP.md#f-vc-06)) |
| Weather years, validation resolutions 3H and `1460seg`, the comparison study of 3H and `1460seg` | SP §4.1 ([F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles), [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release), [F-SP-05](../FEATURE-MAP.md#f-sp-05)), SN §6 ([F-SN-03](../FEATURE-MAP.md#f-sn-03)) | check split per weather year and resolution ([F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)); 3H against `1460seg` ([F-VC-06-REQ-02](#f-vc-06-req-02--3h-and-1460seg-runs-give-the-same-austrian-results)) |
| The 2025 cutout as a registered dataset | DA §5 ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | base-year checks with weather year 2025 ([F-VC-03-REQ-03](#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)) |
| Effective configuration per result folder | WF §7 ([F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)) | none: the diff of two runs reads the solved networks ([F-VC-12](../FEATURE-MAP.md#f-vc-12)) |
| Regular runs in AGGM's private GitLab | esminfra, not PyPSA-AT | — |

## Non-goals

- **Full-load-hour paths over the horizons.** Reason: the sources assume constant
  availability, and the current implementation is sufficient.
- **Endogenous demand** (industry sectors, heat, transport). Reason: a far-future candidate at
  most; calibrated demand stays exogenous.
- **Repeated solves while calibrating as a requirement.** Reason: a normal part of implementing a
  requirement.
- **Austrian-style calibration of other countries.** Reason: no resources and no knowledge for the
  same care outside Austria; changes need a documented reason ([F-VC-10-REQ-01](#f-vc-10-req-01--every-country-specific-change-outside-austria-has-a-documented-reason)).
- **VC checks of corridors, project bounds and first-appearance years.** Reason: SC re-evaluates
  every register row after the solve and OT and TC test them.
- **Open-TYNDP data as a pass-or-fail reference.** Reason: they are a model input, not
  independent.
- **Hard checks of future horizons against plans.** Reason: the model optimises and may depart
  from plans; plans are plausibility bands.
- **Plausibility bands on exogenous future demand.** Reason: an input is checked exactly as a
  calibration target.
- **Reviving the validator bot.** Reason: archived upstream, needs its own infrastructure and an
  output format PyPSA-AT does not produce; a successor is a candidate.
- **Sector checks in this domain.** Reason: each sector domain owns its checks. Exceptions are the
  grid checks ([F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map), [F-VC-03-REQ-05](#f-vc-03-req-05--osm-rated-capacity-and-tyndp-ntc-agree-per-austrian-border)) and the bioenergy fleet
  checks ([F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control)).
- **Describing known defects.** Reason: defects belong to the planning step.

## Known shortcomings

- **No validation of foreign results before the counterfactual run.** Until the counterfactual
  run of [F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) exists, foreign base-year fleets and dispatch are checked only by the
  PyPSA-Eur standard and PP's input data checks, so errors abroad that shift Austrian trade can go
  unseen. The counterfactual run and the checks that follow it remove it.
- **No Swiss reference for the wet biomass share.** Switzerland is not checked in
  [F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics). The research check of that requirement removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| PEMMDB of the first TYNDP year against the powerplantmatching fleet still operating, per non-AT/DE country and technology | OT specification | VC / PP / OT |
| Circular trade (flows that pass through several countries without serving demand) as a finding for every weather year | VC specification | VC |
| Evaluate the successors of the validator bot (pypsa-app, snakedispatch) for an automatic comparison of `main` and a pull request on AGGM infrastructure | VC specification | VC / EQ |
| More glossary terms for validation and calibration | VC specification | VC |
| Austrian fleet after the last restricted year (default 2040) against ÖNIP 2040 and later national plans, as a plausibility band | VC specification | VC |
| Plausibility of endogenous future demand beyond the electricity total (hydrogen, sector coupling) | VC specification | VC |
| Price plausibility (annual mean and spread of AT prices against EPEX and THE), qualitative | — | VC |
| Comparison of optimised NUTS3 demand with the AGGM estimates ([F-IN-14](../FEATURE-MAP.md#f-in-14)) | — | IN / VC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Statistik Austria, Energiebilanzen 1970–2025 (published 2026-10-30), https://www.statistik.at/statistiken/energie-und-umwelt/energie/energiebilanzen | [F-VC-01-REQ-02](#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance) | 2026-11-30 |
| Statistik Austria, Nutzenergieanalyse (reference year 2024; 2025 due 2026-12-11), https://www.statistik.at/statistiken/energie-und-umwelt/energie/nutzenergieanalyse | [F-VC-02](../FEATURE-MAP.md#f-vc-02) | 2026-11-30 |
| E-Control, Betriebsstatistik 2025 (dataset `e-control` in the dataset registry ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned))); dated publication page missing | [F-VC-07-REQ-01](#f-vc-07-req-01--base-year-electricity-trade-matches-e-control-in-total-and-per-neighbour) | — |
| ENTSOG Transparency Platform, https://transparency.entsog.eu | [F-VC-07-REQ-02](#f-vc-07-req-02--base-year-gas-flows-are-reported-next-to-entsog-per-border-point) | 2026-11-30 |
| ÖNIP, final version April 2024, https://www.bmwet.gv.at/Services/Publikationen/publikationen-energie/netzinfrastrukturplan.html; publication date per APG, press release 2024-04-02, https://pb1-medien.apg.at/im/dl/pboxx-pixelboxx-25517/PA_ÖNIP_02042024_FINAL.pdf | [F-VC-09-REQ-01](#f-vc-09-req-01--future-austrian-electricity-demand-is-shown-against-projected-values), [F-VC-09-REQ-02](#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans) | 2026-12-10 |
| E-Control, Bestandsstatistik and Betriebsstatistik 2025 (Datenstand May 2026; dataset `e-control`) | [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control) | 2026-11-04 |
| E-Control, EAG-Monitoringbericht 2026 (Tab. 1, 13, 19) | [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control) | 2026-10-15 |
| E-Control, Anlagenregister (`anlagenregister 2026-08`) | [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control), [F-VC-05-REQ-07](#f-vc-05-req-07--solid-biomass-chp-fleet-matches-e-control) | 2026-10-15 |
| AGGM inGRID (biogas plant list) | [F-VC-05-REQ-06](#f-vc-05-req-06--biogas-chp-fleet-matches-e-control) | — |
| Eurostat, energy balances `nrg_bal_c` (primary production 2024, data updated 2026-08-27) | [F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics) | 2026-10-15 |
| JRC ENSPRESO (`enspreso_biomass` 2019-06-20, `ENS_Med`) | [F-VC-05-REQ-08](#f-vc-05-req-08--wet-versus-solid-biomass-outside-austria-is-checked-against-statistics) | 2026-10-15 |
| KLIEN study on Austrian biomass potentials, Kurzfassung March 2026 | [F-VC-09-REQ-02](#f-vc-09-req-02--future-biomethane-and-solid-biomass-use-are-shown-against-austrian-plans) | 2026-10-15 |
| APG, *Power grid Austria* page (about 7,000 system-km at 380, 220 and 110 kV) | [F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map) | 2026-10-23 |
| ENTSO-E grid map, edition 2024 (downloads updated 2024-11-20) | [F-VC-03-REQ-04](#f-vc-03-req-04--the-austrian-transmission-grid-matches-apg-and-the-entso-e-grid-map) | 2026-10-23 |
| ENTSO-E, TYNDP 2026 (CC BY 4.0): `ReferenceGrid_Electricity.xlsx` | [F-VC-03-REQ-05](#f-vc-03-req-05--osm-rated-capacity-and-tyndp-ntc-agree-per-austrian-border) | 2026-12-16 |
| Umweltbundesamt REP-0995, Energie- und Treibhausgasszenarien 2025 (WEM/WAM), https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0995.pdf | [F-VC-09-REQ-01](#f-vc-09-req-01--future-austrian-electricity-demand-is-shown-against-projected-values) | 2026-11-30 |
| ENTSO-E/ENTSOG TYNDP 2024 scenarios report (January 2025) | [F-VC-08](../FEATURE-MAP.md#f-vc-08) | 2026-11-30 |
| HiGHS option definitions, https://ergo-code.github.io/HiGHS/dev/options/definitions/; Gurobi parameter reference, https://docs.gurobi.com/projects/optimizer/en/current/reference/parameters.html | [F-VC-05-REQ-02](#f-vc-05-req-02--default-tolerances-per-kind-of-check), [F-VC-06](../FEATURE-MAP.md#f-vc-06) | 2026-11-30 |
| Sargent, R. G. (2013), Verification and validation of simulation models, J. Simulation 7(1):12–24, doi:10.1057/jos.2012.20 | glossary | 2026-11-30 |
| ACER Decision 07/2025, ERAA 2024 Annex 1 (forced-outage rates); Danish Energy Agency technology data (via PyPSA technology-data) | non-goal full-load-hour paths | 2026-11-30 |
| Mertens, Poncelet, Duerinck, Delarue (2020), Applied Energy: representation of neighbouring countries | [F-VC-08-REQ-02](#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays) | 2026-12-01 |
| PyPSA-Eur validation documentation, https://pypsa-eur.readthedocs.io/en/latest/validation.html | [F-VC-01](../FEATURE-MAP.md#f-vc-01) | 2026-11-30 |
