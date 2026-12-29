# §4.18 Solve and constraints wiring

## Requirements index

| ID | Description |
|---|---|
| [F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point) | Every Austrian solve-time constraint is registered through one entry point. |
| [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) | One register holds every bound per horizon, location and carrier. |
| [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) | Bounds act through component attributes or through named constraints with readable duals. |
| [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) | Constraint expressions come from the PyPSA statistics accessor and are checked after the solve. |
| [F-SC-05-REQ-01](#f-sc-05-req-01--no-negative-loads) | No Load is negative, except process emissions; a remaining negative Load fails the run. |
| [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) | One register holds every known infrastructure project with its status, year and source. |
| [F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) | Each grid project enters the asset of its bus pair with its own capacity, cost and build year. |
| [F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors) | Non-grid projects form corridors per technology; only FID capacity is certain to be built. |
| [F-SC-07-REQ-01](#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective) | Existing capacity carries no capital cost in the objective. |
| [F-SC-08-REQ-01](#f-sc-08-req-01--the-solved-network-carries-its-commit-and-input-tables) | The solved network carries its commit and input tables. |
| [F-SC-09-REQ-01](#f-sc-09-req-01--a-diagnostic-slack-is-available-and-off-by-default) | A diagnostic slack is available and off by default. |

## Introduction

This domain covers the PyPSA-AT solve workflow and the constraints used by Austrian and European
scenarios. It defines where Austrian solve-time constraints are registered, how every bound on a
model variable is described in one register, how known infrastructure projects enter the model,
and that no upstream heuristic leaves a negative load behind. The domain owns the wiring and the
interfaces; the meaning of each limit stays with its feature domain.

Only the myopic solve is supported ([F-WF-04-REQ-01](workflow.md#f-wf-04-req-01--network-changes-at-the-latest-possible-hook)). The provenance of the solved network (the
AT input tables its reports read, the pypsa-at git SHA and a dirty flag in `n.meta`) is [F-SC-08](../FEATURE-MAP.md#f-sc-08) of this domain
([F-SC-08-REQ-01](#f-sc-08-req-01--the-solved-network-carries-its-commit-and-input-tables)). SC owns the constraints and their duals: every other domain that reads a
shadow price points here ([F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point) criterion 5).

Research checks before implementation:

- Research check: fill URL and retrieval date for the Main sources marked —, done before
  implementation.

## Non-functional Requirements

### F-SC-01-REQ-01 — Single Austrian constraint entry point

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [I] | [F-SC-01](../FEATURE-MAP.md#f-sc-01); [F-WF-04](../FEATURE-MAP.md#f-wf-04); `config/config.at.yaml:solving.options.custom_extra_functionality`; `scripts/pypsa-at/additional_functionality.py` |

**User story.** As an AGGM modeller, I want Austrian solve-time constraints registered through
one entry point, so that their interactions are easy to review and no limit is applied twice.

**Description.** One configured PyPSA-AT function wraps the PyPSA-DE extra functionality and
registers the Austrian constraints after it. Every bound on a model variable reaches the model
either through the corridor register ([F-SC-02](../FEATURE-MAP.md#f-sc-02)) or as a named constraint of one feature. The
entry point has no toggles of its own: each feeding feature's `enable` decides which constraints
reach the model ([F-WF-02](../FEATURE-MAP.md#f-wf-02)). The goal is constraint registration that is discoverable and
reviewable in one place and stays compatible with the upstream solve workflow.

**Acceptance criteria.**
1. Configuration names one Austrian entry point for solve-time constraints. [T]
2. The entry point invokes the PyPSA-DE functionality, then the Austrian constraints listed in a
   constraint catalogue (name, sense, source of the right-hand side, owning feature). [I]
3. Adding or removing a constraint touches the owning feature and the catalogue only; no hidden
   registration in several files. [I]
4. No limit is applied by both PyPSA-DE and PyPSA-AT, and no bound is applied both by the
   corridor register and by one of the mechanisms it unifies ([F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 6). [T]
5. Every AT constraint is a named GlobalConstraint whose dual is readable from the solved
   network. [T]
6. In a myopic run each AT limit applies once per horizon: limits stored in the network do not
   compound across horizons (the per-horizon compounding of the `v1.xx` limit, is the
   counter-example), and capacity built in earlier horizons counts once against corridor and
   project bounds. [T]

**Rationale and sources.** The order of constraints does not change the solution of an LP;
double application and unreadable duals do. Criterion 6 traces to [F-EQ-06](../FEATURE-MAP.md#f-eq-06) and the compounding of `v1.xx` limits across horizons.
Sources: the configured callback and the implementation file.

**External dependencies and stakeholders.** PyPSA-DE and PyPSA-Eur (`extra_functionality`
contract, H3).

**Benefit / effort.** High: a limit applied twice or compounded across horizons changes Austrian
capacities and costs. Medium: catalogue, naming and one test per constraint.

## Functional Requirements

### F-SC-02-REQ-01 — One corridor register

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] [V] | [F-SC-02](../FEATURE-MAP.md#f-sc-02); [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor); [F-SP-11](../FEATURE-MAP.md#f-sp-11); [F-OT-01](../FEATURE-MAP.md#f-ot-01); [F-EG-05](../FEATURE-MAP.md#f-eg-05); [F-EG-06](../FEATURE-MAP.md#f-eg-06); [F-HY-03](../FEATURE-MAP.md#f-hy-03); [F-HY-04](../FEATURE-MAP.md#f-hy-04); [F-RG-02](../FEATURE-MAP.md#f-rg-02); [F-HT-10](../FEATURE-MAP.md#f-ht-10); [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous); `config/config.at.yaml:mods.corridors`; `mods/constraints/corridor_register.py`; `scripts/pypsa-at/build_corridors_at.py`; `scripts/pypsa-at/build_hydro_corridors_at.py`; `scripts/pypsa-at/build_pemmdb_corridors_at.py` |

**User story.** As an AGGM modeller, I want every bound on a model variable described as a row
of one register, so that I can read all limits of a run in one file and a new limit needs no
bespoke constraint code.

**Description.** The corridor register (`resources/<prefix>/<run>/corridors.csv`, one per scenario, configured under `mods.corridors`) is the single register of bounds. A row names its
location(s), component class(es), carrier(s), the bus carrier at which a flow is measured, the
bounded quantity (`accessor`), the basis (`total` or `additions`), the scope (planning horizon or
snapshot), the sense of the bound and its `origin`, with one column per planning horizon of the run
(`planning_horizons`); the quantities and their meaning are the table of [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor). Bounds
are cumulative: a `total` row states the capacity or energy allowed in a horizon including the
existing assets, an `additions` row states the capacity added since the base year. No arithmetic
on existing capacity happens in the register or in the constraint code: the constraint expression
carries the existing capacity as its constant ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)). The register is built once per
scenario, from the scenario's effective configuration, from every source that bounds variables today: the PyPSA-DE
`limits_capacity_*`/`limits_volume_*`/`limits_production_*` configuration as far as EG
and H2 do not lift it, the floors of the regulatory constraints on one quantity ([F-RG-02](../FEATURE-MAP.md#f-rg-02),
[F-RG-03](../FEATURE-MAP.md#f-rg-03), [F-RG-08](../FEATURE-MAP.md#f-rg-08)), the PEMMDB bands ([F-OT-01](../FEATURE-MAP.md#f-ot-01)), the
TYNDP NTC limits ([F-EG-06](../FEATURE-MAP.md#f-eg-06)), the hydro corridors ([F-HY-03](../FEATURE-MAP.md#f-hy-03), [F-HY-04](../FEATURE-MAP.md#f-hy-04)), the heat production bounds
([F-HT-10](../FEATURE-MAP.md#f-ht-10)) and the project register ([F-SC-06](../FEATURE-MAP.md#f-sc-06)). These sources keep their own configuration and
files; the register unifies how their values reach the model, and the solve step reads no bound
from any file but the register. The `origin` of a row is the source table that wrote it, or for a
regulatory row the configuration key of its target; two rows that bound the same quantity differ in
their origin, and every message names it. Regulatory rows follow the common rules of
[F-RG-08](../FEATURE-MAP.md#f-rg-08): they start at the start year of their target, bind in the
base year as well, and an enabled one never acts on nothing. The register serves any planning horizon between 2025 and 2050
([F-SP-11](../FEATURE-MAP.md#f-sp-11)); the planning horizons are shared by all scenarios of a run ([F-SN-07-REQ-03](scenarios.md#f-sn-07-req-03--shared-settings-of-one-run-fail-early-when-overridden)).

Today one configured callback exists, but bounds also reach the model through four separate
mechanisms: PyPSA-DE `limits_capacity_*`/`limits_volume_*` (used by [F-RG-02](../FEATURE-MAP.md#f-rg-02)),
`mods.PEMMDB_corridors` ([F-OT-01](../FEATURE-MAP.md#f-ot-01)), `mods.tyndp_lower_bounds` ([F-EG-05](../FEATURE-MAP.md#f-eg-05)) and
`add_ror_vintages`, which writes `p_nom_max` from the trajectories file ([F-HY-04](../FEATURE-MAP.md#f-hy-04),
`mods/network/hydro.py:379-431` on pypsa-at `main` after `b51d772ee`). `trajectories.csv`
covers nominal capacities only and is written by the hydro corridors of [F-HY-03](../FEATURE-MAP.md#f-hy-03). Years and
regions missing in the source are padded with 0 (`build_capacity_trajectories_at.py:129-191`),
which caps the base year at the existing capacity and freezes any planning horizon absent from
the source.

**Acceptance criteria.**
1. The register format has the columns `location`, `component`, `carrier`, `bus_carrier`,
   `accessor`, `basis`, `scope`, `sense`, `origin` and one column per planning horizon taken from
   `planning_horizons`. `+` joins several locations, components or carriers in one cell. Every value
   is a positive magnitude; a negative value is an error. One format exists: every source
   writes it and the solve step reads no other. [I] [T]
2. Source values given for other years are interpolated linearly to the planning horizons;
   before the first and after the last source year the nearest value holds. This explicit
   extrapolation applies to register corridors only; AT year-dependent inputs outside the
   register follow [F-SP-11-REQ-01](spatial-temporal-resolution.md#f-sp-11-req-01--planning-horizons-in-five-year-steps) and fail on a missing year. Runs on 5-year
   horizons (2025…2050) work; one-year steps are a candidate ([F-SP-11](../FEATURE-MAP.md#f-sp-11)).
   Interpolation applies to source series only; project rows ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors)) are step
   functions, and so are regulatory rows: the target value from the first planning horizon at or
   after its start year on, no bound before ([F-RG-08-REQ-04](regulatory-constraints.md#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)). The rule is the same for every row kind, directed and snapshot-scope rows
   included. [T]
3. Rows for the base year build no bound, with four exceptions: the regulatory rows
   ([F-RG-08-REQ-04](regulatory-constraints.md#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)), the NTC rows
   ([F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)), the PyPSA-DE limits for Germany, and the base-year ceiling outside Austria and
   Germany that [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous) sets and OT supplies ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)). The deviation between the
   base-year value and the existing capacity is reported as a calibration check against the
   source of the row (reference and tolerance per source, e.g. PEMMDB 2024 for [F-OT-01](../FEATURE-MAP.md#f-ot-01),
   E-Control for [F-HY-04](../FEATURE-MAP.md#f-hy-04)). No value is padded with 0. [V]
4. A variable, location or horizon without a row is unbounded by the register; upstream
   attributes and potentials stay. The only exception is nuclear, which [F-PP-07](../FEATURE-MAP.md#f-pp-07) bounds to its
   projects in every horizon. [T]
5. Supported quantities are those of the table of [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 1 (nominal
   capacity, supply, withdrawal, storage level, net transmission) at planning-horizon or
   snapshot scope. A location is a prefix of the bus `location` values, and all matching
   locations form one aggregate bound; per-location bounds are separate rows. `EU` matches the
   `EU` bus only; `All` matches every location except `EU`. A location `A->B` bounds the net
   flow from A to B, `A<->B` bounds it in both directions by the same value; `<-` is an error
   ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3). Any other quantity, basis, scope or location syntax is an
   explicit error. [T]
6. Each source named in the description produces rows of the register and no longer applies its bound to the model
   directly; one test per source checks that the row equals the source value. [T]
7. Cost and potential overrides are not part of the register; costs come from the cost files
   (TC). When the corridor register (`mods.corridors`) is enabled, an enabled `adjustments` block
   (`maybe_adjust_costs_and_potentials`) fails the run with an explicit error. [T]
8. A snapshot-scope row applies its horizon value to every snapshot of the horizon. A bound that
   varies within the year, such as a storage level by calendar date, is not expressible in the
   register and is rejected. [T]
9. Two scenarios of one run with different bound settings get different registers. [T]
10. A regulatory row that matches no component fails the run with an error that names its
    origin. A regulatory lower bound above the largest value its components can reach (nominal
    capacity, `p_nom_max` if extendable, × `p_max_pu` × snapshot weightings at the measured port)
    fails the run before the solve, naming both values and the origin; a target that
    [F-RG-08-REQ-03](regulatory-constraints.md#f-rg-08-req-03--no-target-is-weakened-silently) lets fall short is reported instead. An enabled regulatory row while
    `mods.corridors` is disabled fails the run. [T]

**Rationale and sources.** One register replaces four parallel bound mechanisms, which is the
only way to test criterion 4 of [F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point). Cumulative bounds per horizon column make the
file readable as the corridor of the whole run and remove the per-horizon arithmetic from the
constraint code. The zero padding of the current build step is the reason for criteria
3 and 4. PyPSA-AT keeps one interface for bounds, so the `adjustments` block cannot run next to
the register. `EU` matches only the `EU` bus because the `EU` bus is a copperplate, not a region,
and a wildcard that included it would count twice.

**Depends on.** [F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point).

**External dependencies and stakeholders.** PyPSA maintainers (variable names across
versions).

**Benefit / effort.** High: the zero padding caps the base year and freezes horizons, and parallel
mechanisms can bound a variable twice. High: five sources to migrate, interpolation and the
base-year check.

### F-SC-02-REQ-02 — Bounds applied through attributes or named constraints

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SC-02](../FEATURE-MAP.md#f-sc-02); [F-SC-01](../FEATURE-MAP.md#f-sc-01); [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor); [F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors); `mods/constraints/corridors.py` |

**User story.** As an AGGM modeller, I want every row of the register applied exactly once and
visible in the solved network, so that I can read which bound was binding and at which shadow
price.

**Description.** For each row, set the PyPSA component attribute when one attribute expresses
the bound (for example `p_nom_min`/`p_nom_max` of one component at planning-horizon scope);
otherwise build one named Linopy constraint. Before the solver starts, rows are checked against
each other, against the attribute bounds of the components they address and against the
constraint names already in the model. The check is static: it finds contradictions that are
visible without a solve, not infeasibility in general.

Today the GlobalConstraints written from `trajectories.csv` carry a constant of 0 and never
receive a dual. Since pypsa-at `b51d772ee` (after the pinned SHA), rows without an
extendable component are dropped at INFO instead of raising; criterion 3 requires the row to be
reported and a violated row to fail the run.

**Acceptance criteria.**
1. A row is applied through the component attribute where one attribute represents the bound,
   otherwise through a Linopy constraint whose left-hand side is the expression [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor)
   prescribes; both paths are tested. [T]
2. Every row applied as a constraint yields one GlobalConstraint named by its row key
   (`location`, `component`, `carrier`, `bus_carrier`, `accessor`, `basis`, `scope`, `sense`,
   `origin`, horizon) with the prefix PyPSA needs to assign the dual (`GlobalConstraint-`), with the real
   limit as `constant` and a readable dual in the solved network. The rows `A->B` and `B->A`
   have different keys and yield two constraints with two duals. No constraint is recorded with
   a constant of 0 unless its bound is 0. [T]
3. A row whose components have no extendable capacity is reported with whether the existing
   capacity already satisfies or violates its bound; a violated row fails the run. [T]
4. Before solving, these conflicts fail the run with an actionable error that names the rows
   and components, and the solver does not start: a lower bound above the upper bound of the
   same row; a row that contradicts `p_nom_min`/`p_nom_max` or the existing capacity of the
   components it addresses; an `additions` lower bound above a `total` upper bound of the same
   components and horizon minus their existing capacity; a constraint name that already exists
   in the Linopy model or in `n.global_constraints`. Until the fleet outside AT and DE follows
   PEMMDB ([F-HY-01-REQ-05](hydropower.md#f-hy-01-req-05--fleet-outside-austria-powerplantmatching-in-the-base-year-pemmdb-from-the-first-tyndp-year) criterion 3, [F-OT-04-REQ-01](opentyndp.md#f-ot-04-req-01--eu-fleet-follows-pemmdb-from-the-first-tyndp-year)), an upper `capacity` row below the
   existing capacity is an exception: the bound becomes the existing capacity, nothing is
   added, and the report and the check table name the row. A strict expected-failure test
   that no such row remains marks when the exception is removed. [T]
5. Unknown quantities, components, carriers, locations, bases or scopes, invalid bounds and
   rows with the same key are explicit errors; nothing is silently skipped. [T]
6. Before the solve, a report lists for every `total` lower-bound row the existing capacity of
   the horizon after retirements and the capacity the row forces the model to build, and for
   every `additions` row the FID vintages that already count toward it ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors)). [T] [I]

**Rationale and sources.** One named constraint per row with the real limit as `constant` makes the
shadow price readable. Duplicate names are the one conflict with other constraints that is
detectable statically, so the name check covers conflicts with global constraints. The
forced-build report answers how an asset that reaches its end of life interacts with a lower
bound: a `total` lower bound forces the rebuild and must say so before the solve.

**Depends on.** [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register); [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor).

**Benefit / effort.** High: rows dropped silently or written with a zero constant leave bounds
unapplied or unreadable. Medium: naming, static checks and tests.

### F-SC-02-REQ-03 — Constraint expressions from the statistics accessor

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-SC-02](../FEATURE-MAP.md#f-sc-02); [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register); [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints); [F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors); [F-EG-06](../FEATURE-MAP.md#f-eg-06); [F-HT-10](../FEATURE-MAP.md#f-ht-10); [F-GG-14](../FEATURE-MAP.md#f-gg-14); [F-HY-03](../FEATURE-MAP.md#f-hy-03); `mods/constraints/corridors.py`; `scripts/pypsa-at/check_corridors_at.py`; `scripts/pypsa-de/additional_functionality.py` (`add_capacity_limits`); `evals/utils.py` (`get_location`); PyPSA `pypsa/optimization/expressions.py` (`n.optimize.expressions`, verified on 1.3.0, 2026-10-30) |

**User story.** As an AGGM modeller, I want every bound of the register built from the same
statistics definitions that report the solved network, so that a constraint and the result it
bounds agree on location, carrier, efficiency and time weighting, and every row can be verified
against the solved network without bespoke code.

**Description.** The left-hand side of every register row applied as a Linopy constraint is a
statistics expression of PyPSA (`n.optimize.expressions`, the model-side twin of
`n.statistics`), selected by the row's `accessor`, `component`, `carrier`, `bus_carrier` and
location, with the time aggregation set by `scope`. The expression of a capacity row contains the
existing capacity as its constant, so a cumulative bound is applied as it is written. The same
row evaluated with `n.statistics` on the solved network is its verification. Locations resolve
through the bus `location` attribute at the component's port; a branch component whose port-0
bus is `EU` resolves at port 1 (the rule of the evaluation package, duplicated and not imported).
Directed rows build the net flow over all branches between two location sets with each branch's
orientation folded in. The accessor is experimental upstream: the requirement names the
behaviour and the accessor as the means, and the implementation records the PyPSA version it is
verified against.

Today the left-hand side of every constraint is assembled by hand from `n.model.variables`, with
regions resolved from component-name prefixes and the existing capacity subtracted and clipped in
pandas (`mods/constraints/trajectories.py:190-283`); the upstream `add_capacity_limits` of
PyPSA-DE does the same. This requirement replaces both.

**Acceptance criteria.**
1. Each supported `accessor` and `scope` builds the expression of this table; any other
   combination is an explicit error (`storage_level` at horizon scope or on `StorageUnit`,
   `transmission` on a row without `->` or `<->`, `supply`, `withdrawal`, `storage_level` or
   `natural_inflow` on a directed row, `natural_inflow` on a component other than `Generator` or at
   snapshot scope, `capacity` on a `->` row). `sum` is the only time aggregation; a peak limit is a
   snapshot-scope row. [T]

   | `accessor` | `scope` | Expression | Unit |
   |---|---|---|---|
   | `capacity` | horizon | `capacity(include_non_extendable=True)`: the nominal attribute of the component class (`p_nom`, `s_nom`, `e_nom`) summed over the matching components, existing capacity included as the constant | MW, MWh |
   | `supply`, `withdrawal` | horizon | `supply` or `withdrawal` at `bus_carrier`, weighted by the snapshot weightings and summed over the horizon | MWh |
   | `supply`, `withdrawal` | snapshot | the same per snapshot, no time aggregation | MW |
   | `storage_level` | snapshot | `operation` of `Store`: the energy level `e` per snapshot | MWh |
   | `transmission` | horizon, snapshot | `transmission` at port 1 over the branches of a directed row (criterion 3), summed over the horizon or per snapshot | MWh, MW |
   | `natural_inflow` | horizon | `supply` of `Generator`s, each weighted by the efficiency of the turbine link of its store (weight 1 on an electricity bus), weighted by the snapshot weightings and summed over the horizon: the natural-inflow generation of [F-HY-10-REQ-01](hydropower.md#f-hy-10-req-01--hydro-energy-accounting-eag-floor-expression-and-validation-categories) | MWh |

2. `basis` selects the components of a `capacity` row: `total` (the default) every matching
   component; `additions` the components whose `build_year` is after the base year of the run
   ([F-SN-01-REQ-02](scenarios.md#f-sn-01-req-02--one-calibrated-2025-base-year-for-all-scenarios)), this horizon's extendable capacity and the vintages of earlier horizons alike.
   `additions` with any other accessor is an error. [T]
3. A directed row `A->B` selects the branches with one end bus in a location of A and the other
   in a location of B, both end buses carrying the row's `bus_carrier`; its expression is the
   net flow from A to B, each branch entering with the sign of its orientation. `A<->B` applies
   the value as an upper bound on the net flow in both directions. `+` lists are allowed on both
   sides, `All` on one side at most. Equal or overlapping sides, a selected branch whose end
   buses carry different bus carriers, and `<-` are errors. `capacity` with `<->` is the summed
   nominal capacity of the selected branches. [T]
4. A carrier cell holds exact carrier names joined by `+`; a name that is not a carrier of the
   network is an error; no substring or prefix match on carriers. [T]
5. A location cell is matched as a prefix of the bus `location` at the component's port; for a
   branch component a port-0 location `EU` is replaced by the port-1 location; `EU` matches the
   `EU` bus only, `All` every location except `EU`. The rule lives in the constraint code and
   imports nothing from the evaluation package. [T]
6. After every solve, each applied row is re-evaluated with the matching `n.statistics` method
   on the solved network (same component, carrier, bus carrier, location rule, port and time
   aggregation); a table with row key, horizon, bound, value, slack and dual is written next to
   the solved network; a value beyond its bound by more than `mods.corridors.tol` fails the
   run naming the row. Snapshot rows report their worst snapshot. Base-year rows use the same
   evaluation for the calibration check of [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 3. [T] [M]
7. A test per table row (each accessor and scope, upper and lower bound, `total` and
   `additions`, a `->` and a `<->` row, `+` lists, `All`, `EU`) on a small network shows that the
   constraint's left-hand side at the optimum equals the statistics value within `tol`. [T]
8. The implementation names the minimum PyPSA version it is verified against, avoids the
   accessor arguments that fail at snapshot scope in that version, files every upstream defect or
   missing method it works around as a PyPSA issue, and links that issue from the workaround in
   the AT constraint code until the fix is released. [I]

**Rationale and sources.** The accessor `StatisticExpressionsAccessor`
(`pypsa/optimization/expressions.py`, verified on PyPSA 1.3.0) returns Linopy expressions with
the arguments of `n.statistics`; its `capacity` combines the extendable variables with the fixed
capacities, which removes the subtraction and the clipping of today's `calculate_limit` and makes
the `constant` of [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) the written bound. Net flow is the only direction-aware
quantity that stays linear with one signed flow variable per branch; the NTC of [F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot)
is defined on the summed flow between two zones. `storage_level` is restricted to `Store`
because the accessor's `operation` of a `StorageUnit` is its net power, not its state of charge.
Three findings on 1.3.0 motivate criterion 8: the `carrier` and `bus_carrier`
filters fail when the snapshot dimension is kept; `transmission` follows the port-0 sign
convention unless port 1 is requested; no state-of-charge accessor exists. They are filed
upstream and worked around in the AT constraint code until released. The location rule
(`get_location`) is SC's; the evaluation package (`evals/utils.py`) applies the same rule, and
the constraint code duplicates it so that the solve step stays independent of the evaluation
package. The heat production bounds of [F-HT-10-REQ-01](heat.md#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon) are `supply`
rows at horizon scope with the heat carrier as `bus_carrier`, the technology as `carrier` and the
region as location prefix.

**Depends on.** [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register); [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints).

**External dependencies and stakeholders.** PyPSA maintainers (statistics expressions
accessor, experimental).

**Benefit / effort.** High: hand-built expressions with prefix-matched regions can bound the wrong
capacity or flow; every row is now verified on every run. High: one builder per accessor, the
directed-row grouper, the verification table, upstream workarounds and the tests.

### F-SC-05-REQ-01 — No negative loads

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SC-05](../FEATURE-MAP.md#f-sc-05); [F-SP-06](../FEATURE-MAP.md#f-sp-06); [F-IN-03](../FEATURE-MAP.md#f-in-03); [F-H2-04-REQ-01](h2.md#f-h2-04-req-01--existing-hydrogen-production-in-the-brownfield); `mods/network/common.py:clip_negative_loads_for_edge_cases` |

**User story.** As an AGGM modeller, I want no load in the model to carry negative demand, so
that upstream subtraction heuristics cannot create phantom supply or move energy between
regions unnoticed.

**Description.** No `Load` has a negative `p_set` at any snapshot, except the documented
process-emission loads. Negative values are fixed at their root causes, the sub-national
splitting heuristics of upstream ([F-SP-06](../FEATURE-MAP.md#f-sp-06)), not clipped. One named rule is permanent:
negative `H2 for industry` Loads, caused by chlorine by-product hydrogen above the regional
demand ([F-IN-03](../FEATURE-MAP.md#f-in-03)), are clipped to zero in every horizon and logged
([F-H2-04-REQ-01](h2.md#f-h2-04-req-01--existing-hydrogen-production-in-the-brownfield) criterion 3). The requirement applies to every region
(the current clip list also covers IT1, IT2, AL and Corsica, FR1), so root causes outside Austria are fixed
too.

**Acceptance criteria.**
1. After network composition, no `Load` has a negative `p_set` at any snapshot, at every
   supported spatial and temporal resolution. The exceptions are a documented list of
   process-emission loads; negative `H2 for industry` Loads are clipped to zero before this
   check. [T]
2. A remaining negative load fails the run and names the component, the snapshots and the
   energy involved; nothing is clipped or skipped silently, and the check never depends on a
   region name, component prefix, resolution or `run.prefix` literal. [T]

**Rationale and sources.** The clip decides by hard-coded regions, resolutions and a
prefix literal, and under other configurations skips or crashes.

**External dependencies and stakeholders.** PyPSA-Eur maintainers of the subtraction
heuristics.

**Benefit / effort.** High: negative loads and the clip shift Austrian regional demand unnoticed.
Medium: root-cause fixes in [F-SP-06](../FEATURE-MAP.md#f-sp-06) and one test.

### F-SC-06-REQ-01 — Shared infrastructure project register

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SC-06](../FEATURE-MAP.md#f-sc-06); [F-EG-05](../FEATURE-MAP.md#f-eg-05); [F-GG-03](../FEATURE-MAP.md#f-gg-03); [F-GG-05](../FEATURE-MAP.md#f-gg-05); [F-HY-04](../FEATURE-MAP.md#f-hy-04); [F-HY-09-REQ-01](hydropower.md#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps); [F-PP-07](../FEATURE-MAP.md#f-pp-07); [F-SF-07](../FEATURE-MAP.md#f-sf-07); [F-CA-07](../FEATURE-MAP.md#f-ca-07); [F-CC-02-REQ-01](co2-infrastructure.md#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list) |

**User story.** As an AGGM modeller, I want every known infrastructure project of every asset
class in one register with a normalized status, so that committed, planned and discussed
capacity is distinguishable across domains and sources.

**Description.** One register holds all known projects with identity, class (grid or
non-grid), technology, location or endpoints, capacity with unit, commissioning year, cost
where relevant, source with edition, source status and normalized status. A *grid project* is
a project that becomes a `Line` or `Link` between two different model buses: power lines and
interconnectors, methane, hydrogen and CO2 pipelines including repurposing. Every project at
one site (power plants, storage, terminals, electrolysers) is *non-grid*. The normalized statuses
are `FID` (final investment decision taken, or under construction), `planned` (in an
authoritative plan without FID, for example in permitting or ENTSOG "Advanced") and
`under_discussion` (proposed but not in an authoritative plan, for example TYNDP "under
consideration" or ENTSOG "Less-Advanced"). The register has no planning horizons; how projects
enter the model is [F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) (grid) and [F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors) (non-grid). The register is
consumed by [F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets), [F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors), [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-GG-03-REQ-01](gasgrid.md#f-gg-03-req-01--known-gas-infrastructure-projects), [F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route), [F-PP-07](../FEATURE-MAP.md#f-pp-07)
and [F-SF-07-REQ-01](synthetic-fuels.md#f-sf-07-req-01--existing-sf-plants-as-brownfield).

Every asset class has exactly one way into the model and every corridor exactly one source of
projects: grid projects enter as components, non-grid projects as rows of the corridor
register; a corridor that receives project components carries no project-derived capacity
bound, and a corridor served by an upstream PyPSA-Eur project list receives no register
project. The rule keeps a project from entering twice through two mechanisms.

**Acceptance criteria.**
1. One documented schema and preparation workflow serve all consuming domains. Each record has
   a stable identity, class, technology, location or endpoints, capacity with unit,
   commissioning year, source with edition, source status and normalized status; grid projects
   also carry their cost. [I]
2. Status is normalized to exactly `FID`, `planned` or `under_discussion`; the mapping from
   each source's statuses is documented and the source status is preserved. [I]
3. The project sources per asset class are the ones the feature domains name ([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year),
   [F-EG-05-REQ-02](electricitygrid.md#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans), [F-PP-07-REQ-01](powerplants.md#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects), [F-HY-09-REQ-01](hydropower.md#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps), [F-CC-02-REQ-01](co2-infrastructure.md#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list), [F-GG-03-REQ-01](gasgrid.md#f-gg-03-req-01--known-gas-infrastructure-projects),
   [F-H2-02-REQ-01](h2.md#f-h2-02-req-01--tyndp-hydrogen-projects-as-the-european-project-source)). Asset classes without a named project source (for example PV and wind
   parks, batteries, heat plants) are not bounded by the register; batteries outside Austria and
   Germany are bounded by the TYNDP corridor alone
   ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)). [I]
4. Conflicting records for the same project are a validation error. [T]
5. A project without a commissioning year fails the build before the solve, naming the
   project; a sourced override row in the AT project data supplies the year. [T]
6. A project commissioned at or before the base year is brownfield, not a project: it is
   excluded from the bounds and reported against the brownfield data of its domain. For a grid
   project the limit is the snapshot year of the pinned grid dataset instead of the base year;
   grid projects commissioned after the base year and at or before the snapshot year are listed
   for review. [T]
7. No corridor receives both a project component and a project-derived capacity bound, and no
   corridor receives projects from both the register and an upstream project list; a violation
   fails the build naming the corridor. [T]
8. Grid project locations are NUTS codes (NUTS 3 in Austria, NUTS 1 or finer in Germany, the
   country code elsewhere) or the node label of an island split, and resolve to one bus in every
   supported clustering; a location that resolves to no bus or to several fails the build naming
   the project. [T]

**Rationale and sources.** The list sits in SC and feeds the corridor register
(`corridors.csv`), with [F-EG-05](../FEATURE-MAP.md#f-eg-05) and [F-GG-03](../FEATURE-MAP.md#f-gg-03) as consumers. Its asset classes are power lines, gas
pipelines, hydropower, hydrogen pipelines, storage, LNG terminals, CO2 pipelines and nuclear.
The status model distinguishes FID, planned and under discussion. The one-path rule keeps
a project from entering both as a border bound and as a component, and keeps an NTC floor from
sitting next to project components; one mechanism per asset class and one source per corridor
prevent this, with the upstream `nep` list kept for Germany ([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)). CO2 pipeline data belong to CC (§4.20,
[F-CC-02-REQ-01](co2-infrastructure.md#f-cc-02-req-01--up-to-the-last-restricted-year-austrian-co2-pipelines-come-only-from-the-project-list)…03); the register only reserves the class.

**External dependencies and stakeholders.** ENTSO-E and ENTSOG (TYNDP), APG (NEP), Austrian
distribution system operators (VNEP), AGGM (LFiP, KNEP), E-Control (KNEP approval).

**Benefit / effort.** High: committed and candidate capacity stay distinct across domains.
High: shared register, source mappings and coordination with five domains.

### F-SC-06-REQ-02 — Grid projects in merged corridor assets

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SC-06](../FEATURE-MAP.md#f-sc-06); [F-EG-05](../FEATURE-MAP.md#f-eg-05); [F-GG-02](../FEATURE-MAP.md#f-gg-02); [F-GG-03](../FEATURE-MAP.md#f-gg-03); [F-EQ-06](../FEATURE-MAP.md#f-eq-06); PyPSA-Eur `transmission_projects` (`manual` list); `solving.options.post_discretization` |

**User story.** As an AGGM modeller, I want each grid project in the model with its own
capacity, cost and build year, so that results show which project is built and the regulated
grid plans are respected.

**Description.** Each grid project enters in every planning horizon at or after its
commissioning year, which is its `build_year`, in the asset of its bus pair and carrier.
Capacity counted as built (an FID project, or a planned project built in an earlier horizon) is
fixed in that asset; the remaining capacity of the planned projects is the upper bound of its
extendable part. The register reaches the solved network as a report table, so the capacity
built per project can be read from every solved network. Upstream offers no candidate AC lines, so an
AC project between buses without a line enters as a new fixed line, a planned project included. DC links and pipelines may open a new
corridor. Outside Austria and Germany the realisation
category of [F-OT-05-REQ-02](opentyndp.md#f-ot-05-req-02--realisation-categories-and-a-strictness-switch) decides
which electricity projects are fixed like FID projects; by default these are also the PCI / PMI
projects without FID. A planned project is extendable
between zero and its capacity, and the result is rounded to zero or full capacity per project. The rounding runs after the solve when the project rounding is enabled, followed by one more
solve, as for the hydrogen pipes of [F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions); a project not built in its commissioning horizon stays a candidate in every later
horizon. Up to the last restricted year of the sector ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5), grid projects
are the only way grid capacity grows: they are the known projects of the Austrian
methane grid freeze ([F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year)) and replace the percentage cap. A
repurposing project moves capacity from the source carrier to the target carrier. The grid
projects are consumed by [F-EG-05](../FEATURE-MAP.md#f-eg-05), [F-GG-03-REQ-01](gasgrid.md#f-gg-03-req-01--known-gas-infrastructure-projects) and [F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year).

All grid projects of every carrier are rows of the project register
([F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register)) and enter at compose,
where PyPSA-Eur builds the pipeline networks and after the clustering that would merge project
lines with existing ones. The upstream `nep` and `manual` lists stay on for the corridors
outside Austria; upstream projects with an Austrian endpoint are removed before they enter. The
upstream `tyndp2020` list is off, because the projects of the pinned TYNDP edition replace it
([F-OT-05-REQ-01](opentyndp.md#f-ot-05-req-01--tyndp-storage-and-transmission-projects-outside-austria-and-germany)). No upstream list adds a project touching Austria ([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year)).

At the pinned SHA transmission expansion was capped by the
interim `v1.25` line volume limit; the 2026-10 merge replaced it by `vopt`
because fixed limits compound per horizon, so transmission expansion is unbounded until [F-SC-06](../FEATURE-MAP.md#f-sc-06)
is implemented.

**Acceptance criteria.**
1. Each grid project has its identity, capacity, cost and `build_year` equal to its
   commissioning year in the solved network; from that year on its capacity is in the asset of
   its bus pair and carrier, and the capacity built per project is readable from the solved
   network. [T]
2. An FID project, or one fixed by its realisation category, is fixed capacity of its asset from
   its commissioning year; the optimizer has no build/no-build or capacity choice. [T]
3. The remaining capacity of a planned project is the upper bound of the extendable part of its
   asset, except for an AC project between buses without a line (criterion 9); when the project rounding is enabled, the result is rounded to zero or full capacity
   per project and the network is solved again. Enabling the project rounding together with the
   upstream unit rounding (`solving.options.post_discretization`) in iterative solves fails before
   the solve, naming both settings. A project not built, or built only in part, in
   its commissioning horizon remains a candidate for the rest in every later horizon. [T]
4. An `under_discussion` project is treated as planned when the sector includes
   `under_discussion` projects ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 5); otherwise it is absent. [T]
5. Up to the last restricted year of the sector, no grid capacity is added except through
   projects; after it, expansion at the technology cost of the cost file is possible in
   addition. [T]
6. A repurposing project counts toward the target carrier's asset and removes the capacity it
   converts from the source carrier's asset: for a hydrogen pipeline, the hydrogen capacity divided by
   the retrofit ratio ([F-GG-08-REQ-02](gasgrid.md#f-gg-08-req-02--hydrogen-repurposing-coupled-to-methane-capacity)). [T]
7. The project register serves every grid carrier and its projects enter at compose; an upstream
   project with an Austrian endpoint is removed and reported; a project that enters twice fails
   the build naming it. [T] [I]
8. A pipeline project has the length of its node pair ([F-GG-10-REQ-02](gasgrid.md#f-gg-10-req-02--one-length-per-node-pair-for-every-pipeline)). A
   project with a published plan cost carries that cost as its total, independent of the
   length; a project without one costs the per-km cost of its class (new build or repurposing)
   times that length. [T]
9. An FID or planned AC project between two buses without an existing line is a new non-extendable
   line with its capacity and the reactance of its line type and length. [T]
10. While grid projects are enabled, a base grid holding lines or links tagged as under
    construction fails the build naming them. [T]

**Rationale and sources.** Grid projects differ in cost and route, so each keeps its identity
and cost; they share one asset per bus pair because parallel assets between the same buses make
the solve harder and an extendable AC line at zero capacity distorts the flows of its parallel
lines (owner decisions on PR #283, 2026-12-23). Upstream offers no new AC candidate lines for the
same reason; a line with known capacity has no such effect. A planned AC project without a line is
therefore fixed: leaving it out would distort the grid only because the model cannot offer a new
extendable line (owner decision on PR #285, 2026-12-28). The project rounding has its own
setting, because the upstream unit rounding rounds whole assets and would fix merged corridor
assets before the projects are rounded. OSM records what was built by its snapshot, so grid projects up to that year are
already in the base grid; an entity under construction in the archive could be an FID project a
second time. Zero-or-full rounding mirrors how a line or pipeline is built. The 25 % line-volume
cap is an interim measure; the project register is the only bound on transmission expansion up to the last restricted year, and afterwards expansion is free at the technology cost. PyPSA-AT
extends the existing upstream mechanism instead of building a second one and lets it carry gas,
hydrogen and CO2 pipeline projects as well; PyPSA-Eur's `transmission_projects` handles status
filter, `build_year` and fixed-versus-extendable capacity for lines and links (v2026.09.0,
retrieved 2026-10-23), but builds pipelines in the sector phase, hence the second injection
point.

**Depends on.** [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register).

**Benefit / effort.** High: grid build-out follows the plans; today transmission expansion is
unbounded. High: compose-time pipelines for three carriers on top of upstream, with one project
table and component creation per carrier; discretization exists upstream.

### F-SC-06-REQ-03 — Non-grid projects as technology corridors

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SC-06](../FEATURE-MAP.md#f-sc-06); [F-SC-02](../FEATURE-MAP.md#f-sc-02); [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor); [F-SC-07-REQ-01](#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective); [F-PP-07](../FEATURE-MAP.md#f-pp-07); [F-OT-01](../FEATURE-MAP.md#f-ot-01); [F-HY-04](../FEATURE-MAP.md#f-hy-04); [F-SF-07](../FEATURE-MAP.md#f-sf-07); [F-H2-05](../FEATURE-MAP.md#f-h2-05) |

**User story.** As an AGGM modeller, I want non-grid projects aggregated into realizable
build-out corridors per technology and location, so that the optimizer chooses a cost-optimal
ramp-up inside what is realizable without pretending to pick named projects.

**Description.** Non-grid projects are aggregated by technology and applicable location into
`additions` rows of the corridor register ([F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register); [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 2): the
rows bound the capacity added since the base year, so an existing asset that reaches its end of
life never forces a rebuild, and capacity not built stays available later. A project counts
toward every planning horizon at or after its commissioning year, summed per planning horizon
(the power-plant year buckets of the configuration end at the base year). FID capacity enters as non-extendable vintages created by one
generic SC step and needs no lower-bound row: the vintage is the floor. Planned capacity raises
only the upper bound and describes the largest realizable ramp-up. After the last restricted year
of the sector, the upper bound no longer applies. Austrian storage hydro and underground gas storage have no
last restricted year: their corridors apply in every horizon ([F-GG-06-REQ-01](gasgrid.md#f-gg-06-req-01--fixed-storage-working-volumes-at-the-right-node)); nuclear follows PP's rule ([F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-HY-09-REQ-01](hydropower.md#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)). Corridors use the technology cost of the
cost file; there is no location-dependent
cost for non-grid projects. The corridors are consumed by [F-PP-07](../FEATURE-MAP.md#f-pp-07), [F-HY-04](../FEATURE-MAP.md#f-hy-04), [F-SF-07-REQ-01](synthetic-fuels.md#f-sf-07-req-01--existing-sf-plants-as-brownfield) and
[F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route).

**Acceptance criteria.**
1. Non-grid project capacity is aggregated by technology and applicable location into
   `additions` upper-bound rows of the register; a project counts toward every horizon at or
   after its commissioning year; projects are summed per planning horizon, which is their year
   bucket, because the power-plant year buckets of the configuration end at the base year. [T]
2. FID capacity enters as non-extendable vintages: one generic SC step at compose time creates,
   for every FID non-grid project, a copy of the technology's extendable component at the
   project's location (bus, carrier, efficiency and technical attributes) with the project
   capacity, `build_year` equal to the commissioning year, no capital cost in the objective ([F-SC-07-REQ-01](#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective); the
   reported cost includes it, [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets)) and
   no extendability, in the first horizon at or after commissioning; a project without such a
   template component fails the build naming the project. No lower-bound row is written for FID
   capacity; the vintages appear in the pre-solve report of [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints) criterion 6. The
   optimizer has no build/no-build or capacity choice for FID capacity. [T]
3. Planned capacity raises only the upper bound; the optimized result does not identify which
   named projects are built. [T]
4. `under_discussion` capacity is treated as planned (upper bound only) when the sector
   includes `under_discussion` projects (criterion 5); otherwise it is absent. [T]
5. Per-sector configuration enables or disables project-list-derived bounds and decides
   whether `under_discussion` projects are included. The last restricted year is a
   configuration value: a horizon is restricted when its year is lower than or equal to it and
   unrestricted when its year is higher; the value need not be a planning horizon.
   Electricity, methane and hydrogen share one key, default 2040; CO2 has its own key, default
   2035. Hydrogen has two exceptions in restricted horizons: retrofits of methane pipelines from the
   retrofit start year, and new-build candidates along an existing corridor
   ([F-H2-07-REQ-03](h2.md#f-h2-07-req-03--new-hydrogen-connections-only-after-the-last-restricted-year)). FID vintages are added when commissioned even when the bounds are disabled.
   The bounds are disabled for Austrian electrolysis, which expands freely ([F-H2-05-REQ-01](h2.md#f-h2-05-req-01--electrolysis-siting-free-in-austria-with-the-1-gw-floor-banded-in-europe)). Nuclear,
   Austrian storage hydro and underground gas storage have no last restricted year. [T]
6. A technology without projects is unbounded by the register ([F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 4),
   except nuclear, which does not expand without a project in any horizon ([F-PP-07](../FEATURE-MAP.md#f-pp-07)). [T]
7. Nuclear capacity follows [F-PP-07-REQ-01](powerplants.md#f-pp-07-req-01--nuclear-capacity-comes-only-from-the-existing-fleet-and-researched-projects) alone: projects are fixed additions and no planned
   project raises an upper bound; no technology is bounded twice
   ([F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point) criterion 4). [T]

**Rationale and sources.** A planned project in the lower bound would force a build; only FID
capacity is committed. The default of 2040 keeps 2030 and 2035 project-bounded, matching
projects that are known ten years ahead. Nuclear stays project-bound in every horizon. The
`additions` basis answers how an end-of-life asset interacts with a project bound: a `total`
bound computed from projects would let the optimizer rebuild retired capacity as if it were a
project, an `additions` bound does not. One generic vintage step keeps the one-path rule of
[F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) testable, where today only hydro adds vintages (`add_ror_vintages`).

**Depends on.** [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register); [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register).

**Benefit / effort.** High: Austrian build-out in early horizons stays inside what is realizable.
Medium: aggregation into the register and the generic vintage step.

### F-SC-07-REQ-01 — Existing capacity carries no capital cost in the objective

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-SC-07](../FEATURE-MAP.md#f-sc-07); [F-SC-02](../FEATURE-MAP.md#f-sc-02); [F-HY-01-REQ-03](hydropower.md#f-hy-01-req-03--electric-side-sizing-convention); [F-EQ-06](../FEATURE-MAP.md#f-eq-06); [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets) |

**User story.** As an AGGM modeller, I want the objective value of a planning horizon to
contain only the costs the scenario can influence, so that cost comparisons between scenarios
and horizons are not dominated by the annuities of assets built decades ago.

**Description.** Several brownfield components are
modelled as extendable with the existing capacity as lower bound (hydro stores, turbines and
pumps, run-of-river vintages, and any other asset whose growth a corridor bounds). PyPSA
charges the capital cost on the whole optimised capacity, so the existing capacity pays an
annuity in every horizon although it is sunk. The target: existing capacity enters each horizon without capital
cost (for example as a separate non-extendable component or as a vintage with zero capital
cost), only additions pay their annuity, and the reported system cost separates sunk from new.
The rule is generic for every brownfield component the AT layer makes extendable; hydro is the
largest case ([F-HY-01-REQ-03](hydropower.md#f-hy-01-req-03--electric-side-sizing-convention)). Fixed operation and maintenance cost of existing
assets stays where the cost files put it.

**Acceptance criteria.**
1. For every extendable component with a positive lower bound in a horizon, the capital cost
   charged in the objective applies to the capacity above that lower bound only; a test on a
   small network with one existing and one new unit shows the objective difference equals the
   new unit's annuity. [T]
2. On a solved run the sum of capital cost × existing capacity of hydro, run-of-river and
   every other brownfield class is reported next to the objective, and the capital cost of existing capacity inside the
   objective is zero. [M]
3. Every other extendable brownfield class (gas pipelines, gas and hydrogen storage, and any
   further class the AT layer makes extendable) is checked on a solved run for an annuity on
   existing capacity, and the result is reported per class. [M]

**Rationale and sources.** The rule is generalised here from the
hydro case and is implemented before cost comparisons between scenarios are published.

**Depends on.** [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) (bounds through the register); [F-HY-01-REQ-02](hydropower.md#f-hy-01-req-02--three-plant-classes-with-explicit-components) (hydro
components).

**External dependencies and stakeholders.** PyPSA (objective construction).

**Benefit / effort.** High: sunk annuities dominate the Austrian system cost and the objective.
Medium: one brownfield convention applied to the hydro components and the vintages, plus a
reporting line.

### F-SC-08-REQ-01 — The solved network carries its commit and input tables

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SC-08](../FEATURE-MAP.md#f-sc-08); [F-DA-05-REQ-01](data.md#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files); [F-TC-06-REQ-01](technology-costs.md#f-tc-06-req-01--the-base-cost-dataset-is-pinned-to-an-exact-version); [F-PF-01-REQ-02](performance.md#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration); [F-MC-01](../FEATURE-MAP.md#f-mc-01); `rules/pypsa-at/solve.smk` (`REPORT_TABLES`); `mods/utils.py:attach_resources_to_network_meta` |

**User story.** As an AGGM modeller, I want every solved network to name the code it was
produced with and to carry the AT input tables its reports read, so that the statistics store and
the evaluations can be built from an archived network without the source code or the
`resources/` folder, and every result is traceable to a commit.

**Description.** Before solving, an AT step writes into `n.meta` the pypsa-at git commit, the
repository URL, a dirty flag (uncommitted changes in tracked files) and the AT input tables that
reports read: the statistics store ([F-WF-16](../FEATURE-MAP.md#f-wf-16)), the evaluations and the IAMC export
([F-MC-01](../FEATURE-MAP.md#f-mc-01)), including the cost inputs TC names ([F-TC-06-REQ-01](technology-costs.md#f-tc-06-req-01--the-base-cost-dataset-is-pinned-to-an-exact-version) criterion 2) and the result
licence ([F-DA-09-REQ-03](data.md#f-da-09-req-03--every-result-states-its-licence)). Tables that only tests read stay out: tests are part of the source
code and read them from the `resources/` folder of the run, and every table makes the archived
network larger. The data provenance (registry hash) is DA's ([F-DA-05-REQ-01](data.md#f-da-05-req-01--every-result-carries-a-hash-of-the-registry-files)), the run
metadata and the statistics store manifest are WF's.

**Acceptance criteria.**
1. Every solved network carries the pypsa-at git commit, the repository URL and the dirty flag
   in `n.meta`, written before the solve. [T]
2. A run from a working tree with uncommitted changes in tracked files sets the dirty flag; a
   clean tree does not. [T]
3. Every AT input table that the statistics store, the evaluations or the IAMC export read is in
   `n.meta`; an evaluation reads one table from the solved network without the `resources/`
   folder. [T]
4. `n.meta` carries no AT input table that only tests read. [T]
5. A failed provenance step fails the solve rule; no network is written without its commit. [T]

**Rationale and sources.** Results are cited by commit ([F-EQ-10-REQ-02](engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)); the benchmark
record, the IAMC export and the statistics store read the commit from the network. Archived
networks in the NetCDF store are evaluated without the source code ([F-WF-16](../FEATURE-MAP.md#f-wf-16)); tests run from
the source tree, where `resources/` exists.

**Benefit / effort.** Low: traceability of results without effect on them. Low: one step next to
the existing table attachment.

### F-SC-09-REQ-01 — A diagnostic slack is available and off by default

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] [I] | [F-SC-09](../FEATURE-MAP.md#f-sc-09), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-VC-08-REQ-01](validation-calibration.md#f-vc-08-req-01--nothing-expands-in-austria-in-the-base-year), [F-VC-08-REQ-02](validation-calibration.md#f-vc-08-req-02--a-counterfactual-run-decides-whether-the-base-year-rule-outside-austria-stays), [F-WF-02-REQ-01](workflow.md#f-wf-02-req-01--one-enable-toggle-per-feature) |

**User story.** As an AGGM modeller, I want to switch on a slack when a configuration turns
infeasible, so that I see which carrier is missing where and when.

**Description.** With the switch on, every model region has one supply generator at a prohibitive
marginal cost (configuration value, default 10,000 €/MWh) for electricity, heat, methane and
hydrogen, in every horizon. The switch is off by default, the base year and every weather year included: a fleet that cannot
meet demand makes the run infeasible, and the cause is corrected in the calibration. Slack is a
tool to find the cause, never part of a result. The fallback slack of the effort-sharing balance
([F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)) is a different term and stays.

**Acceptance criteria.**
1. With the default configuration no network contains a slack generator. [T]
2. With the switch on, a test network whose fleet cannot meet demand solves, and the run reports the
   slack per carrier, region and snapshot. [T]
3. A run in which slack is used is marked as diagnostic in the run report and in the solved
   network's metadata. [T]
4. The field descriptions of the pydantic model of this `mods` block say in plain words what the
   slack is, that a run using it is no result, and that missing supply is a calibration error; the
   generated configuration schema shows them. [I]

**Rationale and sources.** An infeasible solve names no cause; a slack shows carrier, place and
time of the gap.

**Benefit / effort.** Medium: shortens the search for the cause of an infeasible run. Low: one
generator per region and carrier, one switch and a report.

## Relevant related domains and requirements

| Item | Owner | SC role |
|---|---|---|
| Hook H3 for constraint registration; the `enable` toggles of the feeding features (the toggle selects inputs with `branch()` and the code reads the same key); the extra-functionality script as a solve input; the solver-licence resource | WF §7 ([F-WF-02](../FEATURE-MAP.md#f-wf-02), [F-WF-02-REQ-02](workflow.md#f-wf-02-req-02--a-toggle-switches-the-graph-and-the-code-together), [F-WF-04](../FEATURE-MAP.md#f-wf-04), [F-WF-04-REQ-01](workflow.md#f-wf-04-req-01--network-changes-at-the-latest-possible-hook), [F-WF-07-REQ-01](workflow.md#f-wf-07-req-01--rules-declare-all-at-code-they-load), [F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)) | entry point [F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point) |
| Only the myopic solve is supported; a configuration with another foresight fails before any job starts | WF §7 ([F-WF-04-REQ-01](workflow.md#f-wf-04-req-01--network-changes-at-the-latest-possible-hook) criterion 3) | none |
| TYNDP interconnector projects at Austrian borders and the APG / DSO domestic projects; NTC flow limits; last restricted year of the electricity sector (key shared with the gas grid) | EG §4.2 ([F-EG-05-REQ-01](electricitygrid.md#f-eg-05-req-01--tyndp-interconnector-projects-as-components-by-commissioning-year), [F-EG-05-REQ-02](electricitygrid.md#f-eg-05-req-02--austrian-domestic-grid-projects-from-the-apg-and-dso-network-development-plans), [F-EG-06-REQ-01](electricitygrid.md#f-eg-06-req-01--one-border-limit-the-ntc-flow-limit-per-zone-pair-direction-and-snapshot), [F-EG-12-REQ-01](electricitygrid.md#f-eg-12-req-01--brownfield-plus-projects-up-to-the-last-restricted-year-free-expansion-after)) | grid projects of the register, one component each by commissioning year ([F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets)); corridors between non-Austrian zones keep the upstream PyPSA-Eur project lists; NTC flow limits are directed snapshot-scope rows `A->B` with `accessor=transmission` and `bus_carrier=AC`, one per border and direction ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3); no capacity floor exists next to the components |
| Gas pipeline, storage and LNG projects; the frozen methane grid; flow bounds of gas corridors; the storage filling obligation | GG §4.10 ([F-GG-02-REQ-01](gasgrid.md#f-gg-02-req-01--frozen-methane-grid-up-to-the-last-restricted-year), [F-GG-03-REQ-01](gasgrid.md#f-gg-03-req-01--known-gas-infrastructure-projects), [F-GG-05-REQ-01](gasgrid.md#f-gg-05-req-01--gas-supply-split-by-source-and-route), [F-GG-14-REQ-01](gasgrid.md#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve)) | pipeline projects are grid projects, storage and LNG projects are corridors; projects are the known additions to the frozen methane grid; a flow bound of a gas corridor, where GG sets one, is a directed row ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3); the filling obligation is date-specific and outside the register |
| Hydro corridors and hydro projects | HY §4.4 ([F-HY-03-REQ-01](hydropower.md#f-hy-03-req-01--hydro-corridors-outside-austria-from-pemmdb-per-horizon), [F-HY-09-REQ-01](hydropower.md#f-hy-09-req-01--austrian-storage-hydro-fixed-volumes-project-bound-turbines-and-pumps)) | hydro corridors are `capacity` rows and their writer produces the register format ([F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 1, no transitional reader); hydro projects are non-grid projects |
| Hydrogen pipelines, storage, electrolysers and Austrian electrolysis projects; flow bounds of hydrogen corridors | H2 §4.11 ([F-H2-02-REQ-01](h2.md#f-h2-02-req-01--tyndp-hydrogen-projects-as-the-european-project-source), [F-H2-05-REQ-01](h2.md#f-h2-05-req-01--electrolysis-siting-free-in-austria-with-the-1-gw-floor-banded-in-europe)) | pipelines are grid projects; storage and electrolysers are non-grid; Austrian electrolysis projects are FID vintages of the generic SC step ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors) criterion 2); a flow bound of a hydrogen corridor, where H2 sets one, is a directed row ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3) |
| Per-technology heat production bounds | HT §4.7 ([F-HT-10-REQ-01](heat.md#f-ht-10-req-01--an-upper-bound-on-annual-production-per-heat-technology-region-and-horizon)) | `supply` rows of the register at horizon scope with the heat carrier as `bus_carrier` and the region as location prefix |
| Nuclear expands only from the project register, in every horizon | PP §4.5 ([F-PP-07](../FEATURE-MAP.md#f-pp-07)) | register rows of nuclear projects ([F-SC-06-REQ-03](#f-sc-06-req-03--non-grid-projects-as-technology-corridors)) |
| E-fuel and CCU plants; regional potentials | SF §4.13 ([F-SF-07-REQ-01](synthetic-fuels.md#f-sf-07-req-01--existing-sf-plants-as-brownfield), [F-SF-07-REQ-02](synthetic-fuels.md#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity)) | non-grid projects; regional potentials use the corridor register |
| Buildout values for biomass conversion technologies | BM §4.12 ([F-BM-06-REQ-02](biomass.md#f-bm-06-req-02--bm-supplies-buildout-values-to-the-corridor-register)) | values of the corridor register |
| National effort-sharing budgets; cross-border CO2 pipeline flow | CA §4.14 ([F-CA-01-REQ-03](carbon-accounting.md#f-ca-01-req-03--carbon-features-are-toggleable-and-work-across-resolutions), [F-CA-01-REQ-05](carbon-accounting.md#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit)) | budgets are registered through the SC entry point; a bounded cross-border CO2 flow is a directed row with the CO2 carrier as `bus_carrier` ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3) |
| Regulatory targets and their quantities; the register of laws, distinct from SC's bounds register | RG §4.15 ([F-RG-07-REQ-01](regulatory-constraints.md#f-rg-07-req-01--one-register-lists-every-relevant-provision-with-its-source), [F-RG-08-REQ-04](regulatory-constraints.md#f-rg-08-req-04--a-target-applies-from-the-first-horizon-at-or-after-its-legal-year)) | common registration and bounds behaviour; legal targets are not interpolated between their years |
| PEMMDB bands | OT §4.17 ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) | PEMMDB bands become rows of the register |
| Root causes of negative loads in the sub-national splitting heuristics | SP §4.1 ([F-SP-06](../FEATURE-MAP.md#f-sp-06)), IN §4.8 ([F-IN-03](../FEATURE-MAP.md#f-in-03)) | no-negative-load check [F-SC-05-REQ-01](#f-sc-05-req-01--no-negative-loads) |
| Project costs and technology costs of free expansion; the base-year rule; the brownfield cost convention | TC §4.16 ([F-TC-01-REQ-03](technology-costs.md#f-tc-01-req-03--projects-carry-their-own-cost-the-cost-file-is-the-flagged-fallback), [F-TC-07-REQ-01](technology-costs.md#f-tc-07-req-01--technology-costs-are-global), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-10-REQ-02](technology-costs.md#f-tc-10-req-02--one-cost-convention-for-existing-and-new-assets)) | mechanism of the brownfield convention ([F-SC-07-REQ-01](#f-sc-07-req-01--existing-capacity-carries-no-capital-cost-in-the-objective)) |
| Base-year ceiling outside Austria and Germany: the upper TYNDP corridor of the first TYNDP year | TC §4.16 ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)); OT §4.17 supplies the corridor ([F-OT-01-REQ-01](opentyndp.md#f-ot-01-req-01--capacity-corridor-per-country-technology-and-horizon)) | applies the ceiling as a register row ([F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 3) |
| A common terrain model for the cost of free grid expansion of all carriers, electricity included, after the last restricted year; CO2 and hydrogen keep their carrier-specific terrain and detour factors ([F-CC-05-REQ-02](co2-infrastructure.md#f-cc-05-req-02--co2-pipeline-costs-carry-a-terrain-factor), [F-H2-07-REQ-02](h2.md#f-h2-07-req-02--new-pipeline-costs-carry-the-terrain-of-their-route)) | TC §4.16 (candidate) | none |
| Solver benchmarks, the judgement of the solve status, the solver per run type and crossover; IIS analysis beyond the solver is a PF non-goal | PF §10 ([F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-01-REQ-01](performance.md#f-pf-01-req-01--every-solve-writes-a-benchmark-record), [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-PF-03-REQ-01](performance.md#f-pf-03-req-01--solved-means-optimal)…03, [F-PF-04](../FEATURE-MAP.md#f-pf-04), [F-PF-04-REQ-01](performance.md#f-pf-04-req-01--solver-per-run-type)) | none |
| Single source of truth for constraint registration; the CI check that no PyPSA-AT constraint is left without shadow prices; the terms of use ask published results to cite the commit | EQ §11 ([F-EQ-06-REQ-01](engineering.md#f-eq-06-req-01--one-implementation-per-shared-rule), [F-EQ-21-REQ-01](engineering.md#f-eq-21-req-01--every-pypsa-at-constraint-has-its-shadow-prices-in-the-network), [F-EQ-10-REQ-02](engineering.md#f-eq-10-req-02--the-documentation-says-what-pypsa-at-can-and-cannot-do)) | SC owns the constraints and their duals ([F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point) criterion 5); the solved network's inputs, git SHA and dirty flag are [F-SC-08-REQ-01](#f-sc-08-req-01--the-solved-network-carries-its-commit-and-input-tables) |

## Non-goals

- **Solver configuration and solver-status handling.** Reason: solver selection, options and
  solver-status handling are provided upstream.
- **Upstream DAG internals and cluster (SLURM) scheduling.** Reason: they belong to §7.4; the
  solver-licence resource is workflow concurrency and belongs to WF ([F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)).
- **Cost and potential overrides through the register, and the `adjustments` feature in
  PyPSA-AT runs.** Reason: costs come from the cost files (TC), bounds from the register.
- **Project identity for non-grid projects.** Reason: the optimizer never selects named non-grid
  projects; corridors describe the realizable build-out.
- **A general infeasibility pre-check.** Reason: only the static conflicts of [F-SC-02-REQ-02](#f-sc-02-req-02--bounds-applied-through-attributes-or-named-constraints)
  criterion 4 are checked before solving.
- **Bounds that vary within a planning horizon** (a storage level by calendar date, an hourly
  profile) in the MVP. Reason: the register holds one value per horizon; such bounds stay named
  constraints of their feature ([F-GG-14-REQ-01](gasgrid.md#f-gg-14-req-01--storage-filling-obligations-and-strategic-reserve), [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) criterion 8).
- **A second bound file for corridors.** Reason: directed bounds are rows of the one register
  ([F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) criterion 3).
- **Gross flow per direction on a bidirectional branch.** Reason: the register bounds net flow,
  which is linear; a gross bound would need split links or integer variables.

## Known shortcomings

- **Asset classes without a project source are not bounded by the register.** PV and wind
  parks, batteries, heat plants and every other class without a named project source
  ([F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) criterion 3) can grow in early horizons beyond what is realizable, bounded
  only by corridors and potentials of their domains. A named project source per class removes
  it; the neighbours' plans are a candidate.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Infeasibility diagnostics: a failed solve names the AT constraints involved | [F-PF-01](../FEATURE-MAP.md#f-pf-01) | SC / PF |
| Network development plans and gas grid plans of Austria's neighbours as further project sources | SC domain | SC / PP |
| Whole-project decisions for planned pipeline projects: a corridor-consistent rule for the zero-or-full rounding of [F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) criterion 3, so that no corridor loses a link that did not make the cut | H2 domain | SC |
| A `snapshots` filter column of the register for bounds that hold on a subset of snapshots (a date, a season), which would bring the GG filling obligation into the register once a second consumer needs it | — | SC |
| `storage_level` for `StorageUnit` once PyPSA exposes the state of charge through the statistics expressions | [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) | SC |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| PyPSA 1.3.0, statistics expressions accessor `n.optimize.expressions` (`pypsa/optimization/expressions.py`) | [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) | 2026-10-30 |
| PyPSA-Eur v2026.09.0, `transmission_projects` (`tyndp2020`, `nep` and `manual` lists) | [F-SC-06-REQ-02](#f-sc-06-req-02--grid-projects-in-merged-corridor-assets) | 2026-10-23 |
| PyPSA-DE extra functionality (`scripts/pypsa-de/additional_functionality.py`, `add_capacity_limits`, `limits_capacity_*`, `limits_volume_*`) | [F-SC-01-REQ-01](#f-sc-01-req-01--single-austrian-constraint-entry-point), [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register), [F-SC-02-REQ-03](#f-sc-02-req-03--constraint-expressions-from-the-statistics-accessor) | — |
| ENTSO-E TYNDP projects | [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) | — |
| APG Netzentwicklungsplan (NEP); Austrian distribution system operators' network development plans (VNEP) | [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) | — |
| AGGM LFiP and KNEP (KNEP approved by E-Control); ENTSOG TYNDP | [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) | — |
| Hydropower operator publications and UVP / permitting notices (list compiled by HY) | [F-SC-06-REQ-01](#f-sc-06-req-01--shared-infrastructure-project-register) | 2026-10-22 |
| PEMMDB 2024 ([F-OT-01](../FEATURE-MAP.md#f-ot-01)) and E-Control ([F-HY-04](../FEATURE-MAP.md#f-hy-04)) as calibration references of base-year rows | [F-SC-02-REQ-01](#f-sc-02-req-01--one-corridor-register) | — |
