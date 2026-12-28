# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
"""
Archives and build paths of the data sources PyPSA-AT adds.

F-DA-02-REQ-01 criteria 1-4 and 6, F-DA-06-REQ-01 and F-DA-07-REQ-01
criterion 1 on the AT registry ``data/pypsa-at/versions.csv``
and the production configurations.
"""

import copy
import re
from pathlib import Path

import pandas as pd
import pytest
import yaml
from snakemake.utils import update_config

from scripts._helpers import (
    AT_REGISTRY_COLUMNS,
    _load_data_version,
    load_data_versions,
)
from scripts.lib.validation.config.data import VersionsSchema

ROOT = Path(__file__).parent.parent
AT_REGISTRY = ROOT / "data" / "pypsa-at" / "versions.csv"
ARCHIVE_STATUS = {"Zenodo", "repository", "third-party archive", "not archivable"}

# Default stack of Snakefile (plotting files carry no data entries) and the
# production scenario file, read on top of it.
BASE_STACK = ["config.default.yaml", "config.de.yaml", "config.at.yaml"]
SCENARIO_FILES = ["scenarios.manual.yaml"]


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
    base = _stack(BASE_STACK)
    configs = [(" + ".join(BASE_STACK), base)]
    for scenario_file in SCENARIO_FILES:
        scenarios = yaml.safe_load((ROOT / "config" / scenario_file).read_text())
        for name, overrides in (scenarios or {}).items():
            config = copy.deepcopy(base)
            update_config(config, overrides or {})
            configs.append((f"{scenario_file}:{name}", config))
    return configs


PRODUCTION_CONFIGS = _production_configs()
DATASETS = sorted(_registry()["dataset"].unique())
UPSTREAM_REGISTRY = ROOT / "data" / "versions.csv"
UPSTREAM_STACK = ["config.default.yaml", "config.de.yaml"]
# Datasets read from primary although the registry has an archive row, each with its reason.
PRIMARY_EXCEPTIONS = {
    "costs": "PyPSA-DE pins v0.14.0-2020-v2 for its cost calibration; that version has no archive row",
    "swiss_energy_balances": "upstream reads primary; the archive is a Wayback Machine snapshot that refused connections in CI",
    "bfs_gdp_and_population": "upstream reads primary; the archive is a Wayback Machine snapshot that refused connections in CI",
}

# Downloads in AT rules that bypass the dataset registry, each with its reason.
# A new data source goes into data/pypsa-at/versions.csv instead.
LITERAL_URL_EXCEPTIONS = {
    "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage2_Leitungsmeldungen_weiterer_potenzieller_Wasserstoffnetzbetreiber.xlsx": "repeats the PyPSA-DE input of build_wasserstoff_kernnetz (rules/pypsa-de/modifications.smk)",
    "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage3_FNB_Massnahmenliste_Neubau.xlsx": "repeats the PyPSA-DE input of build_wasserstoff_kernnetz (rules/pypsa-de/modifications.smk)",
    "https://fnb-gas.de/wp-content/uploads/2024/07/2024_07_22_Anlage4_FNB_Massnahmenliste_Umstellung.xlsx": "repeats the PyPSA-DE input of build_wasserstoff_kernnetz (rules/pypsa-de/modifications.smk)",
    "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_DEU_1.json.zip": "repeats the PyPSA-DE input of build_wasserstoff_kernnetz (rules/pypsa-de/modifications.smk)",
}
# AT Python modules that download themselves, each with where their URL comes from.
DOWNLOADING_MODULES = {
    "scripts/pypsa-at/retrieve_anlagenregister_at.py": "base URL from the anlagenregister build row, passed as rule param",
}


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


def _resolved_versions(config: dict) -> dict[str, list[str]]:
    """Registry versions each dataset resolves to, as in ``dataset_version`` (rules/common.smk)."""
    data = config["data"]
    rows = load_data_versions(*(ROOT / file for file in data["version_files"]))
    rows = rows[rows["supported"]]
    resolved = {}
    for name, entry in data.items():
        if name == "version_files":
            continue
        match = rows[(rows["dataset"] == name) & (rows["source"] == entry["source"])]
        if entry["version"] == "latest":
            match = match[match["latest"]]
        else:
            match = match[match["version"] == entry["version"]]
        resolved[name] = match["version"].tolist()
    return resolved


@pytest.mark.parametrize(
    "config", [c for _, c in PRODUCTION_CONFIGS], ids=[n for n, _ in PRODUCTION_CONFIGS]
)
def test_production_pins_every_at_dataset(config: dict) -> None:
    """F-DA-06-REQ-01 criterion 1."""
    unpinned = [d for d in DATASETS if config["data"][d]["version"] == "latest"]
    assert not unpinned, f"pin the version of {unpinned} in config.at.yaml"


