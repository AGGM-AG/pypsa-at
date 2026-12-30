# §6, §7 Workflow and configuration

## Requirements index

| ID | Description |
|---|---|
| [F-WF-01-REQ-01](#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last) | Upstream defaults, PyPSA-DE, `config.at.yaml`, `plotting.at.yaml` and the scenario file load in a fixed order; last wins. |
| [F-WF-01-REQ-02](#f-wf-01-req-02--at-settings-live-under-mods-data-is-the-only-exception) | Every AT setting lives under `mods`; `data` is the only exception; AT feature keys outside `mods` are migrated. |
| [F-WF-01-REQ-03](#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name) | Long-lived scenarios live in `scenarios.manual.yaml` as deltas and are selected by `run.name`. |
| [F-WF-01-REQ-04](#f-wf-01-req-04--two-wildcards-and-no-new-ones) | `{run}` and `{horizon}` are the only wildcards; no new wildcard is added. |
| [F-WF-02-REQ-01](#f-wf-02-req-01--one-enable-toggle-per-feature) | Every `mods` feature block has `enable` as its first key; toggles are per feature, not per rule; scalar parameters sit inside their feature block. |
| [F-WF-02-REQ-02](#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together) | A toggle selects inputs with `branch()` and the code reads the same key; with toggles off, every `_at` rule of the enabled features still runs. |
| [F-WF-03-REQ-01](#f-wf-03-req-01--at-rule-files-mirror-upstream-modules-they-override) | AT overrides live in same-named AT rule files; AT-only rule files need no upstream counterpart. |
| [F-WF-03-REQ-02](#f-wf-03-req-02--overrides-by-rule-inheritance-and-the-_at-suffix) | Upstream rules change only through `use rule … as …_at with:` plus `ruleorder`; every AT rule name ends in `_at`. |
| [F-WF-03-REQ-03](#f-wf-03-req-03--required-at-overrides-appear-in-the-graph-of-all_at) | An automated test proves that default-enabled features use required `_at` overrides in `all_at`. |
| [F-WF-04-REQ-01](#f-wf-04-req-01--network-changes-at-the-latest-possible-hook) | Network changes enter through four hooks in a fixed order, each as late as possible. |
| [F-WF-04-REQ-02](#f-wf-04-req-02--new-functionality-as-new-at-files) | New functionality comes as new AT files plus rewiring: data preparation in `scripts/pypsa-at`, network changes in `mods`. |
| [F-WF-04-REQ-03](#f-wf-04-req-03--pass-through-components-without-investment-cost-have-fixed-infinite-capacity) | Pass-through components without investment cost have fixed infinite capacity. |
| [F-WF-05-REQ-01](#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe) | Scenarios share no resources, and each builds its clustering outputs from its own clustering and countries, until a list of shareable files and a test prove that overrides still rebuild everything else. |
| [F-WF-06-REQ-01](#f-wf-06-req-01--all_at-is-the-one-default-target) | `all_at` is the default target, set in one place; it excludes the outputs of the upstream `rule all`; `pixi run workflow` runs it. |
| [F-WF-07-REQ-01](#f-wf-07-req-01--rules-declare-all-at-code-they-load) | Every rule declares as input every AT code file its script loads, directly or transitively. |
| [F-WF-07-REQ-02](#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params) | AT code reads configuration only through rule params, so inputs and params are a rule's complete contract. |
| [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time) | Schema models cover `mods` and the AT `data` entries; an unknown or misspelt AT key fails before any job starts. |
| [F-WF-08-REQ-02](#f-wf-08-req-02--the-schema-documents-every-option) | Every option is documented by its schema description and a YAML comment; keys are sorted alphabetically with domain prefixes. |
| [F-WF-08-REQ-03](#f-wf-08-req-03--one-key-sets-the-regional-resolution) | Regional resolution comes from `clustering.administrative` alone; Osttirol is always a separate region. |
| [F-WF-08-REQ-04](#f-wf-08-req-04--upstream-key-changes-fail-loudly) | Keys that upstream renames or removes fail loudly in AT configs and in AT and vendored rules. |
| [F-WF-09-REQ-01](#f-wf-09-req-01--run-helper-writes-a-separate-overlay) | The run helper writes a separate overlay file and leaves `config.at.yaml` untouched. |
| [F-WF-10-REQ-01](#f-wf-10-req-01--regular-runs-on-main) | The baseline on `main` runs at `1460seg` and 3H, the other MVP scenarios at `1460seg`; AGGM decides when. |
| [F-WF-10-REQ-02](#f-wf-10-req-02--resources-sized-for-supported-machines) | AT rules fit existing workstation and production resources; profiles describe those environments. |
| [F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch) | By team convention the run prefix is `<type>-<topic>-<resolution>` from the branch, changed on behaviour change, kept on merge; releases use `<version>-<resolution>`. |
| [F-WF-12-REQ-02](#f-wf-12-req-02--the-prefix-never-changes-behaviour) | Neither the workflow graph nor model code depends on the prefix; the behaviour of the reduced CI test network is selected by the explicit switch `mods.full_network.enable`. |
| [F-WF-12-REQ-03](#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration) | Results and network metadata keep the effective configuration and resolution. |
| [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | Solves with a licensed solver claim a licence resource whose limit is set in config and on the CLI. |
| [F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files) | A ledger classifies every workflow and tooling file and names its merge rule; upstream-only files never enter `main` silently. |
| [F-WF-14-REQ-02](#f-wf-14-req-02--contributor-instructions-state-the-workflow-contract) | `CLAUDE.md` and the AT documentation state the workflow contract and contradict no WF requirement. |
| [F-WF-15-REQ-01](#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds) | The store holds one defined list of statistics: capacities, balances, trade, curtailment, sectoral final energy, costs and prices. |
| [F-WF-16-REQ-01](#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution) | Every statistic in the statistics store uses the snapshot weightings, and the store names the temporal resolution. |
| [F-WF-16-REQ-02](#f-wf-16-req-02--vented-heat-is-reported) | The statistics store reports vented heat per heat system and horizon for Austria. |
| [F-WF-16-REQ-03](#f-wf-16-req-03--heat-reporting-tables-per-horizon-at-3h) | Per horizon at 3H, the store holds the Austrian DH supply per technology in the coldest week, the heat-pump electricity peak and the heat-Load peak. |
| [F-WF-16-REQ-04](#f-wf-16-req-04--the-statistics-store-has-one-versioned-layout) | The statistics store has one versioned layout. |
| [F-WF-16-REQ-05](#f-wf-16-req-05--the-store-manifest-names-origin-and-content) | The store manifest names commit, data, scenario, licence and file checksums. |
| [F-WF-16-REQ-06](#f-wf-16-req-06--a-statistic-from-the-store-equals-the-one-from-the-network) | A statistic from the store equals the one computed from the network. |
| [F-WF-16-REQ-07](#f-wf-16-req-07--the-solved-networks-of-a-store-are-archived) | The solved networks of a store are archived. |

## Introduction

This domain covers how PyPSA-AT is configured and run: the configuration stack, the AT keys and
their schema, feature toggles, the AT rule layer and its overrides, the hook points into upstream
scripts, rerun triggers, targets, run naming, solve resources and the ownership of workflow and
tooling files.

PyPSA-AT runs as a Snakemake workflow on top of PyPSA-Eur and PyPSA-DE. Every counterfactual,
sensitivity and production run depends on one predictable configuration stack, on toggles that
really switch features, and on a rule layer that runs the AT rules it claims. The domain answers
one question for the stakeholder: can I trust that this run used exactly the configuration and
code I think it used, and can we merge the next upstream release without breaking that?

Three goals hold the requirements together: PyPSA-AT is easy to use, easy to maintain, and cheap
to merge with upstream. The AT layer therefore adds files instead of editing upstream ones,
overrides upstream rules by inheritance, keeps its settings in one config section, and declares
everything a rule depends on.

The configuration stack, the AT rule files, the four hook points, `all_at` and the run helper
exist.

## Non-functional Requirements

### F-WF-07-REQ-01 — Rules declare all AT code they load

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-07](../FEATURE-MAP.md#f-wf-07), [F-WF-04](../FEATURE-MAP.md#f-wf-04) |

**User story.** As an AGGM modeller, I want every output to be rebuilt when the AT code that
produced it changes, so that a rerun after a code change is reproducible without
`--forceall`.

**Description.** Snakemake reruns a `script:` rule when its own script changes, not when a
module it imports changes. Every rule whose script loads AT code therefore lists that code as
input: every `mods` module and every AT script it loads, directly or transitively, including
code loaded through configuration such as the custom extra functionality of the solve. How
the list is kept small (slimmer imports, a declared package) is implementation.

**Acceptance criteria.**
1. For every rule whose script loads AT code, the declared code inputs contain every AT module
   and script the script loads, directly or transitively. [T]
2. The solve rule declares the extra-functionality script and every module it loads. [T]
3. After a change to any AT module, a dry run plans every rule whose script loads that module,
   and no other AT rule for that reason. [T]

**Rationale and sources.** Every rule that triggers a script importing from `mods` declares the
imported modules; transitive loads count. Snakemake issue #1694 (code trigger = script
modification date).

**External dependencies and stakeholders.** EQ (test strategy, [F-EQ-01](../FEATURE-MAP.md#f-eq-01)).

**Benefit / effort.** Medium: a guard; stale outputs after a code change without a forced rerun
no longer give wrong results without notice. Low: one input list per rule and one static test.

### F-WF-07-REQ-02 — AT code reads configuration only through rule params

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-07](../FEATURE-MAP.md#f-wf-07), [F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-WF-05](../FEATURE-MAP.md#f-wf-05) |

**User story.** As an AGGM modeller, I want a scenario override of any AT key to reach the code
and to trigger a rerun, so that a scenario never runs with the base configuration by mistake.

**Description.** A rule's inputs and params are its complete contract. AT code (`mods`,
`scripts/pypsa-at`) reads configuration values through the params of the rule that runs it,
never by reading the whole configuration object. Params follow the scenario through
`config_provider`, and a change of a param triggers a rerun.

**Acceptance criteria.**
1. No module in `mods` and no script in `scripts/pypsa-at` reads the configuration object of
   the job directly; every value comes from rule params. [T]
2. A change of an AT configuration value in a scenario file plans a rerun of every rule whose
   params carry that value. [T]

**Rationale and sources.** Snakemake documentation, *Command line interface* (`params` rerun
trigger).

**Benefit / effort.** High: a scenario override that never reaches the code gives wrong
scenario results. Medium: existing direct reads in several `mods` files are migrated.

### F-WF-10-REQ-02 — Resources sized for supported machines

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [M] [I] [D] | [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-SP-04](../FEATURE-MAP.md#f-sp-04) |

**User story.** As an AGGM modeller, I want the resource requests of AT rules to fit the
workstation and current production host, so that runs neither fail on memory nor block the
machine.

**Description.** Memory, threads and runtime of AT rules, and upstream rules the AT layer
inherits, are declared for the existing supported environments: 365H on the workstation of
§10.1, and 3H and segmented runs on the current production host. Repository profiles describe
these environments. This requirement does not provision machines on demand. The solve rule
declares `mem_mb` and `runtime`, sized from the peaks of the PF benchmark record; Snakemake
enforces them only under a global `--resources` limit or a cluster executor.

**Acceptance criteria.**
1. The solve rule's memory (`mem_mb`), thread and runtime requests for each supported
   resolution cover the peak use of the benchmark record of a regular run on its supported
   environment. [M]
2. A 365H run of the default configuration completes on the workstation of §10.1 without a
   resource failure. [D]
3. Repository profiles for the workstation and current production host are documented and do
   not provision or select a machine. [I]

**Rationale and sources.** §10.1 (365H on a 4-CPU / 31 GB workstation, 3H on the current
production host). Snakemake documentation,
*Command line interface* (profiles, `--set-resources`).

**Depends on.** [F-WF-10-REQ-01](#f-wf-10-req-01--regular-runs-on-main).

**External dependencies and stakeholders.** PF (measured peaks, [F-PF-01-REQ-04](performance.md#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size)), SP (resolutions,
[F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles)).

**Benefit / effort.** Low: fewer failed runs, no effect on results. Low: values from the
benchmark record.

### F-WF-12-REQ-01 — Run prefix follows the branch

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [I] | [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-WF-09](../FEATURE-MAP.md#f-wf-09), [F-SN-07](../FEATURE-MAP.md#f-sn-07) |

**User story.** As an AGGM modeller, I want the name of a result folder to tell me which change
of model behaviour produced it, so that results of different code states never mix.

**Description.** `run.prefix` names the result folder. It changes by hand whenever a branch
changes model behaviour, and it stays when the branch is merged. A branch `<type>/<topic>`
uses the prefix `<type>-<topic>-<resolution>` (type from Conventional Commits), a release run
`<version>-<resolution>`. The resolution token is the one of the run (for example `3H`, `365H` or
`1460seg`), so scenario names stay free of it and the same
scenario can be compared across resolutions ([F-SN-07-REQ-03](scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)). The rule is an AGGM
team convention written in `CLAUDE.md`; no code checks it, so other users may name their
result folders freely.

**Acceptance criteria.**
1. A branch that changes model behaviour sets `run.prefix` to `<type>-<topic>-<resolution>` derived from
   its branch name `<type>/<topic>`. [I]
2. Merging the branch keeps its prefix on `main`. [I]
3. A release run uses `<version>-<resolution>` as its prefix. [I]

**Rationale and sources.** Conventional Commits 1.0.0. PyPSA-Eur documentation, `run.prefix`.

**External dependencies and stakeholders.** EQ (branch naming, §11.6).

**Benefit / effort.** Low: traceability of result folders. Low: a convention.

### F-WF-12-REQ-03 — A result folder keeps its effective configuration

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-WF-09](../FEATURE-MAP.md#f-wf-09), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-SP-04](../FEATURE-MAP.md#f-sp-04) |

**User story.** As an AGGM modeller, I want every result folder to carry the configuration it
was produced with and its resolution, so that two runs can be compared and an operations job
can treat 1H results differently from 3H results.

**Description.** The effective, merged configuration of a run (stack plus scenario plus CLI
overrides) is stored with its results. The temporal resolution can be read from the folder
without loading a network. The git SHA, the dirty flag and the input tables belong to the
solved network ([F-SC-08](../FEATURE-MAP.md#f-sc-08)); comparing two configurations belongs to VC.

**Acceptance criteria.**
1. Every result folder contains the effective configuration of the run as a file. [T]
2. The temporal resolution of the run can be read from a file of the result folder without
   loading a network. [T]
3. The solved network's `n.meta` contains the same effective configuration as the result-folder
   file. [T]

**Rationale and sources.** Comparing the configurations of two runs belongs to VC. 1H results
are kept longer than 3H results; retention is an operations job outside this specification.

**Depends on.** [F-WF-09-REQ-01](#f-wf-09-req-01--run-helper-writes-a-separate-overlay).

**External dependencies and stakeholders.** SC ([F-SC-08](../FEATURE-MAP.md#f-sc-08)), VC (config comparison).

**Benefit / effort.** Low: traceability of runs, no effect on results. Low: one file per
result folder.

### F-WF-14-REQ-01 — Ownership ledger of workflow and tooling files

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-WF-14](../FEATURE-MAP.md#f-wf-14), [F-EQ-05](../FEATURE-MAP.md#f-eq-05), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an upstream contributor, I want to know for every workflow and tooling file
who owns it and how an upstream merge treats it, so that merges are cheap and no upstream-only
file re-enters PyPSA-AT unnoticed.

**Description.** A ledger in this specification classifies every workflow, configuration and
tooling file as AT-owned, AT-extended, upstream or mixed, and names its merge rule. Files that
PyPSA-AT replaced (upstream `doc/`, upstream `CHANGELOG.md`) are marked upstream-only and
removed. `.gitignore` is no mechanism for this, because it does not affect tracked files. The
merge procedure itself belongs to EQ. The ledger (WF rows):

| File or pattern | Class | Merge rule |
|---|---|---|
| `Snakefile` | AT-extended | Take upstream; AT lines (`configfile:` overlays, AT includes, AT constants) re-applied after upstream counterparts. |
| `config/config.default.yaml`, `config/plotting.default.yaml`, `config/schema.default.json` | upstream | Take upstream; regenerate with `pixi run generate-config`. |
| `config/config.de.yaml`, `rules/pypsa-de/*.smk`, `scripts/pypsa-de/*`, `data/pypsa-de/*` | upstream (PyPSA-DE, imported) | Replaced from the named PyPSA-DE commit at each import, on demand and before each release ([F-EQ-11-REQ-01](engineering.md#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)); AT edits only in marked blocks, re-applied after the import. Files listed as left out are not brought back. |
| `config/config.at.yaml`, `config/plotting.at.yaml`, `config/scenarios.manual.yaml`, `config/test/config.at10.yaml` | AT-owned | Keep ours. |
| `config/config.sysgf.yaml`, `config/scenarios.sysgf.yaml`, `config/scenarios.report.2026.yaml` | upstream-only (PyPSA-DE), not imported | Deleted; the PyPSA-DE import does not bring them back. |
| `rules/*.smk` (upstream modules) | upstream | Take upstream; only kept PyPSA-DE patches in marked blocks are re-applied ([F-EQ-11-REQ-03](engineering.md#f-eq-11-req-03--kept-pypsa-de-patches-in-pypsa-eur-files-are-at-maintained)). |
| `rules/pypsa-at/*.smk` | AT-owned | Keep ours; re-check every `use rule` and `ruleorder` against the new upstream rule. |
| `rules/open-tyndp/*`, `scripts/open-tyndp/*` | upstream (vendored Open-TYNDP) | Kept as vendored and documented with its source commit; unused vendored rules stay and are documented as unused ([F-OT-02-REQ-04](opentyndp.md#f-ot-02-req-04--vendored-open-tyndp-code-documented)). |
| `scripts/lib/validation/**` | upstream, AT-extended in marked blocks | Take upstream; re-apply the marked AT blocks. |
| `scripts/*.py` (upstream) | upstream, AT edits in marked blocks | Take upstream; re-apply marked blocks ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)). |
| `scripts/pypsa-at/**`, `mods/**`, `evals/**`, `test/test_mods/**`, `test/test_evals/**` | AT-owned | Keep ours. |
| `pixi.toml` | AT-extended | Take upstream; re-apply the marked AT block. |
| `pixi.lock` | automated | Never merged by hand; regenerated by its update workflow. |
| `profiles/**` | AT-owned | Keep ours. |
| `mkdocs.yml`, `.readthedocs.yml` | AT-owned | Keep ours. |
| `README.md`, `CHANGELOG.AT.md`, `REVIEW.md`, `CLAUDE.md`, `.claude/**` | AT-owned | Keep ours. |
| `pytest.ini`, `test/conftest.py` | AT-owned | Keep ours; port upstream test fixtures deliberately. |
| `.gitignore` | AT-extended | Union of both; AT lines kept. |
| `CITATION.cff`, `.pre-commit-config.yaml`, `.git-blame-ignore-revs`, `.lychee.toml`, `.github/dependabot.yaml` | AT-owned | Keep ours; port upstream changes deliberately. |
| `.github/ISSUE_TEMPLATE/**`, `.github/pull_request_template.md` | AT-owned | Keep ours. |
| `.github/workflows/test.yaml`, `push-images.yaml`, `security-scan.yaml` | mixed | Merge by hand; AT jobs and targets kept. |
| `.github/workflows/link-check.yaml`, `zizmor.yaml` | AT-owned | Keep ours. |
| `.github/workflows/codeql.yaml`, `update-lockfile.yaml`, `release.yaml` | upstream | Take upstream; AT paths and targets checked. |
| `.github/workflows/validate.yaml` | upstream-only, retired | Removed; re-added only if the EQ candidate after the MVP is accepted. |
| upstream `doc/`, upstream `CHANGELOG.md`, upstream `envs/` | upstream-only | Removed on every merge; replaced by the MkDocs site (`mkdocs.yml`), `CHANGELOG.AT.md`, pixi. |

**Acceptance criteria.**
1. Every file of the ledger has one ownership class and one merge rule. [I]
2. Every file in the repository root, `config/`, `rules/`, `profiles/` and `.github/` is in
   the ledger or matches a ledger pattern. [I]
3. After an upstream merge, no file marked upstream-only exists on `main`. [I]
4. `pixi.lock` changes on `main` only through its automated update workflow. [I]

**Rationale and sources.** The ledger is part of this specification and has no automated
check. git documentation, *gitignore* and *gitattributes*.

**External dependencies and stakeholders.** EQ (merge procedure §11.5, [F-EQ-05](../FEATURE-MAP.md#f-eq-05), [F-EQ-11](../FEATURE-MAP.md#f-eq-11);
marked edits [F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Benefit / effort.** Low: cheaper merges, no effect on results. Low: the ledger exists in this
specification.

### F-WF-14-REQ-02 — Contributor instructions state the workflow contract

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-WF-14](../FEATURE-MAP.md#f-wf-14), [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-EQ-10](../FEATURE-MAP.md#f-eq-10) |

**User story.** As an upstream contributor, I want the contributor instructions to describe
the workflow as it is required, so that a person or an agent following them does not
reintroduce a defect.

**Description.** `CLAUDE.md` and the AT documentation state the workflow contract
of this domain: configuration stack, `mods` keys, toggles, `_at` rules, hooks, code inputs,
prefix rule, licence resource. They contain no statement that a WF requirement contradicts,
such as "the DAG must not depend on the config".

**Acceptance criteria.**
1. `CLAUDE.md` contains no statement that contradicts a WF requirement. [I]
2. The AT documentation has one page that explains the configuration stack, the toggles and the
   AT rule layer. [I]
3. `CLAUDE.md` states the prefix rule of [F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch) and that `{run}` and `{horizon}` are
   the only workflow wildcards ([F-WF-01-REQ-04](#f-wf-01-req-04--two-wildcards-and-no-new-ones)). [I]

**Rationale and sources.** A rule that forbids a configuration-dependent graph contradicts
[F-WF-02-REQ-02](#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together).

**External dependencies and stakeholders.** EQ (documentation, §11.3).

**Benefit / effort.** Low: guidance for contributors, no effect on results. Low: edits to two
documents.

## Functional Requirements

### F-WF-01-REQ-01 — Layered configuration stack with the AT overlay last

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM modeller, I want the Austrian configuration to be one overlay on top
of the upstream defaults, so that an upstream merge changes defaults without editing AT values
and I know which file has the last word.

**Description.** The configuration loads in this order, the last one winning: PyPSA-Eur
defaults, PyPSA-Eur plotting defaults, PyPSA-DE (`config.de.yaml`, KN2045_Mix), the AT
baseline `config.at.yaml`, the AT plotting overlay `plotting.at.yaml` (colours used by the
evaluations), and the scenario file. `config.at.yaml` is the single place of the Austrian
baseline. The KN2045_Mix settings inherited from PyPSA-DE stay until the owning sector domain
decides otherwise; a sector domain that needs a different Austrian or European value
overrides it in its own block.

**Acceptance criteria.**
1. The configuration files load in the order upstream defaults, upstream plotting, PyPSA-DE,
   `config.at.yaml`, `plotting.at.yaml`, scenario file. [T]
2. A value set in `config.at.yaml` overrides the same key of every upstream file; a value set
   in the scenario file overrides `config.at.yaml`. [T]
3. AT plotting colours come only from `plotting.at.yaml`. [I]
4. Passwords and access keys come only from environment variables; no configuration file, tracked file or
   result contains one. [I]

**Rationale and sources.** The KN2045_Mix settings describe a German path to climate
neutrality in 2045 and act for every country of the model.

**Depends on.** Research check: list every KN2045_Mix factor that acts outside Germany (for example industry fractions); foreign aviation keeps its factors ([F-TR-07-REQ-04](transport.md#f-tr-07-req-04--foreign-aviation-contract)); the owning sector domain decides per factor
whether Austria and the other countries keep it, done before implementation.

**External dependencies and stakeholders.** SN (baseline and scenario deltas, [F-SN-01](../FEATURE-MAP.md#f-sn-01)).

**Benefit / effort.** Medium: every Austrian value takes effect in a known order. Low: exists;
tests only.

### F-WF-01-REQ-02 — AT settings live under `mods`; `data` is the only exception

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-WF-08](../FEATURE-MAP.md#f-wf-08), [F-WF-02](../FEATURE-MAP.md#f-wf-02) |

**User story.** As an upstream contributor, I want every AT setting in one section, so that the
AT schema extends upstream in one place and upstream-owned schema modules stay untouched.

**Description.** Every configuration key that PyPSA-AT invents lives under `mods`. The only
exception is `data`, where every AT dataset is registered; its schema is extended inside
marked `Block Maintained by PyPSA-AT` comments. AT feature keys outside `mods` today
(top-level `demand`, `industry.demand_profiles`, `industry.annual_demand_overrides`) move into
`mods` in the same PR as the schema. Values that PyPSA-AT sets for keys upstream defines
(e.g. `clustering.administrative`, `solving.constraints` limits) stay where upstream defines them.

**Acceptance criteria.**
1. Every configuration key that is not defined by the PyPSA-Eur or PyPSA-DE schema sits under
   `mods`, except dataset entries under `data`. [T]
2. `config.at.yaml` has no top-level `demand` key and no AT-invented key under `industry`. [T]
3. AT changes to upstream schema modules exist only for `data` and only inside marked blocks.
   [I]

**Rationale and sources.** New keys outside `mods` would require changes in upstream-owned
schema modules; `data` is the explicit exception. The aliases are retired in one PR with the
schema ([F-WF-02-REQ-01](#f-wf-02-req-01--one-enable-toggle-per-feature)).

**Depends on.** [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**External dependencies and stakeholders.** IN, TR, HT (semantics of the migrated keys).

**Benefit / effort.** Low: one schema in one place, no effect on results. Medium: key migration
across rules, code and tests.

### F-WF-01-REQ-03 — Long-lived scenarios in one file, selected by name

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-SN-01](../FEATURE-MAP.md#f-sn-01) |

**User story.** As an AGGM modeller, I want the maintained scenarios in one file and to choose
which ones run by name, so that a scenario run does not need a hand-edited copy of the
configuration.

**Description.** `config/scenarios.manual.yaml` holds the long-lived scenarios as deltas to the
baseline. `run.name` selects one, several or all of them. Which scenarios exist and what they
contain belongs to SN.

**Acceptance criteria.**
1. Setting `run.name` to a scenario name runs that scenario; `all` runs every scenario of the
   file. [T]
2. A scenario name in `run.name` that is not in the file fails before any job starts. [T]

**Rationale and sources.** PyPSA-Eur documentation, `run.name` and `run.scenarios`.

**External dependencies and stakeholders.** SN (§6.4).

**Benefit / effort.** Low: convenience of selecting scenarios. Low: exists.

### F-WF-01-REQ-04 — Two wildcards and no new ones

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-SP-11](../FEATURE-MAP.md#f-sp-11) |

**User story.** As an upstream contributor, I want the AT layer to add no wildcard, so that
the file layout and the upstream merge stay simple.

**Description.** The workflow knows two wildcards: `{run}` (scenario) and `{horizon}`
(planning year, four digits). No AT rule introduces another. Network options such as the
transmission limit are configuration values owned by their domain (EG §4.2).

**Acceptance criteria.**
1. Every wildcard in an AT rule is `{run}` or `{horizon}`. [T]
2. `{horizon}` accepts four-digit years only. [T]

**Rationale and sources.** `CLAUDE.md` *Wildcard Constraints*.

**External dependencies and stakeholders.** EG (transmission limit, [F-EG-12](../FEATURE-MAP.md#f-eg-12)), SP (horizons,
[F-SP-11](../FEATURE-MAP.md#f-sp-11)).

**Benefit / effort.** Low: simple file layout and merges, no effect on results. Low: exists;
one test.

### F-WF-02-REQ-01 — One `enable` toggle per feature

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-08](../FEATURE-MAP.md#f-wf-08) |

**User story.** As an AGGM modeller, I want to switch every Austrian feature off by one key, so
that counterfactual runs isolate one feature at a time.

**Description.** Every feature block under `mods` has `enable` as its first key. Toggles exist
per feature, not per rule: a rule without its own toggle belongs to a feature or to the AT
baseline (mandatory data preparation and overrides). Scalar parameters move into the block of
their feature, which has `enable` first. The block `mods.demand` groups the updates of the
Austrian demand: it has its own `enable`, which switches all updates off, and holds one feature
block per update. Inside `mods`, `enable` replaces every alias such as
`apply_trajectories` and every plain boolean that switches a feature. The aliases of the blocks
outside `mods` (`use_nea_demand`) are retired when their blocks move into
`mods` ([F-WF-01-REQ-02](#f-wf-01-req-02--at-settings-live-under-mods-data-is-the-only-exception)). A block without a reader is removed.

**Acceptance criteria.**
1. Every block under `mods` is a mapping whose first key is `enable` with a boolean value. [T]
2. No scalar value sits directly under `mods`. [T]
3. Every `enable` key is read by the code of its feature. [T]
4. Every key under `mods` is read by AT code. [T]
5. Every update under `mods.demand` is a block that fulfils criteria 1, 3 and 4. An update acts only
   if its own `enable` and `mods.demand.enable` are both true. [T]

**Depends on.** [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**Benefit / effort.** Medium: a toggle that its feature does not read makes counterfactual runs
wrong. Medium: blocks and readers change together.

### F-WF-02-REQ-02 — A toggle switches the graph and the code together

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-03](../FEATURE-MAP.md#f-wf-03), [F-SC-01](../FEATURE-MAP.md#f-sc-01) |

**User story.** As an AGGM modeller, I want a run with features switched off to run the
same AT rules and to differ only in those features, so that the comparison with the baseline is
valid.

**Description.** The workflow graph may depend on configuration (conditional inputs,
conditional rules). Every input that depends on a toggle, in any AT rule including compose and
solve, is selected with `branch()`. The code that uses the input reads the same `enable` key.
Switching a toggle off must never make Snakemake fall back to an upstream rule, which
`ruleorder` allows silently when the AT rule cannot be satisfied.

**Acceptance criteria.**
1. Every toggle-dependent input of an AT rule is selected with `branch()` on the feature's
   `enable` key. [T]
2. The code that consumes a toggle-dependent input reads the same `enable` key as the rule
   that selects it. [T]
3. In each of three toggle modes (every `enable` key `true`, every `enable` key `false`, and a
   mixed set of both), a dry run of `all_at` plans the `_at` rules of the all-`true` mode
   minus only the rules of the disabled features, and no upstream rule that an `_at` rule
   overrides. [T]
4. In each of the three toggle modes, the myopic run builds and solves at 365H for every
   planning horizon, and the solved networks show the changes of the enabled features only.
   [D]

**Rationale and sources.** The DAG may depend on configuration. Snakemake documentation,
*Rules* (`ruleorder` uses a lower rule when the higher one cannot be applied; `branch()`).
Three modes put every toggle into both states and prove the toggle mechanism; one run per
toggle adds no evidence on it. Some features act only from 2030, so the runs cover every
planning horizon.

**Depends on.** [F-WF-02-REQ-01](#f-wf-02-req-01--one-enable-toggle-per-feature), [F-WF-03-REQ-03](#f-wf-03-req-03--required-at-overrides-appear-in-the-graph-of-all_at).

**External dependencies and stakeholders.** SC (constraint toggles, [F-SC-01](../FEATURE-MAP.md#f-sc-01)).

**Benefit / effort.** High: a silent fallback to an upstream rule drops Austrian changes from
the results. Medium: rewiring with `branch()` and one test across all toggles.

### F-WF-03-REQ-01 — AT rule files mirror upstream modules they override

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-03](../FEATURE-MAP.md#f-wf-03) |

**User story.** As an upstream contributor, I want AT rules in AT-owned files that mirror the
upstream modules, so that I find them and an upstream merge never conflicts on a rule file.

**Description.** An AT rule that overrides an upstream module lives in
`rules/pypsa-at/<upstream-name>.smk` and is included after that module. AT-only rule files may
define new workflow steps or outputs without an upstream counterpart. Upstream rule files hold no
AT rule; only kept PyPSA-DE patches sit there in marked blocks ([F-EQ-11-REQ-03](engineering.md#f-eq-11-req-03--kept-pypsa-de-patches-in-pypsa-eur-files-are-at-maintained)); the check that upstream files differ only inside marked blocks belongs to EQ
([F-EQ-08-REQ-02](engineering.md#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits)).

**Acceptance criteria.**
1. Every AT override is in a same-named file under `rules/pypsa-at/` for its upstream module. [T]
2. Each AT rule file that contains an override is included after its upstream counterpart; an
   AT-only file needs no upstream counterpart. [T]

**Rationale and sources.** AT-only rule files are allowed where no upstream module is
overridden.

**External dependencies and stakeholders.** EQ (marked edits, [F-EQ-08](../FEATURE-MAP.md#f-eq-08); merges, [F-EQ-05](../FEATURE-MAP.md#f-eq-05)).

**Benefit / effort.** Low: conflict-free merges, no effect on results. Low: exists.

### F-WF-03-REQ-02 — Overrides by rule inheritance and the `_at` suffix

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-03](../FEATURE-MAP.md#f-wf-03) |

**User story.** As an upstream contributor, I want every AT rule recognisable by its name and
every override to keep the upstream inputs it does not mean to change, so that merges and
reviews see at once what the AT layer replaced.

**Description.** An upstream rule is overridden with `use rule X as X_at with:`. The `with:`
directive replaces each listed directive wholesale, so an override starts from upstream
inputs and changes only what it means to change. `ruleorder` sets priority only when rules can
produce the same output. A new AT rule with a distinct output does not need inheritance or
`ruleorder`. Every rule defined in `rules/pypsa-at`, override or new rule, ends in `_at`.

**Acceptance criteria.**
1. Every rule defined in `rules/pypsa-at/*.smk` has a name ending in `_at`. [T]
2. Every AT override uses `use rule … as …_at`; `ruleorder` ranks it above an upstream rule only
   when both can produce the same output. [T]
3. A new AT rule with a distinct output does not require `ruleorder` against an upstream rule.
   [T]
4. The inputs of every `_at` override contain every upstream input of the overridden rule
   that the override does not deliberately replace. [T]

**Rationale and sources.** Snakemake documentation, *Modularization*.

**Benefit / effort.** Medium: an override that drops an upstream input changes results unseen.
Medium: several rules are renamed and their inputs checked.

### F-WF-03-REQ-03 — Required AT overrides appear in the graph of `all_at`

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-03](../FEATURE-MAP.md#f-wf-03), [F-WF-06](../FEATURE-MAP.md#f-wf-06) |

**User story.** As an AGGM modeller, I want proof that the workflow runs the AT rules it claims,
so that a result never comes silently from an upstream rule.

**Description.** An automated test builds the graph of `all_at` for the default configuration
and the CI configuration. It checks that each override required by a feature enabled in that
configuration is planned and that its upstream rule is not. Optional features need not be
enabled by default.

**Acceptance criteria.**
1. For the default configuration, the graph of `all_at` contains every `_at` override required
   by its enabled features and excludes the upstream rules they override. [T]
2. The same check passes for the CI configuration, based on its enabled features. [T]
3. The test does not require optional feature toggles to be enabled. [T]

**Rationale and sources.** A silent fallback to an upstream rule fails CI. Default graph
checks do not imply that every optional feature is enabled.

**Depends on.** [F-WF-03-REQ-02](#f-wf-03-req-02--overrides-by-rule-inheritance-and-the-_at-suffix).

**External dependencies and stakeholders.** EQ (CI, [F-EQ-02](../FEATURE-MAP.md#f-eq-02)).

**Benefit / effort.** High: a silent fallback to an upstream rule drops Austrian changes from
the results. Low: one dry-run test.

### F-WF-04-REQ-01 — Network changes at the latest possible hook

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-WF-04](../FEATURE-MAP.md#f-wf-04), [F-SC-01](../FEATURE-MAP.md#f-sc-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08) |

**User story.** As an AGGM modeller, I want every Austrian network change to enter at one known
point in a fixed order, as late as possible, so that upstream logic is not undone by a later
step and the modification order can be reviewed.

**Description.** Four hooks call AT code from upstream scripts, each through one orchestrator:
H1 `prepare_sector_network` (in the compose step, after the upstream sector components and the
temporal aggregation, before existing capacities and the brownfield network); H2
`modify_prenetwork` (in the compose step, after the brownfield network, just before the
network is written); H3 the extra functionality of the solve (custom constraints only, the last
step before the solver); H4 `prepare_solve` (in the solve step, before the model is built: checks and the
record in the network metadata, no change of components). A change enters at
the latest hook that can carry it; the trade-off between a late attribute update and an early
reuse of upstream logic is decided case by case. Only the myopic solve is supported; the
overnight and perfect-foresight solve variants are dropped.

**Acceptance criteria.**
1. AT changes to network components enter only through H1 or H2; custom constraints only
   through H3. [I]
2. The compose step calls H1 after the temporal aggregation and before existing capacities and
   brownfield, and H2 after brownfield. [T]
3. A configuration with a foresight other than myopic fails before any job starts. [T]

**Rationale and sources.** Design rule of §7.3.

**External dependencies and stakeholders.** SC (constraints, [F-SC-01](../FEATURE-MAP.md#f-sc-01)), SC (`n.meta`,
[F-SC-08](../FEATURE-MAP.md#f-sc-08)).

**Benefit / effort.** Medium: upstream steps cannot undo Austrian network changes. Low: exists.

### F-WF-04-REQ-02 — New functionality as new AT files

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-WF-04](../FEATURE-MAP.md#f-wf-04), [F-EQ-08](../FEATURE-MAP.md#f-eq-08) |

**User story.** As an upstream contributor, I want new Austrian functionality in new files, so
that an upstream merge does not conflict with it.

**Description.** New functionality comes as new AT code files plus rewiring of rules and calls,
not as edits of upstream code. Data preparation goes into `scripts/pypsa-at`, network changes
into `mods`. Where an edit inside an upstream file is cheaper than vendoring, it sits in a
marked `Block Maintained by PyPSA-AT`, including the hook calls themselves. EQ owns the
convention and its check ([F-EQ-08-REQ-01](engineering.md#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked)).

**Acceptance criteria.**
1. Data preparation code of the AT layer is in `scripts/pypsa-at`; network modification code is
   in `mods`. [I]

**Rationale and sources.** The target is not zero upstream edits: small edits stay inside marked
blocks.

**External dependencies and stakeholders.** EQ ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Benefit / effort.** Low: cheaper merges, no effect on results. Low: a convention.

### F-WF-04-REQ-03 — Pass-through components without investment cost have fixed infinite capacity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| all | MUST | [T] | [F-WF-04](../FEATURE-MAP.md#f-wf-04), [F-IN-03-REQ-01](industry.md#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply), PyPSA-Eur #2440 |

**User story.** As an AGGM modeller, I want the AT layer to follow the upstream convention for
pass-through components, so that the optimisation carries no capacity variable without a cost.

**Description.** A Link or Generator that `mods` adds or rewires and that has no investment
cost (a pass-through such as the `H2 → H2 for industry` Link) has a fixed infinite capacity
(`p_nom = inf`), not an extendable one, as upstream does since PyPSA-Eur #2440. Components with
an investment cost stay extendable.

**Acceptance criteria.**
1. In every composed network, no Link or Generator added or rewired by `mods` is extendable
   with zero capital cost. [T]

**Rationale and sources.** PyPSA-Eur #2440 (merged 2026-11-26, on `main` through the upstream
merge) switched about 25 upstream pass-throughs (fuel supply and demand for industry, process
emissions, CO2 and heat venting, aviation and agriculture fuels) from extendable to a fixed
infinite capacity. The AT `H2 for industry` Link (`mods/network/h2.py`), which mirrors the
upstream `gas for industry` Link, was still extendable.

**Benefit / effort.** Low: fewer optimisation variables, no change of results. Low: one
attribute and one test.

### F-WF-05-REQ-01 — Nothing is shared until sharing is proven safe

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-05](../FEATURE-MAP.md#f-wf-05), [F-SN-07](../FEATURE-MAP.md#f-sn-07) |

**User story.** As an AGGM modeller, I want a scenario override of any key to rebuild every
output it affects, so that no scenario silently reuses an output built for another scenario.

**Description.** Resources are not shared between scenarios of one prefix
(`run.shared_resources.policy: false`). Downloads and pinned datasets that are keyed by their
own version or year are not resources in this sense. Sharing expensive outputs becomes allowed
only when a requirement names the shareable files and an automated test proves that a scenario
override still rebuilds every non-shared file.

**Acceptance criteria.**
1. With the committed configuration, no resource is shared between scenarios. [T]
2. A scenario that overrides an AT key gets its own copy of every output that depends on that
   key. [T]
3. A clustering output (network, busmap, regions) used by one scenario was built from that
   scenario's clustering and countries. [T]

**Rationale and sources.** PyPSA-Eur documentation, `run.shared_resources`.

**Depends on.** [F-WF-07-REQ-02](#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params).

**External dependencies and stakeholders.** SN (scenario-safe keys; clustering and countries per scenario, [F-SN-07-REQ-01](scenarios.md#f-sn-07-req-01--several-scenarios-in-one-run)).

**Benefit / effort.** High: an output reused from another scenario gives wrong scenario
results. Low: sharing is off; tests only.

### F-WF-06-REQ-01 — `all_at` is the one default target

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-WF-06](../FEATURE-MAP.md#f-wf-06), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As an AGGM modeller, I want one command that produces the solved networks, the
statistics store and the validation report, so that I never need the upstream plots.

**Description.** `all_at` is the default target, set in one place (`run.default_target_rule`).
It deliberately excludes the outputs of the upstream `rule all` in favour of the run outputs
of §7.5 (statistics store, NetCDF store, validation report), and is extended when a new AT output
is needed. The evaluation export is not part of `all_at`. `pixi run workflow` runs it.

**Acceptance criteria.**
1. Running the workflow without a target builds `all_at`. [T]
2. The default target is set by one setting only. [I]
3. The graph of `all_at` contains no output of the upstream `rule all`. [T]
4. `pixi run workflow` builds `all_at`. [T]

**External dependencies and stakeholders.** EQ (AT integration tests behind the validation
report, [F-EQ-01](../FEATURE-MAP.md#f-eq-01)).

**Benefit / effort.** Low: one command for the run outputs, no effect on results. Low: exists.

### F-WF-08-REQ-01 — Unknown AT keys fail at parse time

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-08](../FEATURE-MAP.md#f-wf-08), [F-WF-01](../FEATURE-MAP.md#f-wf-01) |

**User story.** As an AGGM modeller, I want a misspelt or unknown AT key to stop the workflow
before any job runs, so that a typo never runs as the default.

**Description.** Pydantic models cover every key under `mods` and every AT entry under `data`,
with unknown keys forbidden. The models extend the upstream schema in the way upstream
provides for soft forks, and `pixi run generate-config` keeps defaults and JSON schema in sync.
The strict schema test runs on `config.at.yaml` and the AT test configuration.

**Acceptance criteria.**
1. Every key under `mods` and every AT entry under `data` is declared in a schema model. [T]
2. An unknown or misspelt key under `mods` fails configuration validation before any job
   starts, naming the key. [T]
3. A value of the wrong type under `mods` fails configuration validation, naming the key. [T]
4. The strict schema test passes on `config/config.at.yaml` and `config/test/config.at10.yaml`
   without an expected failure. [T]

**Rationale and sources.** Full models; `extra="allow"` no longer masks unknown keys. The schema
of `data` is extended inside marked blocks. PyPSA-Eur documentation, *Validation*; pydantic
documentation (`extra="forbid"`).

**External dependencies and stakeholders.** EQ (tests).

**Benefit / effort.** Medium: a guard; a misspelt key no longer runs the default silently.
Medium: models for every block.

### F-WF-08-REQ-02 — The schema documents every option

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-WF-08](../FEATURE-MAP.md#f-wf-08) |

**User story.** As an AGGM modeller, I want every option to say what it does, in which unit,
which values it allows and where its default comes from, so that I can configure a run
without reading code.

**Description.** All relevant configuration options are in the central YAML. Each AT option
has a schema field description with meaning, unit, allowed values and the source of its
default; the YAML carries at least a one-line comment consistent with it. Keys under `mods`
are sorted alphabetically and carry a domain prefix, so that the order groups by domain and
can be produced automatically from the schema.

**Acceptance criteria.**
1. Every AT schema field has a description stating meaning, unit (where one applies) and
   allowed values. [T]
2. Every AT schema field with a default names the source of the default, or states that it is
   a modelling choice. [I]
3. Every AT option in `config.at.yaml` has a YAML comment. [T]
4. Keys under `mods` start with a domain prefix and are in alphabetical order. [T]

**Depends on.** [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**Benefit / effort.** Low: documented options, no effect on results. Medium: descriptions and
comments for every AT key.

### F-WF-08-REQ-03 — One key sets the regional resolution

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-08](../FEATURE-MAP.md#f-wf-08), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-02](../FEATURE-MAP.md#f-sp-02) |

**User story.** As an AGGM modeller, I want to choose the regional resolution once, so that a
second setting cannot contradict it and fail late in the run.

**Description.** `clustering.administrative` is the single source of the regional resolution of
Austria and Germany. Osttirol (AT333) is always a region of its own, so NUTS2 gives ten Austrian
regions; no option merges it into Tirol. Configuration validation rejects unsupported values.

**Acceptance criteria.**
1. The regional resolution of Austria and Germany is set only by `clustering.administrative`.
   [T]
2. NUTS2 level yields ten Austrian regions, and no configuration key merges Osttirol into Tirol. [T]
3. A value that the clustering does not support fails configuration validation before any job starts,
   naming the key. [T]

**Depends on.** [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**External dependencies and stakeholders.** SP (clustering choice and region set, [F-SP-01](../FEATURE-MAP.md#f-sp-01),
[F-SP-02](../FEATURE-MAP.md#f-sp-02); SP names the four configurations AT10/AT35 × DE5/DE16 after this setting).

**Benefit / effort.** Low: contradictions fail early instead of late, no effect on results. Low:
one validation rule.

### F-WF-08-REQ-04 — Upstream key changes fail loudly

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-WF-08](../FEATURE-MAP.md#f-wf-08), [F-EQ-05](../FEATURE-MAP.md#f-eq-05), [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an upstream contributor, I want a key that upstream renamed or removed to
fail in the AT configuration and rules, so that a merge never leaves a setting silently
ignored.

**Description.** After an upstream merge, an AT configuration file that still uses a removed
or renamed upstream key fails validation. An AT or vendored rule that reads a key the
configuration no longer defines fails instead of receiving an empty value.

**Acceptance criteria.**
1. An AT configuration file that sets a key removed from the upstream schema fails
   validation, naming the key. [T]
2. An AT or vendored rule in the graph of `all_at` that reads an undefined configuration key
   fails before any job starts. [T]

**Depends on.** [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**External dependencies and stakeholders.** EQ (merges, [F-EQ-05](../FEATURE-MAP.md#f-eq-05)).

**Benefit / effort.** Medium: a silently ignored upstream key changes results unnoticed. Low:
two validation checks.

### F-WF-09-REQ-01 — Run helper writes a separate overlay

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] | [F-WF-09](../FEATURE-MAP.md#f-wf-09), [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-SP-04](../FEATURE-MAP.md#f-sp-04) |

**User story.** As an AGGM modeller, I want to set clustering, resolution, solver, scenario,
prefix and seed of a production run with one command, without changing the committed
baseline.

**Description.** The run helper writes a run-specific configuration overlay that the workflow
loads with `--configfile`. `config.at.yaml` and its comments stay unchanged. The overlay is
stored with the results of the run.

**Acceptance criteria.**
1. Running the helper leaves `config/config.at.yaml` byte-identical. [T]
2. The overlay written by the helper, loaded on top of the stack, sets every value the helper
   was given. [T]
3. The overlay is stored in the result folder of the run. [T]

**External dependencies and stakeholders.** SP (resolutions), PF (solver options).

**Benefit / effort.** Low: convenience of production runs. Low: the helper exists.

### F-WF-10-REQ-01 — Regular runs on `main`

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] [I] | [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-VC-03](../FEATURE-MAP.md#f-vc-03), [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM modeller, I want the default configuration on `main` to be built and
solved at the resolutions we rely on, so that a change that breaks solvability or
results is found.

**Description.** The default configuration on `main`, the baseline, runs with `all_at` at `1460seg` and 3H, and at
1H once it solves after the MVP. The other scenarios of the MVP sweep
([F-SN-08-REQ-01](scenarios.md#f-sn-08-req-01--mvp-sweep-of-four-weather-years-and-three-clusterings)) run at `1460seg` only. AGGM decides when and how often each run starts, depending on the questions at hand; the
specification sets no schedule. The AGGM-internal pipeline that starts the regular runs reports a failed
run with the failing rule and stores the results; PyPSA-AT holds no code for this. The results feed
the PF benchmarks and the VC checks.

**Acceptance criteria.**
1. A run of the default configuration on `main` with `all_at` can be started at `1460seg` and at 3H, and
   the MVP sweep at `1460seg`. The 1H run follows after the MVP and is not part of this MUST. [D]
2. A failed regular run is reported to the team with the failing rule. [D]
3. The results of every regular run are kept where PF and VC read them. [I]

**Rationale and sources.** The resolutions follow the roles of §3.4: 365H for tests and
development runs, 3H for the baseline and [V], `1460seg` for regular runs and sweeps.

**Depends on.** [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves), [F-WF-10-REQ-02](#f-wf-10-req-02--resources-sized-for-supported-machines).

**External dependencies and stakeholders.** SP (resolutions, [F-SP-04](../FEATURE-MAP.md#f-sp-04)), PF ([F-PF-01](../FEATURE-MAP.md#f-pf-01)), VC
([F-VC-03](../FEATURE-MAP.md#f-vc-03)).

**Benefit / effort.** Medium: regular runs make validation of `main` possible. Medium:
failure reporting and result storage.

### F-WF-12-REQ-02 — The prefix never changes behaviour

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-WF-06](../FEATURE-MAP.md#f-wf-06), [F-EQ-02](../FEATURE-MAP.md#f-eq-02) |

**User story.** As an AGGM modeller, I want a run to behave the same whatever its prefix is
called, so that renaming a folder never changes what runs.

**Description.** Neither the workflow graph nor model or test code depends on the value of
`run.prefix`. Special behaviour of the reduced CI test network (network modifications adapted
to fewer countries or regions, relaxed checks) is selected by the explicit switch
`mods.full_network.enable`: `true` by default, `false` in the CI test configuration. The
special cases that exist today are kept; only their trigger changes. WF owns the CI
configuration and its relaxations; VC lists which checks may be relaxed in CI
([F-VC-03-REQ-02](validation-calibration.md#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why) criterion 4).

**Acceptance criteria.**
1. No rule, `mods` module, AT script or test reads `run.prefix` to decide behaviour. [T]
2. The special behaviour is selected by `mods.full_network.enable`; it is `true` by default and
   `false` only in the CI test configuration. [T]
3. With `false`, the CI run adapts its special cases to the reduced network. The checks
   that relax in CI are listed ([F-VC-03-REQ-02](validation-calibration.md#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why) criterion 4); a check that relaxes without being listed warns. [T]
4. AT integration tests use the result path they are given. Without one, they fall back to
   the newest result folder and warn which folder they use. [T]

**External dependencies and stakeholders.** EQ (CI, [F-EQ-02](../FEATURE-MAP.md#f-eq-02); tests, [F-EQ-01](../FEATURE-MAP.md#f-eq-01)); VC (checks that may be
relaxed in CI).

**Benefit / effort.** Medium: renaming a folder can no longer change what runs. Low: one
configuration switch replaces the prefix checks.

### F-WF-13-REQ-01 — Solver licences limit concurrent solves

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [D] | [F-WF-13](../FEATURE-MAP.md#f-wf-13), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-PF-01](../FEATURE-MAP.md#f-pf-01) |

**User story.** As an AGGM modeller, I want to run several scenarios in parallel without
starting more licensed solves than we have licences, so that no solve fails on a licence
error.

**Description.** Every solve job that uses a solver which needs a licence claims one unit of a
custom Snakemake resource for solver licences, at any resolution. The limit is a configuration
value in the block of this feature under `mods`, with default 1, and can be overridden on the command line or in a profile.
The resource is added to the AT solve rule through the `use rule … with:` overlay. Solvers
without a licence limit claim nothing.

**Acceptance criteria.**
1. Every solve job with a licensed solver claims exactly one unit of the licence resource. [T]
2. Every solve job with a solver without licence limit claims no unit. [T]
3. The licence limit is set in the configuration with default 1 and can be overridden on the
   command line. [T]
4. With limit N, no more than N licensed solve jobs run at the same time. [D]

**Rationale and sources.** Snakemake documentation, *Rules* (`resources`, `--resources`); Gurobi
support (token use limit); HiGHS licence (MIT).

**External dependencies and stakeholders.** PF (solver options).

**Benefit / effort.** Low: no solve fails on a licence error, no effect on results. Low: one
resource on the solve rule.

### F-WF-15-REQ-01 — One statistics package defines what the store holds

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-WF-15](../FEATURE-MAP.md#f-wf-15), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance), [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets), [F-EQ-21-REQ-01](engineering.md#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network), [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release) |

**User story.** As an AGGM stakeholder (management), I want to know which results every run
delivers, so that the research questions can be answered from the store without opening a network.

**Description.** PyPSA-AT computes every statistic once, with `pypsa.statistics` and the AT
extensions upstream does not provide. Per planning horizon, the statistics store holds for every
model region:

| Statistic | Grouped by | Unit and sign |
|---|---|---|
| Installed, optimal and newly built capacity | carrier, bus carrier | MW or MWh, positive |
| Energy balance | carrier, bus carrier | MWh/a (CO2: t/a), supply positive, withdrawal negative |
| Trade | neighbouring region, carrier, bus carrier | MWh/a (CO2: t/a): import positive, export positive, net = import − export |
| Curtailment | carrier | MWh/a, positive |
| Losses of lines, links and storage | carrier, bus carrier | MWh/a, positive |
| Storage dispatch: energy discharged | carrier, bus carrier | MWh/a, positive |
| Pumped storage split into natural inflow and pumped energy | carrier | MWh/a |
| Remaining potential and technical potential | carrier | MW |
| Final energy per sector | sector, carrier, energy carrier | MWh/a, positive |
| Investment cost, split into sunk and new, and operating cost | carrier | €/a in 2025 € |
| Marginal price: mean over time and mean weighted with demand | bus carrier | €/MWh (CO2: €/t) |
| Shadow price of every PyPSA-AT constraint | constraint name | € per unit of the bound |
| Peak electricity load | Austria in total | MW, positive |
| Winter residual load: highest value and mean | Austria in total | MW, demand exceeding generation positive |
| Longest period of low wind and solar output | Austria in total | h, positive |

The last three rows are given for Austria in total instead of per model region; [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release) defines them.

Balance and marginal price are also stored per snapshot for the bus carriers of a configurable
list. It starts with electricity, hydrogen, methane and district heat and is extended when an
evaluation needs more.

Carriers keep their raw names; the store applies no grouping or renaming, so that evaluations can
group them freely. Final energy is the one table with an added key, the sector: industry,
transport, agriculture, and households and services together, because the model does not separate
the two for heat. The sector comes from the mappings the sector domains document for the
energy-balance check ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)); district heat counts as an energy carrier. Sector
domains may require further tables; they define the quantity, WF stores it.

**Acceptance criteria.**
1. The store of a solved run holds every statistic of the table for every planning horizon and
   model region, or for Austria in total where the table says so, with its unit. [T]
2. On a small test network with known results, every statistic has the value, unit and sign of the
   table. [T]
3. For every pair of neighbouring regions and bus carrier, net trade equals import minus export, and the import of
   one region from the other equals the export of the other before losses. [T]
4. Carrier names in the store equal those of the network. [T]
5. The sector rows of final energy add up to the total Austrian final energy of the run, and every
   row names its sector. [T]
6. Adding a bus carrier to the list adds its time series without a code change. [T]

**Depends on.** [F-EQ-21-REQ-01](engineering.md#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network) (shadow prices in the network).

**External dependencies and stakeholders.** PyPSA (`pypsa.statistics`); all sector domains (tables
of their own, sector mappings).

**Benefit / effort.** High: capacities, flows, costs and prices behind every research question are
guaranteed outputs. Medium: most statistics exist; prices, shadow prices and the sector table are
added.

### F-WF-16-REQ-01 — Store statistics use snapshot weightings and name the resolution

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-WF-15](../FEATURE-MAP.md#f-wf-15), [F-SP-10](../FEATURE-MAP.md#f-sp-10), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release) |

**User story.** As an AGGM modeller, I want a statistic of a segmented run to mean the same as
the statistic of a run with equal time steps, so that I can compare `1460seg` and 3H results
from the store.

**Description.** Segmented resolutions have snapshots of different length. Every statistic in
the statistics store weights its snapshots with the snapshot weightings of the network, for
equidistant and segmented runs alike, and the store names the temporal resolution of the run
(for example `3H`, `365H`, `1460seg`).

**Acceptance criteria.**
1. Every yearly statistic in the store of a segmented run equals the sum of its per-snapshot
   values multiplied by the snapshot weightings of the network. [T]
2. The store manifest names the temporal resolution of the run, for equidistant and segmented
   runs. [T]
3. The resolution in the manifest equals the resolution in the result folder
   ([F-WF-12-REQ-03](#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)). [T]

**Depends on.** [F-WF-12-REQ-03](#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration).

**External dependencies and stakeholders.** SP (segmented resolutions, [F-SP-10](../FEATURE-MAP.md#f-sp-10)).

**Benefit / effort.** High: unweighted statistics of segmented runs report wrong Austrian
totals. Low: weighting and one manifest field.

### F-WF-16-REQ-02 — Vented heat is reported

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [M] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-HT-08](../FEATURE-MAP.md#f-ht-08), §2 item 17 |

**User story.** As an AGGM modeller, I want vented heat to be visible, so that I notice when CHPs
or conversion plants produce heat nobody needs.

**Description.** Heat venting is enabled in every heat system (`sector.heat_vent`). It is intended
as a slack for must-run heat (CHPs, conversion waste heat); HT owns the heat technologies
([F-HT-08](../FEATURE-MAP.md#f-ht-08)). The statistics
store reports it.

**Acceptance criteria.**
1. The statistics store holds vented heat per heat system and horizon for Austria. [M]

**External dependencies and stakeholders.** HT (heat systems, [F-HT-08](../FEATURE-MAP.md#f-ht-08)).

**Benefit / effort.** Low: reporting, no effect on results. Low: one store table.

### F-WF-16-REQ-03 — Heat reporting tables per horizon at 3H

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [M] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-HT-09](../FEATURE-MAP.md#f-ht-09), [F-HT-11](../FEATURE-MAP.md#f-ht-11) |

**User story.** As an AGGM stakeholder (management), I want to see how district heat and heat
pumps cover the coldest week, so that late gas build-out is a result I can explain.

**Description.** For every horizon of a 3H run the statistics store holds three Austrian heat
tables: the district-heat supply per technology in the coldest week (the week with the highest
Austrian heat Load of the horizon), storage discharge included; the heat-pump electricity
peak; and the heat-Load peak. Some of this is only visible at 3H or finer. HT owns the quantities and the gas-for-heat
allocation ([F-HT-08-REQ-05](heat.md#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon)).

**Acceptance criteria.**
1. For every horizon of a 3H run, the store holds the Austrian DH supply per technology in the
   coldest week, storage discharge included. [M]
2. For every horizon of a 3H run, the store holds the Austrian heat-pump electricity peak and
   the Austrian heat-Load peak. [M]

**Depends on.** [F-WF-16-REQ-01](#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution).

**External dependencies and stakeholders.** HT (quantities, [F-HT-08-REQ-05](heat.md#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon); validation, [F-HT-11](../FEATURE-MAP.md#f-ht-11)).

**Benefit / effort.** Medium: shows how Austrian heat is covered in the coldest week; no
effect on results. Low: three store tables.

### F-WF-16-REQ-04 — The statistics store has one versioned layout

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-WF-06](../FEATURE-MAP.md#f-wf-06) |

**User story.** As an AGGM modeller, I want the store to have a fixed, versioned layout, so that
tools that read it keep working or fail with a clear message.

**Description.** The rule `build_statistics_store_at` writes one directory per scenario after solving:
`manifest.json`, `meta.json`, `yearly/<signature>.parquet` and
`snapshots/<signature>/year=<YYYY>/location=<code>/part-0.parquet`. A signature is one statistic
of [F-WF-15-REQ-01](#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds). The tables have the columns component, raw carrier, bus
carrier, location, unit, trade scope and port, plus the keys the statistic adds. A semantic
`schema_version` counts the layout: a change that breaks a reader raises the major version.

**Acceptance criteria.**
1. Every file of a store follows the layout, and every table has the columns of its signature. [T]
2. The store names its `schema_version`; a change that removes or renames a file, column or unit
   raises the major version. [T] [I]
3. A store built by the workflow loads with the package versions recorded in its manifest. [T]
4. Each schema version is documented with its tables, columns and units. [I]

**Depends on.** [F-WF-15-REQ-01](#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds).

**Benefit / effort.** Medium: evaluations outside PyPSA-AT rely on the layout. Medium: one rule and
its schema.

### F-WF-16-REQ-05 — The store manifest names origin and content

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-SC-08-REQ-01](solve-constraints.md#f-sc-08-req-01--the-solved-network-carries-its-commit-and-input-tables), [F-DA-05-REQ-01](data.md#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files), [F-SN-09-REQ-01](scenarios.md#f-sn-09-req-01--every-result-records-its-scenario) |

**User story.** As an external researcher, I want the store to say which model, scenario and data
produced it, so that I can cite and check a number.

**Description.** The manifest repeats the provenance of the solved networks: git commit, dirty
flag, data provenance, scenario fields and result licence. It adds a configuration hash, the package versions, the
temporal resolution, and per file the row count and a SHA-256.

**Acceptance criteria.**
1. The manifest holds every field named above for its scenario. [T]
2. Commit, dirty flag, data provenance, scenario fields and licence equal those in `n.meta` of the solved
   networks. [T]
3. Row count and SHA-256 of every file match the file. [T]

**Benefit / effort.** Low: traceability, no effect on results. Low: one file.

### F-WF-16-REQ-06 — A statistic from the store equals the one from the network

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-WF-15](../FEATURE-MAP.md#f-wf-15) |

**User story.** As an AGGM modeller, I want to trust the store as much as the solved network, so
that nobody has to open a network to check a number.

**Description.** The store condenses the networks and changes no value. A component that is absent
counts as zero flow.

**Acceptance criteria.**
1. In CI, every yearly statistic read from the store equals the one computed from the networks
   exactly, and every time series within 1e-6. [T]
2. A carrier or component that exists in one horizon only appears with zero or no flow in the
   others and breaks no statistic. [T]

**Benefit / effort.** High: every published number comes from the store. Low: one test on the CI
run.

### F-WF-16-REQ-07 — The solved networks of a store are archived

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [D] [T] | [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM modeller, I want the networks behind a store to stay available, so that
a question the store does not answer can still be answered.

**Description.** The solved `.nc` files a store was built from are kept in one folder per store on
the AGGM network share, the NetCDF store. The modelling team owns it. The files stay as long as a
store built from them is in use, and they are the input for a rebuild after a major schema change,
run with the statistics package at the recorded commit. Where the network share is not available, for
example outside AGGM, the files stay in the results folder and the manifest names that path.

**Acceptance criteria.**
1. The manifest names the path (network share or results folder) and SHA-256 of every solved
   network. [T]
2. A store can be rebuilt from the archived networks at the recorded commit. [D]

**Benefit / effort.** Medium: keeps detailed results available, no effect on them. Low: copying the
files and two manifest fields.

## Relevant related domains and requirements

| Item | Owner | WF role |
|---|---|---|
| Location rule (`get_location`) | SC §4.18 ([F-SC-02-REQ-03](solve-constraints.md#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 5) | applies the same rule in the evaluation package |
| Merge procedure and contract ledger | EQ §11 ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)) | WF owns the ledger rows for workflow and configuration files ([F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)). |
| Marked upstream edits and the check that upstream files differ only inside marked blocks | EQ §11 ([F-EQ-08-REQ-01](engineering.md#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked), [F-EQ-08-REQ-02](engineering.md#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits)) | WF hook calls and upstream rule files follow the convention ([F-WF-03-REQ-01](#f-wf-03-req-01--at-rule-files-mirror-upstream-modules-they-override), [F-WF-04-REQ-02](#f-wf-04-req-02--new-functionality-as-new-at-files)). |
| PyPSA-Eur as the primary upstream and the PyPSA-DE import | EQ §11 ([F-EQ-11](../FEATURE-MAP.md#f-eq-11)) | Ledger rows of the PyPSA-DE layer ([F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)). |
| CI and test strategy | EQ §11 ([F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-02](../FEATURE-MAP.md#f-eq-02)) | WF owns complete rule inputs ([F-WF-07-REQ-01](#f-wf-07-req-01--rules-declare-all-at-code-they-load)) and the effective configuration in the result folder ([F-WF-12-REQ-03](#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)). |
| Objective pin in the regular runs | EQ §11 ([F-EQ-17](../FEATURE-MAP.md#f-eq-17)) | The regular runs carry it ([F-WF-10-REQ-01](#f-wf-10-req-01--regular-runs-on-main)). |
| Release tags and versions | EQ §11 ([F-EQ-15](../FEATURE-MAP.md#f-eq-15)) | WF owns the release run prefix ([F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch)). |
| Constraint toggles and right-hand sides, the extra functionality behind hook H3 | SC §4.18 ([F-SC-01](../FEATURE-MAP.md#f-sc-01)) | WF owns the generic toggle contract ([F-WF-02-REQ-02](#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together)) and the licence resource ([F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves)), which is workflow concurrency, not cluster scheduling. |
| The scenarios, the baseline and the keys a scenario may override or must share, including planning horizons | SN §6.4 ([F-SN-01](../FEATURE-MAP.md#f-sn-01), [F-SN-07](../FEATURE-MAP.md#f-sn-07)) | WF owns the stack order, the selection by `run.name`, the resolution token in `run.prefix` ([F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch)) and the parse-time validation of the scenario rules SN defines: the check of shared settings ([F-SN-07-REQ-03](scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)) and the weather-year consistency check ([F-SN-03-REQ-01](scenarios.md#f-sn-03-req-01--one-weather-year-per-scenario-sets-every-weather-dependent-input)) ([F-WF-01-REQ-01](#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last), [F-WF-01-REQ-03](#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name)). |
| The clustering choice, the region set and the resolutions | SP §4.1 ([F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-11](../FEATURE-MAP.md#f-sp-11)) | WF owns the consistency of coupled keys ([F-WF-08-REQ-03](#f-wf-08-req-03--one-key-sets-the-regional-resolution)) and the regular runs ([F-WF-10-REQ-01](#f-wf-10-req-01--regular-runs-on-main)). |
| Comparison of the configurations of two runs; the checks fed by the regular runs | VC §9 ([F-VC-12-REQ-01](validation-calibration.md#f-vc-12-req-01--the-configuration-settings-of-two-runs-can-be-compared), [F-VC-03](../FEATURE-MAP.md#f-vc-03)) | WF runs the regular runs ([F-WF-10-REQ-01](#f-wf-10-req-01--regular-runs-on-main)); the comparison reads the solved networks. |
| Registration of every AT dataset under `data` and its resolution through the registry; archive preference, pinning and its CI test (no `latest` datasets), and licences of datasets | DA §5 ([F-DA-01-REQ-01](data.md#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-02-REQ-01](data.md#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-04-REQ-01](data.md#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | WF owns the schema validation of the AT `data` entries ([F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time)). |
| The benchmark record of every run and its measured peaks; the solver per run type; no fixed time or memory budgets | PF §10.4 ([F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-04-REQ-01](performance.md#f-pf-04-req-01--solver-per-run-type)) | WF owns resource sizing, including the declared `mem_mb` and `runtime` of the solve rule ([F-WF-10-REQ-02](#f-wf-10-req-02--resources-sized-for-supported-machines)) and the regular runs that carry the benchmarks. |
| Heat technologies and heat systems; the gas-for-heat quantity and the CHP fuel allocation rule; heat validation | HT §4.7 ([F-HT-08-REQ-05](heat.md#f-ht-08-req-05--gas-used-for-heat-is-reported-per-horizon), [F-HT-11](../FEATURE-MAP.md#f-ht-11)) | The statistics store carries the gas-for-heat quantity, vented heat ([F-WF-16-REQ-02](#f-wf-16-req-02--vented-heat-is-reported)) and the heat tables ([F-WF-16-REQ-03](#f-wf-16-req-03--heat-reporting-tables-per-horizon-at-3h)). |
| Segmented resolutions | SP §4.1 ([F-SP-10](../FEATURE-MAP.md#f-sp-10)) | Store statistics use the snapshot weightings ([F-WF-16-REQ-01](#f-wf-16-req-01--store-statistics-use-snapshot-weightings-and-name-the-resolution)). |
| The transmission limit | EG §4.2 ([F-EG-12](../FEATURE-MAP.md#f-eg-12)) | None; it is a configuration value, not a wildcard ([F-WF-01-REQ-04](#f-wf-01-req-04--two-wildcards-and-no-new-ones)). |
| The semantics of each feature's own toggle and keys | Every feature domain (GG, H2, HY, PP, HT, IN, TR, ED, RE, OT, CA, BM, SF) | WF owns the generic contract ([F-WF-02-REQ-01](#f-wf-02-req-01--one-enable-toggle-per-feature), [F-WF-02-REQ-02](#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together), [F-WF-08-REQ-02](#f-wf-08-req-02--the-schema-documents-every-option)). |

## Non-goals

- **Comparing several scenarios, and charts of comparisons.** Reason: the workflow ends at the
  statistics store; `pypsa-at-views` reads several stores and compares them. The only exceptions
  are two tools for exactly two runs, both started by hand: the comparison report
  ([F-SP-04-REQ-02](spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release))
  and the configuration diff
  ([F-VC-12-REQ-01](validation-calibration.md#f-vc-12-req-01--the-configuration-settings-of-two-runs-can-be-compared)).
- **Grouping or renaming carriers in the store.** Reason: raw carriers keep evaluations flexible
  ([F-WF-15-REQ-01](#f-wf-15-req-01--one-statistics-package-defines-what-the-store-holds)).
- **New configuration keys outside `mods`, except `data`.** Reason: they would require changes
  in upstream-owned schema modules ([F-WF-01-REQ-02](#f-wf-01-req-02--at-settings-live-under-mods-data-is-the-only-exception)).
- **A toggle per rule.** Reason: many AT rules are mandatory data preparation or overrides;
  toggles are per feature ([F-WF-02-REQ-01](#f-wf-02-req-01--one-enable-toggle-per-feature)).
- **Outputs of the upstream `rule all` in the default target.** Reason: the run outputs of
  §7.5 replace them ([F-WF-06-REQ-01](#f-wf-06-req-01--all_at-is-the-one-default-target)).
- **A configuration-diff tool in WF.** Reason: comparing the configurations of two runs is
  handed to VC ([F-VC-12-REQ-01](validation-calibration.md#f-vc-12-req-01--the-configuration-settings-of-two-runs-can-be-compared)).
- **The PyPSA-DE `build_scenarios` mechanism.** Reason: unused.
- **Overnight and perfect-foresight solves.** Reason: only the myopic solve is supported
  ([F-WF-04-REQ-01](#f-wf-04-req-01--network-changes-at-the-latest-possible-hook)).
- **The validator bot for the MVP.** Reason: it needs self-hosted runners, out of scope for
  now; a candidate in EQ after the MVP.
- **Results retention and the janitor.** Reason: an operations job on the result server, not
  part of the repository; keeping 1H results longer than 3H results and excluding them from
  the janitor is an operations note.
- **Cluster (SLURM) scheduling and machine provisioning.** Reason: §7.4; [F-WF-10-REQ-02](#f-wf-10-req-02--resources-sized-for-supported-machines)
  describes profiles for existing environments only.
- **`.gitignore` as a guard against upstream files.** Reason: it does not affect tracked files;
  the ledger and the merge procedure carry the intent ([F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)).

## Known shortcomings

- **German KN2045_Mix factors outside Germany.** Until every KN2045_Mix factor that acts
  outside Germany is listed and decided by its sector domain, German assumptions shape Austrian
  and European results ([F-WF-01-REQ-01](#f-wf-01-req-01--layered-configuration-stack-with-the-at-overlay-last)). The research check and the per-factor decisions
  remove it.
- **No automated check of the ownership ledger.** An upstream-only file that re-enters `main`
  is found only in review ([F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)). The automated check of the candidates removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Sharing expensive scenario-independent outputs with a named list and a rebuild test | [F-WF-05](../FEATURE-MAP.md#f-wf-05) intent | WF |
| Generated rule and file graphs (`pixi run update-dags`) kept current with the rule layer | — | WF / EQ |
| An automated check that no upstream-only file exists on `main` | alternative to the manual check of [F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files) | WF / EQ |
| Scenario-safe keys: a documented list of keys a scenario may override inside one prefix | — | SN / WF |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Snakemake documentation, *Modularization* (`use rule … with:`: every directive except the execution step is replaced wholesale; `params` keyword arguments are replaced selectively), https://snakemake.readthedocs.io/en/stable/snakefiles/modularization.html | [F-WF-03-REQ-02](#f-wf-03-req-02--overrides-by-rule-inheritance-and-the-_at-suffix), [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | 2026-11-11 |
| Snakemake documentation, *Rules* (`ruleorder` resolves ambiguity only; a lower rule is used when the higher one cannot be applied, e.g. missing input; `branch()`; `resources` and `--resources` limits; `default_target`; `ancient()`; code tracking), https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html | [F-WF-02-REQ-02](#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together), [F-WF-03-REQ-02](#f-wf-03-req-02--overrides-by-rule-inheritance-and-the-_at-suffix), [F-WF-06-REQ-01](#f-wf-06-req-01--all_at-is-the-one-default-target), [F-WF-07-REQ-01](#f-wf-07-req-01--rules-declare-all-at-code-they-load), [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | 2026-11-11 |
| Snakemake documentation, *Command line interface* (`--rerun-triggers` code, input, mtime, params, software-env; `--set-resources`; profiles map keys to CLI options), https://snakemake.readthedocs.io/en/stable/executing/cli.html | [F-WF-07-REQ-01](#f-wf-07-req-01--rules-declare-all-at-code-they-load), [F-WF-07-REQ-02](#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params), [F-WF-10-REQ-02](#f-wf-10-req-02--resources-sized-for-supported-machines), [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | 2026-11-11 |
| Snakemake issue #1694, *Change in rerun behavior in Snakemake 7.8* (the code trigger of a `script:` rule tracks the script's modification date only, not imported modules), https://github.com/snakemake/snakemake/issues/1694 | [F-WF-07-REQ-01](#f-wf-07-req-01--rules-declare-all-at-code-they-load) | 2026-11-11 |
| Conventional Commits 1.0.0 (`<type>[optional scope]: <description>`; types `feat`, `fix`, `build`, `chore`, `ci`, `docs`, `style`, `refactor`, `perf`, `test`), https://www.conventionalcommits.org/en/v1.0.0/ | [F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch) | 2026-11-11 |
| Keep a Changelog 1.1.0, https://keepachangelog.com/en/1.1.0/ | [F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files) | 2026-11-11 |
| git documentation, *gitignore* ("Files already tracked by Git are not affected"), https://git-scm.com/docs/gitignore | [F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files) | 2026-11-11 |
| git documentation, *gitattributes* (merge drivers run only for a file-level three-way merge; no built-in `ours` driver), https://git-scm.com/docs/gitattributes | [F-WF-14-REQ-01](#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files) | 2026-11-11 |
| pydantic documentation, *Configuration* (`extra="forbid"` raises `extra_forbidden`; default `ignore`), https://pydantic.dev/docs/validation/latest/api/pydantic/config/ | [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time) | 2026-11-11 |
| PyPSA-Eur documentation, *Validation* (pydantic models in `scripts/lib/validation/config/`; `pixi run generate-config`; unknown keys accepted with `extra="allow"`; soft forks extend the schema with a `ConfigUpdater`), https://pypsa-eur.readthedocs.io/en/latest/validation_dev/ | [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time) | 2026-11-11 |
| PyPSA-Eur documentation, *Configuration*, section `run` (`prefix`, `name`, `scenarios`, `shared_resources.policy` and `exclude`), https://pypsa-eur.readthedocs.io/en/latest/configuration/ | [F-WF-01-REQ-03](#f-wf-01-req-03--long-lived-scenarios-in-one-file-selected-by-name), [F-WF-05-REQ-01](#f-wf-05-req-01--nothing-is-shared-until-sharing-is-proven-safe), [F-WF-12-REQ-01](#f-wf-12-req-01--run-prefix-follows-the-branch) | 2026-11-11 |
| PyPSA-Eur PR #2307, *Add config validator task for pixi*, https://github.com/PyPSA/pypsa-eur/pull/2307 | [F-WF-08-REQ-01](#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time) | 2026-11-11 |
| Gurobi support, *How do I release a shared license?* (floating licences enforce a use limit by tokens; a further solve is denied when all tokens are in use), https://support.gurobi.com/hc/en-us/articles/360013417731 | [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | 2026-11-11 |
| HiGHS licence (MIT), https://github.com/ERGO-Code/HiGHS/blob/master/LICENSE.txt | [F-WF-13-REQ-01](#f-wf-13-req-01--solver-licences-limit-concurrent-solves) | 2026-11-11 |
