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

import argparse
import csv
import json
import logging
from pathlib import Path
from typing import Any

import netCDF4

logger = logging.getLogger(__name__)

MISSING = "<missing>"
# Names of the run; two result folders always differ in them.
RUN_NAMES = {"run.prefix", "run.name"}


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
    FileNotFoundError
        If the folder has no solved network.
    ValueError
        If the horizons of the run have different configurations.
    """
    networks = sorted((run / "networks").glob("solved_*.nc"))
    if not networks:
        raise FileNotFoundError(f"No solved networks in {run / 'networks'}.")

    settings = read_settings(networks[0])
    for network in networks[1:]:
        if rows := compare_settings(settings, read_settings(network)):
            raise ValueError(
                f"{run} has no single configuration: {networks[0].name} and "
                f"{network.name} differ in {', '.join(row[0] for row in rows)}."
            )
    return settings


def main(argv: list[str] | None = None) -> None:
    """
    Compare two runs and write the differing settings to a CSV file.

    Parameters
    ----------
    argv
        Command-line arguments, by default those of the process.
    """
    parser = argparse.ArgumentParser(
        description="List the configuration settings that differ between two runs."
    )
    parser.add_argument("first", type=Path, help="result folder of the first run")
    parser.add_argument("second", type=Path, help="result folder of the second run")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/config_diff.csv"),
        help="CSV file to write (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    rows = compare_settings(
        read_run_settings(args.first), read_run_settings(args.second)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["setting", args.first, args.second])
        writer.writerows(rows)
    logger.info(f"{len(rows)} differing settings written to {args.output}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
