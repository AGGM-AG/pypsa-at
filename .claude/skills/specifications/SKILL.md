---
name: specifications
description: Add, change or review requirements in the PyPSA-AT specs (specs/domains/<domain>.md, specs/FEATURE-MAP.md), with feature-based requirement IDs (F-<CODE>-<nn>-REQ-<nn>). Use this skill whenever a new feature or a change of behaviour has no counterpart in the specs yet, the user asks to specify the intended behaviour of a part of PyPSA-AT, to break a domain (GG, H2, HY, PP, HT, IN, TR, RG, CA, …) into requirements, or mentions REQ IDs, FEATURE-MAP or specs/domains, even if they don't say "specification".
---

# Specifications

The specs live in `specs/` of this repository, next to the code they describe. Read
`template.md` in this folder (file template, requirement format, benefit and effort scale) and
`specs/GLOSSARY.md` (terms, verification tags, IDs) first. This skill adds only what they do not
say.

| File | Content |
|---|---|
| `specs/SPECIFICATION.md` | Purpose, scope and intent per section |
| `specs/FEATURE-MAP.md` | *Epics*: domain codes and their files. *Features*: one row per feature: intent, status, code it lives in, dependencies |
| `specs/domains/*.md` | Requirements per domain |
| `specs/OPEN-QUESTIONS.md` | Questions the PyPSA-AT team members have to decide; exists only while questions are open |

## Specify a feature or a change

Use this when code and specs have to change together (`CLAUDE.md`, *Specs and Code Stay in
Sync*).

1. Search `specs/FEATURE-MAP.md` and the domain file for the behaviour. Extend an existing
   requirement before adding a new one.
2. Without a match, take the domain from the *Epics* table of `specs/FEATURE-MAP.md`. Add the requirement to a feature of
   that domain. If none fits, add a feature row with the next free number and the status `open`.
3. Show the user the new or changed requirement with its acceptance criteria. **Wait for
   approval** before you implement it.
4. Update the requirements index of the domain file and every link to a changed heading.
5. Commit the specs in the same pull request as the code.

## Specify a whole domain

1. **Inputs.** Read the `F-⟨CODE⟩-*` rows of `specs/FEATURE-MAP.md` and the features they link,
   `specs/OPEN-QUESTIONS.md` if it exists, the other files in `specs/domains/` (boundaries), and the code and
   docs the features cite (`mods/`, `rules/pypsa-at/`, `scripts/pypsa-at/`, `evals/`, `test/`,
   `config/config.at.yaml`, `docs-at/`). Use current primary legal and statistical sources, with
   retrieval date.
2. **Scope.** List the real Austrian system of the domain from reality sources alone, then map
   each item to a model path or to none. Each item ends as a requirement, a candidate or a
   non-goal.
3. **Questions.** Ask the user the questions that block intent before writing the requirements
   they block, with the recommended option first. Unanswered ones go into
   `specs/OPEN-QUESTIONS.md`.
4. **Requirements.** Write one requirement per behaviour. Every feature in scope has at least
   one. An item another domain owns is linked, not specified.
5. **Links.** Add new features to `specs/FEATURE-MAP.md`. Link the domain file from the *Epics*
   table there and from its section in `specs/SPECIFICATION.md`.
6. **Approval.** Work on a branch `docs/spec-⟨code⟩`. Show the user the requirement list (ID,
   obligation, one line, benefit / effort), the open questions and every missing source. Commit
   and open the pull request only after approval.

## Rules

- **Requirement IDs.** Every requirement belongs to exactly one feature. Its ID is the feature ID
  plus a counter per feature: `F-GG-01-REQ-01`, `F-GG-01-REQ-02`, `F-GG-08-REQ-01`. Other
  features it touches go into *Traces*.
- **Target state, not defects.** The specs describe the target state of PyPSA-AT. Where the code
  already fulfils a requirement, write it anyway; where it does not, write the desired behaviour,
  not the defect.
- **Intent and acceptance, no implementation.** Acceptance criteria are verifiable statements
  only, without answers or decisions in parentheses; reasons go to *Rationale and sources*.
- **Sourced numbers.** Numbers come from published sources with a retrieval date. Results of model
  runs and findings of code reviews do not appear.

## Open questions

Ask the user first. Only a question that stays unanswered goes into `specs/OPEN-QUESTIONS.md`.
Create the file if it does not exist, with this content and one row per question:

```markdown
# Open questions

| ID | Kind | Question | Feature(s) | Blocks | Recommendation |
|---|---|---|---|---|---|
| Q-SPEC-01 | ⟨intent / data / scope⟩ | ⟨question⟩ | ⟨linked feature IDs⟩ | ⟨linked requirement IDs⟩ | ⟨recommended answer⟩ |
```

When a question is answered, write the decision into the requirement and delete the row. Delete
the file with its last row.

## Check before you hand over

- The requirements index of each changed file lists every requirement exactly once.
- Every link to a file or heading in `specs/` resolves.
- Every acceptance criterion ends with a verification tag.
