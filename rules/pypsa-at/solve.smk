# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Solve rule extensions for AT-specific datasets.
"""

# Inputs of the solve whose tables reports (statistics store, evaluations,
# IAMC export) read from the solved network; tables only tests read stay
# out of n.meta (F-SC-08-REQ-01).
REPORT_TABLES = ["energy_totals"]


def solve_code_at(w: "snakemake.io.Wildcards") -> list[str]:
    """AT code of the solve, the custom extra functionality included (F-WF-07)."""
    extra = input_custom_extra_functionality(w)
    return at_code(scripts("solve_network.py"), *([extra] if extra else []))


use rule solve_network_de as solve_network_at with:
    input:
        **rules.solve_network_de.input,
        tyndp_trajectories=branch(
            config_provider("mods", "PEMMDB_trajectories", "enable"),
            resources("tyndp_trajectories.csv"),
        ),
        tyndp_transmission_trajectories=branch(
            config_provider("mods", "tyndp_cross_border_flow_limits", "enable"),
            resources("tyndp_transmission_trajectories.csv"),
        ),
        trajectories=branch(
            config_provider("mods", "trajectories", "enable"),
            resources("trajectories.csv"),
        ),
        code_files=solve_code_at,
    params:
        **rules.solve_network_de.params,
        apply_trajectories=config_provider("mods", "trajectories", "enable"),
        trajectories_tol=config_provider("mods", "trajectories", "tol"),
        report_tables=lambda wildcards, input: {
            key: input[key] for key in REPORT_TABLES
        },
        admin_levels=config_provider("clustering", "administrative"),
        custom_clustering=custom_clustering_at,
        # read by the mods constraints (F-WF-07-REQ-02)
        mods=config_provider("mods"),


ruleorder: solve_network_at > solve_network_de > solve_network
