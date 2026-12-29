# Code Review Instructions

Review the PR against its target branch. Prioritize functional correctness and report only actionable issues introduced or exposed by the change.

## 1. Verify correctness

Check behavior, tests, edge cases, error handling, units, sign conventions, index alignment, component/carrier selection, and snapshot or investment-period weightings. Results must be deterministic and independent of local state or undeclared inputs.

Require focused tests for changed behavior and regression tests for bug fixes, or the reason in the description why no test is possible. Check the test rules in *Writing Tests* of `CLAUDE.md`: an AT test names its requirement in the docstring, a test checks the guarantee and not the code's own inputs, a switched-off feature skips, and an expected failure is strict, names its finding and holds for one version. Check compatibility when configuration keys, APIs, or output schemas change.

For Snakemake changes, verify inputs, outputs, parameters, wildcards, resources, and dependencies. Configuration options must have appropriate defaults, validation, and documentation.

## 2. Prefer reuse and established interfaces

Do not duplicate logic available within the PR, `mods/`, `scripts/_helpers.py`, `evals/`, `scripts/pypsa-at`, `rules/pypsa-at`, upstream PyPSA-Eur, or dependencies.

Prefer shared helpers, clear pandas vectorization, and `pypsa.statistics` where they provide the required behavior. Do not sacrifice correctness or readability solely for reuse or vectorization.

## 3. Keep code maintainable

Code must be concise and easy to follow. If a function has multiple responsibilities, propose a split and name the responsibilities.

Functions must have typed parameters and return values. Public or non-obvious functions need short NumPy-style docstrings with parameter descriptions, no type information (types come from the signature), and the bare-colon `Returns` layout described in the *Docstrings* section of `CLAUDE.md`.

## 4. Keep project documentation current

Documentation must be written for its audience: energy-system experts who are not programmers. Flag docs that assume programming knowledge, lean on code-level detail instead of explaining concepts, or use unexplained implementation jargon.

Until documentation 1.0 is written after the implementation phase (F-EQ-10-REQ-01), the documentation site shows the specs in `specs/`. Update the specs for substantial or user-visible changes, and Mermaid diagrams and DAG assets when workflows, architecture, or data flows change.

## 5. Report precise findings

For each finding, state:
- severity,
- exact file and line, or the missing artifact,
- what is wrong and when it occurs,
- the consequence,
- a concise fix suggestion.

Include a minimal example when the trigger is not obvious. Separate correctness issues from optional improvements, and do not report speculative issues or unrelated pre-existing problems.