# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Write the configuration settings that differ between two runs to a CSV file.

The effective configuration of a run is read from the metadata of its solved
networks; the networks themselves are not loaded.

Usage: pixi run compare-configs results/<prefix>/<run> results/<prefix>/<run>
"""

import csv
import json
from pathlib import Path
from typing import Any

import click
import netCDF4

MISSING = "<missing>"
# Names of the run; two result folders always differ in them.
RUN_NAMES = {"run.prefix", "run.name"}
RESULT_FOLDER = click.Path(exists=True, file_okay=False, path_type=Path)


def _parse_float(text: str) -> float | int:
    """Read 1.0 as 1, so that both spellings of a number are the same value."""
    number = float(text)
    return int(number) if number.is_integer() and abs(number) < 1e15 else number


def _flatten(value: Any, name: str = "") -> dict[str, str]:
    """Map dotted setting names to values in JSON notation."""
    if not (isinstance(value, dict) and value):
        return {name: json.dumps(value, ensure_ascii=False)}
    settings = {}
    for key, item in value.items():
        settings |= _flatten(item, f"{name}.{key}" if name else key)
    return settings


def read_settings(network: Path) -> dict[str, str]:
    """
    Read the effective configuration stored in a solved network.

    Parameters
    ----------
    network
        Path of the solved network.

    Returns
    -------
    :
        Values in JSON notation by dotted setting name, without the wildcards
        and the names of the run.
    """
    with netCDF4.Dataset(network) as dataset:
        meta = json.loads(dataset.getncattr("meta"), parse_float=_parse_float)
    config = dict(meta["snakemake_config"])
    config.pop("wildcards", None)
    settings = _flatten(config)
    return {name: settings[name] for name in settings if name not in RUN_NAMES}


def compare_settings(
    first: dict[str, str], second: dict[str, str]
) -> list[tuple[str, str, str]]:
    """
    List the settings that differ.

    Parameters
    ----------
    first
        Settings of the first run.
    second
        Settings of the second run.

    Returns
    -------
    :
        Name and both values of every differing setting, sorted by name. A
        setting that one run does not have gets the value ``<missing>``.
    """
    rows = [
        (name, first.get(name, MISSING), second.get(name, MISSING))
        for name in sorted(first.keys() | second.keys())
    ]
    return [row for row in rows if row[1] != row[2]]


def read_run_settings(run: Path) -> dict[str, str]:
    """
    Read the effective configuration of a run.

    Parameters
    ----------
    run
        Result folder of the run.

    Returns
    -------
    :
        Values in JSON notation by dotted setting name.

    Raises
    ------
    click.ClickException
        If the folder has no solved network or if the horizons of the run have
        different configurations.
    """
    networks = sorted((run / "networks").glob("solved_*.nc"))
    if not networks:
        raise click.ClickException(f"No solved networks in {run / 'networks'}.")

    settings = read_settings(networks[0])
    for network in networks[1:]:
        if rows := compare_settings(settings, read_settings(network)):
            raise click.ClickException(
                f"{run} has no single configuration: {networks[0].name} and "
                f"{network.name} differ in {', '.join(row[0] for row in rows)}."
            )
    return settings


@click.command()
@click.argument("first", type=RESULT_FOLDER)
@click.argument("second", type=RESULT_FOLDER)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False, path_type=Path),
    default=Path("results/config_diff.csv"),
    show_default=True,
    help="CSV file to write. An existing file is overwritten.",
)
def main(first: Path, second: Path, output: Path) -> None:
    """
    List the configuration settings that differ between two runs.

    FIRST and SECOND are the result folders of the runs, for example
    results/PREFIX/SCENARIO. Each needs at least one solved network
    (networks/solved_HORIZON.nc). Only the metadata of the networks is read.

    The CSV file has one line per differing setting, with the value of both
    runs. A setting that one run does not have is shown as <missing>. The names
    of the runs (run.prefix, run.name) are not compared.
    """
    rows = compare_settings(read_run_settings(first), read_run_settings(second))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["setting", first, second])
        writer.writerows(rows)
    click.echo(f"{len(rows)} differing settings written to {output}")


if __name__ == "__main__":
    main()
