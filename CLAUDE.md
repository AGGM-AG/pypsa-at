# CLAUDE.md — PyPSA-AT Project Context

PyPSA-AT is a sector-coupled open-source energy system optimization model for Austria, developed at AGGM (Austrian Gas
Grid Management AG).

**Upstream lineage:** PyPSA-Eur → PyPSA-DE → **PyPSA-AT** (this repo)
**Workflow engine:** Snakemake | **Package manager:** Pixi | **Python ≥ 3.12**

## Where to Work

**AT-owned files — edit freely:**

| Path                                      | Purpose                             |
|-------------------------------------------|-------------------------------------|
| `config/config.at.yaml`                   | Main AT configuration               |
| `rules/pypsa-at/`                         | AT-specific Snakemake rules         |
| `mods/`                                   | Model modification logic            |
| `evals/`                                  | Postprocessing solved networks      |
| `scripts/pypsa-at/`                       | AT-specific scripts                 |
| `test/`                                   | Tests (see *Writing Tests*)         |
| `specs/`                                  | Requirements (see *Specs and Code Stay in Sync*) |
| `.claude/skills/specifications/`          | Skill for writing requirements      |
| `mkdocs.yml`                              | Documentation site (renders `specs/`) |
| `data/versions.csv`                       | Dataset version registry            |
| `Snakefile`                               | Root entry point (ok to edit)       |
| `.readthedocs.yml` and other infra files  | ok to edit                          |

**Upstream files — do NOT touch (except critical hotfixes):**

- `scripts/*.py` (except `scripts/pypsa-at/`)
- `rules/` (except `rules/pypsa-at/`)
- `config/config.default.yaml`, `config/config.de.yaml`
- `scripts/pypsa-de/`, `rules/pypsa-de/`, `data/pypsa-de/`: the PyPSA-DE layer. Imported with
  `pixi run import-pypsa-de <commit>`, which merges the PyPSA-DE changes; AT code goes elsewhere, edits here into marked blocks.
  Files left out and the keep-or-drop record of every PyPSA-DE feature are in
  `data/pypsa-at/upstream/upstream.yaml` (F-EQ-11)

Edits in upstream files encapsulate PyPSA-AT code with inline comments: 
```python
# --- START: Block Maintained by PyPSA-AT ---
# Context on the Hotfix: explain the why and the context
...  # ← critical hotfixes in upstream file
# --- END: Block Maintained by PyPSA-AT ---
```

Every block starts with a reason line (F-EQ-08-REQ-01). Adding or rewording the reason
line of an existing block is allowed in upstream files. `pixi run check-upstream-edits`
finds unmarked edits; it runs in every upstream update and weekly, not in PR CI.

## Specs and Code Stay in Sync

`specs/` describes the target state of PyPSA-AT: features in `specs/FEATURE-MAP.md`, requirements
in `specs/domains/*.md`, terms in `specs/GLOSSARY.md`. Every feature in the code has its
counterpart in the specs.

Before you implement a new feature or change the behaviour of an existing one, look it up in the
feature map and read its requirements. Then:

- **The specs cover it:** implement it as specified. Prove every MUST criterion the way its tag
  says, for example [T] by a test.
- **The specs do not cover it:** add the requirement, and a feature row if none fits, with the
  `specifications` skill. The user approves the requirement before you write code. Specs and code
  go into the same pull request.
- **The code has to differ from the specs,** or a requirement is unclear or cannot be met: stop and
  ask the user. Never reinterpret a requirement or adapt it to the code silently.
- **You remove or replace a specified behaviour:** update its requirement in the same pull request.

Bug fixes, refactoring and tooling that leave the specified behaviour unchanged need no change in
the specs.

**Before every release,** compare specs and code in both directions: every feature in the code has a
requirement, and every `implemented` feature meets its MUST criteria. Report deviations to the
user, who decides whether code or specs change. Update the status column of
`specs/FEATURE-MAP.md` in this step only, not per pull request.

---

## Configuration Stack (last wins)

Loaded as `configfile:` directives at the top of `Snakefile`, in this order:

