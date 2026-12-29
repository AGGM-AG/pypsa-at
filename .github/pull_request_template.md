Before asking for a review for this PR make sure to complete the following checklist:

## Changes proposed in this Pull Request


## Checklist

**Required:**
- [ ] Changes are tested locally and behave as expected.
- [ ] Changed behaviour has a new or changed test, or the description says why none is possible. CI runs the AT10 test configuration (`config/test/config.at10.yaml`).
- [ ] Code and workflow changes are documented.
- [ ] The description is human-written and any AI-generated content is marked.

**If applicable:**
- [ ] For result changes, the default configuration was solved at 365H with the baseline scenario; the result folder is named above.
- [ ] For significant model changes (new functionality, noticeably different results, or changed inputs), a brief entry has been added to `CHANGELOG.AT.md`. Small fixes, refactoring, performance, tooling, CI and docs need no entry until the 1.0 release.
- [ ] For new data sources or versions, [these instructions](https://pypsa-eur.readthedocs.io/en/latest/data_sources) have been followed.
- [ ] New or changed behaviour is specified in `specs/` (requirements and feature map).
- [ ] For an upstream update, F-EQ-05-REQ-01 is followed: release or commit named, `upstream.yaml` updated, `pytest -m "upstream_contract or upstream_workaround"` passes, 365H and 3H baseline runs before and after are referenced.
