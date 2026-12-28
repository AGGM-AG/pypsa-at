# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Configuration diff of two result folders."""

import csv
import shlex
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import pypsa
import pytest
import tomllib

from utils.compare_run_configs import main

ROOT = Path(__file__).parent.parent

CONFIG = {
    "run": {"prefix": "main-365H", "name": ["AT"], "disable_progressbar": True},
    "clustering": {"temporal": {"averaging": "365h", "segmentation": False}},
    "countries": ["AT", "DE"],
    "costs": {"year": 2030, "fill": None},
}


def _write_run(folder: Path, config: dict, horizons: tuple[str, ...] = ("2030",)):
    """Write solved networks that carry ``config`` like the solve does."""
    (folder / "networks").mkdir(parents=True, exist_ok=True)
    for horizon in horizons:
        n = pypsa.Network()
        n.meta["snakemake_config"] = config | {"wildcards": {"horizon": horizon}}
        n.export_to_netcdf(folder / "networks" / f"solved_{horizon}.nc")
    return folder


def _diff(tmp_path: Path, first: dict, second: dict) -> list[list[str]]:
    """Return the lines of the file written for two configurations."""
    output = tmp_path / "new_folder" / "diff.csv"
    runs = [_write_run(tmp_path / "a", first), _write_run(tmp_path / "b", second)]
    main([*map(str, runs), "--output", str(output)])
    with output.open(newline="", encoding="utf-8") as file:
        header, *rows = csv.reader(file)
    assert header == ["setting", *map(str, runs)]
    return rows


def test_lists_only_differing_settings_with_both_values(tmp_path: Path) -> None:
    other = deepcopy(CONFIG)
    other["clustering"]["temporal"]["averaging"] = "3h"
    other["countries"] = ["AT"]
    other["run"]["disable_progressbar"] = False
    assert _diff(tmp_path, CONFIG, other) == [
        ["clustering.temporal.averaging", '"365h"', '"3h"'],
        ["countries", '["AT", "DE"]', '["AT"]'],
        ["run.disable_progressbar", "true", "false"],
    ]


def test_missing_setting_differs_from_empty_value(tmp_path: Path) -> None:
    other = deepcopy(CONFIG)
    del other["costs"]["fill"]
    other["mods"] = {"new": {"enable": True}}
    assert _diff(tmp_path, CONFIG, other) == [
        ["costs.fill", "null", "<missing>"],
        ["mods.new.enable", "<missing>", "true"],
    ]


@pytest.mark.parametrize(
    ("first", "second", "differs"),
    [(1, 1.0, False), (1, True, True), (1, "1", True), ([0.0], [0], False)],
)
def test_values_differ_by_meaning(tmp_path: Path, first, second, differs) -> None:
    rows = _diff(tmp_path, {"key": first}, {"key": second})
    assert bool(rows) is differs


def test_same_configuration_gives_empty_list(tmp_path: Path) -> None:
    other = deepcopy(CONFIG)
    other["run"] |= {"prefix": "feat-topic-365H", "name": ["AT_other"]}
    assert _diff(tmp_path, CONFIG, other) == []


def test_horizons_of_one_run_share_the_configuration(tmp_path: Path) -> None:
    run = _write_run(tmp_path / "a", CONFIG, ("2030", "2040"))
    main([str(run), str(run), "--output", str(tmp_path / "diff.csv")])

    _write_run(run, CONFIG | {"countries": ["AT"]}, ("2050",))
    with pytest.raises(ValueError, match="solved_2050.nc differ in countries"):
        main([str(run), str(run), "--output", str(tmp_path / "diff.csv")])


def test_folder_without_solved_networks_fails(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="No solved networks"):
        main([str(tmp_path), str(tmp_path)])


def test_pixi_task_writes_the_file(tmp_path: Path) -> None:
    """The command of the pixi task runs from the project root."""
    pixi = tomllib.loads((ROOT / "pixi.toml").read_text())
    program, *arguments = shlex.split(pixi["tasks"]["compare-configs"])
    assert program == "python"
    run = _write_run(tmp_path / "a", CONFIG)
    output = tmp_path / "diff.csv"
    subprocess.run(
        [sys.executable, *arguments, run, run, "--output", output], cwd=ROOT, check=True
    )
    assert output.exists()