```
config.default.yaml    (PyPSA-Eur defaults)
↓
plotting.default.yaml  (PyPSA-Eur plotting defaults)
↓
config.de.yaml         (PyPSA-DE overrides)
↓
config.at.yaml ← work here  (AT10 default configuration)
↓
plotting.at.yaml       (AT tech_colors overlay — last word on plotting)
↓
scenarios.manual.yaml  (stakeholder overrides, via run.scenarios.file)
```

### Feature toggles

Every new feature section in `config/config.at.yaml` (e.g. a block under `mods:`) carries
a boolean `enable` key as its first entry. The Python orchestrator in `mods/` guards on it
and returns early when `false`. New features default to `enable: true`.

If a toggle also decides whether a rule's inputs are needed at all (a download or an
expensive build step), drop those inputs from the DAG as PyPSA-Eur does, so a disabled
feature triggers no downloads and no extra rules:

- Toggles that can differ between scenarios: `branch(config_provider(...), then=...)` in
  the rule's `input:` (e.g. `gadm` in `build_wasserstoff_kernnetz_at`). The condition is
  resolved per scenario.
- Settings that are the same for every scenario, such as a dataset's `source`: a
  module-level `if` around the rule definition (e.g. `if NEA_AT["source"] == "primary":`).
  A module-level `if` only sees the base config, never scenario overrides.

## Workflow & DAG Phases

```
retrieve
↓
build_electricity   (+ AT overrides: OSM line filter, base network, NUTS3 shapes,
↓                     power plants, hydro inflow, costs, capacity trajectories)
build_sector        (+ AT overrides: gas network, heat demand, energy balances, transport)
↓
compose             ← most Austria-specific model changes happen here
↓                     (compose_network_at, one job per {horizon})
solve
↓
postprocess
↓
evals + validate    (all_at: export_evaluation_pypsa_at, validate_pypsa_at)
```

Upstream composes the network in a single `compose_network` rule. 
The AT orchestrators `prepare_sector_network` and `modify_prenetwork` from 
`mods/` are called inside `scripts/compose_network.py`.

### Key filenames not obvious from context

- `rules/pypsa-at/` — AT rules, named after the upstream file they extend or override:
  `rules/pypsa-at/<name>.smk` ↔ `rules/<name>.smk` (`retrieve`, `build_electricity`,
  `build_sector`, `compose`, `solve`, `collect`). Each is included after its upstream
  counterpart. New AT rules go into the file of the phase whose upstream rules they
  replace or feed; do not add AT files without an upstream counterpart
- `rules/pypsa-at/collect.smk` — defines `rule all_at`, the `default_target` of the workflow
- `mods/` is a package tree, not flat modules: `mods/__init__.py` (lazily re-exports every
  orchestrator), `mods/clustering/`, `mods/constraints/`, `mods/demand/`, `mods/network/`,
  plus `mods/constants.py` and `mods/utils.py`
- `evals/cli.py` — entry point behind `pixi run evals`
- `data/versions.csv` — dataset version registry (see *Data Versions*)

### Wildcard Constraints

The global wildcard constraints are defined at the top of `Snakefile` (not in config):

```python
wildcard_constraints:
    horizon=r"[0-9]{4}",    # planning horizon, e.g. 2030, 2040, 2050
    run=r"[^/]+",           # scenario name; never matches into resource subfolders
```

AT outputs that would collide with an upstream filename pattern go into a
subfolder (e.g. `resources("nuts3/profile_{technology}.nc")`), not a name variant.

**Never add new wildcards** If you think you need one, you probably don't. 
Exhaust all alternatives first and discuss with the team before introducing any new wildcard.

### Snakemake

Path providers — module-level globals bound in `Snakefile` from `path_provider()` /
`script_path_provider()` in `scripts/_helpers.py`. Call them in rules, do not import them:

- `resources(...)` - path under `resources/` (scenario-aware)
- `logs(...)` - path under `logs/`
- `benchmarks(...)` - path under `benchmarks/`
- `scripts(...)` - path under `scripts/`

Rule functions from `rules/common.smk`:

