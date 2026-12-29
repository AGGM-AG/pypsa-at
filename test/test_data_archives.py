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
from typing import Any

import pandas as pd
import pytest
import yaml
from snakemake.utils import update_config

from scripts._helpers import AT_REGISTRY_COLUMNS, _load_data_version
from scripts.lib.validation.config.data import VersionsSchema
from test.workflow_graph import CONFIGS, graph, graphs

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


# Datasets whose rules need the edition for file names or a check of the workbook.
EDITION_DATASETS = ["e-control", "kfz-bestand-at", "statistik-at-regions"]
EXTRACT_RULES = ["extract_kfz_bestand_at", "extract_statistik_at_regions_at"]


def summarise(workflow: Any) -> dict[str, Any]:
    """Dataset versions as the workflow resolves them (graph subprocess)."""
    dataset_version = workflow.globals["dataset_version"]

    def version(name: str, entry: dict[str, str]) -> str | None:
        try:
            return dataset_version(name, **entry)["version"]
        except ValueError:
            return None

    rules = {rule.name: rule for rule in workflow.rules}
    return {
        "resolved": {
            config_name: {
                name: version(name, entry)
                for name, entry in config["data"].items()
                if name != "version_files"
            }
            for config_name, config in PRODUCTION_CONFIGS
        },
        "editions": {
            "econtrol_urls": sorted(
                f.storage_object.query for f in rules["retrieve_econtrol_at"].input
            ),
            "econtrol_typ": str(
                rules["overwrite_powerplants_at"].input.bestandsstatistik_typ
            ),
            "checked_versions": {
                name: rules[name].params.version
                for name in EXTRACT_RULES
                if name in rules
            },
        },
    }


def _status(dataset: str) -> str:
    (status,) = _registry().query("dataset == @dataset")["archive_status"].unique()
    return status


def test_registry_is_listed_after_the_upstream_file() -> None:
    files = _stack(BASE_STACK)["data"]["version_files"]
    assert files == ["data/versions.csv", "data/pypsa-at/versions.csv"]


def test_registry_passes_the_upstream_schema() -> None:
    registry = _load_data_version(AT_REGISTRY, validate=False)
    assert not VersionsSchema.validate(registry).empty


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
        path = url.removeprefix("https://github.com/AGGM-AG/pypsa-at/blob/main/")
        assert path.startswith("data/pypsa-at/") and (ROOT / path).is_file(), url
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
        # nothing to rebuild: a third-party archive is no AGGM archive, and a file
        # in the repository is maintained by hand
        if r["archive_status"] not in {"third-party archive", "repository"}
    ],
    ids=lambda r: f"{r['dataset']}-{r['version']}",
)
def test_archive_has_a_build_row(row: pd.Series) -> None:
    """F-DA-07-REQ-01 criterion 1 (AGGM archives)."""
    builds = _registry().query(
        "dataset == @row.dataset and version == @row.version and source == 'build'"
    )
    assert not builds.empty, f"{row['dataset']} {row['version']} has no build row"


@pytest.mark.parametrize(
    "config", [c for _, c in PRODUCTION_CONFIGS], ids=[n for n, _ in PRODUCTION_CONFIGS]
)
def test_production_pins_every_at_dataset(config: dict) -> None:
    """F-DA-06-REQ-01 criterion 1."""
    unpinned = [d for d in DATASETS if config["data"][d]["version"] == "latest"]
    assert not unpinned, f"pin the version of {unpinned} in config.at.yaml"


@pytest.mark.parametrize("name", [n for n, _ in PRODUCTION_CONFIGS])
def test_production_resolves_to_named_versions(name: str) -> None:
    """F-DA-06-REQ-01 criterion 2, upstream datasets included."""
    resolved = graph(*CONFIGS["default"])[__name__]["resolved"][name]
    missing = [dataset for dataset, version in resolved.items() if version is None]
    assert not missing, f"no supported registry row for {missing}"
    latest = [dataset for dataset, version in resolved.items() if version == "latest"]
    assert not latest, f"{latest} resolve to a registry row with version 'latest'"


def test_primary_downloads_the_files_of_the_build_row(tmp_path: Path) -> None:
    """A ``primary`` row has no edition: its file names and checks must not need one."""
    files = {}
    for source in ["primary", "build"]:
        version = "unknown" if source == "primary" else "latest"
        entry = {"source": source, "version": version}
        files[source] = tmp_path / f"{source}.yaml"
        files[source].write_text(
            yaml.safe_dump({"data": dict.fromkeys(EDITION_DATASETS, entry)})
        )
    primary, build = (
        summary[__name__]["editions"]
        for summary in graphs([(str(files["primary"]),), (str(files["build"]),)])
    )
    assert primary["econtrol_urls"] == build["econtrol_urls"]
    typ = Path(primary["econtrol_typ"])
    assert typ.parent.as_posix() == "data/e-control/primary/unknown"
    assert typ.name == Path(build["econtrol_typ"]).name
    assert typ.name in {Path(url).name for url in primary["econtrol_urls"]}
    # only the pinned edition of a build row is checked against the workbook
    assert set(primary["checked_versions"].values()) == {None}
    assert None not in build["checked_versions"].values()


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
