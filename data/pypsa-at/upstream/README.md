<!--
SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG

SPDX-License-Identifier: MIT
-->

# Upstream updates

PyPSA-Eur is the primary upstream of PyPSA-AT; every PyPSA-Eur release is merged. The
PyPSA-DE layer is imported from a named commit (F-EQ-11). This folder holds what an upstream
update needs (F-EQ-05, F-EQ-08):

| File | Content |
|---|---|
| `upstream.yaml` | The PyPSA-Eur release and commit of the last merge, the PyPSA-DE commit, and the files the upstream-edit check skips |
| `contract_ledger.csv` | One row per upstream behaviour PyPSA-AT relies on, with its consuming domain, its status and the test that pins it |
| `workarounds.csv` | PyPSA-AT workarounds of upstream defects, with upstream reference, location, removal condition and test |

## Marked edits

Every PyPSA-AT edit inside an upstream file sits in a block with a reason line:

```python
# --- START: Block Maintained by PyPSA-AT ---
# Why the edit is needed
...
# --- END: Block Maintained by PyPSA-AT ---
```

Deleted upstream lines are replaced by a block with a reason line.

`pixi run check-upstream-edits` compares every upstream file with the commit recorded in
`upstream.yaml` and fails on any difference outside a marked block, on a marker in another style
and on a block without reason line. With `--blocks-from <ref>` it also fails when a file has fewer
marked blocks than in `<ref>`, for example `main` before a merge. The check runs by hand in every
upstream update and weekly (`.github/workflows/upstream-edits.yaml`, Mondays, also startable
from the Actions tab); it is not part of the pull request CI.

## Procedure of an upstream update

1. Open a branch and a pull request of its own for each PyPSA-Eur release or PyPSA-DE import.
   Its title names the release or commit, e.g. `chore: upstream merge pypsa-eur v2027.02.0`.
2. Before merging, run the baseline at 365H and at 3H and keep both result folders.
3. Merge the upstream release. Take upstream for upstream files and re-apply the marked blocks
   (merge rules per file: F-WF-14 ledger in `specs/domains/workflow.md`).
4. Update `upstream.yaml`: release and commit of PyPSA-Eur; for an import, the PyPSA-DE commit.
5. Run `pixi run check-upstream-edits --blocks-from origin/main`. It must pass, unless a block
   is removed on purpose because upstream fixed its reason; say so in the pull request.
6. Walk every row of `contract_ledger.csv` with the consuming domain: run its evidence test
   and set `status` (`holds`, `changed`, `broken`, `workaround`, `removed`) and `verified_for`
   to the new release. Fix or report every `changed` or `broken` row in the pull request.
7. Check every row of `workarounds.csv`: if upstream fixed the defect, remove the workaround,
   its rows and its block, and keep the test where it still pins the behaviour.
8. Run the baseline at 365H and at 3H again and reference both pairs of result folders in the
   pull request description.