- `config_provider(*keys, default=None)` - access configuration in Snakemake rules
- `dataset_version(name, ...)` - resolve a dataset URL/version from `data/versions.csv`
- `solver_threads(w)` - resource callable for `solve` rules
- `cost_year(w)`, `solved_previous_horizon(w)` - per-horizon inputs for myopic runs
- `input_cutout(wildcards, cutout_names="default")` - resolve cutout inputs

Additional relevant Snakemake rule functions:

- `branch(condition, then, otherwise)` - choose different input files based on a given conditional

## Common Commands

```bash
# before anything: Pull latest and sync with main
git fetch --all && git pull && git merge origin/main
# situational: resolve obvious conflicts but escalate non-obvious cases to the user

# Dry-run (show plan, no execution)
pixi run snakemake -n -c1 -p

# Full run
pixi run workflow

# Run specific rules (possible for rules without wildcards)
pixi run snakemake <rule> -call

# Force rebuild of specific output (filename includes wildcards)
pixi run snakemake -f <output_file> -call

# Restart after failure
pixi run snakemake -call --rerun-incomplete

# Clean up stale locks after kill
rm -rf .snakemake/locks/

# Run evaluations
pixi run evals "results/{prefix}/{scenario}"

# Linting
pixi run ruff check .
pixi run ruff format .
pixi run check-complexity   # added and changed functions against origin/main
pixi run check-imports      # public interface of mods/

# Testing
pixi run pytest --result-path="results/{prefix}/{scenario}"  # all tests
pixi run pytest -m "AT" --result-path="results/{prefix}/{scenario}"  # PyPSA-AT modifications

# Generate workflow DAGs (Rules and Files)
pixi run snakemake rulegraph --cores 1
pixi run snakemake filegraph --cores 1
pixi run update-dags                   # regenerate all_at-{rule,file}graph.png in the repo root

# Regenerate config defaults + JSON schema after touching scripts/lib/validation
pixi run generate-config

# Wipe logs/, resources/, benchmarks/, results/, .snakemake/ (interactive confirm)
pixi run reset

# Docs
pixi run -e doc mkdocs build --strict
```

## Working Principles

Before writing any code:

1. Analyse — read relevant files, understand existing patterns
2. Propose architecture — explain the approach, wait for feedback
3. Break into small tasks — incremental, no big-bang changes
4. Touch only what's needed — minimal, surgical edits

### Modifying Networks

When adding Austrian-specific network modifications:

1. Add business logic to `mods/`. Separate complex logic in functions and collect them in one orchestrator.
2. Register orchestrator in `_SUBMODULES` of `mods/__init__.py` and in `tach.toml`
3. Call it from the relevant script. Changes to the composed network belong in the existing
   `prepare_sector_network` or `modify_prenetwork` orchestrators, which
   `scripts/compose_network.py` already calls inside a PyPSA-AT block. Do not add new hooks
   to upstream scripts; extra inputs/params go into `rules/pypsa-at/compose.smk`
4. Add tests under `test/test_mods/` — mirror the `mods/` package layout
   (`test/test_mods/network/`, `.../constraints/`, `.../demand/`, `.../clustering/`)

### Adding Evaluation Views

To add new analysis/visualization:

1. Create view function in `evals/views/`. A view aggregates `pypsa.statistics`
2. Register views in `evals/views/__init__.py`
3. Add plotting utilities to `evals/plots/` if needed
4. Add tests for `evals/*.py` modules (not views or plots)

### Writing Documentation

Documentation 1.0 is written after the implementation phase, starting in March 2027
(F-EQ-10-REQ-01). Until then, MkDocs renders `specs/` as the site on
`pypsa-at.readthedocs.io` (`docs_dir: specs` in `mkdocs.yml`):

- `specs/index.md` is the landing page; `specs/assets/` holds the logo.
- The navigation is built from the files, so a new domain file needs no `mkdocs.yml` edit.
- Heading anchors are GitHub-style, so links in `specs/` resolve on GitHub and on the site.
- Build locally to verify: `pixi run -e doc mkdocs build --strict`

### Writing Tests

Tests live in `test/`. Shared fixtures and `--result-path` are defined in `test/conftest.py`.

