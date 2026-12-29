# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Unit tests for scripts/pypsa-at/build_tyndp_extract_at.py (F-OT-02-REQ-03)."""

import re
import subprocess
from pathlib import Path

import pandas as pd
import pytest
from build_tyndp_extract_at import (
    TABLES,
    add_identity,
    annual_inflow,
    extract_h2_imports,
    extract_ntc,
    extract_thermal_parameters,
)


def test_add_identity_prefixes_edition_and_scenario():
    out = add_identity(pd.DataFrame({"value": [1.0]}), "2026", "NT+")
    assert list(out.columns) == ["edition", "scenario", "value"]
    assert out.loc[0, "edition"] == "2026"
    assert out.loc[0, "scenario"] == "NT+"


def test_add_identity_refuses_a_column_clash():
    with pytest.raises(ValueError, match="identity columns"):
        add_identity(pd.DataFrame({"scenario": ["All"]}), "2026", "NT+")


def test_annual_inflow_sums_daily_values():
    daily = pd.DataFrame({"WS1": [1.0] * 365, "WS2": [2.0] * 365})
    daily.index.name = "DAY"
    assert annual_inflow(daily).to_dict() == {"WS1": 365.0, "WS2": 730.0}


def test_annual_inflow_scales_weekly_means_to_a_year():
    weekly = pd.DataFrame({"WS1": [7.0] * 52})
    weekly.index.name = "WEEK"
    assert annual_inflow(weekly)["WS1"] == pytest.approx(365.0)


@pytest.fixture
def reference_grid(tmp_path):
    path = tmp_path / "ReferenceGrid_Electricity.xlsx"
    sheet = pd.DataFrame(
        {
            "Border": ["AT00-DE00", "AT00-CH00", None],
            "TY2026_2025TY Direct NTC (MW)": [4900.0, 1200.0, None],
            "TY2026_2025TY Indirect NTC (MW)": [4900.0, 1100.0, None],
            "Summary Direction 1": [8050.0, 1200.0, None],
            "Summary Direction 2": [7550.0, 1100.0, None],
            "P47_d": [3150.0, 0.0, None],
            "P47_in": [2650.0, 0.0, None],
        }
    )
    with pd.ExcelWriter(path) as writer:
        sheet.to_excel(writer, sheet_name="Year_2040", index=False)
    return path


def test_extract_ntc_keeps_reference_summary_and_nonzero_projects(reference_grid):
    ntc = extract_ntc(reference_grid).set_index(["border", "item"])
    assert set(ntc.index) == {
        ("AT00-DE00", "reference"),
        ("AT00-CH00", "reference"),
        ("AT00-DE00", "summary"),
        ("AT00-CH00", "summary"),
        ("AT00-DE00", "P47"),
    }
    row = ntc.loc[("AT00-DE00", "P47")]
    assert (row["year"], row["from_node"], row["to_node"]) == (2040, "AT00", "DE00")
    assert (row["direct"], row["indirect"]) == (3150.0, 2650.0)


def test_extract_thermal_parameters_reads_the_first_block(tmp_path):
    path = tmp_path / "PEMMDB_CommonData.xlsx"
    header = [None, "Category #", "Fuel", "Type", "Efficiency range", "Std eff",
              "CO2", "VOM"]  # fmt: skip
    rows = [
        ["ENTSO-E Market Modelling Database"] + [None] * 7,
        header,
        [None] * 8,
        [None, None, None, None, "%", "%", "kg / Net GJ", "€/MWh"],
        [None, 1, "Nuclear", "-", "30% - 35%", 0.33, 0, 9],
        [None, 2, "Hard coal", "old 1", "30% - 37%", 0.35, 94, 3.3],
        [None] * 8,
        [None, "Category #", "Other block", None, None, None, None, None],
        [None, 3, "Not read", "x", None, 0.9, 1, 1],
    ]
    with pd.ExcelWriter(path) as writer:
        pd.DataFrame(rows).to_excel(
            writer, sheet_name="Common Data", header=False, index=False
        )
    out = extract_thermal_parameters(path)
    wide = out.pivot_table(index=["fuel", "type"], columns="parameter", values="value")
    assert set(wide.index) == {("Nuclear", ""), ("Hard coal", "old 1")}
    assert wide.loc[("Hard coal", "old 1"), "co2_factor"] == 94
    assert wide.loc[("Nuclear", ""), "efficiency"] == 0.33
    assert set(out["market_node"]) == {"all"}


