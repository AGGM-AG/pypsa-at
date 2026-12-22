# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
"""
Archives and build paths of the data sources PyPSA-AT adds.

F-DA-02-REQ-01 criteria 1-4 and F-DA-07-REQ-01 criterion 1 on the AT
registry ``data/pypsa-at/versions.csv`` and the production configurations.
"""

import copy
import re
from pathlib import Path

import pandas as pd
import pytest
import yaml
from snakemake.utils import update_config

from scripts._helpers import AT_REGISTRY_COLUMNS, _load_data_version
from scripts.lib.validation.config.data import VersionsSchema

ROOT = Path(__file__).parent.parent
AT_REGISTRY = ROOT / "data" / "pypsa-at" / "versions.csv"
ARCHIVE_STATUS = {"Zenodo", "repository", "third-party archive", "not archivable"}

# Default stack of Snakefile (plotting files carry no data entries) and the
# committed scenario files read on top of it.
BASE_STACK = ["config.default.yaml", "config.de.yaml", "config.at.yaml"]
PRODUCTION = {
    "scenarios.manual.yaml": BASE_STACK,
    "scenarios.report.2026.yaml": BASE_STACK,
    "scenarios.sysgf.yaml": [*BASE_STACK, "config.sysgf.yaml"],
}


def _registry() -> pd.DataFrame:
    return pd.read_csv(AT_REGISTRY, dtype=str, na_filter=False)


def _supported(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["tags"].str.split().apply(lambda tags: "supported" in tags)]


def _stack(files: list[str]) -> dict:
    config: dict = {}
    for file in files:
        update_config(config, yaml.safe_load((ROOT / "config" / file).read_text()))
    return config


def _production_configs() -> list[tuple[str, dict]]:
    configs = []
    for scenario_file, stack in PRODUCTION.items():
        base = _stack(stack)
        configs.append((" + ".join(stack), base))
        scenarios = yaml.safe_load((ROOT / "config" / scenario_file).read_text())
        for name, overrides in (scenarios or {}).items():
            config = copy.deepcopy(base)
            update_config(config, overrides or {})
            configs.append((f"{scenario_file}:{name}", config))
    return configs


PRODUCTION_CONFIGS = _production_configs()
DATASETS = sorted(_registry()["dataset"].unique())


def _status(dataset: str) -> str:
    (status,) = _registry().query("dataset == @dataset")["archive_status"].unique()
    return status


def test_registry_is_listed_after_the_upstream_file() -> None:
    files = _stack(BASE_STACK)["data"]["version_files"]
    assert files == ["data/versions.csv", "data/pypsa-at/versions.csv"]


def test_registry_passes_the_upstream_schema() -> None:
    VersionsSchema.validate(_load_data_version(AT_REGISTRY, validate=False))


def test_loader_drops_only_the_at_columns(tmp_path: Path) -> None:
    df = _registry()
    df["unexpected"] = "x"
    file = tmp_path / "versions.csv"
    df.to_csv(file, index=False)
    with pytest.raises(Exception, match="unexpected"):
        _load_data_version(file)
    assert set(AT_REGISTRY_COLUMNS) <= set(_registry().columns)


@pytest.mark.parametrize("dataset", DATASETS)
def test_one_archive_status_per_dataset(dataset: str) -> None:
    statuses = _registry().query("dataset == @dataset")["archive_status"].unique()
    assert len(statuses) == 1 and statuses[0] in ARCHIVE_STATUS, statuses


@pytest.mark.parametrize("dataset", DATASETS)
def test_archived_or_marked_not_archivable(dataset: str) -> None:
    """F-DA-02-REQ-01 criterion 1."""
    rows = _supported(_registry().query("dataset == @dataset"))
    if _status(dataset) == "not archivable":
        assert (rows["source"] != "archive").all()
        primary = rows.query("source == 'primary'")
        assert not primary.empty
        assert primary["note"].str.contains("Not archivable: ").all(), (
            f"{dataset}: the primary row's note must give the reason"
        )
    else:
        assert (rows["source"] == "archive").any(), f"{dataset} has no archive row"


@pytest.mark.parametrize(
    "row",
    [r for _, r in _registry().query("source == 'archive'").iterrows()],
    ids=lambda r: f"{r['dataset']}-{r['version']}",
)
def test_archive_url_names_a_concrete_version(row: pd.Series) -> None:
    """F-DA-02-REQ-01 criterion 2."""
    url = row["url"]
    if row["archive_status"] == "Zenodo":
        assert re.fullmatch(r"https://zenodo\.org/records/\d+/files", url), url
    elif row["archive_status"] == "repository":
        assert (ROOT / url).exists(), url
    else:
        assert row["version"] in url, url


@pytest.mark.parametrize(
    "config", [c for _, c in PRODUCTION_CONFIGS], ids=[n for n, _ in PRODUCTION_CONFIGS]
)
@pytest.mark.parametrize("dataset", DATASETS)
def test_production_reads_the_archive(dataset: str, config: dict) -> None:
    """F-DA-02-REQ-01 criteria 3 and 4."""
    source = config["data"][dataset]["source"]
    if _status(dataset) == "not archivable":
        assert source == "primary", f"{dataset} has no archive but reads {source}"
    else:
        assert source == "archive", f"{dataset} has an archive but reads {source}"


@pytest.mark.parametrize(
    "row",
    [
        r
        for _, r in _supported(_registry().query("source == 'archive'")).iterrows()
        # a third-party archive is no AGGM archive: nothing to rebuild
        if r["archive_status"] != "third-party archive"
    ],
    ids=lambda r: f"{r['dataset']}-{r['version']}",
)
def test_archive_has_a_build_row(row: pd.Series) -> None:
    """F-DA-07-REQ-01 criterion 1 (AGGM archives)."""
    builds = _registry().query(
        "dataset == @row.dataset and version == @row.version and source == 'build'"
    )
    assert not builds.empty, f"{row['dataset']} {row['version']} has no build row"