@pytest.mark.parametrize(
    "config", [c for _, c in PRODUCTION_CONFIGS], ids=[n for n, _ in PRODUCTION_CONFIGS]
)
def test_production_resolves_to_named_versions(config: dict) -> None:
    """F-DA-06-REQ-01 criterion 2, upstream datasets included."""
    resolved = _resolved_versions(config)
    not_one_row = {name: v for name, v in resolved.items() if len(v) != 1}
    assert not not_one_row, f"no single registry row for {not_one_row}"
    latest = [name for name, versions in resolved.items() if versions == ["latest"]]
    assert not latest, f"{latest} resolve to a registry row with version 'latest'"


def test_registry_versions_are_named() -> None:
    """F-DA-06-REQ-01 criterion 3."""
    offending = _registry().query(
        "version == 'latest' or (version == 'unknown' and source != 'primary')"
    )
    assert offending.empty, offending[["dataset", "version", "source"]].to_string()


def test_primary_rows_have_version_unknown() -> None:
    """F-DA-06-REQ-01 criterion 4."""
    offending = _registry().query("source == 'primary' and version != 'unknown'")
    assert offending.empty, offending[["dataset", "version"]].to_string()


def _archived_datasets() -> set[str]:
    upstream = pd.read_csv(UPSTREAM_REGISTRY, dtype=str, na_filter=False)
    rows = _supported(pd.concat([upstream, _registry()]))
    return set(rows.query("source == 'archive'")["dataset"])


@pytest.mark.parametrize(
    "config", [c for _, c in PRODUCTION_CONFIGS], ids=[n for n, _ in PRODUCTION_CONFIGS]
)
def test_production_reads_every_available_archive(config: dict) -> None:
    """F-DA-06-REQ-01 criterion 5, upstream datasets included."""
    archived = _archived_datasets()
    not_archivable = set(
        _registry().query("archive_status == 'not archivable'")["dataset"]
    )
    primary = {
        name
        for name, entry in config["data"].items()
        if isinstance(entry, dict) and entry.get("source") == "primary"
    }
    offending = (primary & archived) - not_archivable - set(PRIMARY_EXCEPTIONS)
    assert not offending, (
        f"{sorted(offending)} read primary although an archive exists; set "
        "source: archive in config.at.yaml or list the exception with its reason"
    )
    assert set(PRIMARY_EXCEPTIONS) <= primary & archived, "stale PRIMARY_EXCEPTIONS"


def test_at_config_repeats_no_upstream_value() -> None:
    """F-DA-06-REQ-01 criterion 6."""
    upstream = _stack(UPSTREAM_STACK)["data"]
    at = yaml.safe_load((ROOT / "config" / "config.at.yaml").read_text())["data"]
    repeated = sorted(
        name
        for name, entry in at.items()
        if name != "version_files" and upstream.get(name) == entry
    )
    assert not repeated, f"config.at.yaml repeats the upstream value of {repeated}"


def test_at_rules_download_only_registered_sources() -> None:
    """F-DA-02-REQ-01 criterion 6: AT rules download through the registry."""
    urls = {
        url
        for rule_file in (ROOT / "rules" / "pypsa-at").glob("*.smk")
        for url in re.findall(r"[\"'](https?://[^\"']+)[\"']", rule_file.read_text())
    }
    assert urls - set(LITERAL_URL_EXCEPTIONS) == set(), (
        "AT rules download from literal URLs; register the dataset in "
        "data/pypsa-at/versions.csv and resolve it with dataset_version()"
    )
    assert set(LITERAL_URL_EXCEPTIONS) <= urls, (
        "stale entries in LITERAL_URL_EXCEPTIONS"
    )


def test_at_python_downloads_only_registered_sources() -> None:
    """F-DA-02-REQ-01 criterion 6: AT code that downloads takes its URL from the registry."""
    pattern = re.compile(
        r"^\s*(import|from)\s+(requests|httpx|urllib\.request|urllib3)\b", re.M
    )
    modules = {
        path.relative_to(ROOT).as_posix()
        for folder in ["scripts/pypsa-at", "mods", "evals"]
        for path in (ROOT / folder).rglob("*.py")
        if pattern.search(path.read_text())
    }
    assert modules == set(DOWNLOADING_MODULES), (
        "AT modules that download must take their URL from the registry; "
        "list them in DOWNLOADING_MODULES with the source of the URL"
    )
