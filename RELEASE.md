<!--
SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
SPDX-License-Identifier: CC-BY-4.0
-->

# Release checklist

Copy this list into the release issue or pull request and tick off each step. The linked
requirement says what the step asks for. A feature that adds a release step adds it here.

Patch releases follow
[F-EQ-15-REQ-01](specs/domains/engineering.md#f-eq-15-req-01--one-main-branch-release-tags-and-patch-branches).

## Prepare

- [ ] Check for a newer PyPSA-DE commit and import it (`pixi run import-pypsa-de <commit>`). State
  in the release pull request the PyPSA-DE commit imported last and whether a newer one was checked
  ([F-EQ-11-REQ-01](specs/domains/engineering.md#f-eq-11-req-01--pypsa-eur-is-the-primary-upstream-the-pypsa-de-layer-is-imported))
- [ ] Compare specs and code in both directions and update the status column of
  `specs/FEATURE-MAP.md` (`CLAUDE.md`, *Specs and Code Stay in Sync*)
- [ ] Give `CHANGELOG.AT.md` a section with version and date; update `CITATION.cff` and `README.md`
  ([F-EQ-15-REQ-03](specs/domains/engineering.md#f-eq-15-req-03--what-a-release-contains))

## Run

All runs use the commit that is tagged.

- [ ] 365H: all four clusterings build and solve
  ([F-EQ-01-REQ-01](specs/domains/engineering.md#f-eq-01-req-01--which-tests-run-when))
- [ ] 3H: the baseline builds and solves in every horizon. Not needed for a patch release that
  changes no result; its release notes link the run of the patched release instead
  ([F-SP-04-REQ-01](specs/domains/spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles))
- [ ] `1460seg`: the baseline builds and solves in every horizon
  ([F-SP-04-REQ-01](specs/domains/spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles))

## Check

- [ ] Start the comparison report of the 3H and the `1460seg` run by hand
  ([F-SP-04-REQ-02](specs/domains/spatial-temporal-resolution.md#f-sp-04-req-02--comparison-of-resolutions-on-every-release))
- [ ] Compare the Austrian results with a solve at tightened solver tolerances
  ([F-VC-06-REQ-01](specs/domains/validation-calibration.md#f-vc-06-req-01--small-austrian-region-accuracy-is-checked-once-per-release-against-a-high-accuracy-solve))
- [ ] A team member checks the 3H run and records the check and the failed validation checks in
  the release notes
  ([F-EQ-15-REQ-03](specs/domains/engineering.md#f-eq-15-req-03--what-a-release-contains))
- [ ] All checks required for pull requests have passed on the commit
  ([F-EQ-15-REQ-03](specs/domains/engineering.md#f-eq-15-req-03--what-a-release-contains))

## Publish

- [ ] Tag the commit `vYYYY.0M.MICRO` (annotated) and check it with `pixi run check-release <tag>`
  ([F-EQ-15-REQ-02](specs/domains/engineering.md#f-eq-15-req-02--calendar-version-numbers))
- [ ] Publish the GitHub release with the open validation findings
  ([F-EQ-15-REQ-03](specs/domains/engineering.md#f-eq-15-req-03--what-a-release-contains))
- [ ] Check that Read the Docs serves a version for the tag
  ([F-EQ-15-REQ-03](specs/domains/engineering.md#f-eq-15-req-03--what-a-release-contains))
