# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Solve rule extensions for AT-specific datasets.
"""

from mods import result_licence

# Inputs of the solve whose tables reports (statistics store, evaluations,
# IAMC export) read from the solved network; tables only tests read stay
# out of n.meta (F-SC-08-REQ-01).
REPORT_TABLES = ["energy_totals", "grid_projects"]


def solve_code_at(w: "snakemake.io.Wildcards") -> list[str]:
    """AT code of the solve, the custom extra functionality included (F-WF-07)."""
    extra = input_custom_extra_functionality(w)
    return at_code(scripts("solve_network.py"), *([extra] if extra else []))


use rule solve_network as solve_network_at with:
    input:
        **rules.solve_network.input,
        # PyPSA-DE patches these inputs and params into rules/solve.smk
        energy_totals=resources("energy_totals.csv"),
        co2_totals_name=resources("co2_totals.csv"),
        tyndp_zones="data/pypsa-at/tyndp_zones.csv",
        tyndp_transmission_trajectories=branch(
            tyndp_enabled("tyndp_cross_border_flow_limits"),
            resources("tyndp_transmission_trajectories.csv"),
        ),
        corridors=branch(
            config_provider("mods", "corridors", "enable"),
            resources("corridors.csv"),
        ),
        # grid rows: identity of the projects merged into corridor assets
        grid_projects=resources("projects.csv"),
        code_files=solve_code_at,
    params:
        **rules.solve_network.params,
        n_clusters=config_provider("clustering", "cluster_network", "n_clusters"),
        energy_totals_year=config_provider("energy", "energy_totals_year"),
        corridors=config_provider("mods", "corridors"),
        report_tables=lambda wildcards, input: {
            key: input[key] for key in REPORT_TABLES
        },
        # licence of the result, written into n.meta
        result_licence=lambda w: result_licence(get_config(w)),
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        # read by the mods constraints (F-WF-07-REQ-02)
        mods=config_provider("mods"),


ruleorder: solve_network_at > solve_network


rule check_corridors_at:
    input:
        network=RESULTS + "networks/solved_{horizon}.nc",
        corridors=resources("corridors.csv"),
        code_files=at_code(scripts("pypsa-at/check_corridors_at.py")),
    output:
        check=RESULTS + "networks/corridors_check_{horizon}.csv",
    log:
        logs("check_corridors_at_{horizon}.log"),
    resources:
        mem_mb=8000,
    params:
        planning_horizons=config_provider("planning_horizons"),
        corridors=config_provider("mods", "corridors"),
    message:
        "Checking the corridor register on the solved network of {wildcards.horizon}"
    script:
        scripts("pypsa-at/check_corridors_at.py")
