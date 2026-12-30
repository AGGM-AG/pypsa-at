# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""View of the Austrian distribution grids."""

from pathlib import Path

from pypsa import NetworkCollection

from evals.distribution_grids import distribution_grid_report


def view_distribution_grids(
    result_path: str | Path,
    nc: NetworkCollection,
    config: dict,
) -> None:
    """
    Write the table of the Austrian gas and electricity distribution grids.

    Parameters
    ----------
    result_path
        Path of the result folder.
    nc
        The solved networks with the year as index.
    config
        Configuration with the subdirectory of the evaluations and the file name.
    """
    output_path = Path(result_path) / config["global"]["subdir"] / "CSV"
    output_path.mkdir(parents=True, exist_ok=True)
    file_name = f"{config['view']['file_name']}.csv"
    distribution_grid_report(nc).to_csv(output_path / file_name)
