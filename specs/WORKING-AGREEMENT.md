# Working agreement

1. One session per domain: a session writes the requirements of one epic into
   `domains/<domain>.md`.
2. Open questions go into `OPEN-QUESTIONS.md`; the PyPSA-AT team members decide them.
3. A pull request is opened only after the PyPSA-AT team members confirm it.

## Domain file template

Every file in `domains/` follows this structure. `domains/validation-calibration.md` is the
reference example.

```markdown
# §<n> <Domain title>

## Requirements index

| ID | Description |
|---|---|
| [F-XX-NN-REQ-NN](#<heading-anchor>) | <One sentence that summarises the requirement.> |

## Introduction

<What the domain owns and what it leaves to other domains. It describes the target
state, not the current implementation.>

## Non-functional Requirements

### F-XX-NN-REQ-NN — <Short statement or full sentence>

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | <linked feature and requirement IDs> |

**User story.** As a <role>, I want <capability>, so that <benefit>.

**Description.** <What the requirement means, as target state.>

**Acceptance criteria.**
1. <Testable criterion.> [T]

**Rationale and sources.** <Why, with sources.>

**Depends on.** <Linked requirement or feature IDs.>

**External dependencies and stakeholders.** <Parties outside the PyPSA-AT team.>

**Benefit / effort.** <High / Medium / Low>: <reason>. <High / Medium / Low>: <reason>.

## Functional Requirements

### F-XX-NN-REQ-NN — <Short statement or full sentence>

<Same metadata table and paragraphs as above.>

## Relevant related domains and requirements

| Item | Owner | <XX> role |
|---|---|---|
| <What another domain owns> | <Domain code §n (linked IDs)> | <What this domain does with it, or "none"> |

## Non-goals

- **<Item>.** Reason: <why it is out of scope>.

## Known shortcomings

- **<Item>.** <Effect on results>. <What would remove it>.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| <Possible later requirement> | <Where it came from> | <Domain code(s)> |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| <Author, title, URL> | <Linked IDs it supports> | <YYYY-MM-DD> |
```

Rules for the template:

- Headings appear in this order with this capitalisation. A section without content keeps its
  heading and states "None."
- A requirement title is a short statement or a full sentence.
- Requirements sit under the two requirement headings sorted by ID. The index lists every
  requirement of the file sorted by ID, and each row links to its heading.
- Each requirement has the metadata table with the four columns above and the paragraph labels
  in the order above. **User story.**, **Description.**, **Acceptance criteria.** and
  **Benefit / effort.** are required. **Rationale and sources.**, **Depends on.** and
  **External dependencies and stakeholders.** are left out when they have no content.
- Every acceptance criterion ends with its verification method ([T], [M], [I], [D], [V];
  see `GLOSSARY.md`).
- Obligation words in uppercase (MUST, SHOULD, MAY) appear only in the metadata table.
- Every requirement, feature or open-question ID outside its own heading is a markdown link.
- Every external source a requirement relies on has a row in **Main sources**.
- Requirement text states decisions, not who made them or when.
- Issue and pull-request numbers, review findings and results of model runs do not appear; the
  text stands on its own.
- **Benefit / effort.** rates benefit as the improvement of model quality and effort as the
  one-time human effort to meet the requirement, each High, Medium or Low. Effort is not a
  duration and does not include maintenance after the requirement is met.
  - Benefit High: moves an Austrian headline quantity (generation, demand, imports per
    carrier, emissions, capacity) by at least 1 TWh/a, 1 Mt CO2 or 1 % in any horizon; or
    changes non-AT results that shape Austrian imports and prices; or is a legal obligation
    (licence, attribution). Medium: smaller effects, validation checks, and guards against
    silent errors (pinning, contract ledger, loud failure); a guard is High only where it
    catches a defect that exists today. Low: reporting, scenario levers that leave the default
    unchanged, tidiness; reporting of an Austrian headline quantity is Medium.
  - Effort Low: up to about 2 person-days; Medium: up to about 2 person-weeks; High: more.
    An uncertain size takes the higher class.
- **Depends on.** names concrete requirement or feature IDs or a research check;
  **External dependencies and stakeholders.** names organisations or datasets, never persons;
  **Rationale and sources.** gives reasons and sources, never who decided. A paragraph that
  only says "everything that …" is left out.
- An acceptance criterion that another requirement's criterion already guarantees is left out.
- A known limitation that a requirement accepts goes into **Known shortcomings**, not into an
  open question.
- Terms follow `GLOSSARY.md`; requirements link no documentation paths or documentation build
  commands.
