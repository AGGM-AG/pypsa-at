# Set the Slurm Resources of a Run

The workflow runs on VSC-5 (`zen3_0512`) through the Snakemake profile
`~/.config/snakemake/slurm/config.yaml`. Every job asks Slurm for the memory
(`mem_mb`) and run time (`runtime`) of its rule. A request that is too small
kills the job (`oom-kill` in `logs/slurm/*.out`); one that is too large blocks
cores and memory that nobody uses. This page says where the requests are set,
how they were sized, and which peaks the finished workflows measured.

## Where the requests are set

| What | Where | Why there |
|---|---|---|
| Memory of single rules | `set-resources` in `~/.config/snakemake/slurm/config.yaml` | rule names come from PyPSA-Eur and PyPSA-AT, whose rule files stay untouched |
| Memory of all other rules | `default-resources` in the same profile (2000 MB) | |
| Memory and time of the solve | `solving.mem_mb`, `solving.runtime` in `config/config.design-principles.yaml` | `solve_network_at` reads them from the config; the value depends on the run set |

> [!WARNING]
> Do not pass `--set-resources` on the command line. It replaces the whole
> `set-resources` block of the profile instead of adding to it, so every rule
> listed there falls back to its rule-file value.

The profile is outside the repository and is shared with
`pypsa-industry-sensitivities`. Snakemake ignores rule names a workflow does not
define, so the entries of both workflows sit side by side, grouped by comments.

Start a run with the profile and the config files only:

```bash
PIXI_FROZEN=true pixi run snakemake -call all_at \
  --profile ~/.config/snakemake/slurm/config.yaml \
  --configfile config/config.design-principles.yaml config/config.design-principles-sensitivities.yaml \
  --rerun-incomplete
```

## How the requests are sized

- **Request = measured peak + 30-60 %.** The peak is `max_rss` of the rule's
  benchmark file (see [Benchmarks](#benchmarks)). Without a benchmark, the peak
  comes from `seff <jobid>` after the job, or from loading the rule's largest
  input by hand.
- **Rules with several processes** (dask, multiprocessing) sum `max_rss` over
  all processes and count shared memory more than once. Their real peak is
  lower: `build_energy_totals` shows 20.4 GB and runs with 10000 MB.
- **The solve** gets 160000 MB and 8 h. No design-principle solve has a
  benchmark yet; comparable 6h runs of `pypsa-industry-sensitivities` peaked at
  102 GB (biomass, 1.4-1.7 h per horizon) and 137.5 GB (wind, 2.6-4.8 h per
  horizon). An infeasible solve adds at most 30 min of IIS search (`IIS_TIME_LIMIT` in
  `mods/carbon_accounting/infeasibility.py`). Lower both values once the first
  solves have finished.
- **`restart-times: 1`** resubmits a failed job once with the same request. It
  catches failed downloads, not too small memory.

## Current requests

Rules that set their own value in the profile (MB). All other rules use their
rule-file value or the 2000 MB default.

| Rule | Request | Peak | Note |
|---|---|---|---|
| `solve_network_at` | 160000 | not measured | config, 8 h |
| `compose_network_at` | 32000 | not measured | |
| `validate_pypsa_at` | 32000 | not measured | |
| `build_solar_thermal_profiles` | 20000 | 16.0 GB | summed over dask workers |
| `build_industrial_production_per_country` | 16000 | 16.4 GB | summed over processes |
| `export_evaluation_pypsa_at` | 16000 | not measured | 120 min |
| `build_renewable_profiles` | 6000 | 4.5 GB | |
| `cluster_electricity_demand` | 6000 | not measured | OOM at 3000 |
| `build_eurostat_balances` | 4000 | 2.5 GB | |
| `build_biomass_potentials` | 4000 | not measured | OOM at 2000 |
| `build_co2_totals` | 3000 | not measured | OOM at 1000 |
| `build_transformation_output_coke` | 3000 | not measured | OOM at 1000 |
| `build_nuts3_shapes_at` | 2500 | 1.1 GB | OOM at 1500 |
| `build_shapes` | 2000 | 0.5 GB | |

`build_biomass_potentials`, `build_co2_totals` and
`build_transformation_output_coke` all load the full
`eurostat_energy_balances.csv` (381 MB, 14 million rows) with `pd.read_csv`,
which alone peaks at 1.8 GB. Their rule files still request 1000-2000 MB, from
before PyPSA-Eur took the balances from the Eurostat API.

## Benchmarks

Regenerate the table after a finished workflow and replace the one below:

```bash
pixi run python evals/carbon_accounting/scripts/benchmark_peaks.py design-principles
```

The script reads `benchmarks/<prefix>/` (build rules) and
`results/<prefix>/*/benchmarks/` (solve). Names are benchmark file names
without the horizon; `total` is `build_solar_thermal_profiles`. Rules without a
`benchmark:` entry (e.g. `build_co2_totals`) do not appear; read their peak with
`seff <jobid>`, using the job id at the end of the `logs/slurm/*.out` name.

### design-principles, build phase (2026-12-02)

953 benchmark files from the run of 2026-12-01, which stopped at 48 % of the
steps (before compose and solve). Peaks below 1 GB are left out; all other 61
benchmarks peaked at 0.18-0.9 GB.

| benchmark | n | peak (GB) | max (min) |
|:--|--:|--:|--:|
| build_energy_totals | 7 | 20.41 | 0.4 |
| build_industrial_production_per_country | 15 | 16.00 | 1.0 |
| total (build_solar_thermal_profiles) | 14 | 15.62 | 1.3 |
| build_renewable_profile_solar-hsat | 7 | 4.40 | 3.7 |
| build_renewable_profile_solar | 7 | 4.10 | 3.5 |
| build_daily_heat_demand_total | 7 | 2.98 | 0.5 |
| determine_availability_matrix_onwind | 7 | 2.89 | 2.5 |
| determine_availability_matrix_solar | 7 | 2.88 | 1.6 |
| build_eurostat_balances | 15 | 2.45 | 1.2 |
| determine_availability_matrix_solar-hsat | 7 | 2.12 | 1.8 |
| determine_availability_matrix_offwind-dc | 7 | 2.09 | 1.6 |
| build_renewable_profile_offwind-dc | 7 | 1.91 | 1.3 |
| build_renewable_profile_offwind-ac | 7 | 1.87 | 1.3 |
| determine_availability_matrix_offwind-ac | 7 | 1.79 | 1.2 |
| build_renewable_profile_onwind-raw | 7 | 1.76 | 2.3 |
| base_network | 7 | 1.61 | 0.5 |
| build_nea_at | 15 | 1.50 | 9.7 |
| build_inflow_profile | 7 | 1.36 | 0.4 |
| build_hydro_profile | 7 | 1.32 | 0.3 |
| build_electricity_demand_simplified | 7 | 1.25 | 1.5 |
| cluster_network | 7 | 1.14 | 0.2 |
| build_nuts3_shapes | 7 | 1.12 | 1.2 |

### Reference: solves of pypsa-industry-sensitivities

Gurobi, AT at NUTS 2 (`adm`), from `solve_benchmarks.csv`,
`industry_sensitivities_benchmarks.csv` and
`results/wind-buildout-sensitivities-6h/*/benchmarks/` of that repository.

| prefix | resolution | peak (GB) | solve time per horizon |
|:--|:--|--:|:--|
| wind-buildout-sensitivities-6h | 6H | 137.5 | 2.6-4.8 h |
| biomass-sensitivities | 6H | 101.6 | 1.35-1.7 h |
| industrial-demand-sensitivities | 24H | 26.7 | 0.27-0.62 h |
