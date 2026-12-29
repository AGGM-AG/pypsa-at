# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
"""
AT columns of the dataset registry and the documentation page built from them.

F-DA-04-REQ-01 and F-DA-04-REQ-02 on ``data/pypsa-at/versions.csv``. That the
workflow resolves the registry (REQ-02 criterion 3) is tested in
``test_data_archives.py``.
"""

import subprocess
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
import pytest
import yaml

from scripts._helpers import AT_REGISTRY_COLUMNS, _load_data_version
from scripts.lib.validation.config.data import VersionsSchema, not_empty
from utils.data_sources_page import HEADER, PAGE, build_page, read_registry

ROOT = Path(__file__).parent.parent
AT_REGISTRY = ROOT / "data" / "pypsa-at" / "versions.csv"

ALLOWED = {
    "licence_passes_on": ["yes", "no"],
    "commercial_use": ["yes", "no"],
    "archive_status": ["Zenodo", "repository", "third-party archive", "not archivable"],
    "party": ["first-party", "second-party", "third-party"],
    "kind": ["reported", "measured"],
}
AT_COLUMNS = {
    name: pa.Column(str, pa.Check.isin(ALLOWED[name]) if name in ALLOWED else not_empty)
    for name in AT_REGISTRY_COLUMNS
}
AT_SCHEMA = pa.DataFrameSchema(
    {**{name: pa.Column(str) for name in VersionsSchema.columns}, **AT_COLUMNS},
    strict=True,
    ordered=True,
)


def _registry() -> pd.DataFrame:
    return pd.read_csv(AT_REGISTRY, dtype=str, na_filter=False)


def _table() -> list[dict[str, str]]:
    """Table lines of the page, keyed by column header."""
    lines = [x for x in build_page(read_registry()).splitlines() if x.startswith("|")]
    cells = [line.strip("| ").split(" | ") for line in lines]
    assert cells[0] == HEADER
    assert all(len(line) == len(HEADER) for line in cells)
    return [dict(zip(HEADER, line)) for line in cells[2:]]


def test_registry_passes_the_at_schema() -> None:
    """F-DA-04-REQ-02 criterion 1: AT columns, then the upstream part."""
    registry = _load_data_version(AT_REGISTRY, validate=False)
    assert not AT_SCHEMA.validate(_registry(), lazy=True).empty
    assert not VersionsSchema.validate(registry, lazy=True).empty


@pytest.mark.parametrize("empty", ["", " "])
@pytest.mark.parametrize("column", AT_REGISTRY_COLUMNS)
def test_empty_at_column_fails(column: str, empty: str) -> None:
    """F-DA-04-REQ-02 criterion 2."""
    df = _registry()
    df.loc[df.index[-1], column] = empty
    with pytest.raises(pa.errors.SchemaError, match=column):
        AT_SCHEMA.validate(df)


def test_missing_at_column_fails() -> None:
    with pytest.raises(pa.errors.SchemaError, match="owner"):
        AT_SCHEMA.validate(_registry().drop(columns="owner"))


def test_supported_rows_of_a_dataset_agree() -> None:
    """The page shows one line per dataset, so its rows must not differ."""
    df = _registry()
    df = df[df["tags"].str.split().apply(lambda tags: "supported" in tags)]
    counts = df.groupby("dataset")[AT_REGISTRY_COLUMNS].nunique()
    assert (counts == 1).all(axis=None), counts[(counts != 1).any(axis=1)]


def test_requested_permission_allows_no_commercial_use() -> None:
    """An unclear answer counts as not allowed."""
    df = _registry().query("license == 'permission requested'")
    assert set(df["commercial_use"]) <= {"no"}
    # AGGM archives nothing new of it; a pinned mirror and a file that was already
    # in the repository are allowed
    assert set(df["archive_status"]) <= {
        "not archivable",
        "third-party archive",
        "repository",
    }


def test_page_lists_every_data_source_once() -> None:
    """F-DA-04-REQ-01 criterion 1."""
    listed = [line["Dataset, version"].split("]")[0].lstrip("[") for line in _table()]
    assert listed == list(_registry()["dataset"].unique())


def test_page_follows_the_registry() -> None:
    """F-DA-04-REQ-01 criterion 1: a new registry row appears on the page."""
    rows = read_registry()
    assert "new-source" not in build_page(rows)
    assert "[new-source]" in build_page([*rows, {**rows[-1], "dataset": "new-source"}])


@pytest.mark.parametrize("line", _table(), ids=lambda line: line["Dataset, version"])
def test_page_line_names_every_attribute(line: dict[str, str]) -> None:
    """F-DA-04-REQ-01 criterion 2."""
    dataset = line["Dataset, version"].split("]")[0].lstrip("[")
    rows = _registry()
    rows = rows[rows["dataset"] == dataset]
    rows = rows[rows["tags"].str.split().apply(lambda tags: "supported" in tags)]
    row = rows.iloc[0]
    assert "](https://" in line["Dataset, version"]
    for version in set(rows["version"]) - {"unknown"} or {"current download"}:
        assert version in line["Dataset, version"].split("<br>")[1]
    assert line["Description"] == row["description"]
    assert line["Owner, party"] == f"{row['owner']}<br>{row['party']}"
    assert line["Licence"].split("<br>")[0] == row["license"]
    assert ("no commercial use" in line["Licence"]) == (row["commercial_use"] == "no")
    assert ("applies to results" in line["Licence"]) == (
        row["licence_passes_on"] == "yes"
    )
    assert line["Attribution"] == row["attribution"]
    assert row["archive_status"] in line["Archive"]
    assert line["Kind"] == row["kind"]


def test_documentation_build_generates_the_page() -> None:
    """F-DA-04-REQ-01 criterion 1: the hook is registered in mkdocs.yml."""
    # mkdocs.yml carries !!python tags, so only the hooks block is parsed
    text = (ROOT / "mkdocs.yml").read_text()
    block = text[text.index("\nhooks:") :].split("\n\n")[0]
    assert yaml.safe_load(block)["hooks"] == ["utils/data_sources_page.py"]


def test_no_second_inventory() -> None:
    """F-DA-04-REQ-01 criterion 3."""
    files = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    assert f"specs/{PAGE}" not in files, "the page is generated, never committed"
    assert not [f for f in files if "inventory" in Path(f).name.lower()]
    with_licence = [
        f
        for f in files
        if f.endswith(".csv")
        and {"license", "licence"}
        & set((ROOT / f).open(encoding="utf-8", errors="ignore").readline().split(","))
    ]
    assert with_licence == ["data/pypsa-at/versions.csv"]
