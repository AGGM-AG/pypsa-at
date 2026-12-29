# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Content of the ``osm-at`` archive and of the base network built from it (F-EG-01).

The archive tests read the archive of ``config.at.yaml`` in ``data/osm/archive``,
or the folder in the environment variable ``OSM_AT_ARCHIVE``, for example a fresh
build in ``resources/<run>/osm/build-at``. Without files they are skipped.
"""

import os
from pathlib import Path

import build_osm_network_at
import pandas as pd
import pypsa
import pytest
import yaml

from mods.network.osm_lines import TRANSMISSION_KV
from test.conftest import run_resource_path
from test.reference_values import PYPSA_AT_VERSION

ROOT = Path(__file__).parents[1]
BASE_VERSION = "0.8"
# F-VC-05-REQ-02: capacity of an input against an independent reference
CAPACITY_TOLERANCE = 0.10
HVDC = pd.read_csv(
    ROOT / "test" / "test_data" / "hvdc_interconnectors.csv", keep_default_na=False
)
# OSM ways of lines that a sufficiently recent extract must contain
NAMED_LINES = {
    "380-kV-Salzburgleitung": ["way/763416490", "way/796664105", "way/105362719"],
    "220 kV Reschenpass line": ["way/1004273735"],
}


# A link that OSM has and the archive lacks is a known defect of the archive
INTERCONNECTORS = [
    pytest.param(
        row,
        id=row["name"],
        marks=[
            pytest.mark.xfail(
                PYPSA_AT_VERSION == "0.1.0-alpha",
                strict=True,
                reason=f"F-EG-01: {row['deviation']}",
            )
        ]
        if row["deviation"] and row["link_ids"]
        else [],
    )
    for _, row in HVDC.iterrows()
]


def _read(folder: Path) -> dict[str, pd.DataFrame]:
    return {
        name: build_osm_network_at.read_component(folder / f"{name}.csv")
        for name in build_osm_network_at.ARCHIVE_COLUMNS
    }


@pytest.fixture(scope="module")
def archive() -> dict[str, pd.DataFrame]:
    config = yaml.safe_load((ROOT / "config" / "config.at.yaml").read_text())
    osm = config["data"]["osm"]
    default = ROOT / "data" / "osm" / osm["source"] / osm["version"]
    folder = Path(os.environ.get("OSM_AT_ARCHIVE", default))
    if not (folder / "buses.csv").exists():
        pytest.skip(f"no osm-at archive in {folder}")
    return _read(folder)


@pytest.fixture(scope="module")
def prebuilt(archive) -> dict[str, pd.DataFrame]:
    """The PyPSA-Eur network below the archive, for the countries of the archive."""
    folder = ROOT / "data" / "osm" / "archive" / BASE_VERSION
    if not (folder / "buses.csv").exists():
        pytest.skip(f"no prebuilt PyPSA-Eur network in {folder}")
    countries = archive["buses"]["country"].unique().tolist()
    return build_osm_network_at.limit_to_countries(_read(folder), countries)


def test_archive_meets_its_contract(archive) -> None:
    """F-EG-01-REQ-01 criteria 1, 2 and 4, F-EG-01-REQ-02 criterion 1."""
    build_osm_network_at.check_archive(archive)
    for name, columns in build_osm_network_at.ARCHIVE_COLUMNS.items():
        assert archive[name].columns.tolist() == columns


def test_archive_documentation_names_every_column() -> None:
    """F-EG-01-REQ-01 criterion 1."""
    text = (ROOT / "data" / "pypsa-at" / "osm_at_archive.md").read_text()
    columns = set().union(*build_osm_network_at.ARCHIVE_COLUMNS.values())
    assert not [column for column in sorted(columns) if f"`{column}`" not in text]


def test_austria_has_110_kv_lines(archive) -> None:
    """F-EG-01-REQ-02 criterion 1."""
    low = archive["lines"].query("voltage < @TRANSMISSION_KV")
    assert set(low["voltage"]) == {110.0}


@pytest.mark.parametrize("component", ["lines", "links", "converters"])
def test_prebuilt_network_is_unchanged(archive, prebuilt, component) -> None:
    """F-EG-01-REQ-01 criterion 3: every HVDC link, and the grid from 220 kV up."""
    expected = prebuilt[component]
    columns = ["bus0", "bus1", "voltage"]
    actual = archive[component].reindex(expected.index)[columns]
    assert (
        actual.astype(str)
        .compare(
            expected[columns].astype({"voltage": actual["voltage"].dtype}).astype(str)
        )
        .empty
    )


@pytest.mark.parametrize("line", NAMED_LINES)
def test_recent_austrian_lines_are_present(archive, line) -> None:
    """F-EG-01-REQ-01 criterion 7."""
    ways = set(archive["lines"]["tags"].str.split(";").explode())
    assert set(NAMED_LINES[line]) <= ways


def test_rebuild_reproduces_the_archive() -> None:
    """
    F-EG-01-REQ-01 criterion 5.

    Compares a rebuild in ``OSM_AT_ARCHIVE`` with the published files.
    """
    osm = yaml.safe_load((ROOT / "config" / "config.at.yaml").read_text())["data"]
    published = ROOT / "data" / "osm" / "archive" / osm["osm"]["version"]
    rebuilt = os.environ.get("OSM_AT_ARCHIVE")
    if not rebuilt or not (published / "buses.csv").exists():
        pytest.skip("needs a rebuild in OSM_AT_ARCHIVE and the published archive")
    for name in build_osm_network_at.ARCHIVE_COLUMNS:
        file = f"{name}.csv"
        assert (Path(rebuilt) / file).read_bytes() == (published / file).read_bytes()


def _links(links: pd.DataFrame, link_ids: str) -> pd.DataFrame:
    """Links whose id starts with one of the OSM relations in ``link_ids``."""
    relation = links.index.str.split("-").str[0]
    return links[relation.isin(link_ids.split(";"))]


def _check_interconnector(row: pd.Series, links: pd.DataFrame) -> None:
    found = _links(links, row["link_ids"])
    if not row["link_ids"]:
        pytest.skip(f"no DC link in OSM: {row['deviation']}")
    assert len(found) == len(row["link_ids"].split(";")), f"{row['name']} is missing"
    assert found["p_nom"].sum() == pytest.approx(
        row["capacity_mw"], rel=CAPACITY_TOLERANCE
    )


@pytest.mark.parametrize("row", INTERCONNECTORS)
def test_interconnectors_of_the_archive(archive, row) -> None:
    """F-EG-01-REQ-02 criterion 2, on the archive."""
    _check_interconnector(row, archive["links"])


@pytest.fixture(scope="module")
def base_network(nc, project_root) -> pypsa.Network:
    path = run_resource_path(
        next(iter(nc.networks.values)), project_root, "networks/base.nc"
    )
    return pypsa.Network(path)


@pytest.mark.AT
def test_base_network_voltages(base_network) -> None:
    """F-EG-01-REQ-02 criterion 1."""
    n = base_network
    austrian = n.buses.index[n.buses["country"] == "AT"]
    domestic = n.lines["bus0"].isin(austrian) & n.lines["bus1"].isin(austrian)
    low = n.lines["v_nom"] < TRANSMISSION_KV
    assert (low & domestic).any()
    assert n.lines.index[low & ~domestic].empty


@pytest.mark.AT
@pytest.mark.parametrize("row", INTERCONNECTORS)
def test_interconnectors_of_the_base_network(base_network, row) -> None:
    """F-EG-01-REQ-02 criterion 2."""
    if not set(row["countries"].split("-")) <= set(base_network.buses["country"]):
        pytest.skip("country outside this run")
    links = base_network.links.query("carrier == 'DC'")
    _check_interconnector(row, links)
