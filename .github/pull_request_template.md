Before asking for a review for this PR make sure to complete the following checklist:

## Changes proposed in this Pull Request


## Checklist

**Required:**
- [ ] Changes are tested locally and behave as expected.
- [ ] Code and workflow changes are documented.
- [ ] The description is human-written and any AI-generated content is marked.

**If applicable:**
- [ ] For significant model changes (new functionality, noticeably different results, or changed inputs), a brief entry has been added to `CHANGELOG.AT.md`. Small fixes, refactoring, performance, tooling, CI and docs need no entry until the 1.0 release.
- [ ] For new data sources or versions, [these instructions](https://pypsa-eur.readthedocs.io/en/latest/data_sources) have been followed.
- [ ] New or changed behaviour is specified in `specs/` (requirements and feature map).
- [ ] For an upstream update, the procedure in `data/pypsa-at/upstream/README.md` is followed: release or commit named, `upstream.yaml` updated, `pytest -m "upstream_contract or upstream_workaround"` passes, 365H and 3H baseline runs before and after are referenced.