| Location            | Covers                                                          |
|---------------------|-----------------------------------------------------------------|
| `test/test_mods/`   | `mods/` — mirrors the package layout, plus its own `conftest.py` |
| `test/test_evals/`  | `evals/*.py` modules (not views or plots)                        |
| `test/test_*.py`    | `scripts/pypsa-at/` scripts, config schema, data versions layer  |
| `test/test_data/`   | Test fixtures data                                               |

A few top-level files (`test_base_network.py`, `test_build_shapes.py`,
`test_build_powerplants.py`) come from upstream — treat them like other upstream code.

`pytest.ini` puts `.`, `scripts`, `scripts/pypsa-at` and `scripts/open-tyndp` on
`pythonpath`, so import script modules directly — no `sys.path` juggling in test files.

Which checks run when. A feature that adds a check to CI adds it here and in F-EQ-01-REQ-01:

| When | What runs |
|---|---|
| Pre-commit | Lint, format and docstring checks |
| Every pull request and daily on `main` | Unit tests; cognitive complexity of changed functions (`pixi run check-complexity`); imports of `mods/` (`pixi run check-imports`); AT10 test configuration (`config/test/config.at10.yaml`) solved with the AT tests on its networks. On a draft the AT10 run waits until the pull request is ready |
| Daily in AGGM's GitLab | The networks of the four clusterings compose |
| Weekly and in every upstream update | `pixi run check-upstream-edits` |
| Locally before a result-changing pull request | Default configuration at 365H with the baseline scenario `AT_KN2040`: `pixi run workflow` |
| Before a release | 365H solve of the four clusterings; 3H run of the baseline |
| Regular runs on `main` | Baseline at `1460seg` and 3H |

Run the baseline at `1460seg` or `3h` locally (needs Gurobi). The helper overwrites
`config/config.at.yaml`; do not commit that change:

```bash
pixi run python scripts/pypsa-at/configure_run.py --clustering AT35DE5 --resolution 1460seg --solver gurobi --scenario AT_KN2040 --randomize false
pixi run workflow
```

**Unit tests** — test small isolated logic
**Integration tests** — validate business logic (`mods/`) or end-to-end results

The `nc` fixture is loaded from a solved run. Pass `--result-path` to point pytest at results;
without it, AT tests fall back to the newest result folder and warn:

```bash
pixi run pytest test/test_mods/ --result-path=results/{prefix}/{scenario}
```

Rules for every test (`test/test_test_rules.py` checks the expected failures and assertions):

- A pull request that changes behaviour in `mods/`, `scripts/pypsa-at/` or `evals/` adds or
  changes the test for it, or says in its description why none is possible
- The docstring of an AT test names the requirement it verifies, e.g. `Verifies F-GG-06-REQ-01.`
  A technical check without a requirement says so and names what relies on it.
  Requirement IDs stay out of docstrings in production code
- A test checks the guarantee of a requirement, not the code's own inputs, and asserts something
- A test of a switched-off feature skips with the reason: `require_config(nc, ..., enable=False)`
- A test of peaks, storage rates, dispatch, full-load hours or prices over time calls
  `require_resolution(nc)`, which skips on runs coarser than `1460seg`
- A known defect is a strict expected failure for one version, so it fails again after the next
  version change: `@pytest.mark.xfail(PYPSA_AT_VERSION == "0.1.0-alpha", strict=True,
  reason="F-WF-08: ...")`, with `PYPSA_AT_VERSION` from `test/reference_values.py`

Style:

- Use `tmp_path` (pytest built-in) for temporary files; no manual cleanup needed
- Compare DataFrames with `.compare()`: `assert df_out.compare(df_expected).empty`
- Session-scoped fixtures for expensive setup (config loading, large data); function-scoped otherwise
- prefer many small isolated and simple tests
- Group complicated large tests in a class

## Coding Conventions

They apply to all new and changed PyPSA-AT code (F-EQ-20). Existing code is changed in separate
refactoring pull requests; do not retrofit it on the side.