def _h2_files(tmp_path, capacities, profile_columns):
    imports = tmp_path / "imports.xlsx"
    profiles = tmp_path / "profiles.xlsx"
    pd.DataFrame(
        {
            "YEAR": [2030] * len(capacities),
            "SCENARIO": ["All"] * len(capacities),
            "CORRIDOR": list(capacities),
            "MAX CAPACITY [MW]": list(capacities.values()),
            "Unnamed: 4": [None] * len(capacities),
        }
    ).to_excel(imports, index=False)
    pd.DataFrame({"Hour": [1, 2], **profile_columns}).to_excel(profiles, index=False)
    return imports, profiles


def test_extract_h2_imports_renames_the_sheet_scenario(tmp_path):
    files = _h2_files(
        tmp_path, {"TN-ITh2-LOW": "TIME-SERIES-DATA"}, {"TN-ITh2-LOW-2030": [0.0, 5.0]}
    )
    corridors = extract_h2_imports(*files)
    assert list(corridors.columns) == [
        "year",
        "source_scenario",
        "corridor",
        "max_capacity_mw",
        "p_nom_mw",
        "energy_year_mwh",
    ]


def test_extract_h2_imports_flat_capacity_from_profile_mean_or_static(tmp_path):
    files = _h2_files(
        tmp_path,
        {"TN-ITh2-LOW": "TIME-SERIES-DATA", "NO-NLh2-LOW": 300},
        {"TN-ITh2-LOW-2030": [0.0, 5.0]},
    )
    corridors = extract_h2_imports(*files).set_index("corridor")
    assert corridors.loc["TN-ITh2-LOW", "p_nom_mw"] == 2.5
    assert corridors.loc["NO-NLh2-LOW", "p_nom_mw"] == 300
    assert corridors.loc["NO-NLh2-LOW", "energy_year_mwh"] == 300 * 8760


def test_extract_h2_imports_fails_without_a_profile(tmp_path):
    files = _h2_files(
        tmp_path, {"TN-ITh2-LOW": "TIME-SERIES-DATA"}, {"DZ-ITh2-LOW-2030": [1.0, 1.0]}
    )
    with pytest.raises(ValueError, match="TN-ITh2-LOW-2030"):
        extract_h2_imports(*files)


# --------------------------------------------------------------------------
# Registry, repository and archive (F-OT-02-REQ-02 c5, REQ-03 c1 and c3)
# --------------------------------------------------------------------------

ROOT = Path(__file__).parents[1]
TYNDP_DATASETS = {"tyndp_2026", "tyndp-extract-at", "tyndp-projects"}


def _tyndp_rows() -> pd.DataFrame:
    registry = pd.read_csv(
        ROOT / "data" / "pypsa-at" / "versions.csv", dtype=str, na_filter=False
    )
    return registry[registry["dataset"].isin(TYNDP_DATASETS)]


def test_registry_names_edition_retrieval_date_and_status():
    rows = _tyndp_rows()
    assert set(rows["dataset"]) == TYNDP_DATASETS
    for row in rows.itertuples():
        assert re.search(r"TYNDP 20\d\d", row.note), row
        assert re.search(r"retrieved \d{4}-\d{2}-\d{2}", row.note), row
        assert re.search(r"\b(draft|final)\b", row.note), row


def test_no_tyndp_excel_file_is_tracked():
    files = subprocess.run(
        ["git", "ls-files", "*.xlsx", "*.xlsm", "*.xls"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    tyndp = [f for f in files if re.search(r"tyndp|pemmdb", f, re.IGNORECASE)]
    assert not tyndp, f"TYNDP Excel files in the repository: {tyndp}"


@pytest.mark.parametrize("table", TABLES)
def test_rebuild_equals_the_archive(table: str):
    """Runs where both the rebuilt and the archived extract of a version exist."""
    folder = ROOT / "data" / "tyndp-extract-at"
    pairs = [
        (build, folder / "archive" / build.parent.name / build.name)
        for build in sorted((folder / "build").glob(f"*/{table}.parquet"))
    ]
    pairs = [(b, a) for b, a in pairs if a.exists()]
    if not pairs:
        pytest.skip("no version with both a rebuilt and an archived extract")
    for build, archive in pairs:
        pd.testing.assert_frame_equal(pd.read_parquet(build), pd.read_parquet(archive))
