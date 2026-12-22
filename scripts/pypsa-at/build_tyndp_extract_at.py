# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build the TYNDP extract of PyPSA-AT from the raw TYNDP data bundle (F-OT-02-REQ-03).

The extract holds only the TYNDP data PyPSA-AT reads, one Parquet table per
dataset, each in long format with ``edition`` and ``scenario`` columns:

- ``pemmdb_capacities``: PEMMDB capacities per market node, planning year,
  PEMMDB carrier and type (NT+ point values), parsed with the vendored
  Open-TYNDP functions.
- ``thermal_parameters``: standard efficiency, CO2 emission factor and
  variable O&M cost per thermal fuel and type (PEMMDB Common Data, the same
  for every market node).
- ``ntc``: reference-grid NTC and project increments per border, direction
  and planning year.
- ``hydro_inflows``: annual inflow energy per market node, PECD hydro
  technology, planning year and weather scenario.
- ``h2_imports``: hydrogen import corridors per planning year, with a flat
  capacity ``p_nom_mw`` and its annual energy ``energy_year_mwh`` (a pipeline
  corridor given as a time series takes the annual mean of its profile).

A dataset without a scenario split carries the scenario ``none``. The tables
are the default input of a run once archived on Zenodo; this rule rebuilds
them from the raw files of the pinned edition.
"""

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# The vendored Open-TYNDP modules live in the hyphenated scripts/open-tyndp/,
# which is no package; Snakemake runs this script from the project root.
sys.path.append(str(Path("scripts", "open-tyndp").resolve()))

from _sb_helpers import AVAILABLE_WSCENARIOS  # noqa: E402
from build_tyndp_pemmdb_data import (  # noqa: E402
    PEMMDB_SHEET_MAPPING,
    _process_battery_capacities,
    _process_electrolyser_capacities,
    _process_other_nonres_capacities,
    _process_other_res_capacities,
    _process_res_capacities,
    _process_thermal_hydrogen_capacities,
    read_pemmdb_data,
)

from mods.utils import TYNDP_NO_SCENARIO  # noqa: E402
from scripts._helpers import configure_logging, set_scenario_config  # noqa: E402

logger = logging.getLogger(__name__)

TABLES = [
    "pemmdb_capacities",
    "thermal_parameters",
    "ntc",
    "hydro_inflows",
    "h2_imports",
]

THERMAL_TECHS = [k for k, v in PEMMDB_SHEET_MAPPING.items() if v == "Thermal"]
# PEMMDB sheets PyPSA-AT reads and the vendored parser of each
PEMMDB_SHEETS = {
    "Thermal": lambda data, node, ws, sheet: _process_thermal_hydrogen_capacities(
        data, node, ws, sheet, THERMAL_TECHS
    ),
    "Other Non-RES": _process_other_nonres_capacities,
    "Wind": _process_res_capacities,
    "Solar": _process_res_capacities,
    "Hydro": _process_res_capacities,
    "Other RES": _process_other_res_capacities,
    "Battery": _process_battery_capacities,
    "Electrolyser": _process_electrolyser_capacities,
}


def pemmdb_nodes(pemmdb_dir: Path, year: int) -> list[str]:
    """Market nodes with a PEMMDB workbook in a planning year."""
    files = (pemmdb_dir / str(year)).glob(f"PEMMDB_*_NationalTrends_{year}.xlsx")
    return sorted(
        f.name.removeprefix("PEMMDB_").removesuffix(f"_NationalTrends_{year}.xlsx")
        for f in files
    )


def node_capacities(
    data: dict[str, pd.DataFrame], node: str, wscenario: int
) -> pd.DataFrame:
    """
    Parse the PEMMDB sheets of one market node into long-format capacities.

    Parameters
    ----------
    data
        The sheets of the node's PEMMDB workbook.
    node
        The market node.
    wscenario
        The weather scenario whose capacities are kept.

    Returns
    -------
    :
        One row per PEMMDB carrier, type and quantity (``p_nom`` or ``e_nom``).
    """
    frames = []
    for sheet, parse in PEMMDB_SHEETS.items():
        if sheet not in data:
            continue
        df = parse(data[sheet], node, wscenario, sheet)
        if df is None or df.empty:
            continue
        energy = df["unit"].str.contains("h")
        frames.append(
            pd.DataFrame(
                {
                    "market_node": node,
                    "pemmdb_carrier": df["pemmdb_carrier"].astype(str),
                    "pemmdb_type": df["pemmdb_type"].astype(str),
                    "quantity": np.where(energy, "e_nom", "p_nom"),
                    "value": pd.to_numeric(df["p_nom"], errors="coerce"),
                    "unit": df["unit"].astype(str),
                }
            )
        )
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True).dropna(subset=["value"])
    return (
        out.groupby(
            ["market_node", "pemmdb_carrier", "pemmdb_type", "quantity", "unit"],
            as_index=False,
        )["value"]
        .sum()
        .reset_index(drop=True)
    )


def extract_pemmdb_capacities(
    pemmdb_dir: Path, years: list[int], wscenarios: dict[int, int]
) -> pd.DataFrame:
    """
    PEMMDB capacities of every market node and planning year.

    Parameters
    ----------
    pemmdb_dir
        The unpacked ``PEMMDB_2.X`` folder.
    years
        The PEMMDB planning years.
    wscenarios
        The weather scenario per planning year.

    Returns
    -------
    :
        Long-format capacities with ``year`` and ``wscenario`` columns.
    """
    frames = []
    for year in years:
        ws = wscenarios[year]
        for node in pemmdb_nodes(pemmdb_dir, year):
            data = read_pemmdb_data(
                node, str(pemmdb_dir), ws, year, list(PEMMDB_SHEETS)
            )
            if data is None:
                continue
            df = node_capacities(data[node], node, ws)
            if not df.empty:
                frames.append(df.assign(year=year, wscenario=ws))
        logger.info(f"PEMMDB {year} (WS{ws:03d}) parsed.")
    return pd.concat(frames, ignore_index=True)


def extract_thermal_parameters(common_data: Path) -> pd.DataFrame:
    """
    Standard efficiency, CO2 factor and VOM per thermal fuel and type.

    Parameters
    ----------
    common_data
        ``PEMMDB_CommonData.xlsx`` of the pinned edition.

    Returns
    -------
    :
        One row per fuel, type and parameter; ``market_node`` is ``all``,
        because the Common Data applies to every market node.
    """
    raw = pd.read_excel(common_data, sheet_name="Common Data", header=None)
    header = raw.index[raw[1].astype(str).str.strip() == "Category #"][0]
    rows = raw.iloc[header + 1 :, 1:8]
    rows.columns = ["category", "fuel", "type", "range", "efficiency", "co2", "vom"]
    # the first block runs from the first numbered category to the next gap;
    # empty rows and the unit row sit between the header and the block
    numbered = pd.to_numeric(rows["category"], errors="coerce").notna()
    start = numbered.idxmax()
    gap = ~numbered.loc[start:]
    rows = rows.loc[start : gap.idxmax() - 1] if gap.any() else rows.loc[start:]
    rows["type"] = rows["type"].astype(str).str.strip().replace("-", "")
    long = rows.melt(
        id_vars=["fuel", "type"],
        value_vars=["efficiency", "co2", "vom"],
        var_name="parameter",
    )
    units = {"efficiency": "per unit", "co2": "kg/GJ", "vom": "EUR/MWh"}
    return long.assign(
        market_node="all",
        parameter=long["parameter"].map(
            {"efficiency": "efficiency", "co2": "co2_factor", "vom": "VOM"}
        ),
        unit=long["parameter"].map(units),
        value=pd.to_numeric(long["value"]),
    )[["market_node", "fuel", "type", "parameter", "value", "unit"]]


def extract_ntc(reference_grid: Path) -> pd.DataFrame:
    """
    Reference-grid NTC and project increments per border and year.

    Each ``Year_<year>`` sheet holds per border the 2025 reference NTC, the
    summary per direction and one column pair per grid project
    (``P16_d``/``P16_in``: increase in the direct and indirect direction).

    Parameters
    ----------
    reference_grid
        ``Line-data/ReferenceGrid_Electricity.xlsx`` of the pinned edition.

    Returns
    -------
    :
        Columns ``year, border, from_node, to_node, item, direct, indirect,
        unit``; ``item`` is ``reference``, ``summary`` or the project id.
    """
    frames = []
    for sheet, df in pd.read_excel(reference_grid, sheet_name=None).items():
        year = int(sheet.removeprefix("Year_"))
        df = df.dropna(subset=["Border"])
        ref_direct = next(c for c in df.columns if "Direct NTC" in str(c))
        ref_indirect = next(c for c in df.columns if "Indirect NTC" in str(c))
        items = {
            "reference": (ref_direct, ref_indirect),
            "summary": ("Summary Direction 1", "Summary Direction 2"),
        }
        projects = sorted(
            {c[:-2] for c in df.columns if str(c).endswith("_d")}
            & {c[:-3] for c in df.columns if str(c).endswith("_in")}
        )
        items |= {p: (f"{p}_d", f"{p}_in") for p in projects}
        for item, (direct, indirect) in items.items():
            part = pd.DataFrame(
                {
                    "year": year,
                    "border": df["Border"].astype(str),
                    "item": item,
                    "direct": pd.to_numeric(df[direct], errors="coerce"),
                    "indirect": pd.to_numeric(df[indirect], errors="coerce"),
                }
            )
            if item not in ("reference", "summary"):
                part = part[
                    (part["direct"].fillna(0) != 0) | (part["indirect"].fillna(0) != 0)
                ]
            frames.append(part)
    ntc = pd.concat(frames, ignore_index=True)
    nodes = ntc["border"].str.split("-", n=1, expand=True)
    return ntc.assign(from_node=nodes[0], to_node=nodes[1], unit="MW")[
        ["year", "border", "from_node", "to_node", "item", "direct", "indirect", "unit"]
    ]


def annual_inflow(df: pd.DataFrame) -> pd.Series:
    """Annual inflow energy per weather scenario from daily or weekly MWh."""
    ws = df[[c for c in df.columns if str(c).startswith("WS")]]
    if df.index.name == "WEEK":
        return ws.mean() * 365 / 7
    return ws.sum()


def extract_hydro_inflows(hydro_dir: Path, years: list[int]) -> pd.DataFrame:
    """
    Annual hydro inflow energy per node, technology, year and weather scenario.

    Parameters
    ----------
    hydro_dir
        The unpacked ``Hydro-Inflow`` folder.
    years
        The planning years.

    Returns
    -------
    :
        Columns ``market_node, technology, year, wscenario, value, unit``.
    """
    frames = []
    for year in years:
        for file in sorted((hydro_dir / "Hydro Inflows" / str(year)).glob("*.csv")):
            node, rest = file.stem.split("_Hydro_Inflows_")
            technology = rest.removesuffix(f"_{year}")
            energy = annual_inflow(pd.read_csv(file, index_col=0))
            frames.append(
                pd.DataFrame(
                    {
                        "market_node": node,
                        "technology": technology,
                        "year": year,
                        "wscenario": energy.index.str.removeprefix("WS").astype(int),
                        "value": energy.to_numpy(),
                        "unit": "MWh/a",
                    }
                )
            )
    return pd.concat(frames, ignore_index=True)


def extract_h2_imports(imports: Path, profiles: Path) -> pd.DataFrame:
    """
    Hydrogen import corridors with a flat capacity and its annual energy.

    A corridor with the capacity ``TIME-SERIES-DATA`` takes the annual mean of
    its hourly profile (D11 B of PR #280; F-H2-01 replaces the TYNDP bands).

    Parameters
    ----------
    imports
        ``Hydrogen/H2 IMPORTS GENERATORS PROPERTIES.xlsx``.
    profiles
        ``Hydrogen/H2 IMPORT PROFILES.xlsx``.

    Returns
    -------
    :
        The corridors as read (one row per year and corridor, columns in
        snake case, the sheet's ``SCENARIO`` as ``source_scenario``) plus
        ``p_nom_mw`` and ``energy_year_mwh`` (``p_nom_mw`` × 8760 h).

    Raises
    ------
    ValueError
        If a time-series corridor has no profile.
    """
    corridors = pd.read_excel(imports)
    corridors.columns = [
        str(c)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("[", "")
        .replace("]", "")
        .replace("/", "_per_")
        .replace("€", "eur")
        for c in corridors.columns
    ]
    corridors = corridors.loc[:, ~corridors.columns.str.startswith("unnamed")]
    # the sheet's own SCENARIO column ("All") would clash with the identity column
    corridors = corridors.rename(columns={"scenario": "source_scenario"})
    for column in corridors.columns:
        if corridors[column].dtype == object:
            corridors[column] = corridors[column].astype(str)
    profile_mean = pd.read_excel(profiles, index_col="Hour").mean()
    key = corridors["corridor"] + "-" + corridors["year"].astype(str)
    time_series = corridors["max_capacity_mw"] == "TIME-SERIES-DATA"
    missing = sorted(set(key[time_series]) - set(profile_mean.index))
    if missing:
        raise ValueError(f"H2 import corridors without a profile: {missing}")
    static = pd.to_numeric(corridors["max_capacity_mw"], errors="coerce")
    p_nom = key.map(profile_mean).where(time_series, static).fillna(0.0)
    return corridors.assign(p_nom_mw=p_nom, energy_year_mwh=p_nom * 8760)


def add_identity(df: pd.DataFrame, edition: str, scenario: str) -> pd.DataFrame:
    """
    Prefix a table with the edition and scenario columns.

    Raises
    ------
    ValueError
        If the table already has a column of that name.
    """
    clash = {"edition", "scenario"} & set(df.columns)
    if clash:
        raise ValueError(f"Extract table already has identity columns {clash}.")
    return df.assign(edition=edition, scenario=scenario)[
        ["edition", "scenario", *df.columns]
    ]


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("build_tyndp_extract_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)

    edition = str(snakemake.params.edition)
    scenario = snakemake.params.scenario
    pemmdb_dir = Path(snakemake.input.pemmdb)
    years = sorted(int(p.name) for p in pemmdb_dir.iterdir() if p.name.isdigit())
    wscenarios = {year: AVAILABLE_WSCENARIOS[year][0] for year in years}

    corridors = extract_h2_imports(
        Path(snakemake.input.h2_imports), Path(snakemake.input.h2_import_profiles)
    )
    tables = {
        "pemmdb_capacities": add_identity(
            extract_pemmdb_capacities(pemmdb_dir, years, wscenarios), edition, scenario
        ),
        "thermal_parameters": add_identity(
            extract_thermal_parameters(Path(snakemake.input.common_data)),
            edition,
            TYNDP_NO_SCENARIO,
        ),
        "ntc": add_identity(
            extract_ntc(Path(snakemake.input.elec_reference_grid)),
            edition,
            TYNDP_NO_SCENARIO,
        ),
        "hydro_inflows": add_identity(
            extract_hydro_inflows(Path(snakemake.input.hydro_inflows), years),
            edition,
            TYNDP_NO_SCENARIO,
        ),
        # the hydrogen tables name their own scenario (``All``: no split)
        "h2_imports": add_identity(corridors, edition, TYNDP_NO_SCENARIO),
    }
    for name, table in tables.items():
        path = snakemake.output[name]
        table.to_parquet(path, index=False)
        logger.info(f"Wrote {len(table)} rows to {path}.")