- **Comments state why.** Explain the reason for a decision, never what the next line does.
- **Filter rows with `DataFrame.query`** wherever an expression can state the filter:

  ```python
  large_at = ppl.query("capacity >= 10 & name.str.startswith('AT')")  # yes
  large_at = ppl.loc[(ppl.capacity >= 10) & ppl.name.str.startswith("AT")]  # no
  ```

  Compute a mask or view that several places use once and pass it into the expression.
- **Read network quantities with `n.statistics`** and its groupers (capacities, energy balances,
  costs, ...) wherever a statistics method provides them, also in notebooks and one-off scripts.
- **Build constraints from `n.optimize.expressions`** wherever it provides the quantity, not from
  `n.model["Link-p"]`. For a quantity it lacks, file an upstream issue, work around the gap and
  mark the test of the workaround with `upstream_workaround` (`test/test_upstream_contracts.py`).
- **Configuration errors fail loudly.** Read configuration values with `[]`, never with a `.get()`
  default. Tests read the configuration from `n.meta` with brackets or `network_config(n)`.
- **Keep functions simple.** The cognitive complexity of a new function is at most 10, and a
  changed function above 10 must not get more complex. `pixi run check-complexity` runs
  `complexipy` against `origin/main`. Split a function instead of raising the limit.
- **Import `mods` only through its public interface:** `from mods import X`, never
  `from mods.utils import X`; only `test/` may import submodules. `mods/` imports nothing from
  `scripts/pypsa-at/` or `evals/`, and from upstream `scripts/` only the modules that `tach.toml`
  lists (`pixi run check-imports`).

### Docstrings

Numpy style, checked by ruff in `mods/`, `scripts/pypsa-at/` and `evals/`. Every module and every
function has a docstring, private functions included.

- **Functions:** a one-line summary, then `Parameters`, `Returns` and `Raises` where they apply.
  Types come from the signature, so a parameter entry is the bare name. A return value without a
  name is a bare colon:

  ```python
  def edition_year(path: str) -> int:
      """
      Read the edition year of a data file.

      Parameters
      ----------
      path
          Path of the file.

      Returns
      -------
      :
          The year.
      """
  ```

- **Scripts in `scripts/pypsa-at/`:** the module docstring also documents the rule that runs the
  script (F-EQ-10-REQ-06). Write these sections for every new script and every script whose rule
  you change:
  - `Rule`: the name of the rule, or how the script is invoked if no rule runs it.
  - `Input`, `Params`, `Wildcards`, `Output`: one `name : type` entry with a description for each
    entry the rule declares, and no others. Leave out `code_files` and empty sections. An input
    names the rule that produces it, unless the file is in the repository; an output names the
    rules that read it.
  - `See Also`: the `mods` and `evals` functions the script calls.

## Git & PR Process

- Code reviews follow the criteria in REVIEW.md
- **Branches** (F-EQ-15): `main` is the only long-lived branch. `feat/`, `fix/`, `chore/` and
  `docs/` branches merge into it by pull request, upstream merges included
- **Releases:** an annotated tag `vYYYY.0M.MICRO` on a commit of `main`, e.g. `v2027.03.0`. Check
  it with `pixi run check-release <tag>`. `RELEASE.md` lists the steps
- **Patch of an old release:** branch from the tag of that release, commit the fix, tag it with
  `MICRO` + 1 and port the fix to `main`, or state in the pull request why `main` does not need it
- **Commit messages and pull-request titles** follow Conventional Commits 1.0.0:
  `<type>[optional scope]: <description>`, with the type of the branch. The subject line has at
  most 72 characters. Add a body of a few short lines only where the reason is not obvious
- Run prefix (team convention, not enforced): a branch `<type>/<topic>` that changes model
  behaviour sets `run.prefix` to `<type>-<topic>-<resolution>` (e.g. `feat-gas-storage-3H`),
  a release uses `<version>-<resolution>`; the prefix stays on merge
- Nothing reads the prefix to decide behaviour; the reduced CI test network sets
  `mods.full_network.enable: false`. Tests that relax for it request the
  `reduced_network_relaxed` fixture and are listed in `test/reference_values.py`
