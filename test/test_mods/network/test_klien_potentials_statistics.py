# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""End-to-end tests verifying p_nom_max bounds against KLIEN and TYNDP input data."""

import pandas as pd
import pytest

from mods.utils import network_config
from test.conftest import require_config

_CARRIER_TO_KLIEN_FILE = {
    "solar rooftop": "nuts3_pv_buildings",
    "solar": "nuts3_pv_ground",
    "solar-hsat": "nuts3_pv_ground",
    "onwind": "nuts3_wind",
}


def _klien_scenario_column(meta) -> str:
    cfg = meta["mods"]["klien_potential_limits"]
    if cfg["use_technical_potentials"]:
        return "C_technical_potential"
    return f"C_{cfg['year']}_{cfg['ambition']}_{cfg['climate_scenario']}"


def test_klien_potentials(nc, project_root, is_testrun):
    """
    Verify AT extendable generator p_nom_max against KLIEN study input data for all
    planning horizons and carriers.

    technical_potential(at_port="0") recovers the KLIEN ceiling algebraically: the
    land-use constraint deduction in solve_network cancels with non-extendable p_nom.
    When installed capacity already exceeds the KLIEN ceiling, add_land_use_constraint
    clamps p_nom_max to the installed value; expected uses max(KLIEN, installed) to
    handle this case, mirroring the TYNDP test pattern.
    Only AT regions are compared. Skips when no KLIEN technologies are configured.
    """
    klien_cfg = require_config(nc, "mods", "klien_potential_limits", enable=False)
    technologies = klien_cfg["technologies"]
    if not technologies:
        pytest.skip("klien_potential_limits.technologies is empty — nothing to verify.")

    # KLIEN column and file paths are global config — identical across planning horizons
    meta = network_config(nc["2030"])
    meta_data = meta["data"]["klien_potentials"]
    col = _klien_scenario_column(meta)
    klien_by_carrier = {
        carrier: pd.read_csv(
            project_root
            / "data"
            / "klien_potentials"
            / meta_data["source"]
            / meta_data["version"]
            / f"{_CARRIER_TO_KLIEN_FILE[carrier]}.csv",
            index_col=0,
        )[col]
        for carrier in technologies
    }

    stats_kwargs = dict(
        groupby=["location", "carrier"],
        aggregate_across_components=True,
        nice_names=False,
        drop_zero=False,
    )

    # actual: all planning horizons in one call via NetworkCollection statistics
    actual = nc.statistics.technical_potential(
        carrier=list(technologies), at_port="0", **stats_kwargs
    )
    actual.index.names = ["year", "location", "carrier"]
    actual = actual[
        actual.index.get_level_values("location").str.startswith("AT")
    ].sort_index()

    # expected: aggregate KLIEN NUTS3 potentials to each network location
    expected_vals = {}
    for year, location, carrier in actual.index:
        klien = klien_by_carrier[carrier]
        nuts3_mask = klien.index.str.startswith(location)
        if location == "AT33":
            nuts3_mask &= ~klien.index.str.startswith("AT333")
        expected_vals[(year, location, carrier)] = float(klien[nuts3_mask].sum())

    expect = pd.Series(
        expected_vals,
        index=pd.MultiIndex.from_tuples(
            list(expected_vals.keys()), names=["year", "location", "carrier"]
        ),
    ).sort_index()

    # When installed capacity exceeds the KLIEN ceiling, add_land_use_constraint clamps
    # p_nom_max to installed; technical_potential then returns installed rather than KLIEN.
    installed = nc.statistics.installed_capacity(
        carrier=list(technologies), at_port="0", **stats_kwargs
    )
    installed.index.names = ["year", "location", "carrier"]
    installed = installed[
        installed.index.get_level_values("location").str.startswith("AT")
    ]
    expect = expect.combine(installed.reindex(expect.index, fill_value=0.0), max)

    for carrier in actual.index.unique("carrier"):
        _actual = actual[actual.index.get_level_values("carrier") == carrier]
        _expect = expect[expect.index.get_level_values("carrier") == carrier]
        pd.testing.assert_series_equal(_actual, _expect, atol=1e-4, check_names=False)
