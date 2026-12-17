# §4.19 Model coupling

## Requirements index

| ID | Description |
|---|---|
| [F-MC-01-REQ-01](#f-mc-01-req-01--iamc-export-on-demand) | A solved run is exported to IAMC variables by one on-demand workflow target that is not part of the default target `all_at`; it is the only IAMC export path in PyPSA-AT. |
| [F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at) | The IAMC export code and the IAMC variable definitions are vendored into PyPSA-AT, run in the PyPSA-AT environment and keep the variable set of the recorded upstream commit unchanged. |
| [F-MC-01-REQ-03](#f-mc-01-req-03--the-export-is-complete-or-fails) | The export produces every variable of the set for every region and horizon, from the run folder and pinned datasets only, or it fails. |
| [F-MC-01-REQ-04](#f-mc-01-req-04--every-export-carries-provenance-and-licence) | Every exported file states the PyPSA-AT version and git commit, the run and the licence. |
| [F-MC-01-REQ-05](#f-mc-01-req-05--the-export-is-maintained-with-the-model) | The export is tested on every change of the model and is guaranteed for networks solved with the same PyPSA-AT commit. |
| [F-MC-01-REQ-06](#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer) | Exported results can be uploaded to an IIASA Scenario Explorer instance after human review: manually in the MVP, through the API after the MVP. |

## Introduction

Model coupling covers what PyPSA-AT hands to partner models, in which form, and how partners
trace it back to a run. All coupling is soft coupling: the partner models run on their own, and
PyPSA-AT offers a well-defined IAMC reporting layer ([F-MC-01](../FEATURE-MAP.md#f-mc-01)). Research projects are the first
users: the partner reads the IAMC variables of PyPSA-AT into its own models and owns everything
on its side, including configurations derived from partner results.

MC owns model coupling, not data inputs (both as defined in the glossary): a published model
result that PyPSA-AT reads like any other source belongs to the sector domain that uses it,
and DA governs it ([F-DA-01](../FEATURE-MAP.md#f-da-01)…04). Every partner that couples with PyPSA-AT uses the export
contract of [F-MC-01](../FEATURE-MAP.md#f-mc-01). Further requirements of a coupling project, such as inputs it feeds
back into PyPSA-AT, are added with that project.

```mermaid
flowchart LR
    AT(("PyPSA-AT"))
    subgraph REF["Reference only: documentation"]
        DE["PyPSA-DE / Ariadne KN2045_Mix<br/>inherited settings, kept as is<br/>changing it: non-goal"]
    end
    subgraph IN["One-way input"]
        BX["Other partner results as one-sided inputs<br/>to be added in the future"]
    end
    subgraph OUT["One-way output: contract F-MC-01"]
        BO["Research projects<br/>(CGE and other partner models)<br/>MVP"]
        II["IIASA Scenario Explorer<br/>manual upload in the MVP"]
        AP["Other one-sided outputs as inputs for partner models<br/>to be added in the future"]
    end
    subgraph IT["Iterative soft-link"]
        LO["Partner loop, manual runs<br/>candidate"]
    end
    subgraph HL["Hard-link"]
        JO["Joint optimisation<br/>non-goal"]
    end
    DE -. settings .-> AT
    BX --> AT
    AT -- IAMC --> BO
    AT -- IAMC --> II
    AT -- IAMC --> AP
    AT <-. iterations .-> LO
    JO -. not done .- AT
```

## Non-functional Requirements

### F-MC-01-REQ-04 — Every export carries provenance and licence

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-MC-01](../FEATURE-MAP.md#f-mc-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08) |

**User story.** As an external researcher, I want every IAMC file from PyPSA-AT to say exactly
which model version and run produced it and under which terms I may use it, so that I can
cite, reproduce and pass on the numbers.

**Description.** Each exported file carries the PyPSA-AT version and git commit of the run,
the run name and scenario, and the licence of the result from the network metadata
([F-DA-09-REQ-03](data.md#f-da-09-req-03--every-result-states-its-licence)). The IAMC code and its definitions
are vendored ([F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at)), so the PyPSA-AT commit identifies them as well. The export
metadata carries no data class: the AGGM estimates are published under CC-BY-4.0.

**Acceptance criteria.**
1. Every exported file names the PyPSA-AT version and git commit, the run name and the
   scenario. [T]
2. Every exported file names the licence recorded in the solved network. [T]
3. An export of a run whose git commit is unknown or whose working tree was dirty says so in
   the metadata. [T]

**Depends on.** [F-SC-08](../FEATURE-MAP.md#f-sc-08) (git commit and dirty flag in `n.meta`).

**Benefit / effort.** Low: traceability of exports, no effect on results. Low: a few metadata
fields.

### F-MC-01-REQ-05 — The export is maintained with the model

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-MC-01](../FEATURE-MAP.md#f-mc-01) |

**User story.** As an AGGM modeller, I want to learn at once when a model change breaks the
IAMC export, so that the reporting layer stays usable for data exploration and future
partners.

**Description.** The automated tests run the export on the test run of the continuous
integration, so that new carriers, renamed
components or upstream merges cannot silently break the reporting layer. The export lives in
the PyPSA-AT repository and is guaranteed only for networks solved with the same PyPSA-AT
commit; a network solved with an older commit is exported by checking out that commit.

**Acceptance criteria.**
1. Continuous integration runs the export on its test run and fails on any error or empty
   variable. [T]
2. A change that adds or renames a carrier that the export reads fails a test until the
   mapping is updated. [T]

**Depends on.** [F-MC-01-REQ-01](#f-mc-01-req-01--iamc-export-on-demand); [F-EQ-02](../FEATURE-MAP.md#f-eq-02) (CI test run).

**Benefit / effort.** Low: keeps the reporting layer usable, no effect on results. Low: one CI
test and a carrier-mapping check.

## Functional Requirements

### F-MC-01-REQ-01 — IAMC export on demand

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-MC-01](../FEATURE-MAP.md#f-mc-01) |

**User story.** As an external researcher, I want to obtain the IAMC variables of any solved
PyPSA-AT run with one documented command, so that I can feed them into my own model without
reading PyPSA-AT internals.

**Description.** PyPSA-AT has one on-demand workflow target (a Snakemake target rule that is
requested by name) that turns the solved networks of a run into IAMC variables, per model region and for Austria as a whole, for every planning horizon. It offers the two outputs of the partner
package: yearly values, and time series with one value per snapshot. The default workflow target `all_at` does not
build the export. This target is the only IAMC export path in PyPSA-AT. The script
`scripts/pypsa-at/export_iamc_variables.py` is removed once the new target exists.

**Acceptance criteria.**
1. One documented workflow target exports the IAMC variables of a finished run without
   re-solving it. [T]
2. The default workflow target `all_at` does not build the export. [T]
3. The export covers every planning horizon and every model region of the run, and the sum or mean for
   Austria. [T]
4. The export writes yearly values by default and time series per snapshot on request. [T]
5. PyPSA-AT contains exactly one IAMC export path. [I]

**Depends on.** [F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at).

**Benefit / effort.** Low: reporting for partner models, no effect on PyPSA-AT results. Low: one
target and removal of the old script.

### F-MC-01-REQ-02 — The IAMC code and definitions are part of PyPSA-AT

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-MC-01](../FEATURE-MAP.md#f-mc-01) |

**User story.** As an AGGM modeller, I want the IAMC export and its variable definitions to
live in the PyPSA-AT repository, so that an export never fails because two tools need
different library versions and no second copy of the definitions drifts away.

**Description.** The IAMC code of `maxnutz/pypsa_validation_processing` and the IAMC variable
definitions it uses (from `iiasa/energy-scenarios-at-workflow`) are vendored into PyPSA-AT and
adapted to the PyPSA-AT environment. The variable set and the definitions stay those of a
recorded upstream commit; PyPSA-AT does not extend or rename them for the MVP. After it the set grows step by step; a partner that
needs more proposes it by pull request. The vendored
copies keep the upstream licence notices and record the upstream commits they were taken
from; updates are taken over from upstream by a deliberate version bump.

**Acceptance criteria.**
1. The export runs in the default PyPSA-AT environment with the PyPSA version of the model. [T]
2. The exported variable names, units and definitions equal those of the vendored
   definitions. [T]
3. The vendored code and definitions keep the upstream MIT licence notices and name their
   upstream repositories and commits. [I]
4. Taking over a new upstream commit is one documented step that updates the recorded
   commit. [I]

**Rationale and sources.** The partner package cannot be installed next to PyPSA-AT, because
nomenclature-iamc requires pandas < 3 (dry run of 2026-11-16).

**Benefit / effort.** Low: one environment and one copy of the definitions, no effect on
results. Medium: vendoring and adapting the code to the PyPSA-AT environment.

### F-MC-01-REQ-03 — The export is complete or fails

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-MC-01](../FEATURE-MAP.md#f-mc-01), [F-DA-01](../FEATURE-MAP.md#f-da-01) |

**User story.** As an external researcher, I want an export to contain every variable it
promises, so that a gap in my model input never goes unnoticed.

**Description.** The export produces every variable of the vendored set for every region and
horizon from the run folder and pinned PyPSA-AT datasets alone. Auxiliary inputs the variables
need, such as industry non-energy shares, are pinned datasets of PyPSA-AT; DA registers them
([F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry)). The vendored IAMC code and definitions need no registry row. A variable that
cannot be computed fails the export instead of being skipped with a warning.

**Acceptance criteria.**
1. The export of a run contains every variable of the set for every exported region and
   horizon, with no empty value. [T]
2. A missing input, an unknown carrier or a variable that cannot be computed stops the export
   with an error that names the variable. [T]

**Depends on.** [F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at); [F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry).

**Benefit / effort.** Low: complete partner input, no effect on PyPSA-AT results. Medium:
pinning the auxiliary inputs and the completeness check.

### F-MC-01-REQ-06 — Results can be published on the IIASA Scenario Explorer

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST (manual upload); SHOULD after the MVP (API upload) | [D] [I] | [F-MC-01](../FEATURE-MAP.md#f-mc-01), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) |

**User story.** As an AGGM stakeholder (management), I want selected PyPSA-AT scenarios
published on the IIASA Scenario Explorer, so that researchers and the public can explore and
compare them with other models.

**Description.** An export can be uploaded to an IIASA Scenario Explorer project instance. In
the MVP the upload is a documented manual step; after the MVP it runs programmatically through
the API of the instance. The export passes the validation of the instance (model and scenario
naming, variable names, units, region names). An export is uploaded only after a human has reviewed it; only then do the
results count as published. It is uploaded only from a run whose result licence is CC-BY-4.0, which needs the
licence-clean demand key ([F-ED-03-REQ-02](electricity-demand.md#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies)); the licence of the instance is recorded with the upload.

**Acceptance criteria.**
1. An export passes the validation of the chosen Scenario Explorer instance without manual
   edits. [D]
2. The manual upload is documented step by step. [I]
3. Every upload records the instance, its licence, the date and the person who reviewed the export. [I]
4. After the MVP, one command uploads a reviewed export through the API of the instance. [D]
5. Every uploaded export carries the licence CC-BY-4.0. [I]

**Depends on.** [F-MC-01-REQ-03](#f-mc-01-req-03--the-export-is-complete-or-fails), [F-MC-01-REQ-04](#f-mc-01-req-04--every-export-carries-provenance-and-licence).

**Benefit / effort.** Low: visibility and comparability, no effect on results. Medium: fixing
naming and units until the instance validation passes, and the API upload.

## Relevant related domains and requirements

| Item | Owner | MC role |
|---|---|---|
| Git commit, dirty flag and input tables in `n.meta` | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | the export metadata reads them ([F-MC-01-REQ-04](#f-mc-01-req-04--every-export-carries-provenance-and-licence)) |
| Registry, archives and licence of datasets, including the registry row of every auxiliary input of the export and of the AGGM estimates | DA §5 ([F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)) | the export reads only registered auxiliary inputs ([F-MC-01-REQ-03](#f-mc-01-req-03--the-export-is-complete-or-fails)) |
| AGGM estimates for future Austrian demand as a data input | IN §4.8 ([F-IN-14](../FEATURE-MAP.md#f-in-14)) | none: data input, not coupling |
| Production factors per country, sector and year; they can be filled by hand from a partner model | IN §4.8 ([F-IN-08-REQ-01](industry.md#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year)) | candidate: CGE activity indices as input |
| Statistics store and NetCDF store | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | the export reads the solved run |
| Workflow targets and the rule against new wildcards; iterations with a partner model are separate runs, not a new wildcard | WF §6.5 ([F-WF-01-REQ-04](workflow.md#f-wf-01-req-04--two-wildcards-and-no-new-ones)) | none: the iterative soft-link stays a candidate |
| PyPSA-DE layer; the Ariadne coupling stays fixed to `KN2045_Mix` | EQ §11 ([F-EQ-11](../FEATURE-MAP.md#f-eq-11)) | none: MC holds no requirement on the PyPSA-DE layer |
| Source of the Austrian `co2_budget_national` values (side finding of the MC code trace) | CA §4.14 ([F-CA-01-REQ-01](carbon-accounting.md#f-ca-01-req-01--sourced-budget-values-and-documentation-that-matches-the-model)) | none |
| PyPSA-DE cross-border AC rating on Austrian lines (side finding of the MC code trace) | EG §4.2 ([F-EG-06-REQ-02](electricitygrid.md#f-eg-06-req-02--line-rating-70--on-every-ac-line-ntc-in-tandem-at-the-border)) | none |

## Non-goals

- **Hard-linking PyPSA-AT with another model (joint optimisation).** Reason: only soft
  coupling.
- **The partner side of the coupling.** Reason: any research institute's side of the coupling
  is independent of the project, including configurations derived from partner results;
  PyPSA-AT provides no interface for it in the MVP.
- **A generic import contract, partner provenance fields, a coupled-run archive and a
  coupling register.** Reason: PyPSA-AT provides the export; how partner data enter a run
  depends on the coupling project and cannot be foreseen. `run.prefix` can carry partner and
  iteration information.
- **Extending the IAMC variable set for the MVP.** Reason: the variables of the partner
  repository are kept as they are ([F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at)); new variables such as
  investments come through the partner repository and a version bump.
- **Changing the PyPSA-DE / Ariadne coupling.** Reason: it stays fixed to `KN2045_Mix`; it may
  be investigated for defective code or broken upstream assumptions.
- **The PyPSA-DE IAMC reporting rules (`export_ariadne_variables` and siblings).** Reason: not
  part of the AT targets; the export of [F-MC-01-REQ-01](#f-mc-01-req-01--iamc-export-on-demand) is the only IAMC export path.
- **Published model results used as datasets (NEFI, JRC-IDEES, ENSPRESO, technology-data,
  AGGM estimates).** Reason: data inputs of the sector domains, governed by DA
  ([F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry)).
- **TYNDP and ENTSOG boundary data.** Reason: OT (§4.17) owns them.

## Known shortcomings

- **Export only for networks of the same commit.** A network solved with an older PyPSA-AT
  commit cannot be exported with the current code; it is exported by checking out that commit
  ([F-MC-01-REQ-05](#f-mc-01-req-05--the-export-is-maintained-with-the-model)). An export contract that is stable across commits would remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Industry activity indices of a CGE model (`Industry Activity Level\|<sector>`, IAMC) as the Austrian production factors of [F-IN-08-REQ-01](industry.md#f-in-08-req-01--one-knob-scales-production-per-country-sector-and-year) | MC domain analysis | MC / IN |
| Optimised hydrogen import profiles: a separate model of the exporting regions (RES, flexibility, electrolysis) computes import profiles per corridor and weather year; PyPSA-AT reads them as exogenous input in place of the flat band of [F-H2-01-REQ-02](h2.md#f-h2-01-req-02--flat-delivery-of-every-import-band) | AGGM expert input | MC / H2 |
| Carbon-cycle model for biomass availability and land-use CO2; BM owns the potentials, CA the LULUCF scope ([F-MC-03](../FEATURE-MAP.md#f-mc-03)) | — | MC / BM / CA |
| Further partner results as PyPSA-AT input (e.g. prices or value added from a CGE model) | — | MC |
| Iterative soft-link with a partner model: each iteration is a separately configured, manually started run with its own run name; the iteration number is recorded in the run's provenance; convergence rule agreed with the partner | MC domain analysis | MC |
| Export to AGGM planning tools (LFiP, KNEP, hydraulic tools) for plausibility checks | — | MC / GG |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| `maxnutz/pypsa_validation_processing`, commit `ec953ef` of 2026-11-11 (no release), MIT | IAMC variable set and code to vendor ([F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at)) | 2026-11-16 |
| `iiasa/energy-scenarios-at-workflow`, commit `7298df9` of 2026-04-15, MIT | IAMC variable definitions to vendor ([F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at)) | 2026-11-16 |
| `maxnutz/eurostat-energy-balance_processing`, 2026-10-29, MIT | industry non-energy shares needed by five variables of the set ([F-MC-01-REQ-03](#f-mc-01-req-03--the-export-is-complete-or-fails)) | 2026-11-16 |
| `infra-ensure/coupling-variables`, draft of 2026-11-11, licence not checked | the partner's planned coupling variables (investment, annualised CAPEX, prices, industry activity); partner side (candidates) | 2026-11-16 |
| IAMC `nomenclature` and `common-definitions` (nomenclature-iamc 0.32.1, pyam-iamc 4.0.1), CC0 (common-definitions), https://nomenclature-iamc.readthedocs.io | variable naming, units, country and NUTS region codes ([F-MC-01-REQ-02](#f-mc-01-req-02--the-iamc-code-and-definitions-are-part-of-pypsa-at), [F-MC-01-REQ-06](#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer)) | 2026-11-16 |
| IIASA Scenario Explorer documentation, https://docs.ece.iiasa.ac.at/scenario-databases.html | upload process, per-project instances and licences ([F-MC-01-REQ-06](#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer)) | 2026-11-16 |
| Odenweller et al., REMIND–PyPSA-Eur soft coupling, arXiv:2510.04388 | reference for iterative soft-linking and convergence rules (candidates) | 2026-11-16 |
| Wene (1996), Energy 21(9):809–824 | typology of soft-link, hard-link and integrated coupling (introduction) | 2026-11-16 |
| Böhringer & Rutherford (2008), Energy Economics 30(2):574–596 | typology of soft-link, hard-link and integrated coupling (introduction) | 2026-11-16 |