- All changes to main via Pull Request + human review — no direct pushes
- `gh pr view <nr> --comments` — check review comments
- Keep `CHANGELOG.AT.md` (Keep a Changelog format) slim until the stable 1.0 release (MVP).
  Add a short entry only for significant model changes:
  - new functionality (new features, rules, or config options users work with)
  - changes that alter model results noticeably (e.g. disabling the H2 Kernnetz)
  - changes to inputs: new or replaced datasets, or config changes users must follow

  Skip the entry for everything else, e.g. small fixes, refactoring, performance work,
  file relocations, dataset registry housekeeping, tooling, CI, and docs. When unsure,
  leave it out.
- **Result changes** (F-EQ-16): every pull-request description says how the results changed, or
  that they do not change. Add a section *Result changes* that answers:
  1. Was the change anticipated?
  2. What is its scale in the baseline?
  3. Were there unanticipated changes alongside?
  4. Did the model performance (solve time, memory) change significantly?
  5. Did anything become infeasible?

  Coding agents attach charts that compare the runs before and after the change
- **AI disclosure** (F-EQ-19): the description states whether AI was used, for what (code, tests,
  documentation, description) and which tool. Mark AI-generated text in it
- Fill in `.github/pull_request_template.md`; its checklist is the source of truth:
  tested locally, code and workflow changes documented, changelog entry for significant
  model changes only, AI-generated content marked, data-source instructions followed for
  new datasets
- `pre-commit` runs ruff, ruff-format, codespell, snakefmt, yaml formatting, and no commits to main branch

## Conventions & Key Patterns

- Each `scripts/pypsa-at/*.py` maps 1:1 to a rule name in `rules/pypsa-at/*.smk`.
  Exceptions: AT rules that override upstream rules (`use rule ... as ..._at`) keep the
  upstream script (e.g. `compose_network_at` runs `scripts/compose_network.py`), and no rule
  runs `additional_functionality.py` (loaded via `custom_extra_functionality` in
  `config.at.yaml`) or `configure_run.py` (command line)
- `inputs`/`outputs`/`params` come via the `snakemake` object
- Put model logic into `mods/` behind one orchestrator per script; scripts in
  `scripts/pypsa-at/` read inputs, call it and write outputs. Shared constants and helpers are
  imported from `mods` as well
- Let the Snakemake workflow fail early on missing input (do not catch exceptions to raise warnings, just fail)
- Prefer f-strings over %s whenever possible, especially during logging
- Keep Snakemake simple: implement guard logic that changes behaviour in Python scripts.
  Let the DAG depend on the config only to leave out inputs and rules a run does not need
  (see "Feature toggles").

## Data Versions

External datasets are pinned in `data/versions.csv` (columns: `dataset`, `version`,
`source`, `tags`, `added`, `note`, `url`). Rules resolve them via `dataset_version()`
from `rules/common.smk`; `Snakefile` binds the common ones as constants
(`OSM_DATASET`, `KLIEN_POTENTIALS`, ...).

To add or bump a dataset: add a row to `data/versions.csv` (both `primary` and
`archive` sources where available), then reference it via `dataset_version()`.
`test/test_data_versions_layer.py` guards the layer.

## Common Gotchas

- Tests marked with `AT` require the ``--result-path`` argument to load solved networks
- `mods` subpackages are imported through `mods/__init__.py` re-exports — a new
  orchestrator, helper or constant is invisible to `scripts/` until it is added to
  `_SUBMODULES` there and to `expose` in `tach.toml`.
  The re-exports load lazily, so `from mods import X` loads only the module of `X`
- A rule whose script loads AT code (`mods/`, `scripts/pypsa-at/`, `evals/`) declares it
  with `code_files=at_code(scripts("..."))` in `input:`; Snakemake then reruns the rule
  when that code changes. AT code reads configuration only through rule params, never
  `snakemake.config`. `test/test_rerun_triggers.py` checks both (F-WF-07)
- Scripts under `scripts/pypsa-at/` live in a hyphenated directory (not a valid Python
  package name); `pytest.ini`'s `pythonpath` is what makes them importable in tests
