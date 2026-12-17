# §10.4 Performance and solvability

## Requirements index

| ID | Description |
|---|---|
| [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record) | Every solve writes one benchmark record per planning horizon, into the solved network and into a small file next to the results. |
| [F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration) | The record identifies the run: git hash reference, run label, timestamps and the key configuration attributes as they took effect, including the total number of regions. |
| [F-PF-01-REQ-03](#f-pf-01-req-03--the-record-names-solver-and-machine) | The record names the solver, its version and effective settings, the configured and the actually used threads, and the machine (CPU model, cores, memory). |
| [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size) | The record holds solver time, solve-step wall time, peak memory and the size of the optimisation problem. |
| [F-PF-01-REQ-05](#f-pf-01-req-05--multi-pass-solves-are-recorded-per-pass-and-summed) | Solves with several passes (post-discretization, iterations) are recorded per pass and summed per horizon. |
| [F-PF-01-REQ-06](#f-pf-01-req-06--failed-solves-leave-a-record) | A solve that fails or hits a solver limit still leaves a record with its status and the time until failure; a kill by the operating system is not covered. |
| [F-PF-01-REQ-07](#f-pf-01-req-07--the-record-is-machine-readable-and-collectable) | The record has a versioned, tool-independent schema an external collector can read without opening a network. |
| [F-PF-01-REQ-08](#f-pf-01-req-08--whole-run-time-per-scenario) | Each run reports the time and peak memory of all its rules, downloads included, summed per scenario. |
| [F-PF-02-REQ-01](#f-pf-02-req-01--country-scope-sensitivity) | After the MVP, a one-time analysis: the sensitivity runs of [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) are run one country group at a time at 3H and report the time and memory saved. |
| [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal) | A horizon counts as solved only with an optimal status; the raw solver status and linopy's status are recorded; every AT solver profile (HiGHS and Gurobi) reports optimal for a solve that converged as configured. |
| [F-PF-03-REQ-02](#f-pf-03-req-02--non-optimal-horizons-are-flagged) | A horizon with a solution but without an optimal status is flagged in the record and the validation report; the run continues. |
| [F-PF-03-REQ-03](#f-pf-03-req-03--no-solution-fails-the-run) | A horizon without a solution fails the run; no solved network is written for it. |
| [F-PF-03-REQ-04](#f-pf-03-req-04--numerical-quality-per-horizon) | The record holds the largest tolerance violation and the primal–dual gap of each horizon. |
| [F-PF-04-REQ-01](#f-pf-04-req-01--solver-per-run-type) | The default and CI runs solve with HiGHS; the run helper picks Gurobi for runs finer than 24 h; the workflow itself refuses no combination. |

## Introduction

Every validation check and every scenario result depends on model runs the team can afford and
trust. This domain answers four questions for each run: how long did it take, how much memory did
it need, did either change against earlier runs, and was the solve good enough to report from?

The domain covers what every model run records about its own solve (time, memory, size, solver,
machine, configuration, status), when a solve counts as good enough to report from, which solver
runs which kind of run, and how crossover and post-discretization runs are recorded. The MVP focus
is a complete benchmark record of every model run that a central collector can pick up.
Sensitivity tracking follows after the MVP. PyPSA-AT ends at the benchmark record; the collector
lives outside PyPSA-AT, and collecting records across runs is outside this specification.

The solve step logs solver output, a memory time series and a Snakemake benchmark file per horizon,
each in its own format and place. The solved network carries the merged configuration and the AT
input tables, but no time, memory, problem size, solver version, status or git hash. When the solver
ends without confirming that its solution of the optimisation problem is optimal (for example HiGHS'
`unknown` status or a time limit), the solve is accepted silently as long as a solution can be
parsed, and a solve without a solution only logs a warning. The status concerns the quality of the
solution, not the speed of the machine. No benchmark is collected across runs.

## Non-functional Requirements

### F-PF-01-REQ-01 — Every solve writes a benchmark record

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-WF-12](../FEATURE-MAP.md#f-wf-12) |

**User story.** As an AGGM modeller, I want every solved network to carry the benchmark of its own
solve, so that I can compare runs without searching log files on the server.

**Description.** For every planning horizon the solve step writes one benchmark record. The record
is stored in the solved network's metadata and, with the same content, as a small machine-readable
file next to the results of the run. The file lets a collector read many runs without opening
networks; the network keeps the record with the result it describes. Figures the workflow engine
measures only after the solve job has ended are added to the file, not to the network.

**Acceptance criteria.**
1. Every solved network of a run carries a benchmark record for its planning horizon in its
   metadata. [T]
2. The result folder of every run holds one benchmark file per planning horizon with the same
   record content as the network, plus the job figures of [F-PF-01-REQ-08](#f-pf-01-req-08--whole-run-time-per-scenario). [T]
3. The record is written for every resolution, every solver and every run, including CI and
   manual runs. [T]

**Rationale and sources.** The record sits in the solved network and in a side file, so that
every model run can be benchmarked in one central place. The Snakemake benchmark file is written after the job ends (Snakemake *Rules*), so the solve step
cannot copy it into the network. `n.meta` is saved on export (PyPSA 1.4.0).

**Depends on.** [F-SC-08](../FEATURE-MAP.md#f-sc-08) (git hash and dirty flag in the network).

**External dependencies and stakeholders.** SC (provenance in `n.meta`, [F-SC-08](../FEATURE-MAP.md#f-sc-08)), WF (effective
configuration in the result folder, [F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)).

**Benefit / effort.** Low: one record per horizon replaces three log formats; results do not
change. Medium: the solve step measures time and memory itself and writes two outputs.

### F-PF-01-REQ-02 — The record identifies the run and its configuration

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-SC-08](../FEATURE-MAP.md#f-sc-08), [F-WF-09](../FEATURE-MAP.md#f-wf-09), [F-WF-12](../FEATURE-MAP.md#f-wf-12), [F-SP-01](../FEATURE-MAP.md#f-sp-01), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-TC-11](../FEATURE-MAP.md#f-tc-11) |

**User story.** As an AGGM modeller, I want each benchmark to name the code and the configuration
it ran with, so that I can reproduce the run and compare only runs that are comparable.

**Description.** The record names the run (prefix, scenario name, planning horizon), refers to the
git hash and dirty flag of [F-SC-08](../FEATURE-MAP.md#f-sc-08) (provenance in the solved network), holds the start and end time
of the solve, and lists the configuration attributes that drive solve performance, each as it took
effect in the solve, not as configured. Edits made by the run helper are covered because the record
reads the effective configuration.

**Acceptance criteria.**
1. The record holds run prefix, scenario name, planning horizon, and the git hash and dirty flag
   of [F-SC-08](../FEATURE-MAP.md#f-sc-08). [T]
2. The record holds the start and end time of the solve step in UTC, so that runs on different
   machines and across daylight-saving changes compare directly. [T]
3. The record holds spatial clustering (Austrian and German resolution), number of modelled
   countries, total number of regions of the network (Austrian, German and all other European
   regions together), temporal resolution (averaging or number of segments), foresight, weather
   year and the state of the AT feature toggles. [T]
4. The record holds whether random cost noise was active and its seed, whether crossover was
   active, whether post-discretization was active, and the number of passes the solve ran with
   (single pass, iterations, post-discretization). [T]
5. Every attribute of criteria 3 and 4 is the value that took effect in the solve, derived from
   the combination of configuration keys that decides it; the configured keys themselves are not
   part of the record. [T]

**Rationale and sources.** The record needs the git hash and the run configuration with at least
spatial clustering, temporal resolution and key features. Configuration edits of the run helper
are not traceable by the git hash alone; the run overlay stored with the results ([F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay))
and the effective configuration in `n.meta` ([F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)) cover them. Upstream
`solve_network.py` applies post-discretization only in iterative mode, so the configured value
can differ from the effective one (code on `main` @ `f737c058d`). The record shows only the
effective state, so upstream configuration quirks do not leak into the benchmarks; the total
number of regions is a hardware-free size indicator next to the problem size.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record); [F-SC-08](../FEATURE-MAP.md#f-sc-08).

**External dependencies and stakeholders.** SC (git hash), WF (overlay, [F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay)), TC (noise,
[F-TC-11](../FEATURE-MAP.md#f-tc-11)).

**Benefit / effort.** Low: benchmarks become comparable by configuration; results do not
change. Low: the effective configuration is already in the network.

### F-PF-01-REQ-03 — The record names solver and machine

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-04](../FEATURE-MAP.md#f-pf-04) |

**User story.** As an AGGM modeller, I want each benchmark to name the solver and the machine it
ran on, so that a change in solve time can be traced to a solver update, a setting or the
hardware.

**Description.** The record holds the solver name, the solver version, the effective solver
settings, the configured number of threads, the number of threads the solver actually used, and the
machine: host name, CPU model, number of physical and logical cores, and installed memory.

**Acceptance criteria.**
1. The record holds solver name and solver version as reported by the installed solver. [T]
2. The record holds the effective solver settings, including tolerances, algorithm, crossover and
   seed. [T]
3. The record holds the configured number of solver threads and the number of threads the solver
   reports it used. [T]
4. The record holds host name, CPU model, physical and logical core count and installed memory of
   the machine that ran the solve. [T]

**Rationale and sources.** The record needs threads, solver name, solver version and CPU
information. The configuration may leave threads open while the solver licence allows fewer, so
the threads actually used are recorded, not only the configured value. Solver selection and
options are upstream; PF records them. Gurobi's `Work` is deterministic only on the same hardware
with the same settings (Gurobi *Model attributes*), so the machine is recorded for any
comparison.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**Benefit / effort.** Low: separates solver and hardware effects; results do not change. Low:
the solver and the operating system report the values.

### F-PF-01-REQ-04 — The record holds time, memory and problem size

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-WF-10](../FEATURE-MAP.md#f-wf-10) |

**User story.** As an AGGM modeller, I want to know per horizon how long the solver took, how much
memory the solve needed and how large the problem was, so that I can plan production runs and see
when a change makes the model larger or slower.

**Description.** The record holds the solver time reported by the solver, the wall time of the solve
step from network load to export, the peak memory of the solve step with the sampling interval used
to measure it, the number of variables, constraints and nonzeros of the optimisation problem, and
the solver's iteration counts.

**Acceptance criteria.**
1. The record holds the solver time as reported by the solver and the wall time of the solve
   step. [T]
2. The record holds the peak resident memory of the solve step and the sampling interval of that
   measurement; the interval equals the configured memory-logging frequency. [T]
3. The record holds the number of variables, constraints and nonzeros of the problem passed to the
   solver. [T]
4. The record holds the barrier and simplex iteration counts the solver reports. [T]

**Rationale and sources.** The record needs solver time, peak memory and the size of the linear
programme (LP), i.e. the optimisation problem. LP size combined with clustering and resolution is
a hardware-free indicator. linopy 0.10.1 `SolverReport` holds runtime and iteration counts.
Snakemake samples memory every 30 s after the first seconds (Snakemake 9.27.1 source), so a short
peak can be missed; the interval is part of the record.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** WF (resource sizing from measured peaks,
[F-WF-10-REQ-02](workflow.md#f-wf-10-req-02--resources-sized-for-supported-machines)).

**Benefit / effort.** Low: plans resources and shows growth of the problem; results do not
change. Low: linopy reports time and size, and the solve step samples memory.

### F-PF-01-REQ-05 — Multi-pass solves are recorded per pass and summed

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-H2-06](../FEATURE-MAP.md#f-h2-06), [F-GG-08](../FEATURE-MAP.md#f-gg-08) |

**User story.** As an AGGM modeller, I want the time of a horizon solved in several passes to be
reported as one total and each pass to stay traceable, so that runs with and without
post-discretization compare on the same footing.

**Description.** When a horizon is solved in more than one pass (transmission iterations,
post-discretization, the whole-pipe retrofit re-solve of [F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions)), the record keeps solver
time, wall time, peak memory, problem size and status of every pass, and reports the sum of the
times and the maximum of the memory over all passes as the value of the horizon.

**Acceptance criteria.**
1. For a horizon solved in N passes, the record holds N pass entries, each with the content of
   [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size) and [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal). [T]
2. The horizon's solver time and wall time equal the sum over its passes; its peak memory equals
   the maximum over its passes. [T]

**Rationale and sources.** Post-discretization is supported in the MVP. The time to optimality of
each iteration is kept, and the reported value per year is the sum over all iterations.

**Depends on.** [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size).

**External dependencies and stakeholders.** H2 (whole-pipe retrofit re-solve, [F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions)
crit. 5), GG.

**Benefit / effort.** Low: makes the post-discretization overhead visible; results do not
change. Low: the per-pass figures come from the same record.

### F-PF-01-REQ-06 — Failed solves leave a record

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-03](../FEATURE-MAP.md#f-pf-03) |

**User story.** As an AGGM modeller, I want a solve that fails or hits a solver limit to leave a
benchmark, so that failures show up in the benchmark history instead of disappearing.

**Description.** A solve that ends without a solved network while the solve step is still in control
(solver error, infeasibility, a horizon without solution, a solver time limit) still leaves a
benchmark file with the run identity, the solver and machine, the status reached and the time and
peak memory until the failure. No network is written, so the file is the only record. A process
killed from outside, for example for lack of memory or at the declared job runtime, ends without a chance to write; no
record is promised for it.

**Acceptance criteria.**
1. An infeasible test network leaves a benchmark file with an infeasible status and the time until
   failure. [T]
2. A solve stopped by a time limit leaves a benchmark file with a time-limit status. [T]

**Rationale and sources.** A process killed for lack of memory exits without writing; the kill is
visible in the pipeline log, so the benchmark file is not needed for it.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** WF (the failing rule is reported, [F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)
crit. 2).

**Benefit / effort.** Low: failures become part of the benchmark history; results do not
change. Low: the solve step writes the file before it raises.

### F-PF-01-REQ-07 — The record is machine-readable and collectable

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-PF-01](../FEATURE-MAP.md#f-pf-01) |

**User story.** As an AGGM modeller, I want every benchmark in one fixed, documented format, so
that a collector outside the repository can gather all runs into one table without parsing logs.

**Description.** The record follows one schema with a version number, documented in the repository.
Every field has a name, a unit and a meaning. The side file is a plain format one row per horizon
(or per pass) that common tools read without a tracking service. Adding a field raises the schema
version; renaming or removing one is a breaking change listed in the changelog.

**Acceptance criteria.**
1. The schema of the record is documented with field name, unit and meaning, and carries a
   version number that is part of every record. [I]
2. A test validates a record written by a solve against the documented schema. [T]
3. The side file can be read with pandas without custom parsing and without opening a network. [T]
4. Benchmark files of two runs with the same schema version concatenate into one table with
   identical columns. [T]

**Rationale and sources.** The record goes into the network and into a side file; the collector
and its upload are AGGM-internal. Metrics need a better way of tracking than log files: the Open
Energy Benchmark keeps its results as one CSV table with solver, version, status, runtime, memory,
host and timestamp; run trackers such as MLflow or DVC couple the record to a service or to git. A
plain versioned table stays tool-independent; a tracker can still read it.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** The AGGM-internal collector outside PyPSA-AT.

**Benefit / effort.** Low: the collector stays simple; results do not change. Low: one schema
file and a validation test.

### F-PF-01-REQ-08 — Whole-run time per scenario

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-WF-06](../FEATURE-MAP.md#f-wf-06), [F-WF-10](../FEATURE-MAP.md#f-wf-10) |

**User story.** As an AGGM modeller, I want to know how long a whole run took, downloads and build
rules included, so that I can plan the pipeline slot and see where time goes outside the solver.

**Description.** At the end of a run, the benchmark files of all rules of each scenario are summed
into a whole-run figure: total wall time, total CPU time, the highest peak memory of any rule, and
the share of the retrieve, build, compose, solve and output (statistics store and validation report) phases. The figure is added to the
benchmark file of the run.

**Acceptance criteria.**
1. Every rule of `all_at` writes a workflow benchmark file. [T]
2. After a run, the benchmark file of each scenario holds the summed wall time and CPU time of all
   its rules and the highest peak memory of any rule. [T]
3. The whole-run figure states the time per workflow phase (retrieve, build, compose, solve,
   output). [T]

**Rationale and sources.** Solve time is wanted in total, per network, per scenario and for
downloads. Snakemake `benchmark:` directive (columns `s`, `max_rss`, `cpu_time`).

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** WF (`all_at`, [F-WF-06-REQ-01](workflow.md#f-wf-06-req-01--all_at-is-the-one-default-target)).

**Benefit / effort.** Low: shows where run time goes outside the solver; results do not
change. Medium: benchmark directives on every AT rule of `all_at` and the per-phase sums.

### F-PF-03-REQ-01 — Solved means optimal

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] | [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-VC-06](../FEATURE-MAP.md#f-vc-06) |

**User story.** As an AGGM stakeholder, I want every reported result to come from an optimal solve,
so that I can trust the numbers I present.

**Description.** A planning horizon counts as solved only when the solver reports an optimal status
within its configured tolerances. linopy maps several solver outcomes (optimal, suboptimal,
imprecise, limits, and an unknown status whose solution parses) to the same `ok`; the record
therefore keeps the solver's own status, linopy's status and linopy's termination condition, and the
solved flag is derived from the solver's own status. Every AT solver profile reports optimal for
a solve that converged as configured, so an unknown or suboptimal status points to a real numerical
problem. For HiGHS, this needs the profile to check optimality after the solve with the same
tolerance that the interior-point solver stops at. Gurobi already meets it: its barrier reports
optimal once it reaches its convergence tolerance, also without crossover.

**Acceptance criteria.**
1. The record holds the solver's own model status, linopy's status and linopy's termination
   condition for every horizon and pass. [T]
2. The record holds a solved flag that is true only for an optimal solver status. [T]
3. Every AT HiGHS solver profile, HiPO included, sets the tolerance of HiGHS' final optimality check equal to the
   interior-point stopping tolerance it configures. [T]
4. The CI network, solved with each AT HiGHS profile without crossover, reports an optimal solver
   status. [T]
5. A regular run solved with the AT Gurobi profile without crossover reports an optimal solver
   status for every horizon. [M]

**Rationale and sources.** HiGHS may reduce an IPM "optimal" to "unknown" when relative tolerance
measures fail (HiGHS *KKT conditions*); linopy 0.10.1 parses such a solution and reports `ok`
(`safe_get_solution`). On `main` the HiGHS profile inherited from upstream stops the
interior-point solver at a relative gap of `1e-4` (`ipm_optimality_tolerance`) with crossover off,
while HiGHS' final check keeps its default of `1e-7` (`kkt_tolerance`, HiGHS *Options*), so a converged solve can be relabelled
from optimal to unknown. The mismatch, not the
model, causes the unknown status, so the AT profile aligns the tolerances. Gurobi has no such
second check. CI cannot cover Gurobi because it has no
licence, so criterion 5 is a measurement. The requirement covers both solvers. Solver-status
handling itself is upstream; PF requires what is recorded and how it is judged.

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** VC (numerical accuracy, [F-VC-06](../FEATURE-MAP.md#f-vc-06), §9.5); WF (AT solver
profiles in `config.at.yaml`).

**Benefit / effort.** High: no result is reported from a non-optimal solve without notice. Low:
one tolerance in the HiGHS profile and the status fields of the record.

### F-PF-03-REQ-02 — Non-optimal horizons are flagged

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-WF-06](../FEATURE-MAP.md#f-wf-06), §7.5 |

**User story.** As an AGGM modeller, I want a horizon with a non-optimal solution to be visibly
flagged without stopping the run, so that development runs finish and nobody mistakes the result
for an optimal one.

**Description.** A horizon with a solution but without an optimal status is solved further and
exported; the record and the AT validation report of §7.5 flag it with the solver status, and the
run log warns.

**Acceptance criteria.**
1. A horizon with a parsable solution and a non-optimal status is exported and the run
   continues. [T]
2. The validation report of the run lists every horizon whose solved flag is false, with its solver
   status. [T]
3. The run log carries a warning naming the horizon and the solver status. [T]

**Depends on.** [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal).

**External dependencies and stakeholders.** WF (AT validation report, [F-WF-06](../FEATURE-MAP.md#f-wf-06), §7.5).

**Benefit / effort.** Medium: a non-optimal horizon is visible in the validation report before its
results are used. Low: a warning and one list in the validation report.

### F-PF-03-REQ-03 — No solution fails the run

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-PF-01-REQ-06](#f-pf-01-req-06--failed-solves-leave-a-record) |

**User story.** As an AGGM modeller, I want a horizon without a solution to stop the run, so that
no network without a solution is ever exported or carried into the next horizon.

**Description.** When the solver returns no solution for a horizon (error, abort, unknown status
without a parsable solution, infeasible or unbounded), the solve step fails, writes no solved
network, and leaves the benchmark file of [F-PF-01-REQ-06](#f-pf-01-req-06--failed-solves-leave-a-record). Because status handling is upstream, the
check is either contributed upstream or kept as a marked AT block.

**Acceptance criteria.**
1. A solve that returns no solution for a horizon ends with a failed job and writes no solved
   network for that horizon. [T]
2. No later horizon of a myopic run starts after a horizon without solution. [T]

**Rationale and sources.** Upstream `solve_network.py` raises for infeasibility and the `warning`
status, but logs only a warning for `unknown`, `error` and `aborted`; PyPSA assigns a solution only
for status `ok` (PyPSA 1.4.0), so such a network would be exported without a solution (code on
`main` @ `f737c058d`).

**Depends on.** [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal).

**External dependencies and stakeholders.** EQ (marked upstream edits, [F-EQ-08](../FEATURE-MAP.md#f-eq-08)).

**Benefit / effort.** High: no unsolved network is exported or carried into the next horizon.
Low: one status check in a marked block.

### F-PF-03-REQ-04 — Numerical quality per horizon

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-VC-06](../FEATURE-MAP.md#f-vc-06) |

**User story.** As an AGGM modeller, I want each horizon's record to show how accurately the
solver met its tolerances, so that numerical problems are tracked like time and memory.

**Description.** The record holds the largest primal and dual infeasibility (absolute and relative
where the solver reports both) and the relative primal–dual objective gap of the final solution.
Whether the spread of node sizes harms accuracy is decided by VC ([F-VC-06](../FEATURE-MAP.md#f-vc-06)); PF provides the figures.

**Acceptance criteria.**
1. The record holds the largest primal infeasibility, the largest dual infeasibility and the
   relative primal–dual objective gap of every horizon and pass, for HiGHS and Gurobi. [T]
2. Each value states whether it is absolute or relative. [T]

**Rationale and sources.** HiGHS reports absolute and relative measures in `HighsInfo` (HiGHS *KKT
conditions*); Gurobi barrier stops when the relative gap, feasibility and complementarity fall
below `BarConvTol` (Gurobi *Parameters*).

**Depends on.** [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** VC ([F-VC-06](../FEATURE-MAP.md#f-vc-06)).

**Benefit / effort.** Medium: makes the numerical-accuracy check of VC possible. Low: the
solvers report the values.

## Functional Requirements

### F-PF-02-REQ-01 — Country-scope sensitivity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | SHOULD | [M] | [F-PF-02](../FEATURE-MAP.md#f-pf-02), [F-SP-08](../FEATURE-MAP.md#f-sp-08), [F-SN-01](../FEATURE-MAP.md#f-sn-01), F-VC-* |

**User story.** As an AGGM modeller, I want to know how much solve time and memory each country
group costs, so that the team can weigh a smaller country scope against its effect on the
Austrian results.

**Description.** This is a one-time analysis after the MVP, not something every solve reports:
regular runs only write their benchmark records. The sensitivity runs that [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) requires
before a country leaves the default scope are run one country group at a time at 3H, each against
the full-scope run of the same configuration. Which Austrian results are compared and the
decision to change the default scope stay with SP ([F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)); VC owns the
tolerance: a group may leave when Austrian capacity per technology, Austrian net imports per
carrier and Austrian system cost stay within 5 % of the full-scope run in every horizon, on
AT35DE5, with a small absolute floor (such as 0.1 GW and 0.1 TWh) against solver noise. PF adds
the cost side: the time and memory each group saves, taken from the benchmark records. A general
parameter screening is a candidate.

**Acceptance criteria.**
1. For each tested country group, the 3H runs of the full and the reduced scope of
   [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) criterion 2 each have a benchmark record. [M]
2. The sensitivity report of [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis) lists per group the solver time, wall time and peak
   memory saved per horizon, taken from the two benchmark records. [M]

**Rationale and sources.** The feature starts with the country groups of
[F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis). No country leaves the default scope before the analysis; the order in which
groups are tested is left to the implementer. There is no overlap with SP: SP owns the comparison
and the scope decision, PF the cost figures.

**Depends on.** [F-SP-08-REQ-01](spatial-temporal-resolution.md#f-sp-08-req-01--reduced-country-scope-with-boundary-entries); [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record).

**External dependencies and stakeholders.** SP (comparison and scope decision, [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)), VC
(tolerance, [F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)), SN (baseline, [F-SN-01](../FEATURE-MAP.md#f-sn-01)).

**Benefit / effort.** Low: shows the solve time and memory a smaller country scope saves; the
scope decision and its effect on results stay with SP. Medium: the figures come from the
benchmark records of the SP sensitivity runs, but organising the comparison may exceed two
person-days.

### F-PF-04-REQ-01 — Solver per run type

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] | [F-PF-04](../FEATURE-MAP.md#f-pf-04), [F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-WF-09](../FEATURE-MAP.md#f-wf-09), [F-WF-10](../FEATURE-MAP.md#f-wf-10), [F-WF-13](../FEATURE-MAP.md#f-wf-13) |

**User story.** As an AGGM modeller, I want the pipeline to use a solver that is known to solve a
run in time, so that the one Gurobi licence goes where an open solver is too slow, while I can
still choose HiGHS for any run I am willing to wait for.

**Description.** The committed default and the CI configuration solve with HiGHS. The run helper of
the pipeline (`configure_run.py`, [F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay)) selects Gurobi for every run with a mean time step
below 24 h (`1460seg`, 3H, 1H) and refuses HiGHS for such a run. The workflow itself
accepts any combination of solver and resolution: a user who runs the workflow directly may solve a
fine run with HiGHS. The AT configuration also holds a profile for HiPO, the newer interior-point
solver of HiGHS, as an option. How many Gurobi solves run at once is the licence limit of [F-WF-13](../FEATURE-MAP.md#f-wf-13).

**Acceptance criteria.**
1. The committed default configuration and the CI configuration solve with HiGHS. [T]
2. The run helper refuses HiGHS for a run with a mean time step below 24 h. [T]
3. The workflow builds and solves a run with HiGHS at any resolution without a check that stops
   it. [T]

**Rationale and sources.** HiGHS solves coarse runs, Gurobi productive high-resolution runs; runs
with a mean time step of 24 h and coarser stay on HiGHS. The rule is enforced only in the run
helper, not by a check in the workflow, because users may choose to wait days for a HiGHS run. The
run helper already refuses HiGHS below 24 h (`scripts/pypsa-at/configure_run.py` on `main`). Solver
options themselves are upstream. Gurobi single-use licence: one concurrent solve (Gurobi
*Pricing*).

**External dependencies and stakeholders.** WF (licence limit, [F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves); run helper,
[F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay); regular runs, [F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)), SP (resolutions, [F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles)).

**Benefit / effort.** Low: the solver choice does not change optimal results. Low: the rule
exists in the run helper.

## Relevant related domains and requirements

| Item | Owner | PF role |
|---|---|---|
| Random cost noise against degeneracy (`noisy_costs`) and its once-per-asset rule | TC §4.16 ([F-TC-11-REQ-01](technology-costs.md#f-tc-11-req-01--marginal-cost-noise-is-applied-once-per-asset)) | Records whether it was active and its seed ([F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration)) and relies on it; there is no separate degeneracy check |
| CI runtime | EQ §11 ([F-EQ-02](../FEATURE-MAP.md#f-eq-02)) | The CI run writes a record, but no timing is checked there |
| Marked upstream edits | EQ §11 ([F-EQ-08](../FEATURE-MAP.md#f-eq-08)) | Used by [F-PF-03-REQ-03](#f-pf-03-req-03--no-solution-fails-the-run) |
| Git hash and dirty flag in `n.meta` | SC §4.18 ([F-SC-08](../FEATURE-MAP.md#f-sc-08)) | The record refers to them ([F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration)) |
| Solver selection, options and status handling | upstream (SC §4.18) | Records and judges the status ([F-PF-03](../FEATURE-MAP.md#f-pf-03)) |
| Myopic solve as the only supported solve | SC §4.18 | None |
| Regular runs that carry the benchmarks | WF §6, §7 ([F-WF-10-REQ-01](workflow.md#f-wf-10-req-01--regular-runs-on-main)) | Every run writes the record ([F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record)) |
| Resource sizing from measured peaks | WF §6, §7 ([F-WF-10-REQ-02](workflow.md#f-wf-10-req-02--resources-sized-for-supported-machines): declared `mem_mb` and `runtime` of the solve) | Provides the measured peaks ([F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size)) |
| Licence limit for concurrent Gurobi solves | WF §6, §7 ([F-WF-13-REQ-01](workflow.md#f-wf-13-req-01--solver-licences-limit-concurrent-solves)) | [F-PF-04-REQ-01](#f-pf-04-req-01--solver-per-run-type) points to it |
| Run helper and its overlay | WF §6, §7 ([F-WF-09-REQ-01](workflow.md#f-wf-09-req-01--run-helper-writes-a-separate-overlay)) | Read by [F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration); solver rule of [F-PF-04-REQ-01](#f-pf-04-req-01--solver-per-run-type) |
| Effective configuration in the result folder | WF §6, §7 ([F-WF-12-REQ-03](workflow.md#f-wf-12-req-03--a-result-folder-keeps-its-effective-configuration)) | Read by [F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration) |
| AT validation report that lists non-optimal horizons | WF §7.5 ([F-WF-06](../FEATURE-MAP.md#f-wf-06)) | Supplies the flag ([F-PF-03-REQ-02](#f-pf-03-req-02--non-optimal-horizons-are-flagged)) |
| Resolutions and their roles | SP §4.1 ([F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles)) | Solver per run type ([F-PF-04-REQ-01](#f-pf-04-req-01--solver-per-run-type)) |
| Benchmarks in the network and the solve-time budget | PF (SP points here) | [F-PF-01](../FEATURE-MAP.md#f-pf-01); there is no fixed 3H budget, slowdown alerts outside PyPSA-AT replace it |
| Reduced country scope: the country-scope comparison, the scope decision and the tests that candidate country groups can be removed | SP §4.1 ([F-SP-08-REQ-01](spatial-temporal-resolution.md#f-sp-08-req-01--reduced-country-scope-with-boundary-entries), [F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)) | Adds the time and memory saved ([F-PF-02-REQ-01](#f-pf-02-req-01--country-scope-sensitivity)) |
| Node sizes and the numerical accuracy of the linear programme (LP) | VC §9.5 ([F-VC-06](../FEATURE-MAP.md#f-vc-06)) | Fed by [F-PF-03-REQ-04](#f-pf-03-req-04--numerical-quality-per-horizon) |
| Tolerances of the country-scope comparison (5 % on AT35DE5 in every horizon) | VC §9 ([F-VC-05-REQ-05](validation-calibration.md#f-vc-05-req-05--the-tolerance-of-every-sector-check-is-fixed-before-results-are-examined)); the comparison itself SP ([F-SP-08-REQ-02](spatial-temporal-resolution.md#f-sp-08-req-02--default-scope-changes-only-after-the-sensitivity-analysis)) | None |
| Pinned datasets that keep benchmarks comparable | DA §5 ([F-DA-06-REQ-01](data.md#f-da-06-req-01--production-configurations-are-pinned)) | None |
| Whole-pipe retrofit re-solve | H2 §4.11 ([F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions) crit. 5), GG §4.10 | Records its extra time ([F-PF-01-REQ-05](#f-pf-01-req-05--multi-pass-solves-are-recorded-per-pass-and-summed)) |
| Whether post-discretization runs: `solving.options.skip_iterations` decides, it runs when iterations are on; `post_discretization.enable` stays `true` and has no effect while iterations are off | H2 §4.11 ([F-H2-06-REQ-01](h2.md#f-h2-06-req-01--whole-pipe-retrofit-decisions)), GG §4.10 | Records the effective state ([F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration)) |
| Iteration budgets of coupling runs | MC §4.19 | Each coupled solve writes a record like any other run |

## Non-goals

- **IIS and infeasibility analysis beyond what the solver provides.** The irreducible infeasible
  subset (IIS) is a smallest set of constraints and bounds that cannot hold together; removing any
  one of them makes the rest feasible. Reason: the solver's IIS explains an infeasible model
  sufficiently; users analyse it.
- **A pre-solve degeneracy check.** Reason: the random cost noise of TC handles degeneracy.
- **Exporting the optimisation problem for agent review.** Reason: not pursued.
- **Absolute solve-time checks in pytest.** Reason: solve time depends on the hardware; slowdowns
  are detected outside PyPSA-AT on a fixed machine.
- **Fixed time or memory budgets per resolution.** Reason: slowdown alerts outside PyPSA-AT
  replace them.
- **Collecting, uploading, viewing and alerting on benchmarks across runs.** Reason: PyPSA-AT
  ends at the benchmark record; the collector is specified with the AGGM-internal pipeline.
- **A crossover-overhead measurement on a small model.** Reason: crossover time does not carry
  over reliably from a small model to production resolution; runs with crossover are recorded
  with crossover active ([F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration)), which shows their time.
- **A requirement for the crossover switch itself.** Reason: switching crossover on and off is
  upstream solver configuration.
- **Choosing the production resolution or country scope.** Reason: SP decides ([F-SP-04](../FEATURE-MAP.md#f-sp-04), [F-SP-08](../FEATURE-MAP.md#f-sp-08));
  PF measures.

## Known shortcomings

- **A sweep takes days and has no time limit.** With one licence, solves run one after the other.
  Four horizons of one 3H run needed about 43 hours of solver time, so the six default horizons
  need an estimated 65 hours; `1460seg` needs about 60 % less, roughly 26 hours, so the 12 scenarios of the MVP sweep ([F-SN-08-REQ-01](scenarios.md#f-sn-08-req-01--mvp-sweep-of-four-weather-years-and-three-clusterings)) take at least
  13 days and regular runs wait meanwhile. Sweeps therefore run at `1460seg`
  ([F-SP-04-REQ-01](spatial-temporal-resolution.md#f-sp-04-req-01--temporal-resolutions-and-their-roles)), and their results carry its deviations. More licences or a faster formulation
  remove it.
- **No record for a solve killed from outside.** A solve killed for lack of memory or at the
  declared job runtime leaves no benchmark file, so such failures are missing from the benchmark history and show only
  in the pipeline log ([F-PF-01-REQ-06](#f-pf-01-req-06--failed-solves-leave-a-record)). A record written by a process outside the solve step
  would remove it.
- **Peak memory is sampled.** The solve step logs memory at the configured frequency, so a
  short peak between two samples is missed and the recorded peak can be too low
  ([F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size)). A finer memory-logging interval narrows the gap.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| More efficient problem formulation (fewer variables and constraints for the same result, better use of linopy) | — | PF |
| General parameter screening beyond the country scope: Morris screening on the 365H default over a parameter set chosen at implementation, with a ranking per country, sector and technology as output | [F-PF-02](../FEATURE-MAP.md#f-pf-02) intent | PF, after the MVP |
| Run-to-run determinism: same configuration and seed on the same machine give the same objective within a tolerance; objective drift between regular runs is [F-EQ-17-REQ-01](engineering.md#f-eq-17-req-01--pinned-objectives-reveal-result-changes-and-drift) | §10.2 | PF |
| Solver-reported deterministic effort (Gurobi `Work`) in the record for comparisons on the same machine | Gurobi *Model attributes* | PF |
| TZ-HiGHS, the HiGHS fork of TransitionZero, as open solver (https://github.com/transition-zero/TZ-HiGHS) | pypsa-at branch `chore/tz-highs-benchmark` | PF |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| Snakemake documentation, *Rules* (`benchmark:` directive: columns `s`, `h:m:s`, `max_rss`, `max_vms`, `max_uss`, `max_pss`, `io_in`, `io_out`, `mean_load`, `cpu_time`; `--benchmark-extended`; `.jsonl` output; resources are not checked at run time and are ignored in local execution when no limits are given), https://snakemake.readthedocs.io/en/stable/snakefiles/rules.html | [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record), [F-PF-01-REQ-08](#f-pf-01-req-08--whole-run-time-per-scenario), [F-WF-10-REQ-02](workflow.md#f-wf-10-req-02--resources-sized-for-supported-machines) | 2026-11-18 |
| Snakemake 9.27.1 source, `snakemake/benchmark.py` (process tree sampled every 0.5 s at first, then every 30 s) | [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size) | 2026-11-18 |
| HiGHS documentation, *Enums* (`HighsModelStatus`, `kUnknown`), https://ergo-code.github.io/HiGHS/dev/structures/enums/ | [F-PF-03](../FEATURE-MAP.md#f-pf-03) | 2026-11-18 |
| HiGHS documentation, *KKT conditions* (an IPM "optimal" solution may be reduced to "unknown" when relative measures fail; absolute and relative measures in `HighsInfo`), https://ergo-code.github.io/HiGHS/dev/guide/kkt | [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal), [F-PF-03-REQ-04](#f-pf-03-req-04--numerical-quality-per-horizon) | 2026-11-18 |
| HiGHS documentation, *Solvers* (`run_crossover` off/choose/on; `ipm`, `ipx`, `hipo`, `pdlp`), https://ergo-code.github.io/HiGHS/dev/solvers/ | [F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration), [F-PF-04](../FEATURE-MAP.md#f-pf-04) | 2026-11-18 |
| HiGHS documentation, *Options* (`kkt_tolerance`: if changed from its default 1e-7, used for all feasibility and optimality measures; `ipm_optimality_tolerance`), https://ergo-code.github.io/HiGHS/dev/options/definitions/ | [F-PF-03-REQ-01](#f-pf-03-req-01--solved-means-optimal) | 2026-11-19 |
| Gurobi reference, *Status codes* (OPTIMAL 2, SUBOPTIMAL 13, NUMERIC 12, …), https://docs.gurobi.com/projects/optimizer/en/current/reference/numericcodes/statuscodes.html | [F-PF-03](../FEATURE-MAP.md#f-pf-03) | 2026-11-18 |
| Gurobi reference, *Parameters* (`Crossover` default −1, 0 returns the interior solution; `BarConvTol`), https://docs.gurobi.com/projects/optimizer/en/current/reference/parameters.html | [F-PF-01-REQ-02](#f-pf-01-req-02--the-record-identifies-the-run-and-its-configuration), [F-PF-03-REQ-04](#f-pf-03-req-04--numerical-quality-per-horizon) | 2026-11-18 |
| Gurobi reference, *Model attributes* (`Runtime` wall clock; `Work` deterministic only on the same hardware with the same settings; `BarIterCount`), https://docs.gurobi.com/projects/optimizer/en/current/reference/attributes/model.html | [F-PF-01-REQ-03](#f-pf-01-req-03--the-record-names-solver-and-machine), [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size) | 2026-11-18 |
| Gurobi, *Pricing* (single-use licence: one concurrent solve on one machine; floating licences limited by tokens), https://www.gurobi.com/pricing/ | [F-PF-04-REQ-01](#f-pf-04-req-01--solver-per-run-type) boundary ([F-WF-13](../FEATURE-MAP.md#f-wf-13)) | 2026-11-18 |
| linopy 0.10.1 source, `linopy/constants.py`, `linopy/solvers.py` (`ok` covers optimal, suboptimal, imprecise and limit terminations; an `unknown` status becomes `ok` when the solution parses; `legacy_status` keeps the solver's own status; `SolverReport` with runtime and iteration counts) | [F-PF-03](../FEATURE-MAP.md#f-pf-03), [F-PF-01-REQ-04](#f-pf-01-req-04--the-record-holds-time-memory-and-problem-size) | 2026-11-18 |
| PyPSA 1.4.0 source, `pypsa/networks.py`, `pypsa/network/io.py` (`n.meta` is saved on export as a JSON netCDF attribute); `pypsa/optimization/optimize.py` (solution assigned only for status `ok`) | [F-PF-01-REQ-01](#f-pf-01-req-01--every-solve-writes-a-benchmark-record), [F-PF-03-REQ-03](#f-pf-03-req-03--no-solution-fails-the-run) | 2026-11-18 |
| PyPSA-Eur documentation, *Configuration*, section `solving` (`noisy_costs`, `skip_iterations`, `post_discretization`, `mem_mb`, `runtime`, `memory_logging_frequency`, `store_model`, `seed`), https://pypsa-eur.readthedocs.io/en/latest/configuration/ | [F-PF-01](../FEATURE-MAP.md#f-pf-01), [F-PF-04](../FEATURE-MAP.md#f-pf-04) | 2026-11-18 |
| Open Energy Benchmark (Open Energy Transition), result table `results/benchmark_results.csv` (solver, version, status, termination condition, runtime, memory, objective, duality gap, hostname, run id, timestamp, machine type), https://github.com/open-energy-transition/solver-benchmark | [F-PF-01-REQ-07](#f-pf-01-req-07--the-record-is-machine-readable-and-collectable) | 2026-11-18 |
| Antonini, Krishna, Lerede, *The State of Solvers for Energy Planning*, Zenodo, 2026-05-28, https://zenodo.org/records/20429905 (abstract only) | [F-PF-04](../FEATURE-MAP.md#f-pf-04) | 2026-11-18 |
| MLflow documentation, *Tracking*, https://mlflow.org/docs/latest/ml/tracking/ | [F-PF-01-REQ-07](#f-pf-01-req-07--the-record-is-machine-readable-and-collectable) (tool-independent format) | 2026-11-18 |
| DVC documentation, *Experiment management*, https://doc.dvc.org/user-guide/experiment-management | [F-PF-01-REQ-07](#f-pf-01-req-07--the-record-is-machine-readable-and-collectable) (tool-independent format) | 2026-11-18 |
