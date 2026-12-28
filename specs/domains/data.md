# §5 Data registry, archiving and licensing

## Requirements index

| ID | Description |
|---|---|
| [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry) | Every data source PyPSA-AT adds has rows in `data/pypsa-at/versions.csv` and an entry under `data:` in `config/config.at.yaml`. |
| [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it) | Every data source PyPSA-AT adds whose licence permits archiving has an archive that the default configuration reads; any other source keeps only its primary source, marked as not archivable. |
| [F-DA-02-REQ-02](#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source) | Every AGGM archive record states the licence and attribution its source requires, and the source version or retrieval date. |
| [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) | One documentation page, generated from `data/pypsa-at/versions.csv`, lists every data source PyPSA-AT adds with its licence, attribution, archive status, party and kind. |
| [F-DA-04-REQ-02](#f-da-04-req-02--the-at-registry-is-checked-by-the-schema-test) | The registry schema test checks `data/pypsa-at/versions.csv` and fails when an AT column is empty. |
| [F-DA-05-REQ-01](#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files) | Every solved network and every statistics store carry the `data:` configuration of the run and a hash of every registry file it read. |
| [F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned) | A CI test fails when a production configuration selects a data source PyPSA-AT adds by `latest`, resolves any dataset to a registry row with version `latest`, or reads an AT `primary` row with a version other than `unknown`. |
| [F-DA-07-REQ-01](#f-da-07-req-01--every-archive-has-a-build-path) | Every AGGM archive has a build row and a rule that rebuilds it from the raw source with the same structure, run on demand. |
| [F-DA-09-REQ-01](#f-da-09-req-01--aggm-data-in-the-repository-is-cc-by-40-after-sign-off-by-default) | AGGM data in the repository is CC-BY-4.0 by default and names its third-party sources. |
| [F-DA-09-REQ-02](#f-da-09-req-02--data-files-pypsa-at-adds-carry-a-machine-readable-licence) | Every data file PyPSA-AT adds to the repository, except modelling-decision files, carries a machine-readable licence whose text is in `LICENSES/`. |
| [F-DA-09-REQ-03](#f-da-09-req-03--every-result-states-its-licence) | Every result states its licence: CC-BY-4.0, or that of a restricting input. |
| [F-DA-09-REQ-04](#f-da-09-req-04--a-paid-study-setting-stops-runs-that-read-non-commercial-data) | A run marked as paid study stops when it reads a source without permission for commercial use. |

## Introduction

Every result AGGM publishes rests on input data. This domain answers one question: can anyone
rerun a published PyPSA-AT result years later from the commit, the configuration and the
registry alone, without live websites? The desired outcome is that every PyPSA-AT run stays
reproducible at all times.

The domain governs how a dataset is registered, pinned, archived, documented and licensed. It
owns the registry rows of every dataset a domain uses (for example `nea-at`), the rule that a version bump follows
the PyPSA-Eur procedure, and the 2025 cutout as a registered dataset. The using domain
names the dataset it needs and adds its own checks of a bump (for example the fleet diff test of
[F-PP-09-REQ-05](powerplants.md#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test)).

## Non-functional Requirements

### F-DA-02-REQ-01 — Every data source PyPSA-AT adds has an archive where its licence permits it

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-07](../FEATURE-MAP.md#f-da-07), [F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo) |

**User story.** As an external researcher, I want every dataset of a published PyPSA-AT run to be
downloadable from a frozen archive, so that I can rerun the result years later even when the
original website has changed or gone.

**Description.** Each data source PyPSA-AT adds whose licence permits archiving has an archive
next to its primary source. Zenodo is the archive platform and is preferred when the
primary source changes often. A dataset that is small and immutable may instead be committed to
`data/pypsa-at/`; whether it is small enough is the reviewer's judgement. A
third-party archive with a versioned URL is accepted when the registry pins it. When
an archive exists, the production configuration reads the archive, and the primary source stays
registered for the next bump.

A data source whose licence does not permit archiving keeps only its primary source. Its
`primary` row has the version `unknown`, because the workflow downloads whatever the source
serves at the moment the file is missing, and PyPSA-AT cannot check the content before the
download. The AT registry marks the source as not archivable and gives the reason.
AGGM accepts the risk that an older result can no longer be rerun when such a source changes or
disappears; the source stays a candidate for replacement.

**Acceptance criteria.**
1. Every data source PyPSA-AT adds has an `archive` row in `data/pypsa-at/versions.csv`, or is
   committed to `data/pypsa-at/`, or is marked not archivable with its reason. [T]
2. Every `archive` row points to a Zenodo record of a concrete version, to a file in the
   repository, or to a third-party archive whose URL names a concrete version. [T]
3. Every data source with an `archive` row is read from the archive in the production
   configuration. [T]
4. Only data sources marked not archivable are read from their primary source in the production
   configuration. [T]
5. A dataset committed to `data/pypsa-at/` instead of Zenodo is small and immutable, as judged by
   the reviewer. [I]
6. The test fails when an AT rule downloads from a URL that does not come from the dataset
   registry, or AT Python code downloads without taking its URL from the registry; exceptions are
   listed with their reason. [T]

**Rationale and sources.** The archive duty applies only where the licence permits it.
Committed datasets have no fixed size limit, such as the 500 kB default of the pre-commit hook
`check-added-large-files`.
A production configuration reads `primary` only for sources that are not archivable, with the version `unknown`
([F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned)). Zenodo
keeps records "for the lifetime of the repository", tied to CERN's programme for at least the
next 20 years, and gives each version its own DOI (https://about.zenodo.org/policies/,
https://zenodo.org/help/versioning). PyPSA-Eur mirrors datasets "if the license allows" and
selects them by source and version (`doc/data_sources.md`,
https://github.com/PyPSA/pypsa-eur/blob/master/doc/data_sources.md). FAIR F1 asks for a
persistent identifier (https://www.gofair.foundation/fair-principles/). The same rule decides
where the useful-energy analysis, the FfE profiles, the heat map and the wind production series
are archived: on Zenodo where their licence allows it.

**Depends on.** [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-07-REQ-01](#f-da-07-req-01--every-archive-has-a-build-path).

**External dependencies and stakeholders.** Zenodo; OT (TYNDP extract, [F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo)); WF
(`data:` entries, [F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time)).

**Benefit / effort.** Low: reproducibility of published results, no effect on the results themselves. Medium: one Zenodo record and its upload per dataset across about a dozen AT datasets.

### F-DA-06-REQ-01 — Production configurations are pinned

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-DA-06](../FEATURE-MAP.md#f-da-06), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain), [F-PP-09-REQ-05](powerplants.md#f-pp-09-req-05--source-versions-are-pinned-a-version-bump-is-a-decision-with-a-diff-test), [F-HT-02-REQ-03](heat.md#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-ED-02-REQ-01](electricity-demand.md#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows) |

**User story.** As an AGGM modeller, I want CI to fail when a production configuration would
read a dataset whose content can change without a commit, so that two runs of the same commit
read the same data wherever the data can be frozen.

**Description.** The production configuration is the committed default configuration stack
together with every committed scenario file. In the configuration, `version: latest` selects the
registry row tagged `latest`; that row moves when a row is added. A test in CI composes each
production configuration and fails in three cases. First, a data source PyPSA-AT adds is
selected by `version: latest`. Second, any dataset the configuration reads, upstream included,
resolves to a registry row whose version is `latest`. Third, a data source PyPSA-AT adds is read
from a `primary` row whose version is not `unknown`. The version value `latest` does not appear
in `data/pypsa-at/versions.csv`; `unknown` appears there only in `primary` rows. An
upstream dataset may keep `version: latest` in the configuration while it resolves to a row with
another version. The production configuration reads every dataset from its `archive` row when the
registry has a supported one, upstream datasets included; the AT configuration overrides an
upstream entry that reads `primary` although an archive exists. An entry of `config.at.yaml` that
repeats the composed upstream value is removed. Datasets without an archive row are read from
`primary`. `latest` stays available for configurations that are not
committed as production.

**Acceptance criteria.**
1. The test fails when a data source PyPSA-AT adds is selected by `version: latest` in the
   composed default stack or in any committed scenario file. [T]
2. The test fails when any dataset the composed production configuration reads resolves to a
   registry row whose version is `latest`. [T]
3. The test fails when a row of `data/pypsa-at/versions.csv` has the version `latest`, or a row
   other than a `primary` row has the version `unknown`. [T]
4. The test fails when a `primary` row of `data/pypsa-at/versions.csv` has a version other than
   `unknown`. [T]
5. The test fails when the composed production configuration reads a dataset from `primary` while
   the registry has a supported `archive` row for it, unless the AT registry marks the dataset
   `not archivable` with the reason in its note, or the dataset is listed as an exception with
   its reason (`costs`: PyPSA-DE pins a version without an archive; `swiss_energy_balances`,
   `bfs_gdp_and_population`: the archive is a Wayback Machine snapshot that is not reliably
   reachable, so the upstream `primary` setting stays). [T]
6. The test fails when an entry of `config.at.yaml` `data:` equals the value composed from the
   upstream configuration files. [T]

**Rationale and sources.** Production configurations do not use `latest`; a CI test over the
composed configuration and the registry enforces this. `primary`
with `latest` is not allowed in production. `unknown` is the only version of a `primary` row,
because sources update their files in place and a version or download date in the registry
would mislead. PyPSA-Eur's default retrieves "the `latest` supported version for each dataset
from an archive source"; freezing the data requires an explicit version
(https://github.com/PyPSA/pypsa-eur/blob/master/doc/configuration.md). A pre-commit hook was
considered and rejected: it cannot compose the stack or read the registry.

**Depends on.** [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it).

**External dependencies and stakeholders.** EQ (test suite and CI, [F-EQ-02](../FEATURE-MAP.md#f-eq-02)); WF (configuration stack, [F-WF-01](../FEATURE-MAP.md#f-wf-01)).

**Benefit / effort.** Medium: a silent change of a source can no longer change results between
runs of the same commit. Low: one test over the registry files and the composed configuration
and a few overrides of upstream entries.

## Functional Requirements

### F-DA-01-REQ-01 — Every data source PyPSA-AT adds is registered in the AT registry

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time), [F-IN-14-REQ-01](industry.md#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition), [F-MC-01-REQ-03](model-coupling.md#f-mc-01-req-03--the-export-is-complete-or-fails) |

**User story.** As an AGGM modeller, I want every data source PyPSA-AT adds to be listed in one
AT registry file with its version and source, so that I can see and change the data of a run in
one place and upstream merges never touch it.

**Description.** PyPSA-AT keeps its own registry file, `data/pypsa-at/versions.csv`. It is listed
in `data.version_files` after the upstream `data/versions.csv`, so the workflow reads both and a
row of the AT file wins over an upstream row with the same dataset, version and source.
`data/versions.csv` holds only upstream rows. Every data source PyPSA-AT adds has a `primary` row
in the AT registry and an entry under `data:` in `config/config.at.yaml`. It also has an `archive`
row ([F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)) and a `build` row ([F-DA-07-REQ-01](#f-da-07-req-01--every-archive-has-a-build-path)) where these apply. A data source
that is a file in `data/pypsa-at/` has a single `archive` row with the archive status `repository`
and the GitHub address of the file, and no `primary` row. Upstream datasets keep
their entries in the upstream configuration files and are overridden in the AT configuration
only when [F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned) requires it. AT rules resolve every dataset through the registry, never
through a hard-coded URL. The AGGM estimates and the industry non-energy shares are data sources
in this sense; the vendored IAMC code and definitions are not, and need no row. Datasets
of the PyPSA-DE layer are upstream datasets. Files PyPSA-AT owns live in `data/pypsa-at/` and
belong to one of two classes:

- **Data source**: the values are taken over from a third party or from an AGGM dataset, for
  example the AGGM gas network or the postal-code-to-NUTS extract. It has a registry row.
- **Modelling decision**: every row is AGGM's own choice, correction or selection, for example the
  cost records, the hydro corrections or the TYNDP technology map. It has no registry row, but a
  row that quotes a figure names its source.
 The schema of the `data:` entries belongs to WF.

**Acceptance criteria.**
1. `data.version_files` lists `data/versions.csv` and then `data/pypsa-at/versions.csv`. [T]
2. Every data source PyPSA-AT adds has a `primary` row in `data/pypsa-at/versions.csv`, or an
   `archive` row with the status `repository` when it is a file in the repository, and
   `data/versions.csv` has no row for it. [T]
3. Every data source PyPSA-AT adds has an entry under `data:` in `config/config.at.yaml` that
   names its source and version. [T]
4. No AT rule downloads a dataset from a URL that does not come from the registry. [T]
5. Files in `data/pypsa-at/` that hold AGGM modelling decisions have no registry row, and every
   row of them that quotes a figure names its source; every other file there is a data source with
   a registry row. [I]

**Rationale and sources.** A separate AT registry file keeps the AT rows out of upstream
merges. The fixed roles of `data/` and `resources/` follow from the upstream retrieval layer and
need no requirement. PyPSA-Eur merges
the files of `data.version_files` "with priority given to the later paths in the list"
(`scripts/lib/validation/config/data.py`, `DataConfig.version_files`). PyPSA-Eur's procedure for
a new dataset adds a `primary` row, a retrieve rule, a schema entry and an inventory row
(`doc/data_sources.md`, https://github.com/PyPSA/pypsa-eur/blob/master/doc/data_sources.md).

**External dependencies and stakeholders.** WF (schema and validation of the `data:` entries,
[F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time)); IN and MC (AGGM estimates, IAMC export inputs).

**Benefit / effort.** Low: traceability of the AT datasets, no effect on results. Low: the AT
rows move from one file to the other.

### F-DA-02-REQ-02 — Archive records carry the licence and attribution of their source

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-04](../FEATURE-MAP.md#f-da-04), [F-EG-01](../FEATURE-MAP.md#f-eg-01), [F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo) |

**User story.** As an external researcher, I want every AGGM archive record to state under which
licence I may reuse it and whom to credit, so that I can reuse it without asking AGGM.

**Description.** Every Zenodo record AGGM publishes for a dataset states the licence of the
source, or the permission AGGM relies on. It carries the attribution the source requires and
names the source and its version or retrieval date. Data derived from a share-alike source keeps
that licence; for data derived from OpenStreetMap that is the ODbL. The record repeats the
licence and attribution columns of the dataset's row in `data/pypsa-at/versions.csv`
([F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry)).

**Acceptance criteria.**
1. Every AGGM Zenodo record of a dataset has its licence field set to the source licence or to
   the licence the permission grants. [I]
2. Every AGGM Zenodo record names its source, the source version or retrieval date, and the
   attribution the source requires. [I]
3. Every AGGM Zenodo record of data derived from OpenStreetMap is licensed under the ODbL and
   credits OpenStreetMap contributors. [I]

**Rationale and sources.** Zenodo requires a licence for public files
(https://about.zenodo.org/policies/). ODbL 1.0 §4.3, §4.4
(https://opendatacommons.org/licenses/odbl/1-0/); OSMF attribution
(https://www.openstreetmap.org/copyright); CC BY 4.0 §3(a).

**Depends on.** [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it).

**External dependencies and stakeholders.** Zenodo.

**Benefit / effort.** High: republishing third-party data is lawful only with its licence and
attribution. Low: metadata per record.

### F-DA-04-REQ-01 — The documentation lists every data source PyPSA-AT adds from the AT registry

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-DA-04](../FEATURE-MAP.md#f-da-04), [F-EQ-03](../FEATURE-MAP.md#f-eq-03) |

**User story.** As an external researcher, I want one page that lists every data source PyPSA-AT
adds with its licence, attribution and archive status, so that I know where each input comes
from and whether I may reuse it.

**Description.** `data/pypsa-at/versions.csv` has the upstream registry columns and, in addition,
the columns `description`, `owner`, `license`, `attribution`, `licence_passes_on`, `commercial_use`,
`archive_status`, `party` and `kind`. `licence_passes_on` says whether results take over the licence, and
`commercial_use` whether commercial use is allowed (yes or no each). `license` names the licence of the source, or the permission AGGM relies on; a data source whose licence is not known is not used, unless AGGM has asked its owner for permission: until
the answer, the workflow downloads it from the primary source, it is not archived, and `license` says
`permission requested`. If the primary source has no fixed version, the workflow may download such
a source from a pinned third-party mirror instead. A file that was already in the repository before
the request stays there with the status `repository` until the answer. `archive_status` is one of Zenodo,
repository, third-party archive or not archivable; the reason for not archivable is in `note`.
`party` says who produced the data: first-party (AGGM), second-party (a trusted partner
organisation) or third-party (anyone else). `kind` is reported (statistics, declarations,
estimates) or measured (metered or observed values). One documentation page is generated from the
file at documentation build time and lists every data source PyPSA-AT adds; no second inventory
file exists. Files that hold AGGM modelling decisions are not listed ([F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry)).

**Acceptance criteria.**
1. One documentation page lists every data source of `data/pypsa-at/versions.csv`, generated
   from that file. [T]
2. Every listed row names dataset, description, owner, link, licence, attribution, archive
   status, party, kind and version. [T]
3. No second inventory file of the data sources PyPSA-AT adds exists. [T]

**Rationale and sources.** Licences are tracked for every data source PyPSA-AT adds. The page
is generated from the AT registry file, which carries the attributes, so it cannot fall behind.
A known licence is the only licence rule. The mirror exception keeps an input reproducible that its
owner publishes without versions, such as the TYNDP project list ([F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo));
AGGM itself archives nothing of it (owner decision on PR #285, 2026-12-28). PyPSA-Eur keeps a
`data_inventory.csv` with a licence column for its own datasets (`doc/data_sources.md`).

**Depends on.** [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry).

**External dependencies and stakeholders.** EQ (documentation build, [F-EQ-03](../FEATURE-MAP.md#f-eq-03)).

**Benefit / effort.** Low: provenance and licence in one place, no effect on results. Low: a few
columns and one page macro.

### F-DA-04-REQ-02 — The AT registry is checked by the schema test

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-DA-04](../FEATURE-MAP.md#f-da-04), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-EQ-08](../FEATURE-MAP.md#f-eq-08) |

**User story.** As an AGGM modeller, I want the registry test to fail when I add an AT dataset
without its licence or archive status, so that the documentation never falls behind the data.

**Description.** The upstream schema test checks only the registry files of the upstream default
configuration, and the upstream schema rejects extra columns. The test is extended to
`data/pypsa-at/versions.csv` and validates it against an AT schema: the upstream columns plus the
AT columns of [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry), each required to be filled. The upstream loader keeps only the
upstream columns before its own validation, so the workflow reads the AT file like any other
registry file. That change to an upstream file is a marked minimal edit ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Acceptance criteria.**
1. The test validates `data/pypsa-at/versions.csv` against the AT schema. [T]
2. The test fails when an AT column of a row is empty. [T]
3. The workflow resolves datasets from `data/pypsa-at/versions.csv` without a schema error. [T]

**Rationale and sources.** `VersionsSchema` is declared `strict=True` and the schema test is parametrised over the default
`data.version_files` only (`scripts/lib/validation/config/data.py`,
`test/test_data_versions_layer.py`, pypsa-at `main` 2026-12-01).

**Depends on.** [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry).

**External dependencies and stakeholders.** EQ (CI, [F-EQ-02](../FEATURE-MAP.md#f-eq-02); marked upstream edits, [F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Benefit / effort.** Low: the registry documentation stays complete, no effect on results. Low:
one schema and a marked edit of a few lines.

### F-DA-05-REQ-01 — Every result carries a hash of the registry files

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-DA-05](../FEATURE-MAP.md#f-da-05), [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-EQ-10-REQ-02](engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do), [F-SN-09-REQ-01](scenarios.md#f-sn-09-req-01--every-result-records-its-scenario), [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM stakeholder (ÖNIP), I want every result to show which registry it was
produced with, so that a reviewer can trace a number back to its inputs and see at a glance
whether two runs read the same data.

**Description.** Every solved network carries the `data:` configuration of the run in `n.meta`,
as the solve step stores the whole configuration. Together with the commit ([F-SC-08](../FEATURE-MAP.md#f-sc-08)), this fixes
the registry rows each dataset resolved to. In addition, `n.meta` carries an md5 hash of every
file in `data.version_files`, keyed by its path, so that two results can be compared without
checking out their commits and a run with uncommitted registry changes is visible. Every
statistics store handed to the evaluation carries the same for each scenario it contains. The
commit, the repository URL and the dirty flag belong to the solve domain ([F-SC-08](../FEATURE-MAP.md#f-sc-08)).

**Acceptance criteria.**
1. Every solved network carries the `data:` configuration of the run in `n.meta`. [T]
2. Every solved network carries an md5 hash of every file in `data.version_files`. [T]
3. The statistics store of each scenario carries the same fields. [T]

**Rationale and sources.** The configuration in `n.meta` plus the commit already pin the data; the hash
of the registry files allows a comparison without a checkout. `scripts/solve_network.py` sets `n.meta` to the full configuration (pypsa-at `main`
2026-12-01). FAIR R1.2: "(meta)data are associated with detailed provenance"
(https://www.gofair.foundation/fair-principles/).

**Depends on.** [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry).

**External dependencies and stakeholders.** SC (commit and dirty flag, [F-SC-08](../FEATURE-MAP.md#f-sc-08)); WF (statistics
store manifest, [F-WF-16](../FEATURE-MAP.md#f-wf-16)).

**Benefit / effort.** Low: every result is traceable to its data, no effect on results. Low: one
metadata entry.

### F-DA-07-REQ-01 — Every archive has a build path

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] [D] | [F-DA-07](../FEATURE-MAP.md#f-da-07), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo), [F-EG-01](../FEATURE-MAP.md#f-eg-01) |

**User story.** As an AGGM modeller, I want every AGGM archive to be rebuildable from its raw
source, so that I can produce the next version and anyone can check how the archive was made.

**Description.** Every dataset that AGGM archives has a `build` row in the registry. A file in
the repository (archive status `repository`) is maintained by hand and needs no `build` row. A rule
downloads the raw files and transforms them into the archived version. The rebuild produces
files with the same names, columns and units as the archive. Identical values are expected only
when the raw source has not changed. The build path runs on demand when a version is bumped.
A domain may require more for its own archive. The TYNDP extract, for example, is
rebuilt with identical content ([F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo)), and the OSM grid archive reproduces its published files ([F-EG-01-REQ-01](electricitygrid.md#f-eg-01-req-01--pinned-and-reproducible-osm-at-archive)).

**Acceptance criteria.**
1. Every data source with an AGGM `archive` row also has a `build` row in the registry, except
   files in the repository. [T]
2. For every `build` row, a rule of the workflow produces the archived files from the raw
   source. [I]
3. A rebuild from the raw source of the archived version produces files with the same names,
   columns and units as the archive. [D]

**Rationale and sources.** The rebuild guarantees the same structure, not the same values, and
runs on demand. PyPSA-Eur uses `build` as a source type
in the registry (`doc/data_sources.md`).

**Depends on.** [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it).

**External dependencies and stakeholders.** OT (TYNDP extract); EG (OSM archive); the domains
that own each archived dataset.

**Benefit / effort.** Low: archives stay transparent and renewable, no effect on results.
Medium: one build rule per archived dataset.

### F-DA-09-REQ-01 — AGGM data in the repository is CC-BY-4.0 after sign-off by default

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-DA-09](../FEATURE-MAP.md#f-da-09), [F-DA-04](../FEATURE-MAP.md#f-da-04), [F-GG-01-REQ-03](gasgrid.md#f-gg-01-req-03--aggm-brownfield-transport-corridors-for-austria), [F-GG-06-REQ-01](gasgrid.md#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node), [F-IN-14-REQ-01](industry.md#f-in-14-req-01--the-aggm-estimates-are-one-immutable-file-per-edition) |

**User story.** As an external researcher, I want AGGM's own data in the public repository to
carry a clear open licence, so that I may reuse it like any other open input.

**Description.** AGGM data published in the repository is licensed CC-BY-4.0 by default, once
the AGGM data owner has signed it off. Another licence is possible when the registry row of the dataset
names it with the reason. Examples are the Austrian gas network,
the gas storage compilation and the AGGM estimates. A file that compiles third-party figures
names those sources and their terms in its `attribution` column.

**Acceptance criteria.**
1. Every AGGM data file in the repository has the licence CC-BY-4.0 in
   `data/pypsa-at/versions.csv`, or another licence with the reason in the same row. [I]
2. Every AGGM data file that compiles third-party figures names those sources and their terms in
   its `attribution` column. [I]

**Rationale and sources.** CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/legalcode.en).

**Depends on.** [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry).

**External dependencies and stakeholders.** AGGM (sign-off of its data); GG (gas network, gas
storage), IN (AGGM estimates).

**Benefit / effort.** Low: AGGM data becomes reusable, no effect on results. Low: one licence
value per row.

### F-DA-09-REQ-02 — Data files PyPSA-AT adds carry a machine-readable licence

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [I] | [F-DA-09](../FEATURE-MAP.md#f-da-09) |

**User story.** As an upstream contributor, I want every data file PyPSA-AT adds to declare its
licence in a machine-readable way, so that tools and reusers find the licence without reading
the documentation.

**Description.** Every data file PyPSA-AT commits to the repository carries a machine-readable
licence following the REUSE specification: an entry in `REUSE.toml` or a `.license` sidecar
file. Files that hold AGGM modelling decisions are excluded in the MVP. Every
licence used has its text in `LICENSES/`. An automated REUSE check over the whole repository is
a candidate.

**Acceptance criteria.**
1. Every data file PyPSA-AT commits to the repository, except files that hold AGGM modelling
   decisions, is covered by a `REUSE.toml` entry or a `.license` sidecar file. [I]
2. Every licence named in `REUSE.toml` or a sidecar file has its text in `LICENSES/`. [I]

**Rationale and sources.** REUSE Specification 3.3: `.license`
sidecars for files that cannot hold a comment, `REUSE.toml` annotations, licence texts under
`LICENSES/` (https://reuse.software/spec-3.3/).

**Depends on.** [F-DA-09-REQ-01](#f-da-09-req-01--aggm-data-in-the-repository-is-cc-by-40-after-sign-off-by-default).

**External dependencies and stakeholders.** EQ (pre-commit and CI if a REUSE check is adopted).

**Benefit / effort.** Low: licences are machine-readable, no effect on results. Low: a few
`REUSE.toml` entries.

### F-DA-09-REQ-03 — Every result states its licence

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-DA-09](../FEATURE-MAP.md#f-da-09), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-ED-03-REQ-03](electricity-demand.md#f-ed-03-req-03--the-energiemosaik-licence-is-recorded), [F-MC-01-REQ-04](model-coupling.md#f-mc-01-req-04--every-export-carries-provenance-and-licence), [F-WF-16-REQ-05](workflow.md#f-wf-16-req-05--the-store-manifest-names-origin-and-content) |

**User story.** As an external researcher, I want every result to say under which licence I may
use it, so that I do not reuse a non-commercial result in a paid study.

**Description.** A result is licensed CC-BY-4.0 unless the run read a data source whose licence
passes on to results. The AT registry marks such a source; today this is Energiemosaik
(CC BY-NC-SA 3.0 AT). The result then carries the licence of that source. The metadata also lists every
source the run read without permission for commercial use, because such a source can be read in a run
licensed CC-BY-4.0. The licence is written
into `n.meta` next to the git commit; the statistics store ([F-WF-16-REQ-05](workflow.md#f-wf-16-req-05--the-store-manifest-names-origin-and-content)) and the IAMC export
([F-MC-01-REQ-04](model-coupling.md#f-mc-01-req-04--every-export-carries-provenance-and-licence)) read it from there.
This is a rule of the model, not a legal review.

**Acceptance criteria.**
1. A run that reads no marked source carries CC-BY-4.0 in `n.meta`. [T]
2. A run that reads a marked source carries the licence and the name of that source in
   `n.meta`. [T]
3. The column `licence_passes_on` of the AT registry marks every data source whose licence passes on
   to results. [I]
4. `n.meta` lists every data source the run read without permission for commercial use, with its
   licence. [T]

**Depends on.** [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) (licence column); [F-SC-08](../FEATURE-MAP.md#f-sc-08) (metadata written before the solve).

**Benefit / effort.** Medium: results with a restricted input are not published or sold by mistake.
Low: one registry marker and one metadata field.

### F-DA-09-REQ-04 — A paid-study setting stops runs that read non-commercial data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] | [F-DA-09](../FEATURE-MAP.md#f-da-09), [F-ED-03-REQ-02](electricity-demand.md#f-ed-03-req-02--a-licence-clean-key-is-selectable-per-run-and-mandatory-for-paid-studies), [F-WF-08-REQ-02](workflow.md#f-wf-08-req-02--the-schema-documents-every-option) |

**User story.** As an AGGM modeller, I want a run for a paid study to stop when it reads data that may not be
used commercially, so that I cannot sell such a result by mistake.

**Description.** The column `commercial_use` of the AT registry states for every data source whether commercial use is
allowed. A source
without a clear answer, such as one with a requested permission, counts as not allowed. One configuration
key marks a run as a paid study; it is off by default.

**Acceptance criteria.**
1. With the setting on, a run that reads a source without permission for commercial use stops before the
   first build step and names the source. [T]
2. With the setting off, the run is unaffected. [T]
3. The setting is a field of the pydantic configuration model, and its description says what it does and
   which sources it blocks. [T]
4. The solved network records the setting in its metadata. [T]

**Depends on.** [F-DA-04-REQ-01](#f-da-04-req-01--the-documentation-lists-every-data-source-pypsa-at-adds-from-the-at-registry) (registry); [F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time) (configuration model).

**Benefit / effort.** High: paid studies stay legally correct. Low: one registry column, one key and one
check.

## Relevant related domains and requirements

| Item | Owner | DA role |
|---|---|---|
| Schema and validation of the `data:` entries | WF §6 ([F-WF-08-REQ-01](workflow.md#f-wf-08-req-01--unknown-at-keys-fail-at-parse-time)) | owns the registration of every AT dataset ([F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry)), the archive preference, the pinning and the allowed versions ([F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned)) |
| Statistics store manifest | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | the manifest carries the data provenance of [F-DA-05-REQ-01](#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files) |
| CI and the test suite, marked upstream edits, the citation of the commit as a term of use, the PyPSA-DE import | EQ §11 ([F-EQ-02](../FEATURE-MAP.md#f-eq-02), [F-EQ-08](../FEATURE-MAP.md#f-eq-08), [F-EQ-10-REQ-02](engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do), [F-EQ-11](../FEATURE-MAP.md#f-eq-11)) | owns the pinning rule and its check ([F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned)) |
| Commit, repository URL and dirty flag in the solved network | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | owns the data provenance ([F-DA-05-REQ-01](#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files)) |
| What the TYNDP extract contains, no TYNDP or PEMMDB Excel file in the repository, identical rebuild | OT §4.17 ([F-OT-02-REQ-03](opentyndp.md#f-ot-02-req-03--reproducible-tyndp-extract-archived-on-zenodo)) | owns the generic archive, build-path, registry and attribution duties |
| Use of the AGGM gas network, storage and ENTSOG data | GG §4.10 | owns their registry rows, archive and licence ([F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-09](../FEATURE-MAP.md#f-da-09)) |
| AGGM estimates and the inputs of the IAMC export | IN §4.8 ([F-IN-14](../FEATURE-MAP.md#f-in-14)), MC §4.19 ([F-MC-01](../FEATURE-MAP.md#f-mc-01)) | owns their registry rows, archive and licence ([F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry)) |
| Which dataset each domain uses, when it is bumped, and the domain-specific checks of a bump | every data-using domain (HY, PP, RE, IN, HT, ED, TR, BM, EG, CC, TC) | owns the registry rows of these datasets (for example `nea-at`, [F-HT-02-REQ-03](heat.md#f-ht-02-req-03--heat-inputs-have-pinned-versions-and-archive-rows), [F-ED-02-REQ-01](electricity-demand.md#f-ed-02-req-01--base-load-inputs-have-pinned-versions-and-archive-rows)) and the bump procedure: a new version enters as a new registry row following the PyPSA-Eur procedure for dataset versions (`doc/data_sources.md`), never by a silent download |
| The weather year of a run and the cutout it selects | SP §4.1 ([F-SP-05](../FEATURE-MAP.md#f-sp-05)); SN §6 (weather years per scenario) | registers and pins one cutout per weather year, the 2025 cutout for the base-year validation of VC included ([F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned)) |

## Non-goals

- **Licence clearance, confidentiality and data-owner sign-off.** Reason: they are a guideline
  the PyPSA-AT team follows, not a property of PyPSA-AT. Restricted or confidential data never
  enters the repository or an archive.
- **Confidential AGGM datasets in AGGM-internal runs, their packaging and their versioning.**
  Reason: handled by private GitLab packages, not by PyPSA-AT.
- **The schedule of bumps.** Reason: the PyPSA-AT team bumps dataset versions regularly, and
  AGGM's project management platform keeps the schedule.
- **Archiving upstream datasets and re-describing them.** Reason: PyPSA-Eur archives and documents
  them; PyPSA-AT only pins them, and checks their licence only when a problem is known.
- **Rules for `data/` and `resources/` beyond `data/pypsa-at/`.** Reason: the upstream retrieval
  layer fixes them.
- **Registry rows and licence markers for files that hold AGGM modelling decisions in the MVP.**
  Reason: they are decisions, not data, and git versions them.
- **Hosting infrastructure.** Reason: Zenodo is the archive platform until something more stable
  appears.
- **Private copies of datasets that may not be archived.** Reason: AGGM accepts the risk; private
  copies would be private GitLab scope.
- **A hash of the `data/` folder in results.** Reason: the commit, the pinned registry and the
  archives fix every archived input; for sources read live see Known shortcomings.
- **A build path in CI.** Reason: CI would depend on raw sources that move.

## Known shortcomings

- **A change of a live source goes unnoticed.** Sources without an archive, such as the Austrian
  Heat Map and the upstream datasets without an archive row, can change their content without a commit. Two runs of the same commit can then read different data,
  and the results do not show it. A Zenodo mirror of every source whose licence is cleared
  ([F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it)) and, for the rest, the checksum of the candidates remove it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Ratings of every dataset along the six IBM data-quality dimensions (accuracy, completeness, consistency, timeliness, validity, uniqueness), with a rating method and a responsible rater | DA specification | DA |
| `reuse lint` in pre-commit or CI over the whole repository | — | DA / EQ |
| Marker on files with AGGM modelling decisions: added by the PyPSA-AT team, holds modelling decisions, CC-BY-4.0, for example a `REUSE.toml` entry plus a README in `data/pypsa-at/` | DA specification | DA |
| Replacement of every data source that is not archivable by an open, archivable source | DA specification | DA / using domains |
| A checksum of every file read live from a primary source, recorded in the result, so that two runs show whether they read the same data | DA domain | DA |
| A Zenodo community for all AGGM archive records | — | DA |
| A scheduled job that checks the primary sources for new versions and dead URLs | — | DA / EQ |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Creative Commons, *Attribution 4.0 International* legal code, https://creativecommons.org/licenses/by/4.0/legalcode.en | [F-DA-02-REQ-02](#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source), [F-DA-09-REQ-01](#f-da-09-req-01--aggm-data-in-the-repository-is-cc-by-40-after-sign-off-by-default) | 2026-11-30 |
| Open Data Commons, *Open Database License (ODbL) v1.0*, https://opendatacommons.org/licenses/odbl/1-0/ | [F-DA-02-REQ-02](#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source) | 2026-11-30 |
| OpenStreetMap Foundation, *Copyright and License*, https://www.openstreetmap.org/copyright | [F-DA-02-REQ-02](#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source) | 2026-11-30 |
| Zenodo, *Policies* (retention, file limits, access levels, licence), https://about.zenodo.org/policies/ | [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-02-REQ-02](#f-da-02-req-02--archive-records-carry-the-licence-and-attribution-of-their-source) | 2026-11-30 |
| Zenodo, *Versioning* (version DOI, concept DOI), https://zenodo.org/help/versioning | [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it) | 2026-11-30 |
| Free Software Foundation Europe, *REUSE Specification 3.3*, https://reuse.software/spec-3.3/ | [F-DA-09-REQ-02](#f-da-09-req-02--data-files-pypsa-at-adds-carry-a-machine-readable-licence) | 2026-11-30 |
| PyPSA-Eur, `doc/data_sources.md` (registry columns, source types, tags, mirroring, new datasets, bumps), https://github.com/PyPSA/pypsa-eur/blob/master/doc/data_sources.md | [F-DA-01](../FEATURE-MAP.md#f-da-01), [F-DA-02](../FEATURE-MAP.md#f-da-02), [F-DA-06](../FEATURE-MAP.md#f-da-06), [F-DA-07](../FEATURE-MAP.md#f-da-07), non-goals | 2026-11-30 |
| PyPSA-Eur, `doc/configuration.md`, section `data` (default `latest` from archive; freezing by explicit version), https://github.com/PyPSA/pypsa-eur/blob/master/doc/configuration.md | [F-DA-06-REQ-01](#f-da-06-req-01--production-configurations-are-pinned) | 2026-11-30 |
| pypsa-at `main` 2026-12-01: `scripts/lib/validation/config/data.py` (`version_files`, strict `VersionsSchema`), `test/test_data_versions_layer.py`, `scripts/solve_network.py` (`n.meta`) | [F-DA-01-REQ-01](#f-da-01-req-01--every-data-source-pypsa-at-adds-is-registered-in-the-at-registry), [F-DA-04-REQ-02](#f-da-04-req-02--the-at-registry-is-checked-by-the-schema-test), [F-DA-05-REQ-01](#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files) | 2026-12-01 |
| IBM, *What are data quality dimensions?*, https://www.ibm.com/think/topics/data-quality-dimensions | Candidates | 2026-11-30 |
| GO FAIR Foundation, *FAIR Principles* (F1 persistent identifiers, R1.2 provenance), https://www.gofair.foundation/fair-principles/ | [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it), [F-DA-05-REQ-01](#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files) | 2026-11-30 |
| pre-commit-hooks, `check-added-large-files` (default 500 kB, `--maxkb`), https://github.com/pre-commit/pre-commit-hooks | [F-DA-02-REQ-01](#f-da-02-req-01--every-data-source-pypsa-at-adds-has-an-archive-where-its-licence-permits-it) | 2026-11-30 |
