# §11 Engineering quality

## Requirements index

| ID | Description |
|---|---|
| [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when) | Which tests run when. |
| [F-EQ-01-REQ-02](#f-eq-01-req-02--standard-test-configurations) | Standard test configurations. |
| [F-EQ-01-REQ-03](#f-eq-01-req-03--at-tests-report-the-result-folder-they-ran-on) | AT tests report the result folder they ran on. |
| [F-EQ-01-REQ-04](#f-eq-01-req-04--at-integration-tests-name-their-requirement) | AT integration tests name their requirement. |
| [F-EQ-01-REQ-05](#f-eq-01-req-05--tests-check-guarantees-known-defects-are-expected-failures-per-release) | Tests check guarantees; known defects are expected failures per release. |
| [F-EQ-01-REQ-06](#f-eq-01-req-06--what-we-add-we-test) | What we add, we test. |
| [F-EQ-01-REQ-07](#f-eq-01-req-07--unit-test-coverage-is-reported) | Unit-test coverage is reported. |
| [F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge) | Required checks block the merge. |
| [F-EQ-02-REQ-02](#f-eq-02-req-02--ci-for-untrusted-contributors-runs-after-approval) | CI for untrusted contributors runs after approval. |
| [F-EQ-02-REQ-03](#f-eq-02-req-03--pull-requests-merge-automatically-after-checks-and-approval) | Pull requests merge automatically after checks and approval. |
| [F-EQ-03-REQ-01](#f-eq-03-req-01--documentation-matches-the-code) | Documentation matches the code. |
| [F-EQ-03-REQ-02](#f-eq-03-req-02--strict-documentation-build-on-every-pull-request) | Strict documentation build on every pull request. |
| [F-EQ-04-REQ-01](#f-eq-04-req-01--pull-request-template-states-what-a-reviewer-checks) | Pull-request template states what a reviewer checks. |
| [F-EQ-04-REQ-02](#f-eq-04-req-02--review-criteria-cover-the-specification) | Review criteria cover the specification. |
| [F-EQ-04-REQ-03](#f-eq-04-req-03--changelog-per-release) | Changelog per release. |
| [F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts) | Upstream merges re-verify the AT contracts. |
| [F-EQ-05-REQ-02](#f-eq-05-req-02--upstream-defects-and-their-workarounds-are-listed) | Upstream defects and their workarounds are listed. |
| [F-EQ-06-REQ-01](#f-eq-06-req-01--one-implementation-per-shared-rule) | One implementation per shared rule. |
| [F-EQ-07-REQ-01](#f-eq-07-req-01--linux-only-reproducible-development-environment) | Linux-only reproducible development environment. |
| [F-EQ-08-REQ-01](#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked) | PyPSA-AT edits in upstream files are marked. |
| [F-EQ-08-REQ-02](#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits) | An automated check finds unmarked upstream edits. |
| [F-EQ-09-REQ-01](#f-eq-09-req-01--glossary-of-common-variable-names) | Glossary of common variable names. |
| [F-EQ-09-REQ-02](#f-eq-09-req-02--glossary-of-terms-used-throughout-the-project) | Glossary of terms used throughout the project. |
| [F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness) | Documentation 1.0 is human-written once, at MVP readiness. |
| [F-EQ-10-REQ-02](#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do) | The documentation says what PyPSA-AT can and cannot do. |
| [F-EQ-10-REQ-03](#f-eq-10-req-03--configuration-defaults-are-explained-in-the-schema) | Configuration defaults are explained in the schema. |
| [F-EQ-10-REQ-04](#f-eq-10-req-04--the-documentation-carries-the-pypsa-at-logo) | The documentation carries the PyPSA-AT logo. |
| [F-EQ-10-REQ-05](#f-eq-10-req-05--one-documentation-site-with-a-section-per-audience) | One documentation site with a section per audience. |
| [F-EQ-10-REQ-06](#f-eq-10-req-06--the-developer-reference-runs-from-rule-to-script-to-mods-and-evals) | The developer reference runs from rule to script to `mods` and `evals`. |
| [F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported) | PyPSA-Eur is the primary upstream; the PyPSA-DE layer is imported. |
| [F-EQ-11-REQ-02](#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record) | Every PyPSA-DE feature has a keep-or-drop record. |
| [F-EQ-11-REQ-03](#f-eq-11-req-03--kept-pypsa-de-patches-in-pypsa-eur-files-are-at-maintained) | Kept PyPSA-DE patches in PyPSA-Eur files are AT-maintained. |
| [F-EQ-12-REQ-01](#f-eq-12-req-01--a-switched-off-feature-leaves-no-trace-in-the-network) | A switched-off feature leaves no trace in the network. |
| [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches) | One main branch, release tags and patch branches. |
| [F-EQ-15-REQ-02](#f-eq-15-req-02--calendar-version-numbers) | Calendar version numbers. |
| [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains) | What a release contains. |
| [F-EQ-15-REQ-04](#f-eq-15-req-04--conventional-commits) | Conventional Commits. |
| [F-EQ-16-REQ-01](#f-eq-16-req-01--every-pull-request-states-what-changed-in-the-results) | Every pull request states what changed in the results. |
| [F-EQ-17-REQ-01](#f-eq-17-req-01--pinned-objectives-reveal-result-changes-and-drift) | Pinned objectives reveal result changes and drift. |
| [F-EQ-18-REQ-01](#f-eq-18-req-01--no-deprecation-warnings-triggered-by-pypsa-at-code) | No deprecation warnings triggered by PyPSA-AT code. |
| [F-EQ-19-REQ-01](#f-eq-19-req-01--pull-requests-disclose-ai-use) | Pull requests disclose AI use. |
| [F-EQ-19-REQ-02](#f-eq-19-req-02--the-documentation-explains-how-ai-is-used-for-coding) | The documentation explains how AI is used for coding. |
| [F-EQ-19-REQ-03](#f-eq-19-req-03--claudemd-reviewmd-and-the-specifications-skill-are-the-only-agent-instructions) | `CLAUDE.md`, `REVIEW.md` and the specifications skill are the only agent instructions. |
| [F-EQ-20-REQ-01](#f-eq-20-req-01--comments-state-why) | Comments state why. |
| [F-EQ-20-REQ-02](#f-eq-20-req-02--readable-row-filters-with-dataframequery) | Readable row filters with `DataFrame.query`. |
| [F-EQ-20-REQ-03](#f-eq-20-req-03--network-statistics-through-the-pypsa-statistics-api) | Network statistics through the `pypsa` statistics API. |
| [F-EQ-20-REQ-04](#f-eq-20-req-04--configuration-errors-fail-loudly) | Configuration errors fail loudly. |
| [F-EQ-20-REQ-05](#f-eq-20-req-05--constraints-formulated-through-the-pypsa-expressions-api) | Constraints formulated through the `pypsa` expressions API. |
| [F-EQ-20-REQ-06](#f-eq-20-req-06--new-and-changed-functions-stay-simple) | New and changed functions stay simple. |
| [F-EQ-20-REQ-07](#f-eq-20-req-07--code-outside-mods-imports-only-its-public-interface) | Code outside `mods/` imports only its public interface. |
| [F-EQ-21-REQ-01](#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network) | Every PyPSA-AT constraint has its shadow prices in the network. |

## Introduction

This domain covers how changes to PyPSA-AT are tested, reviewed, documented, versioned and
released, how upstream merges keep Austrian features intact, and how a published result is
traced back to the code that produced it. It owns the documentation as a product; each domain
owns the content of its own pages.

Every other domain relies on this one: a merged pull request must provably do what its
requirements say, a result shown in a publication must be reproducible from a named version,
and an upstream merge must not silently break an Austrian feature.

## Non-functional Requirements

### F-EQ-07-REQ-01 — Linux-only reproducible development environment

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] [I] | [F-EQ-07](../FEATURE-MAP.md#f-eq-07) |

**User story.** As an upstream contributor, I want to get a working environment from the
repository alone, so that I can run the workflow and the tests without asking the team.

**Description.** PyPSA-AT supports Linux. All environments (local, devcontainer, CI, virtual
machines) resolve their packages from the same `pixi.lock`.

**Acceptance criteria.**
1. `README.md` and the documentation state that Linux is the only supported operating
   system. [I]
2. On a fresh Linux machine with pixi installed, the documented setup steps create an
   environment that runs the unit tests without further manual steps. [D]
3. The devcontainer builds from the repository and runs the unit tests. [D]
4. Every environment resolves its packages from the same `pixi.lock`. [I]

**Rationale and sources.** The team uses PyCharm locally and Docker containers on virtual
machines. Windows support is a candidate.

**External dependencies and stakeholders.** WF (`pixi.lock` merge rule, [F-WF-14-REQ-01](workflow.md#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)).

**Benefit / effort.** Low: onboarding without help; results do not change. Low: the environment exists.

### F-EQ-15-REQ-01 — One main branch, release tags and patch branches

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-15](../FEATURE-MAP.md#f-eq-15) |

**User story.** As an external researcher, I want to check out the exact version a result was
produced with and get a fix when a data source of that version breaks, so that old results
stay reproducible.

**Description.** Feature branches (`feat/`, `fix/`, `chore/`, `docs/`) merge into `main` by
pull request. A release is a tag on `main`. Upstream merges land on `main` like any other
change. When an old release needs a patch, for example because a primary data source changed
its format, a branch is created from that release's tag, the fix is committed and tagged as a
patch release, and the fix is ported to `main`. A patch release that changes no result needs no new 3H
run; its release notes refer to the run of the patched release. There is no long-lived `develop` branch.

**Acceptance criteria.**
1. Every change reaches `main` through a pull request. [I]
2. Every release is an annotated tag on a commit of `main`, patch releases of old versions
   excepted. [I]
3. A patch of an old release is tagged on a branch created from that release's tag, and the
   same fix reaches `main` or the pull request states why `main` does not need it. [I]
4. `CLAUDE.md` describes this branching model. [I]

**Rationale and sources.** Enhanced git flow with
`develop` was considered and rejected: the Toptal article's model has no way to patch a release that
is no longer current and recreates `main` at each release, which the ruleset on `main` forbids.
PyPSA-Eur works with one default branch and release tags.

**External dependencies and stakeholders.** WF (run prefix of release runs, [F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)).

**Benefit / effort.** Low: releases stay reproducible and patchable; results do not change. Low:
no change to CI or the ruleset.

### F-EQ-15-REQ-02 — Calendar version numbers

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-15](../FEATURE-MAP.md#f-eq-15), [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an AGGM stakeholder, I want the version of PyPSA-AT to tell me when it was
released and which upstream versions it builds on, so that I can tell two releases apart.

**Description.** Releases are tagged `vYYYY.0M.MICRO`: year, zero-padded month, and a patch
counter starting at 0 (`v2026.12.0`, patch `v2026.12.1`). The release title and the citation
file name the release `PyPSA-AT YYYY.0M.MICRO` and state the PyPSA-Eur release it is based on
and the PyPSA-DE commit its DE layer was imported from ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)), so that readers do not
confuse it with an upstream release of the same month.

**Acceptance criteria.**
1. Every release tag matches `vYYYY.0M.MICRO`. [T]
2. A patch release increases only `MICRO` of the release it patches. [I]
3. The release title and `CITATION.cff` name the release `PyPSA-AT` plus the version, the
   PyPSA-Eur release and the PyPSA-DE import commit. [I]

**Rationale and sources.** PyPSA-Eur is the primary upstream ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). CalVer; PyPSA-Eur release notes (same scheme since v2025.01.0).

**Depends on.** [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches).

**Benefit / effort.** Low: citable versions. Low: a tag pattern and a citation file.

### F-EQ-15-REQ-03 — What a release contains

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [D] | [F-EQ-15](../FEATURE-MAP.md#f-eq-15), [F-EQ-04](../FEATURE-MAP.md#f-eq-04), [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-WF-12](../FEATURE-MAP.md#f-wf-12) |

**User story.** As an external researcher, I want every release to come with its change log,
citation, documentation and a reference run, so that I know what changed and can compare my
results with the team's.

**Description.** A release is a version of PyPSA-AT that passes all software tests and exact input
checks and is published as a GitHub release. A failed validation check does not block it
([F-VC-05-REQ-04](validation-calibration.md#f-vc-05-req-04--a-failed-check-is-a-finding-never-a-reason-to-retune)). It consists of the tag, a change-log section, matching version
information in the citation file and `README.md`, a documentation version for the tag, and a
full-year 3H run of the baseline on the tagged commit, checked by a person before the release
is announced. `RELEASE.md` lists the steps of a release in working order, each with a link to the
requirement it comes from. A feature that adds a release step adds it there.

**Acceptance criteria.**
1. `CHANGELOG.AT.md` has a section headed with the release version and date. [I]
2. `CITATION.cff` and `README.md` state the release version and date. [I]
3. Read the Docs serves a documentation version for the release tag. [D]
4. A full-year 3H run of the baseline scenario on the tagged commit exists, apart from the exception
   for patch releases ([F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches)); its run prefix
   follows [F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch). [D]
5. A team member has checked the release run and recorded the check, with the failed validation checks,
   in the release notes. [I]
6. Every check that [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when) lists for pull requests has passed on the tagged commit. [I]
7. The release is published as a GitHub release of the repository. [I]
8. `RELEASE.md` lists every release step the specification requires, and the steps were ticked off
   for the release. [I]

**Rationale and sources.** Keep a Changelog 1.1.0; Read the Docs *Versions*.

**Depends on.** [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches), [F-EQ-15-REQ-02](#f-eq-15-req-02--calendar-version-numbers), [F-EQ-04-REQ-03](#f-eq-04-req-03--changelog-per-release).

**External dependencies and stakeholders.** WF (release run prefix, [F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)); PF
(benchmark record of the release run, [F-PF-01](../FEATURE-MAP.md#f-pf-01)).

**Benefit / effort.** Low: every release is a citable reference; results do not change. Low: one-off setup of
the release steps.

### F-EQ-15-REQ-04 — Conventional Commits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-15](../FEATURE-MAP.md#f-eq-15) |

**User story.** As an AGGM modeller, I want commit messages to say what kind of change they
are, so that I can find behaviour changes in the history and construct release notes from the
commit history.

**Description.** Commit messages and pull-request titles follow Conventional Commits 1.0.0.
The type of the branch name and of the commit agree (`feat`, `fix`, `chore`, `docs`, …).
Commit messages are short: a subject line of at most 72 characters and, only where the reason
is not obvious, a body of a few short lines; no prose.

**Acceptance criteria.**
1. Every pull-request title merged into `main` follows `<type>[optional scope]:
   <description>` of Conventional Commits 1.0.0. [I]
2. Commit subject lines are at most 72 characters long. [I]
3. `CLAUDE.md` states the rule and the length limits, for people and coding agents. [I]

**Rationale and sources.** Release notes are derived from the commit history. Conventional
Commits 1.0.0.

**External dependencies and stakeholders.** WF (prefix derived from the branch type,
[F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)).

**Benefit / effort.** Low: the history shows behaviour changes; results do not change. Low: a title check and a
rule in `CLAUDE.md`.

### F-EQ-18-REQ-01 — No deprecation warnings triggered by PyPSA-AT code

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EQ-18](../FEATURE-MAP.md#f-eq-18) |

**User story.** As an AGGM modeller, I want PyPSA-AT to use no deprecated library interface,
so that the next library update does not break the model.

**Description.** No `DeprecationWarning` or `FutureWarning` is triggered from PyPSA-AT code:
`mods/`, `scripts/pypsa-at/`, `evals/` and the AT tests, whichever library emits the warning
(the PyPSA ecosystem, pandas, numpy, xarray or another). An automated check in CI fails when
such a warning appears. Warnings triggered from upstream code, including the imported PyPSA-DE
paths ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)), are ignored.

**Acceptance criteria.**
1. The CI test runs and the AT10 integration run emit no `DeprecationWarning` or
   `FutureWarning` whose triggering call lies in PyPSA-AT code. [T]
2. A new warning of that kind makes the CI run fail. [T]

**Rationale and sources.** Upstream-triggered warnings are ignored, because PyPSA-AT
development does not wait for upstream fixes.

**Benefit / effort.** Low: library updates stay cheap; results do not change. Medium: the existing warnings are
fixed once.

## Functional Requirements

### F-EQ-01-REQ-01 — Which tests run when

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [D] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-02](../FEATURE-MAP.md#f-eq-02), [F-EQ-17](../FEATURE-MAP.md#f-eq-17) |

**User story.** As an upstream contributor, I want to know which checks run on my change and
when, so that I run the right ones before I open a pull request.

**Description.** The test matrix lists the checks that exist. A feature that adds a check to CI
adds it here and to `CLAUDE.md`:

| When | What runs |
|---|---|
| Pre-commit | Lint and format checks. |
| Every pull request and daily on `main` | Unit tests; AT10 integration run with the AT tests on its solved networks. |
| Daily in AGGM's GitLab | The networks of the four clusterings compose ([F-SP-01-REQ-01](spatial-temporal-resolution.md#f-sp-01-req-01--four-clustering-configurations-without-code-changes)). |
| Weekly and in every upstream update | Marker check ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)). |
| Locally before a pull request | The author confirms in the pull request that the proposed changes work as expected. |
| Before a release | 365H solve of each of the four clusterings ([F-SP-01-REQ-01](spatial-temporal-resolution.md#f-sp-01-req-01--four-clustering-configurations-without-code-changes)); 3H run of the baseline ([F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains)). |
| Regular runs on `main` ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)) | The baseline at `1460seg` and 3H. One documented command runs it locally; the other scenarios of the regular runs follow with [F-SN-08](../FEATURE-MAP.md#f-sn-08). |

Contributors outside the team run only the CI checks. The CI integration run uses a selected subset of the test scenarios, so that it stays within the time
budget.

**Acceptance criteria.**
1. `CLAUDE.md` states which existing checks run when and the command that runs the baseline at
   `1460seg` and 3H locally. [I]
2. Every check listed for pull requests runs on every pull request to `main` that changes
   code, configuration, data or tests, and in the daily run on `main`; on a draft the integration run
   waits until the pull request is marked as ready. [D]
3. The CI checks of one pull request finish within 45 minutes. [D]

**Rationale and sources.** Checks of features that are not built yet, such as the objective pins
([F-EQ-17](../FEATURE-MAP.md#f-eq-17)), join the matrix with their feature. The contributor documentation follows
with [F-EQ-10](../FEATURE-MAP.md#f-eq-10).

**Depends on.** [F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge).

**External dependencies and stakeholders.** WF (regular runs, [F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)).

**Benefit / effort.** Low: one rule for contributors; results do not change. Low: the checks themselves belong
to other requirements.

### F-EQ-01-REQ-02 — Standard test configurations

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [T] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-SP-04](../FEATURE-MAP.md#f-sp-04) |

**User story.** As an AGGM modeller, I want one named configuration for CI and one for local
checks, so that results of different contributors are comparable.

**Description.** CI uses the AT10 test configuration (`config/test/config.at10.yaml`, AT-owned:
reduced country set, ten Austrian regions, one week). The standard local check before a
result-changing pull request is the default configuration at 365H with the baseline scenario.
The full-year 3H run is used for releases.

The content of a criterion decides on which run it is proven, unless the criterion names a
resolution itself:

| Criterion about | Proven on |
|---|---|
| Workflow, configuration, data and code, also "at every resolution" | unit tests and the AT10 test configuration in CI |
| Solved results that hold for any time step (annual totals, capacities, bounds) | default configuration at 365H |
| Peaks, storage rates, fill levels on a date, ramps, dispatch, full-load hours, prices over time, and every [V] criterion | `1460seg` or 3H |

A check of the last row skips itself on a coarser run
([F-VC-03-REQ-02](validation-calibration.md#f-vc-03-req-02--a-check-skips-itself-when-the-run-cannot-carry-it-and-says-why)).

**Acceptance criteria.**
1. CI integration runs use the AT10 test configuration. [I]
2. `CLAUDE.md` names the AT10 test configuration for CI and the default configuration at 365H with
   the baseline scenario for local checks. [I]
3. The AT10 test configuration carries a PyPSA-AT licence header and owner. [I]
4. A check of peaks, storage rates, dispatch or prices over time skips with the reason "resolution" on a run
   coarser than `1460seg` and runs at `1460seg` and 3H. [T]

**Rationale and sources.** A 365H run has 24 time steps per year, which average peaks and
storage cycles away; validation runs at 3H and `1460seg` ([F-VC-03-REQ-03](validation-calibration.md#f-vc-03-req-03--base-year-validation-runs-on-any-weather-year-at-3h-and-1460seg)).

**External dependencies and stakeholders.** SP (resolutions, [F-SP-04](../FEATURE-MAP.md#f-sp-04)).

**Benefit / effort.** Low: results of different contributors compare; results do not change. Low: the
configurations exist.

### F-EQ-01-REQ-03 — AT tests report the result folder they ran on

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-WF-12](../FEATURE-MAP.md#f-wf-12) |

**User story.** As an AGGM modeller, I want the tests on solved networks to name the result
folder they checked, so that I always know which results a test checked.

**Description.** WF owns how the AT tests find their result folder: they use the result path
they are given, or the newest result folder with a warning when none is given ([F-WF-12-REQ-02](workflow.md#f-wf-12-req-02--the-prefix-never-changes-behaviour) criterion 4).
EQ requires that the test output names the folder used.

**Acceptance criteria.**
1. The test output names the result folder the AT tests ran on. [T]

**Depends on.** [F-WF-12-REQ-02](workflow.md#f-wf-12-req-02--the-prefix-never-changes-behaviour).

**External dependencies and stakeholders.** WF (test result folder, [F-WF-12-REQ-02](workflow.md#f-wf-12-req-02--the-prefix-never-changes-behaviour); `validate_pypsa_at` in
`all_at`, [F-WF-06](../FEATURE-MAP.md#f-wf-06)).

**Benefit / effort.** Low: traceable test results. Low: one line of test output.

### F-EQ-01-REQ-04 — AT integration tests name their requirement

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As a reviewer, I want to see which requirement a test protects, so that I can
tell whether a pull request is covered.

**Description.** The docstring of an AT integration test names the requirement it verifies.
A technical check without a requirement says so in its docstring and names what relies on it.
There is no separate register of tests.

**Acceptance criteria.**
1. The docstring of every AT integration test names the requirement ID it verifies, or states that
   it is a technical check and what relies on it. [I]

**Benefit / effort.** Low: traceability between tests and requirements. Low: one line per test.

### F-EQ-01-REQ-05 — Tests check guarantees; known defects are expected failures per release

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-03](../FEATURE-MAP.md#f-eq-03) |

**User story.** As an AGGM modeller, I want a test to fail when the model breaks its promise,
and a test that waits for a known fix to say so, so that green CI means what it says.

**Description.** Generic rules for every domain: a test checks the guarantee of a requirement,
not the code's own inputs; it asserts something. A test that reveals a known defect fails the
test suite until the defect is fixed. If the defect is still open when a release is prepared,
the test gets a strict expected-failure mark before the release; the mark names the finding or
issue and its condition is the PyPSA-AT version with the defect, so CI is green only for that
version and fails again for the next one. Before the first release, a known defect may carry the
mark with the development version of `CITATION.cff` as its condition. A test of a switched-off
feature skips with the reason; it is not an expected failure. Each domain writes the acceptance criteria for its
own documentation and test defects; EQ states only these rules.

**Acceptance criteria.**
1. Every expected-failure marker in `test/` is strict, names a finding ID or an issue number,
   and applies only to the PyPSA-AT versions named in its condition. [T]
2. An expected-failure marker whose condition no longer matches the current PyPSA-AT version
   does not hide the failure. [T]
3. No test function passes without an assertion or an expected exception. [T]

**Benefit / effort.** Medium: a known defect that moves results stays visible in CI until it is
fixed. Medium: the existing tests are checked for assertions and expected-failure marks.

### F-EQ-01-REQ-06 — What we add, we test

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-04](../FEATURE-MAP.md#f-eq-04) |

**User story.** As a reviewer, I want every new behaviour to come with its test, so that the
test suite grows with the model.

**Description.** A pull request that adds or changes model behaviour adds or updates the tests
that verify it, in the same pull request.

**Acceptance criteria.**
1. A pull request that adds or changes behaviour in `mods/`, `scripts/pypsa-at/` or `evals/`
   contains a new or changed test for that behaviour, or states in its description why none is
   possible. [I]

**Depends on.** [F-EQ-04-REQ-01](#f-eq-04-req-01--pull-request-template-states-what-a-reviewer-checks).

**Benefit / effort.** Low: the test suite grows with the model; results do not change. Low: a
review rule.

### F-EQ-01-REQ-07 — Unit-test coverage is reported

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [D] | [F-EQ-01](../FEATURE-MAP.md#f-eq-01) |

**User story.** As a reviewer, I want to see which AT code the unit tests cover, so that I can
ask for tests where coverage is missing.

**Description.** Every CI run reports the line coverage of the unit-test suite over
`mods/`, `scripts/pypsa-at/` and `evals/`. Tests on solved networks are not counted, because
they do not give usable coverage. There is no threshold.

**Acceptance criteria.**
1. Every CI run publishes the unit-test coverage of `mods/`, `scripts/pypsa-at/` and
   `evals/`. [D]
2. A coverage value does not make the CI run fail. [D]

**Benefit / effort.** Low: shows where tests are missing; results do not change. Low: a coverage report in CI.

### F-EQ-02-REQ-01 — Required checks block the merge

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] [I] | [F-EQ-02](../FEATURE-MAP.md#f-eq-02), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-WF-07](../FEATURE-MAP.md#f-wf-07), [F-WF-08](../FEATURE-MAP.md#f-wf-08), [F-WF-12](../FEATURE-MAP.md#f-wf-12) |

**User story.** As an AGGM modeller, I want a pull request that breaks the AT10 workflow, an
AT guarantee or a convention check to be unmergeable, so that `main` always runs.

**Description.** The checks of the pull-request row of [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when) are required status
checks on `main`. CI special behaviour is selected by an explicit parameter, never by the run
prefix ([F-WF-12-REQ-02](workflow.md#f-wf-12-req-02--the-prefix-never-changes-behaviour)). The bypass rights on the ruleset stay as they are.

**Acceptance criteria.**
1. Each check of the pull-request row of [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when) is a required status check of the
   ruleset on `main`. [I]
2. A pull request with a failing required check cannot be merged without a bypass. [D]
3. The params check ([F-WF-07-REQ-02](workflow.md#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params)) runs as part of the required checks. [I]
4. The code scan (CodeQL), the workflow audit (zizmor) and the scan for known vulnerabilities in
   dependencies run on pull requests and on a schedule. [I]
5. A new package version enters the lock file seven days after its release at the earliest; exceptions are
   listed with their reason. [I]

**Rationale and sources.** The strict documentation build is one of the required checks
([F-EQ-03-REQ-02](#f-eq-03-req-02--strict-documentation-build-on-every-pull-request)).

**Depends on.** [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when).

**External dependencies and stakeholders.** WF (schema, params, CI parameter).

**Benefit / effort.** Low: `main` always runs; results do not change. Low: ruleset settings.

### F-EQ-02-REQ-02 — CI for untrusted contributors runs after approval

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] | [F-EQ-02](../FEATURE-MAP.md#f-eq-02) |

**User story.** As an AGGM modeller, I want the integration run on pull requests from untrusted
contributors to start only after a trusted team member approves it, so that unknown code does
not use our CI resources and secrets unseen, while contributors still get fast feedback.

**Description.** Trusted users are the members of the PyPSA-AT team with write access to the
repository. On a pull request from anyone else, the lint checks, unit tests and documentation
build run automatically; the AT10 integration run starts only when a trusted user approves it.
Every new push needs a new approval.

**Acceptance criteria.**
1. On a pull request from an untrusted contributor, the AT10 integration run does not start
   until a trusted user approves it. [D]
2. Lint checks, unit tests and the documentation build run on such a pull request without
   approval. [D]
3. After a new push to such a pull request, the integration run waits for a new approval. [D]
4. Pull requests from trusted users start every check without approval. [D]

**Rationale and sources.** GitHub documentation, *Approving workflow runs from forks*; *Using environments for deployment*
(required reviewers).

**Benefit / effort.** Low: CI resources and secrets stay protected; results do not change. Low: a protected CI
environment with required reviewers.

### F-EQ-02-REQ-03 — Pull requests merge automatically after checks and approval

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] [I] | [F-EQ-02](../FEATURE-MAP.md#f-eq-02), [F-EQ-04](../FEATURE-MAP.md#f-eq-04), [F-EQ-15](../FEATURE-MAP.md#f-eq-15) |

**User story.** As an upstream contributor, I want my pull request to merge as soon as it has
passed every check and a trusted reviewer approved it, so that I do not wait for someone to
press the button.

**Description.** Auto-merge is switched on automatically for every pull request that is not a
draft, except upstream merges and release pull requests, which a person merges after the
contract-ledger walk or the release run. A pull request merges automatically once all required
checks pass, every Sourcery review thread is resolved (fixed, or dismissed with a reply), and at
least one trusted team member has approved it after the last push. For untrusted contributors the approval of the
integration run ([F-EQ-02-REQ-02](#f-eq-02-req-02--ci-for-untrusted-contributors-runs-after-approval)) comes first. Pull requests are squash-merged into `main` with
the pull-request title as commit subject, so `main` has one Conventional Commit per pull
request; upstream merges use a merge commit and keep the full upstream history.

**Acceptance criteria.**
1. Every non-draft pull request other than an upstream merge or a release pull request has
   auto-merge enabled without manual action. [D]
2. A pull request with all required checks green, all Sourcery threads resolved and at least
   one approving review by a trusted user merges without further manual action. [D]
3. A pull request without an approving review by a trusted user, or with an unresolved
   Sourcery thread, does not merge automatically. [D]
4. Every pull request except an upstream merge reaches `main` as one squashed commit whose
   subject is the pull-request title. [I]
5. Upstream merges reach `main` as a merge commit that keeps the upstream commits. [I]
6. An approval given before the last push to a pull request does not count for auto-merge. [D]

**Rationale and sources.** GitHub documentation, *Automatically merging a pull request*; *About merge methods on GitHub*;
Sourcery (configured in pypsa-at `.sourcery.yaml`).

**Depends on.** [F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge), [F-EQ-02-REQ-02](#f-eq-02-req-02--ci-for-untrusted-contributors-runs-after-approval).

**Benefit / effort.** Low: shorter merge times; results do not change. Low: repository settings and one CI
workflow.

### F-EQ-03-REQ-01 — Documentation matches the code

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-03](../FEATURE-MAP.md#f-eq-03), [F-EQ-10](../FEATURE-MAP.md#f-eq-10) |

**User story.** As an energy expert, I want the documentation to describe what the model
does, so that I can rely on it without reading code.

**Description.** The documentation and the inline code documentation describe current
behaviour, consistently in style, terminology and statements. The user section ([F-EQ-10-REQ-05](#f-eq-10-req-05--one-documentation-site-with-a-section-per-audience))
names no functions, modules, configuration keys or PyPSA component types; names of functions,
modules and configuration keys in the developer section exist in the code; statements about
defaults equal the default configuration. Each domain owns the content of its pages; EQ owns the
rules.

**Acceptance criteria.**
1. Every function, module and configuration key named in the developer section exists on the
   commit the documentation is built from. [T]
2. Every default value stated in the documentation, including the temporal resolution, equals
   the default configuration of that commit. [I]
3. The user section contains no function, module or configuration-key names and no PyPSA
   component types. [I]

**Rationale and sources.** The documentation has two audiences ([F-EQ-10-REQ-05](#f-eq-10-req-05--one-documentation-site-with-a-section-per-audience)).

**Benefit / effort.** Low: readers can rely on the documentation; results do not change. Medium: a name check
and one review of all stated defaults.

### F-EQ-03-REQ-02 — Strict documentation build on every pull request

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] | [F-EQ-03](../FEATURE-MAP.md#f-eq-03), [F-EQ-02](../FEATURE-MAP.md#f-eq-02) |

**User story.** As a reviewer, I want a broken link or a page missing from the navigation to
fail the pull request, so that published documentation has no dead references.

**Description.** A strict documentation build runs on every pull request in a CI workflow of
its own and is a required check. Read the Docs keeps building without strict mode, so a published page never goes
missing because of a warning.

**Acceptance criteria.**
1. A pull request that adds a broken internal reference or a page not in the navigation
   fails a required check. [D]
2. The Read the Docs build of `main` does not fail on warnings. [D]

**Rationale and sources.** Read the Docs config file v2.

**Benefit / effort.** Low: published documentation has no dead references. Low: one CI workflow.

### F-EQ-04-REQ-01 — Pull-request template states what a reviewer checks

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-04](../FEATURE-MAP.md#f-eq-04), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-16](../FEATURE-MAP.md#f-eq-16), [F-EQ-19](../FEATURE-MAP.md#f-eq-19) |

**User story.** As an upstream contributor outside the core team, I want the pull-request
template to tell me everything the reviewer will check, so that my pull request is complete
the first time.

**Description.** The template is a short checklist: tests added or changed; documentation
changed; the change-log entry; the runs done, as links to CI runs or result folders; the
confirmation that the changes work as expected; the result-change section ([F-EQ-16](../FEATURE-MAP.md#f-eq-16)); the AI
disclosure ([F-EQ-19](../FEATURE-MAP.md#f-eq-19)); and the coding conventions ([F-EQ-20](../FEATURE-MAP.md#f-eq-20)). Each item links to the rule it
refers to. The template does not ask contributors to cite requirements; the reviewer checks
the change against them ([F-EQ-04-REQ-02](#f-eq-04-req-02--review-criteria-cover-the-specification)).

**Acceptance criteria.**
1. The pull-request template contains one item for each topic of the description. [I]
2. The template has a checkbox for the runs done, filled in by the author. [I]

**Rationale and sources.** PyPSA-Eur pull-request template.

**Depends on.** [F-EQ-16-REQ-01](#f-eq-16-req-01--every-pull-request-states-what-changed-in-the-results), [F-EQ-19-REQ-01](#f-eq-19-req-01--pull-requests-disclose-ai-use).

**Benefit / effort.** Low: fewer review rounds; results do not change. Low: a template edit.

### F-EQ-04-REQ-02 — Review criteria cover the specification

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-04](../FEATURE-MAP.md#f-eq-04), [F-EQ-01](../FEATURE-MAP.md#f-eq-01), [F-EQ-20](../FEATURE-MAP.md#f-eq-20) |

**User story.** As a reviewer, I want `REVIEW.md` to list the checks for requirements,
verification tags and conventions, so that every reviewer applies the same standard.

**Description.** `REVIEW.md` asks the reviewer to identify the requirements a pull request
touches and to check that each is verified as its tag says ([T] by a test, [I] by inspection, …), that the conventions of [F-EQ-20](../FEATURE-MAP.md#f-eq-20)
hold, and that the result-change statement and the runs are sufficient ([F-EQ-16](../FEATURE-MAP.md#f-eq-16)). It
references only sections that exist.

**Acceptance criteria.**
1. `REVIEW.md` contains a check per verification tag for the requirements a pull request
   touches. [I]
2. `REVIEW.md` contains the conventions of [F-EQ-20](../FEATURE-MAP.md#f-eq-20) and the test rules of [F-EQ-01-REQ-05](#f-eq-01-req-05--tests-check-guarantees-known-defects-are-expected-failures-per-release). [I]
3. Every reference in `REVIEW.md` to another file or section resolves. [I]

**Rationale and sources.** `SPECIFICATION.md` §11.6.

**Benefit / effort.** Low: every reviewer applies the same standard; results do not change. Low: an edit of
`REVIEW.md`.

### F-EQ-04-REQ-03 — Changelog per release

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-04](../FEATURE-MAP.md#f-eq-04), [F-EQ-15](../FEATURE-MAP.md#f-eq-15) |

**User story.** As an AGGM stakeholder, I want one change log that lists user-visible changes
per release, so that I know what a new version changes.

**Description.** PyPSA-AT owns `CHANGELOG.AT.md`; the file ownership ledger lists it as AT-owned,
so merge conflicts with upstream are resolved in favour of PyPSA-AT. It follows Keep a
Changelog 1.1.0: an `Unreleased` section on top collects the entries of merged pull requests;
at release it becomes the section of the release version and date. Entries are one short line
each, at most 150 characters, and agree with the release notes derived from the Conventional
Commits history. Refactoring, file moves, tooling and docs-only changes need no entry.

**Acceptance criteria.**
1. `CHANGELOG.AT.md` has an `Unreleased` section on top; the section per release is checked by
   [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains) criterion 1. [I]
2. Every merged pull request that changes model behaviour adds an entry under `Unreleased`. [I]
3. No changelog entry is longer than 150 characters. [T]
4. The changelog section of a release and its release notes list the same changes. [I]
5. No second changelog file exists. [I]

**Rationale and sources.** Keep a Changelog 1.1.0; Conventional Commits 1.0.0.

**Benefit / effort.** Low: users see what a version changes; results do not change. Low: the changelog exists.

### F-EQ-05-REQ-01 — Upstream merges re-verify the AT contracts

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [T] [I] | [F-EQ-05](../FEATURE-MAP.md#f-eq-05), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-11](../FEATURE-MAP.md#f-eq-11), [F-WF-14](../FEATURE-MAP.md#f-wf-14) |

**User story.** As an AGGM modeller, I want every upstream merge to re-check the upstream
behaviour PyPSA-AT relies on, so that a merge does not silently break an Austrian feature.

**Description.** PyPSA-Eur is the primary upstream of PyPSA-AT; every PyPSA-Eur release is
merged. The PyPSA-DE layer is imported separately ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). Both are upstream updates:
each is a pull request of its own. It names the PyPSA-Eur release or the PyPSA-DE commit it
brings in and records it in the repository (the reference of the marker check,
[F-EQ-08-REQ-02](#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits)); it runs every test of the contract ledger and reports the result after the
update; it re-applies the marked PyPSA-AT blocks; and it references a 365H and a 3H run of the
baseline before and after the update. The contract ledger lives in the tests, not in a separate
file: one test per upstream behaviour the AT layer relies on, written from the current code and
marked as an upstream contract. The marker names the behaviour, the AT code that relies on it and
the consuming domain, which supplies the test; the test result after the update is its status. EQ
owns the marker.

**Acceptance criteria.**
1. Every PyPSA-Eur release is merged in its own pull request; every upstream update pull
   request names the PyPSA-Eur release or the PyPSA-DE commit it brings in, and the repository
   file of recorded upstream commits is updated. [I]
2. Every upstream behaviour the AT layer relies on has a test marked as an upstream contract
   that names the behaviour, the AT code that relies on it and its consuming domain; the update
   pull request reports the result of these tests. [I]
3. The pull request references before and after runs of the baseline at 365H and 3H. [I]
4. After the merge every marked PyPSA-AT block is present. [T]

**Rationale and sources.** PyPSA-Eur is the primary upstream, and every PyPSA-Eur release is
merged ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). The ledger lives in the tests, so it changes with
the code and needs no list on top of it; the consuming domain knows the behaviour it relies on.

**Depends on.** [F-EQ-08-REQ-02](#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits).

**External dependencies and stakeholders.** WF (file ledger, [F-WF-14-REQ-01](workflow.md#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)).

**Benefit / effort.** High: it catches defects that exist today and move headline results, such as
hydro and PHS plants lost in an upstream merge. Medium: the contract marker and
the record of upstream commits are set up once; the domains write their own marked tests.

### F-EQ-05-REQ-02 — Upstream defects and their workarounds are listed

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-EQ-05](../FEATURE-MAP.md#f-eq-05), GG §4.10, PyPSA/pypsa-eur#2191, PyPSA/pypsa-eur#2326 |

**User story.** As an upstream contributor, I want to find every upstream defect that PyPSA-AT
works around, with the condition for removing each workaround, so that a workaround does not
outlive its reason.

**Description.** Every workaround of a known upstream defect has a test marked as an upstream
workaround. The marker names the domain, the upstream issue, the location of the workaround and
the condition for removing it; running the marked tests lists them all. No separate list
exists. Each workaround keeps working, or fails
loudly, when the upstream fix arrives. The gas-grid cases are named in `domains/gasgrid.md`.

**Acceptance criteria.**
1. Every PyPSA-AT workaround of an upstream defect has a test marked as an upstream workaround
   with upstream reference, workaround location and removal condition. [I]
2. Each marked workaround has a test that fails when the workaround stops having an effect or
   conflicts with the upstream fix. [T]

**Rationale and sources.** Feature intent of [F-EQ-05](../FEATURE-MAP.md#f-eq-05). PyPSA-Eur issues #2191 and #2326.

**External dependencies and stakeholders.** GG (gas-grid workarounds).

**Benefit / effort.** Medium: a workaround that stops working unnoticed distorts the sector it covers. Low: few
workarounds, one test each.

### F-EQ-06-REQ-01 — One implementation per shared rule

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-06](../FEATURE-MAP.md#f-eq-06) |

**User story.** As an AGGM modeller, I want the base year, the brownfield deduction, the
region proxies and the constraint registration to exist once, so that a fix cannot be undone
by another copy.

**Description.** Each of these rules has one implementation in `mods/` or
`scripts/pypsa-at/`, used by every caller.

**Acceptance criteria.**
1. The base year, the brownfield deduction, the region proxies and the registration of AT
   constraints each have one implementation, and no other module re-implements them. [I]
2. A test per rule shows that every caller gets the result of that one implementation. [T]

**External dependencies and stakeholders.** SC (constraint registration, [F-SC-01](../FEATURE-MAP.md#f-sc-01)), SP (region
proxies).

**Benefit / effort.** Medium: diverging copies of the base year, brownfield deduction or region proxies give
inconsistent sector and regional results. High: four consolidations, each tested.

### F-EQ-08-REQ-01 — PyPSA-AT edits in upstream files are marked

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-WF-04](../FEATURE-MAP.md#f-wf-04), [F-WF-14](../FEATURE-MAP.md#f-wf-14) |

**User story.** As an upstream contributor, I want every PyPSA-AT edit inside an upstream file
to be marked, so that a merge can find and re-apply it.

**Description.** Every edit inside an upstream file sits in one block style,
`--- START: Block Maintained by PyPSA-AT ---` … `--- END: Block Maintained by PyPSA-AT ---`,
in the comment syntax of the file type (`.py`, `.smk`, `.yaml`, `.toml`, `.csv`), with a line
stating why. Existing edits in other styles or unmarked are converted. The goal is not zero
upstream edits: a marked PyPSA-AT edit in an upstream file is allowed.

**Acceptance criteria.**
1. Every PyPSA-AT edit in an upstream file lies in a block with the START and END markers and
   a reason line. [I]
2. No other marker style exists in upstream files. [I]

**External dependencies and stakeholders.** WF (ledger, [F-WF-14-REQ-01](workflow.md#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)).

**Benefit / effort.** Low: merges find every PyPSA-AT edit; results do not change. Low: the existing edits are
converted to one marker style.

### F-EQ-08-REQ-02 — An automated check finds unmarked upstream edits

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-05](../FEATURE-MAP.md#f-eq-05) |

**User story.** As a reviewer, I want an automated check that runs in every upstream update and
once a week to find any unmarked change to an upstream file, so that I do not have to diff
upstream files by hand.

**Description.** The check compares every upstream file with the upstream commit recorded for
it: PyPSA-Eur files with the PyPSA-Eur release of the last merge, the imported PyPSA-DE paths
with the PyPSA-DE commit of the last import, except the files listed as left out ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). It fails if a difference lies
outside a marked block. The check is not part of the pull request CI.

**Acceptance criteria.**
1. The check compares against the upstream commits recorded in the repository. [I]
2. A difference outside a marked block makes the check fail. [I]

**Rationale and sources.** The check is a tool, not model logic: it is verified by inspecting its runs, not by unit tests. The repository records two upstream commits: the PyPSA-Eur
release and the PyPSA-DE import commit ([F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts), [F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)).

**Depends on.** [F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts) (recorded commits), [F-EQ-08-REQ-01](#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked).

**Benefit / effort.** Low: no manual diff of upstream files; results do not change. Medium: a diff check
against two upstream commits that understands the marker syntax of five file types.

### F-EQ-09-REQ-01 — Glossary of common variable names

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [I] | [F-EQ-09](../FEATURE-MAP.md#f-eq-09), [F-EQ-06](../FEATURE-MAP.md#f-eq-06) |

**User story.** As an AGGM modeller, I want one name for the same value everywhere, so that
I do not have to guess whether `pyear` and `planning_year` are the same.

**Description.** A glossary in the developer section lists common values with description,
canonical name and type (`pyear: int` planning year, `cyear: int` weather year, `byear: int` base year, …),
covering Python variables and configuration keys. CSV column names and wildcards are out of
scope. New and changed code uses the canonical names.

**Acceptance criteria.**
1. The developer section contains the glossary with description, canonical name and type per
   entry. [I]
2. Code in `mods/` and `scripts/pypsa-at/` uses the canonical names for the values the
   glossary lists. [I]

**Benefit / effort.** Low: one name per value; results do not change. Low: one glossary page.

### F-EQ-09-REQ-02 — Glossary of terms used throughout the project

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-09](../FEATURE-MAP.md#f-eq-09), [F-EQ-10](../FEATURE-MAP.md#f-eq-10), SN §6 |

**User story.** As an AGGM stakeholder, I want key terms such as scenario, run and sensitivity
to mean the same thing in every document and every result, so that I read results without
misunderstanding them.

**Description.** The user section has a glossary of the terms that carry the project, derived
from `specs/GLOSSARY.md`: at least scenario, run, sensitivity, narrative, validation,
calibration and corridor. Documentation, specification and code use the terms with
these meanings.

**Acceptance criteria.**
1. The user section contains a glossary with at least the terms scenario, run, sensitivity,
   narrative, validation, calibration and corridor. [I]
2. Every glossary definition agrees with `specs/GLOSSARY.md`. [I]
3. Documentation pages use the glossary terms only with their glossary meaning. [I]

**External dependencies and stakeholders.** SN (scenario terms, `domains/scenarios.md`).

**Benefit / effort.** Low: results are read without misunderstanding; results do not change. Low: the glossary
is derived from `specs/GLOSSARY.md`.

### F-EQ-10-REQ-01 — Documentation 1.0 is human-written once, at MVP readiness

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] [D] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-EQ-03](../FEATURE-MAP.md#f-eq-03) |

**User story.** As an AGGM stakeholder, I want polished, human-written documentation when the
MVP is released, so that I can read it without meeting half-finished pages.

**Description.** Documentation 1.0 is written by people once the MVP is functionally ready,
not during MVP development, and polished before the MVP release. It stays in MkDocs on Read the
Docs at `pypsa-at.readthedocs.io`, with one version per release tag.

**Acceptance criteria.**
1. Documentation 1.0 is published with the MVP release. [D]
2. The narrative pages of documentation 1.0 are written by team members; AI assistance is
   declared per [F-EQ-19](../FEATURE-MAP.md#f-eq-19). [I]

**Rationale and sources.** Writing once at MVP readiness saves effort on incomplete pages.
Great Docs is a candidate after the MVP, because it documents no Read the Docs deployment.

**Depends on.** [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains).

**Benefit / effort.** Low: readable documentation; results do not change. High: the narrative pages are written
by people.

### F-EQ-10-REQ-02 — The documentation says what PyPSA-AT can and cannot do

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-WF-16](../FEATURE-MAP.md#f-wf-16), [F-MC-01](../FEATURE-MAP.md#f-mc-01) |

**User story.** As an AGGM stakeholder without programming skills, I want the documentation to
tell me what the model can answer, what data it uses and how to read its results, so that I
use results correctly.

**Description.** Documentation 1.0 explains what PyPSA-AT can and cannot do, which datasets
it uses, how the workflow runs, what to expect from results and how to use them, and the
model's limitations. It explains in detail what the model assumes and what it decides: for every sector,
which development is given as input (for example the industry path, the road shares and the expansion of
district heating) and which one the optimisation chooses. A few worked examples show how to start a workflow, what it produces and
how to interpret it. Example results (networks, statistics, maps) are shown; they are built from
the statistics store ([F-WF-16](../FEATURE-MAP.md#f-wf-16)). Once results are uploaded to the IIASA Scenario Explorer (model coupling),
the documentation links to it.

**Acceptance criteria.**
1. The documentation has pages on capabilities and limitations, datasets, the workflow, and
   reading results. [I]
2. The documentation has at least one worked example that starts a workflow and explains its
   outputs. [I]
3. The documentation shows example results of a named release run. [I]
4. When a Scenario Explorer instance with PyPSA-AT results exists, the documentation links
   to it. [I]
5. The terms of use in the documentation and `README.md` ask that published or presented
   results cite the PyPSA-AT commit or release tag and the scenario. [I]
6. For every sector the documentation states which developments are given, with their source, and which are
   results of the optimisation, so that no assumption is read as a result. [I]

**Rationale and sources.** Citing the commit is a term of use, not an enforceable requirement;
the commit in the solved network is [F-SC-08](../FEATURE-MAP.md#f-sc-08).

**Depends on.** [F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness).

**External dependencies and stakeholders.** WF (statistics store for the example results,
[F-WF-16](../FEATURE-MAP.md#f-wf-16)); MC (Scenario Explorer upload, [F-MC-01-REQ-06](model-coupling.md#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer)); DA (inventory page,
[F-DA-04](../FEATURE-MAP.md#f-da-04)).

**Benefit / effort.** Low: stakeholders use results correctly; results do not change. Medium: several pages and a
worked example.

### F-EQ-10-REQ-03 — Configuration defaults are explained in the schema

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [T] [I] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-WF-08](../FEATURE-MAP.md#f-wf-08) |

**User story.** As an AGGM modeller, I want every default value and every scaling factor of the
configuration explained where it is defined, so that I can judge an assumption without searching
the code.

**Description.** The configuration schema description of each PyPSA-AT key explains its default
value. Every number that scales a model attribute from a configuration key (a factor, share or
threshold) carries a justification and a source in its schema description. No separate
documentation page of configuration defaults is maintained; the user section explains the main
assumptions in plain words.

**Acceptance criteria.**
1. Every PyPSA-AT configuration key with a default has a schema description that explains the
   default. [T]
2. Every scaling factor, share or threshold among the PyPSA-AT defaults has a justification and
   a source in its schema description. [I]

**Rationale and sources.** Descriptions of the AT options and the sources of their defaults
live in the schema ([F-WF-08-REQ-02](workflow.md#f-wf-08-req-02--the-schema-documents-every-option)).

**Depends on.** [F-WF-08-REQ-02](workflow.md#f-wf-08-req-02--the-schema-documents-every-option) (schema descriptions).

**External dependencies and stakeholders.** WF (schema); TC (cost values).

**Benefit / effort.** Low: every assumption is traceable to a source; results do not change. Medium: one
description per key, with a source for every factor.

### F-EQ-10-REQ-04 — The documentation carries the PyPSA-AT logo

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [I] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10) |

**User story.** As an AGGM stakeholder, I want the documentation to carry the PyPSA-AT logo,
so that readers recognise the product.

**Description.** The documentation uses the PyPSA-AT logo as logo and favicon. Colours and
fonts beyond the documentation theme are not specified.

**Acceptance criteria.**
1. The documentation uses the PyPSA-AT logo as logo and favicon. [I]

**Benefit / effort.** Low: recognition of the product. Low: one logo file.

### F-EQ-10-REQ-05 — One documentation site with a section per audience

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-EQ-03](../FEATURE-MAP.md#f-eq-03), [F-EQ-09](../FEATURE-MAP.md#f-eq-09), [F-EQ-19](../FEATURE-MAP.md#f-eq-19) |

**User story.** As an AGGM manager without programming knowledge, I want a documentation
section written for me, so that I understand what PyPSA-AT does without knowing Python or
PyPSA.

**Description.** The documentation is one site built by one static site generator. Its menu
has a user section and a developer section. The user section addresses management and energy
experts without programming or PyPSA knowledge: capabilities and limitations, datasets, how
the workflow runs, how to read results, worked examples and the term glossary. The developer
section holds the API reference, the contributor guide, the test matrix, the AI-use page and the
variable-name glossary.

**Acceptance criteria.**
1. The documentation is built from one source tree into one site. [I]
2. The top-level menu separates a user section and a developer section. [I]
3. The pages of [F-EQ-10-REQ-02](#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do) are in the user section; the pages of [F-EQ-01-REQ-01](#f-eq-01-req-01--which-tests-run-when),
   [F-EQ-09-REQ-01](#f-eq-09-req-01--glossary-of-common-variable-names) and [F-EQ-19-REQ-02](#f-eq-19-req-02--the-documentation-explains-how-ai-is-used-for-coding) are in the developer section. [I]

**Benefit / effort.** Low: management can read the documentation; results do not change. Low: a menu structure.

### F-EQ-10-REQ-06 — The developer reference runs from rule to script to `mods` and `evals`

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [D] [I] | [F-EQ-10](../FEATURE-MAP.md#f-eq-10), [F-EQ-03](../FEATURE-MAP.md#f-eq-03), [F-EQ-20](../FEATURE-MAP.md#f-eq-20) |

**User story.** As a PyPSA-AT developer, I want the function reference to lead from each
Snakemake rule through its script to the `mods` and `evals` functions it calls, so that I can
follow the code base in the documentation without reading the workflow files.

**Description.** The function reference of the developer section ([F-EQ-10-REQ-05](#f-eq-10-req-05--one-documentation-site-with-a-section-per-audience)) is built
from docstrings alone and covers every Python file under `scripts/pypsa-at/`, now and in
future, besides `mods/` and `evals/`. A script carries the name of the rule that runs it. Its
module docstring, in numpy style ([F-EQ-20-REQ-01](#f-eq-20-req-01--comments-state-why)), says what the script does and documents the
plumbing of that rule: every entry the rule declares under `input`, `params`, `wildcards` and
`output`. Inputs declared under the key `code_files` only retrigger the rule when source code
changes; they are not documented, and a rule declares such files under that key and nowhere
else. An input names the rule that produces it and an output the rules that read it, so the
chain from rule to rule can be read without the workflow graph. Every function defined in a
script is documented and listed on the script's page, and the script names the `mods` and
`evals` functions it calls as cross-references. Pages and navigation are generated, so a new
file appears without a hand-written page or menu entry. Upstream PyPSA-Eur and PyPSA-DE scripts
are out of scope. Review, not a test, compares rules and docstrings. The docstring backlog is
fixed by the MVP. Which side of a mismatched rule and script name is renamed is left to the
implementation.

**Acceptance criteria.**
1. The file stem of every Python file under `scripts/pypsa-at/` equals the name of the rule
   whose `script:` points to it. [I]
2. The module docstring of every Python file under `scripts/pypsa-at/` holds a summary line, a
   description of what the script does and a `Rule` section that names the rule, or, for a
   script no rule runs, says how the script is invoked. [D] [I]
3. The module docstring has the sections `Input`, `Params`, `Wildcards` and `Output`, each
   with one `name : type` entry and a description for every entry the rule declares under that
   directive, and no other entries; inputs under `code_files` are left out; a section is left
   out when the rule declares nothing under its directive. [I]
4. Each `Input` entry names the rule that produces the file, unless the file is part of the
   repository; each `Output` entry names the rules that read the file. [I]
5. A script that calls a function of `mods` or `evals` names it in a `See Also` section as a
   cross-reference that resolves in the documentation build. [D]
6. Every function defined in a script has a numpy docstring and is listed on the script's
   reference page, private functions included. [D]
7. Ruff checks `scripts/pypsa-at/`, `mods/` and `evals/` with the numpy docstring convention
   and with missing module docstrings, missing public function docstrings and undocumented
   arguments as errors, in a required check. [D]
8. The strict documentation build ([F-EQ-03-REQ-02](#f-eq-03-req-02--strict-documentation-build-on-every-pull-request)) renders a reference page for every Python
   file under `scripts/pypsa-at/`, `mods/` and `evals/` without warnings. [D]
9. Reference pages and their navigation are generated during the build; adding a Python file
   under `scripts/pypsa-at/`, `mods/` or `evals/` needs no edit of a page or of the
   navigation to appear in the reference. Script pages are grouped by the rule file of their
   rule and titled with the rule name. [D]
10. `CLAUDE.md` and `REVIEW.md` state the naming rule and the content of the script
    docstring. [I]

**Rationale and sources.** Today the
reference covers only `mods/` and `evals/` through hand-listed stub pages, most scripts carry a
prose or no module docstring, several rule names differ from their script names, and ruff
ignores missing docstrings. mkdocstrings already parses numpy docstrings.

**Benefit / effort.** Low: developers follow rule, script and `mods` function in the
documentation alone; results do not change. High: one-time numpy docstrings with producer and
consumer rules for every function of the scripts, `mods` and `evals`.

### F-EQ-11-REQ-01 — PyPSA-Eur is the primary upstream; the PyPSA-DE layer is imported

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE / EU | MUST | [I] | [F-EQ-11](../FEATURE-MAP.md#f-eq-11), [F-EQ-05](../FEATURE-MAP.md#f-eq-05), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-WF-14](../FEATURE-MAP.md#f-wf-14) |

**User story.** As an upstream contributor, I want PyPSA-Eur releases to reach PyPSA-AT
directly and the PyPSA-DE layer to be updated on its own schedule, so that PyPSA-AT does not wait
for PyPSA-DE to catch up with PyPSA-Eur and still gets PyPSA-DE fixes.

**Description.** PyPSA-Eur is the primary upstream and the only one merged through git history;
the requirements assume PyPSA-Eur v2026.11.1. The PyPSA-DE layer is a secondary upstream: the
paths `scripts/pypsa-de/`, `rules/pypsa-de/`, `data/pypsa-de/` and `config/config.de.yaml` are
imported from a named PyPSA-DE commit, without merging PyPSA-DE history. PyPSA-DE files of these
paths that PyPSA-AT does not use are left out and listed with a reason. An import happens on
demand, and at the latest just before each PyPSA-AT release. The last import is PyPSA-DE
`dfd0a3c25` (2026-12-11). The imported paths count as upstream: the coding conventions
([F-EQ-20](../FEATURE-MAP.md#f-eq-20)) do not apply to them, their warnings count as upstream warnings ([F-EQ-18-REQ-01](#f-eq-18-req-01--no-deprecation-warnings-triggered-by-pypsa-at-code)), and
their constraints are not PyPSA-AT constraints ([F-EQ-21-REQ-01](#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network)). PyPSA-AT edits inside them
sit in marked blocks ([F-EQ-08-REQ-01](#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked)). Cost records in `data/pypsa-de/` change only through the
cost-update gate ([F-TC-01-REQ-01](technology-costs.md#f-tc-01-req-01--one-chain-of-cost-files-with-the-at-file-on-top-covers-every-technology)). Code moved out of the imported paths is PyPSA-AT code.

**Acceptance criteria.**
1. No merge of PyPSA-DE history enters `main`; PyPSA-DE changes arrive only as import pull
   requests. [I]
2. Every PyPSA-DE import pull request changes only the imported paths plus the marked blocks it
   re-applies. [I]
3. The release pull request of every PyPSA-AT release states the PyPSA-DE commit imported last
   and whether a newer PyPSA-DE commit was checked before the release. [I]

**Rationale and sources.** PyPSA-DE stays a live secondary source and is not frozen. Fact
check 2026-12-01: `pypsa-de/main` had no commit after 2026-10-06 and was 92
commits behind PyPSA-Eur v2026.11.1; PyPSA-AT took PyPSA-DE in as one squash commit (`01113f06f`).

**Depends on.** [F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts), [F-EQ-08-REQ-02](#f-eq-08-req-02--an-automated-check-finds-unmarked-upstream-edits).

**External dependencies and stakeholders.** WF (ledger rows, [F-WF-14-REQ-01](workflow.md#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)); TC (cost-update
gate); PyPSA-DE maintainers.

**Benefit / effort.** Low: upstream releases arrive without waiting for PyPSA-DE; results do not
change. Low: the import of named paths from a named commit is set up once.

### F-EQ-11-REQ-02 — Every PyPSA-DE feature has a keep-or-drop record

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE | MUST | [I] | [F-EQ-11](../FEATURE-MAP.md#f-eq-11) |

**User story.** As an AGGM modeller, I want to know which PyPSA-DE behaviour PyPSA-AT keeps and
why any of it was dropped, so that a German model change never reaches Austrian results
unnoticed.

**Description.** Every PyPSA-DE feature, in the PyPSA-DE layer or as a PyPSA-DE patch inside a
PyPSA-Eur file, has a keep-or-drop record next to the recorded upstream commits. Keep is the default: a feature the AT stack uses today stays until a
decision drops it. Every drop is backed by a recorded decision with its reason. The DE5/DE16 spatial
resolution ([F-SP-01](../FEATURE-MAP.md#f-sp-01)) and the KN2045_Mix baseline settings ([F-SN-01](../FEATURE-MAP.md#f-sn-01)) are kept. The PyPSA-DE
function for the German national CO2 budget is dropped, because CA sets the German budget by its own
rule ([F-CA-01-REQ-10](carbon-accounting.md#f-ca-01-req-10--effort-sharing-constraints-for-germany-and-the-other-countries)).

**Acceptance criteria.**
1. Every PyPSA-DE feature of the layer and every PyPSA-DE patch inside a PyPSA-Eur file has a
   keep or drop record. [I]
2. Every drop record names its decision and reason. [I]
3. A PyPSA-DE import that adds a new feature adds its record in the same pull request. [I]

**Depends on.** [F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported).

**Benefit / effort.** Medium: no German model change reaches Austrian results unnoticed. Medium:
one record per feature and patch.

### F-EQ-11-REQ-03 — Kept PyPSA-DE patches in PyPSA-Eur files are AT-maintained

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / DE | MUST | [I] | [F-EQ-11](../FEATURE-MAP.md#f-eq-11), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-EQ-21](../FEATURE-MAP.md#f-eq-21) |

**User story.** As an upstream contributor, I want the PyPSA-DE changes inside PyPSA-Eur files
to be as visible as our own, so that a PyPSA-Eur merge neither loses them silently nor keeps
them by accident.

**Description.** The PyPSA-DE import does not touch PyPSA-Eur files, so every PyPSA-DE patch
kept inside a PyPSA-Eur file ([F-EQ-11-REQ-02](#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record)) is maintained by PyPSA-AT. A small patch sits in a
marked block ([F-EQ-08-REQ-01](#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked)) whose reason line names its PyPSA-DE origin and why it is kept.
A patch too large to count as a small edit under [F-EQ-08](../FEATURE-MAP.md#f-eq-08) moves out of the PyPSA-Eur file into a
PyPSA-AT-owned module, not into an imported PyPSA-DE path where the next import would overwrite
it; only the hook that calls it stays in the PyPSA-Eur file, as a marked block with its reason.
Moved code becomes PyPSA-AT code. It follows the coding conventions ([F-EQ-20](../FEATURE-MAP.md#f-eq-20)) from the
next pull request that changes it, not in the retrofit before the MVP; the shadow-price rule
([F-EQ-21-REQ-01](#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network)) applies to its constraints from the move on.

**Acceptance criteria.**
1. Every kept PyPSA-DE patch in a PyPSA-Eur file lies in a marked block whose reason line names
   its PyPSA-DE origin and why it is kept. [I]
2. A moved patch leaves only a marked hook in the PyPSA-Eur file. [I]
3. A pull request that changes moved code brings the functions it changes to the coding
   conventions of [F-EQ-20](../FEATURE-MAP.md#f-eq-20). [I]

**Rationale and sources.** Fact check 2026-12-29: at `dfd0a3c25`, relative to its PyPSA-Eur base,
PyPSA-DE changes 44 files in `scripts/`, `rules/`, `config/`, `data/`, `test/` and the `Snakefile`,
among them `scripts/add_existing_baseyear.py`, `scripts/prepare_sector_network.py`,
`scripts/build_industry_sector_ratios.py` and `rules/compose.smk`.

**Depends on.** [F-EQ-08-REQ-01](#f-eq-08-req-01--pypsa-at-edits-in-upstream-files-are-marked), [F-EQ-11-REQ-02](#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record).

**Benefit / effort.** Low: PyPSA-Eur merges stay mechanical; results do not change. High: the PyPSA-DE patches
in PyPSA-Eur files are marked or moved once.

### F-EQ-12-REQ-01 — A switched-off feature leaves no trace in the network

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EQ-12](../FEATURE-MAP.md#f-eq-12), [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-BM-03](../FEATURE-MAP.md#f-bm-03) |

**User story.** As an AGGM modeller, I want a feature I switch off to have no effect on the
network, so that sensitivity runs compare what they claim to compare.

**Description.** For every feature with an `enable` switch, a test shows that with the switch
off the composed network carries none of the feature's components, attributes or constraints.
One parametrised test covers all switches, so the test suite does not grow by one test file per
feature. The toggle contract itself (switch and graph) is WF's.

**Acceptance criteria.**
1. Every `mods` feature with an `enable` key has a test that, with the key `false`, the
   network shows none of the feature's changes. [T]

**Rationale and sources.** Feature toggles and coverage across resolutions and myopic runs
are specified in EQ, not in BM.

**Depends on.** [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature), [F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together).

**Benefit / effort.** Medium: sensitivity runs that switch a feature off compare what they claim. Medium: one
parametrised test that detects the changes of every feature.

### F-EQ-16-REQ-01 — Every pull request states what changed in the results

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-16](../FEATURE-MAP.md#f-eq-16), [F-PF-01](../FEATURE-MAP.md#f-pf-01) |

**User story.** As a reviewer, I want each pull request to tell me how it changed the results,
so that unexpected changes are seen before the merge.

**Description.** The pull-request template has a result-change section, filled in by people
or by coding agents. It prompts five questions: was the change anticipated; what is its scale
in the baseline; were there unanticipated changes alongside; did model performance change
significantly; did anything become infeasible. People write what they consider relevant.
Coding agents attach comparison charts of the runs before and after the change. A pull request
without effect on results says so.

**Acceptance criteria.**
1. The pull-request template contains the result-change section with the five questions. [I]
2. Every merged pull request fills in the section or states that it does not change
   results. [I]
3. `CLAUDE.md` tells coding agents to attach before/after comparison charts in the section. [I]

**External dependencies and stakeholders.** PF (solve time and memory, [F-PF-01](../FEATURE-MAP.md#f-pf-01)).

**Benefit / effort.** Low: reviewers see result changes before the merge; results do not change. Low: a
template section.

### F-EQ-17-REQ-01 — Pinned objectives reveal result changes and drift

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [D] | [F-EQ-17](../FEATURE-MAP.md#f-eq-17), [F-EQ-16](../FEATURE-MAP.md#f-eq-16), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-VC-05](../FEATURE-MAP.md#f-vc-05) |

**User story.** As an AGGM modeller, I want a pull request that changes results to show it in
the pinned objective values, and the regular runs to tell me when the objective drifts
although no one changed the model on purpose, so that result changes are never silent.

**Description.** The AT10 test configuration pins the objective of each of its planning
horizons with `solving.check_objective`. A pull request that changes results updates these
pinned values in the same pull request, so the change is visible in the diff. The regular runs
on `main` ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)) are the baseline scenario with its sensitivities for the MVP, and
every scenario with its sensitivities after the MVP; each scenario pins its objective per
temporal resolution and horizon, because the `1460seg` and the 3H run of one scenario have
different objectives; the 3H pins exist for the baseline only. After an intended result change the team updates these pins; an
outside contributor does not have to. The tolerance is relative. The pin checks regression;
validation against reality belongs to VC ([F-VC-05](../FEATURE-MAP.md#f-vc-05)).

**Acceptance criteria.**
1. The AT10 test configuration pins the objective of each of its planning horizons. [I]
2. A pull request that changes the AT10 objective beyond the tolerance fails CI unless it
   updates the pinned values. [T]
3. Every regular-run scenario pins its objective per resolution and horizon; a run is compared
   with the pins of its own resolution, and a difference beyond the tolerance is reported to the
   team with scenario, resolution and horizon. [D]
4. The tolerance is relative, 0.1 %. [I]

**Rationale and sources.** PyPSA-Eur PR #1468 (`check_objective`, default `rtol`
0.001).

**Depends on.** [F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main).

**External dependencies and stakeholders.** WF (regular runs); VC (reference values).

**Benefit / effort.** Medium: unintended result changes and drift are found before they reach a release. Low:
`check_objective` exists upstream.

### F-EQ-19-REQ-01 — Pull requests disclose AI use

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-19](../FEATURE-MAP.md#f-eq-19), [F-EQ-04](../FEATURE-MAP.md#f-eq-04) |

**User story.** As a reviewer, I want to know whether and how AI produced a change, so that I
review it with the right care.

**Description.** Every pull request states whether AI was used, to what extent (for example
code, tests, documentation, description) and which tool. The description is human-written;
AI-generated text in it is marked.

**Acceptance criteria.**
1. Every merged pull request states whether AI was used, its extent and the tool. [I]
2. The pull-request template asks for the three items. [I]

**Rationale and sources.** PyPSA-Eur contributing guide.

**Benefit / effort.** Low: reviewers apply the right care; results do not change. Low: a template item.

### F-EQ-19-REQ-02 — The documentation explains how AI is used for coding

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-19](../FEATURE-MAP.md#f-eq-19), [F-EQ-10](../FEATURE-MAP.md#f-eq-10) |

**User story.** As an external researcher, I want to know how AI is used in developing
PyPSA-AT, so that I can judge the code and its review.

**Description.** A page in the developer section describes how the team uses AI for coding, how
AI-assisted changes are reviewed, and how pull requests disclose it.

**Acceptance criteria.**
1. The documentation has a page on AI use for coding, linked from the navigation. [I]

**Depends on.** [F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness).

**Benefit / effort.** Low: outsiders can judge the code and its review. Low: one page.

### F-EQ-19-REQ-03 — `CLAUDE.md`, `REVIEW.md` and the specifications skill are the only agent instructions

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-19](../FEATURE-MAP.md#f-eq-19), [F-WF-14](../FEATURE-MAP.md#f-wf-14) |

**User story.** As an upstream contributor using a coding agent, I want one current set of
agent instructions, so that the agent does not follow outdated rules.

**Description.** For the MVP the repository holds no agent instruction files other than
`CLAUDE.md`, `REVIEW.md` and the specifications skill (`.claude/skills/specifications/`). They
contradict no requirement of this specification. The
outdated agent files, such as `.claude/agents/*.md`, are removed.

**Acceptance criteria.**
1. The repository contains no agent instruction files except `CLAUDE.md`, `REVIEW.md` and
   `.claude/skills/specifications/`. [I]
2. `CLAUDE.md`, `REVIEW.md` and the specifications skill contain no statement that contradicts a
   requirement of this specification. [I]

**External dependencies and stakeholders.** WF (workflow contract in `CLAUDE.md`,
[F-WF-14-REQ-02](workflow.md#f-wf-14-req-02--contributor-instructions-state-the-workflow-contract)).

**Benefit / effort.** Low: agents follow current rules; results do not change. Low: files are removed and two
files reviewed.

### F-EQ-20-REQ-01 — Comments state why

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-EQ-10-REQ-06](#f-eq-10-req-06--the-developer-reference-runs-from-rule-to-script-to-mods-and-evals) |

**User story.** As an AGGM modeller, I want inline comments in code files to explain why the code does something,
so that I understand decisions the code itself cannot show.

**Description.** Inline comments state the reason for a decision, not what the next line does.
Docstrings follow the numpy style across PyPSA-AT code.

**Acceptance criteria.**
1. `CLAUDE.md` and `REVIEW.md` state the rule. [I]
2. Inline comments in PyPSA-AT code explain reasons, not the mechanics of the following
   line. [I]

**Benefit / effort.** Low: readable code; results do not change. Low: a review rule.

### F-EQ-20-REQ-02 — Readable row filters with `DataFrame.query`

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20) |

**User story.** As an AGGM modeller, I want row filters written as readable expressions, so
that I can check a filter without decoding boolean masks.

**Description.** Rows are filtered with `DataFrame.query(expr)` (for example
`"capacity >= 10 & name.str.startswith('AT')"`) instead of `.loc[mask]`. A mask used in several
places may be pre-computed and passed into the expression, or the filtered view may be
pre-computed and queried further.

**Acceptance criteria.**
1. `CLAUDE.md` and `REVIEW.md` state the rule with an example. [I]
2. PyPSA-AT code filters rows with `query` wherever a `query` expression can express the
   filter. [I]

**Rationale and sources.** pandas `DataFrame.query`.

**Benefit / effort.** Low: readability; results do not change. Medium: retrofit of existing filters.

### F-EQ-20-REQ-03 — Network statistics through the `pypsa` statistics API

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-WF-15](../FEATURE-MAP.md#f-wf-15) |

**User story.** As an AGGM modeller, I want quantities read from a network with the
statistics API, so that the code is short and the same quantity is computed the same way
everywhere.

**Description.** Code that aggregates quantities of a network (capacities, energy balances,
costs, …) uses `n.statistics` with its groupers instead of filtering components by hand. The
rule covers all code in the repository, including marimo notebooks and one-off scripts.

**Acceptance criteria.**
1. `CLAUDE.md` and `REVIEW.md` state the rule. [I]
2. PyPSA-AT code, notebooks and scripts that aggregate network quantities use `n.statistics`
   wherever a statistics method provides the quantity. [I]

**Rationale and sources.** PyPSA *Statistics*.

**External dependencies and stakeholders.** WF (statistics package, [F-WF-15](../FEATURE-MAP.md#f-wf-15)).

**Benefit / effort.** Low: one way to compute each quantity; results do not change. Medium: retrofit of existing
code.

### F-EQ-20-REQ-04 — Configuration errors fail loudly

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-WF-07](../FEATURE-MAP.md#f-wf-07), [F-WF-08](../FEATURE-MAP.md#f-wf-08) |

**User story.** As an AGGM modeller, I want a missing or misspelt configuration key to stop
the run, so that a scenario never runs with a silent default.

**Description.** PyPSA-AT code reads configuration values by key without `.get()` defaults, so
a missing key raises an error. Tests read configuration from `n.meta` with brackets (`[]`) or a
shared test helper, so a missing key fails the test. Values come through Snakemake `params`, never from the
configuration object of the job; that rule and its test are WF's ([F-WF-07-REQ-02](workflow.md#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params)).

**Acceptance criteria.**
1. `CLAUDE.md` and `REVIEW.md` state both rules. [I]
2. PyPSA-AT code reads configuration values without `.get()` defaults. [I]
3. Tests read configuration from `n.meta` with brackets or the shared test helper, never with
   `.get()`. [I]
4. Removing a configuration key that PyPSA-AT code reads makes the rule that reads it fail. [T]

**Rationale and sources.** Snakemake *Rules*, *CLI*
(`params` rerun trigger).

**Depends on.** [F-WF-07-REQ-02](workflow.md#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params), [F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time).

**External dependencies and stakeholders.** WF.

**Benefit / effort.** Medium: no scenario runs with a silent default. Medium: retrofit of existing `.get()`
calls.

### F-EQ-20-REQ-05 — Constraints formulated through the `pypsa` expressions API

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-SC-01](../FEATURE-MAP.md#f-sc-01) |

**User story.** As an AGGM modeller, I want constraints built from the same expressions the
statistics use, so that a constraint and the reported quantity it limits cannot diverge.

**Description.** Code that formulates an optimisation constraint takes the linear expressions
of network quantities (capacities, energy balances, …) from `n.optimize.expressions` with its
groupers instead of assembling them from model variables by hand, wherever the expressions API
provides the quantity. A quantity the expressions API lacks is filed upstream as an issue, and
the PyPSA-AT constraint code works around the gap until the upstream fix is released; the
workaround is listed with its removal condition ([F-EQ-05-REQ-02](#f-eq-05-req-02--upstream-defects-and-their-workarounds-are-listed)).

**Acceptance criteria.**
1. `CLAUDE.md` and `REVIEW.md` state the rule. [I]
2. PyPSA-AT constraints use `n.optimize.expressions` wherever it provides the quantity they
   constrain. [I]
3. Every gap worked around in PyPSA-AT constraint code has an upstream issue and an entry in the
   workaround list of [F-EQ-05-REQ-02](#f-eq-05-req-02--upstream-defects-and-their-workarounds-are-listed). [I]

**Rationale and sources.** The rule extends the statistics rule ([F-EQ-20-REQ-03](#f-eq-20-req-03--network-statistics-through-the-pypsa-statistics-api)) to
constraints. PyPSA documentation, *Statistics* (expressions accessor).

**External dependencies and stakeholders.** SC (constraint registration, [F-SC-01](../FEATURE-MAP.md#f-sc-01)).

**Benefit / effort.** Medium: a constraint and the reported quantity it limits cannot diverge. Medium: retrofit of
existing constraints.

### F-EQ-20-REQ-06 — New and changed functions stay simple

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20) |

**User story.** As a reviewer, I want CI to flag functions that are too complex, so that I do
not have to judge complexity by eye.

**Description.** A pull request fails when it adds a function in `mods/`, `scripts/pypsa-at/` or
`evals/` whose cognitive complexity, measured with `complexipy`, exceeds 10, or when it makes a
function more complex so that it ends above 10.

**Acceptance criteria.**
1. A pull request that adds a function in `mods/`, `scripts/pypsa-at/` or `evals/` with cognitive
   complexity above 10, or makes a function more complex so that it ends above 10, fails a
   required check. [T]
2. Functions the pull request does not touch are not checked. [T]

**Rationale and sources.** complexipy, https://github.com/rohaquinlop/complexipy.

**Benefit / effort.** Low: simpler code; results do not change. Low: one CI check.

### F-EQ-20-REQ-07 — Code outside `mods/` imports only its public interface

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-EQ-20](../FEATURE-MAP.md#f-eq-20), [F-EQ-06](../FEATURE-MAP.md#f-eq-06) |

**User story.** As an AGGM modeller, I want scripts to use `mods/` only through its published
orchestrators, so that I can restructure the inside of `mods/` without breaking scripts.

**Description.** Code outside `mods/` imports only the names listed in `mods.__all__`; the tests
in `test/` are exempt, because they test the internals. `mods/` depends only on libraries, its
own subpackages and the upstream functions in `scripts/` that the `tach` configuration lists; it
imports nothing from `scripts/pypsa-at/` or `evals/`. For the MVP only `mods` has a declared
boundary. A `tach` check enforces the boundaries in CI.

**Acceptance criteria.**
1. A `tach` configuration in the repository declares `mods` with `mods.__all__` as its public
   interface and exempts `test/`. [I]
2. An import from outside `mods/` and `test/` of a name not in `mods.__all__` fails a required
   check. [T]
3. An import inside `mods/` of `scripts/pypsa-at/` or `evals/` code, or of an upstream module of
   `scripts/` that the `tach` configuration does not list, fails a required check. [T]

**Rationale and sources.** Upstream functions are imported instead of copied, so that
upstream fixes reach PyPSA-AT. tach documentation, https://docs.gauge.sh/.

**Benefit / effort.** Low: stable module boundaries; results do not change. Low: one `tach` configuration.

### F-EQ-21-REQ-01 — Every PyPSA-AT constraint has its shadow prices in the network

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-EQ-21](../FEATURE-MAP.md#f-eq-21), [F-SC-01](../FEATURE-MAP.md#f-sc-01), [F-SC-02](../FEATURE-MAP.md#f-sc-02), OT §4.17 |

**User story.** As an AGGM modeller, I want the shadow price of every Austrian constraint in
the solved network, so that I can see what each constraint costs the system.

**Description.** SC owns the PyPSA-AT constraints and their duals: every PyPSA-AT constraint is
a named GlobalConstraint whose dual is readable from the solved network ([F-SC-01-REQ-01](solve-constraints.md#f-sc-01-req-01--single-austrian-constraint-entry-point)
criterion 5). EQ runs the check in CI: no PyPSA-AT constraint appears in the PyPSA log message
that lists constraints whose shadow prices were not assigned.

**Acceptance criteria.**
1. The solve log of the AT10 integration run names no PyPSA-AT constraint as not assigned. [T]

**Rationale and sources.** The imported PyPSA-DE paths count as upstream, so their constraints
are not PyPSA-AT constraints ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). PyPSA `assign_duals`.

**Depends on.** [F-SC-01-REQ-01](solve-constraints.md#f-sc-01-req-01--single-austrian-constraint-entry-point).

**External dependencies and stakeholders.** SC (constraints and their duals), OT (TYNDP
constraints).

**Benefit / effort.** Low: reporting; the shadow price of every Austrian constraint becomes a result, other results do not change. Low: one
log check in CI.

## Relevant related domains and requirements

| Item | Owner | EQ role |
|---|---|---|
| The `mods` key, its toggles and its pydantic schema; unknown keys in AT blocks fail at parse time | WF §6 ([F-WF-01](../FEATURE-MAP.md#f-wf-01), [F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-08](../FEATURE-MAP.md#f-wf-08)) | EQ requires that the schema check runs in CI ([F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge)). |
| AT code reads configuration only through `params` | WF §7 ([F-WF-07-REQ-02](workflow.md#f-wf-07-req-02--at-code-reads-configuration-only-through-rule-params)) | EQ requires that the params test runs in CI ([F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge)). |
| Regular runs on `main`; the AGGM-internal pipelines that run them are not specified | WF §7 ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)) | They carry the objective pin ([F-EQ-17-REQ-01](#f-eq-17-req-01--pinned-objectives-reveal-result-changes-and-drift)). |
| File ownership ledger | WF §7 ([F-WF-14-REQ-01](workflow.md#f-wf-14-req-01--ownership-ledger-of-workflow-and-tooling-files)) | Upstream merges and PyPSA-DE imports work along it ([F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts), [F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)). |
| Effective configuration in the result folder | WF §7 ([F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)) | none |
| Result folder the AT tests read; CI configuration and its CI-only relaxations | WF §7 ([F-WF-12-REQ-02](workflow.md#f-wf-12-req-02--the-prefix-never-changes-behaviour)); VC lists the checks that may be relaxed in CI | The test output names the folder ([F-EQ-01-REQ-03](#f-eq-01-req-03--at-tests-report-the-result-folder-they-ran-on)); CI runs the WF configuration ([F-EQ-01-REQ-02](#f-eq-01-req-02--standard-test-configurations)). |
| Run prefix of the release run | WF §7 ([F-WF-12-REQ-01](workflow.md#f-wf-12-req-01--run-prefix-follows-the-branch)) | The release run of [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains) uses it. |
| Commit, dirty flag and input tables in the solved network | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | The terms of use ask results to cite the commit ([F-EQ-10-REQ-02](#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)). |
| Constraint registration, PyPSA-AT constraints and their duals | SC §4.18 ([F-SC-01](../FEATURE-MAP.md#f-sc-01)) | EQ runs the shadow-price check in CI ([F-EQ-21-REQ-01](#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network)). |
| Dataset registry, resolved data versions in every result, pinned production configurations | DA §5 ([F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-05](../FEATURE-MAP.md#f-da-05), [F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | none |
| Solve-time and memory record per run | PF §10.4 ([F-PF-01](../FEATURE-MAP.md#f-pf-01)) | The pull request states performance changes ([F-EQ-16-REQ-01](#f-eq-16-req-01--every-pull-request-states-what-changed-in-the-results)). |
| Statistics store | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | EQ owns the documentation page that shows example results from it ([F-EQ-10-REQ-02](#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)). |
| IIASA Scenario Explorer upload after the MVP | MC §4.19 ([F-MC-01-REQ-06](model-coupling.md#f-mc-01-req-06--results-can-be-published-on-the-iiasa-scenario-explorer)) | The documentation links to it once it exists ([F-EQ-10-REQ-02](#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)). |
| Tests against real-world reference values | VC §9 ([F-VC-05](../FEATURE-MAP.md#f-vc-05)) | The objective pin checks regression only ([F-EQ-17-REQ-01](#f-eq-17-req-01--pinned-objectives-reveal-result-changes-and-drift)). |

## Non-goals

- **Documentation written during MVP development.** Reason: documentation is written once at MVP
  readiness to save effort on incomplete pages ([F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness)).
- **Upstream-triggered deprecation warnings.** Reason: they clutter the logs whether reported or
  not, and PyPSA-AT development does not wait for upstream fixes ([F-EQ-18-REQ-01](#f-eq-18-req-01--no-deprecation-warnings-triggered-by-pypsa-at-code)).
- **Removing disabled upstream CI workflows.** Reason: upstream merges add them again; disabled
  in GitHub is enough.
- **Agent files other than `CLAUDE.md`, `REVIEW.md` and the specifications skill for the MVP.** Reason: one current set of
  agent instructions; outdated agent files are removed ([F-EQ-19-REQ-03](#f-eq-19-req-03--claudemd-reviewmd-and-the-specifications-skill-are-the-only-agent-instructions)).
- **A long-lived `develop` branch (enhanced git flow).** Reason: it cannot patch old releases
  and needs force pushes to `main` ([F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches)).
- **A coverage threshold in the MVP.** Reason: coverage is reported only ([F-EQ-01-REQ-07](#f-eq-01-req-07--unit-test-coverage-is-reported)).
- **Restricting bypass rights on the `main` ruleset.** Reason: the bypass rights stay as they
  are ([F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge)).
- **Freezing and vendoring PyPSA-DE.** Reason: the PyPSA-DE layer stays an imported upstream so
  that PyPSA-DE updates can still be taken ([F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported)).
- **AGGM corporate-design styling of the documentation.** Reason: no design reference is part
  of the specification; the logo is enough for recognition ([F-EQ-10-REQ-04](#f-eq-10-req-04--the-documentation-carries-the-pypsa-at-logo)).
- **The AGGM-internal regular-run pipelines.** Reason: operations outside the public
  specification; [F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main) states only which runs exist
  and that failures are reported and results stored.

## Known shortcomings

None.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Great Docs as documentation framework | [F-EQ-10](../FEATURE-MAP.md#f-eq-10) intent | EQ, after the MVP |
| Automated upstream sync (GitHub Action) | [F-EQ-05](../FEATURE-MAP.md#f-eq-05) intent | EQ, after the MVP |
| Agent skill for the `pypsa` statistics API | PE domain (dissolved) | EQ, after the MVP |
| Upstream pull-request backlog: AT fixes offered upstream | — | EQ |
| Coverage threshold | — | EQ |
| Solving further clusterings (AT35, DE16) in CI | [F-EQ-12](../FEATURE-MAP.md#f-eq-12) intent | EQ / SP |
| Validator bot that fills the result-change section with a before/after comparison; it needs self-hosted runners, which are out of scope for now | WF domain (retired validator bot) | EQ, after the MVP |
| Windows support | [F-EQ-07](../FEATURE-MAP.md#f-eq-07) intent | EQ |
| A container image per release with the pixi environment and the repository, ready to run the workflow, published as `ghcr.io/aggm-ag/pypsa-at:<vYYYY.0M.MICRO>` | [F-EQ-15](../FEATURE-MAP.md#f-eq-15) intent | EQ |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Conventional Commits 1.0.0 (`<type>[optional scope]: <description>`; `feat`, `fix`; breaking change by `!` or `BREAKING CHANGE:` footer), https://www.conventionalcommits.org/en/v1.0.0/ | [F-EQ-15-REQ-04](#f-eq-15-req-04--conventional-commits), [F-EQ-04-REQ-03](#f-eq-04-req-03--changelog-per-release) | 2026-11-25 |
| Keep a Changelog 1.1.0 (sections Added, Changed, Deprecated, Removed, Fixed, Security; `[Unreleased]` on top; `## [version] - YYYY-MM-DD`), https://keepachangelog.com/en/1.1.0/ | [F-EQ-04-REQ-03](#f-eq-04-req-03--changelog-per-release), [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains) | 2026-11-25 |
| D. Ivanov, *Don't Fear the Repo: Enhanced Git Flow Explained*, Toptal (branches `main` and `develop`; `main` recreated at each release; no patch of a release that is no longer current), https://www.toptal.com/gitflow/enhanced-git-flow-explained | [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches) (rejected alternative) | 2026-11-25 |
| V. Driessen, *A successful Git branching model*, https://nvie.com/posts/a-successful-git-branching-model/ | [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches) (rejected alternative) | 2026-11-25 |
| CalVer, https://calver.org/ (`YYYY.0M.MICRO`) | [F-EQ-15-REQ-02](#f-eq-15-req-02--calendar-version-numbers) | 2026-11-25 |
| PyPSA-Eur release notes (switch to CalVer with v2025.01.0; tags `vYYYY.0M.MICRO`), https://pypsa-eur.readthedocs.io/en/latest/release_notes/ ; releases https://github.com/PyPSA/pypsa-eur/releases | [F-EQ-05-REQ-01](#f-eq-05-req-01--upstream-merges-re-verify-the-at-contracts), [F-EQ-15-REQ-02](#f-eq-15-req-02--calendar-version-numbers) | 2026-11-25 |
| PyPSA-Eur contributing guide (four-eyes review, release-note line per PR, human-written PR descriptions with AI content in a collapsed block), https://pypsa-eur.readthedocs.io/en/latest/contributing/ ; PR template https://github.com/PyPSA/pypsa-eur/blob/master/.github/pull_request_template.md | [F-EQ-04-REQ-01](#f-eq-04-req-01--pull-request-template-states-what-a-reviewer-checks), [F-EQ-19-REQ-01](#f-eq-19-req-01--pull-requests-disclose-ai-use) | 2026-11-25 |
| PyPSA-Eur PR #1468 *check objective in test routines* (`solving.check_objective`: `enable`, `expected_value` per horizon, `atol`, `rtol`; the solve fails when the objective differs by more than `atol + rtol·|expected|`), https://github.com/PyPSA/pypsa-eur/pull/1468 | [F-EQ-17-REQ-01](#f-eq-17-req-01--pinned-objectives-reveal-result-changes-and-drift) | 2026-11-25 |
| PyPSA-Eur issues #2191 and #2326 (upstream defects with an Austrian workaround), https://github.com/PyPSA/pypsa-eur/issues/2191 ; https://github.com/PyPSA/pypsa-eur/issues/2326 | [F-EQ-05-REQ-02](#f-eq-05-req-02--upstream-defects-and-their-workarounds-are-listed) | — |
| PyPSA-DE repository (`main` at `dfd0a3c25`, 2026-12-11, level with PyPSA-Eur v2026.11.1; the fact checks of 2026-12-01 used `f7c95cbe5`, 2026-10-06, 92 commits behind it; changes to PyPSA-Eur files relative to its PyPSA-Eur base), https://github.com/PyPSA/pypsa-de | [F-EQ-11-REQ-01](#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported), [F-EQ-11-REQ-03](#f-eq-11-req-03--kept-pypsa-de-patches-in-pypsa-eur-files-are-at-maintained) | 2026-12-01 |
| PyPSA documentation, *Statistics* (statistics and expressions accessors), https://docs.pypsa.org/latest/user-guide/statistics/ ; API https://docs.pypsa.org/latest/api/networks/statistics/ | [F-EQ-20-REQ-03](#f-eq-20-req-03--network-statistics-through-the-pypsa-statistics-api), [F-EQ-20-REQ-05](#f-eq-20-req-05--constraints-formulated-through-the-pypsa-expressions-api) | 2026-11-25 |
| PyPSA documentation, `Network.optimize.assign_duals` (a constraint's dual is written to the network only when its name maps to a component and attribute), https://docs.pypsa.org/latest/api/networks/optimize/#pypsa.Network.optimize.assign_duals | [F-EQ-21-REQ-01](#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network) | 2026-11-25 |
| pandas documentation, `DataFrame.query` (expression syntax, `@` variables, backtick column names), https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html | [F-EQ-20-REQ-02](#f-eq-20-req-02--readable-row-filters-with-dataframequery) | 2026-11-25 |
| Snakemake documentation, *Rules* (non-file parameters), https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html#snakefiles-params ; *CLI* (`--rerun-triggers … params`), https://snakemake.readthedocs.io/en/stable/executing/cli.html | [F-EQ-20-REQ-04](#f-eq-20-req-04--configuration-errors-fail-loudly) (pointer to [F-WF-07](../FEATURE-MAP.md#f-wf-07)) | 2026-11-25 |
| Read the Docs, *Versions* (one version per branch or tag), https://docs.readthedocs.com/platform/stable/versions.html ; config file v2 (`mkdocs.fail_on_warning`), https://docs.readthedocs.com/platform/stable/config-file/v2.html | [F-EQ-03-REQ-02](#f-eq-03-req-02--strict-documentation-build-on-every-pull-request), [F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness), [F-EQ-15-REQ-03](#f-eq-15-req-03--what-a-release-contains) | 2026-11-25 |
| Great Docs (Posit; Quarto-based, version 0.17.0; deployment documented for GitHub Pages and Netlify), https://posit-dev.github.io/great-docs/ | [F-EQ-10-REQ-01](#f-eq-10-req-01--documentation-10-is-human-written-once-at-mvp-readiness) (candidate) | 2026-11-25 |
| GitHub documentation, *Available rules for rulesets* (required status checks; tag rulesets), https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets | [F-EQ-02-REQ-01](#f-eq-02-req-01--required-checks-block-the-merge), [F-EQ-15-REQ-01](#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches) | 2026-11-25 |
| GitHub documentation, *Approving workflow runs from forks*; *Using environments for deployment* (required reviewers) | [F-EQ-02-REQ-02](#f-eq-02-req-02--ci-for-untrusted-contributors-runs-after-approval) | — |
| GitHub documentation, *Automatically merging a pull request*; *About merge methods on GitHub* | [F-EQ-02-REQ-03](#f-eq-02-req-03--pull-requests-merge-automatically-after-checks-and-approval) | — |
| Sourcery code review (configured in pypsa-at `.sourcery.yaml`) | [F-EQ-02-REQ-03](#f-eq-02-req-03--pull-requests-merge-automatically-after-checks-and-approval) | — |
| complexipy (cognitive complexity), https://github.com/rohaquinlop/complexipy | [F-EQ-20-REQ-06](#f-eq-20-req-06--new-and-changed-functions-stay-simple) | — |
| tach documentation (module boundaries and public interfaces), https://docs.gauge.sh/ | [F-EQ-20-REQ-07](#f-eq-20-req-07--code-outside-mods-imports-only-its-public-interface) | — |
