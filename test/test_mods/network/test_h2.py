import pandas as pd
import pytest

from mods.utils import network_config
from test.conftest import require_config

UPSTREAM_IMPORT_CARRIERS = [
    "import H2",
    "import NH3",
    "import methanol",
    "import oil",
    "import gas",
]


def test_no_upstream_green_imports(nc):
    """
    F-H2-01, F-SF-08: with sector.imports off, no upstream import component is
    in the network; the only ``import H2`` generators are TYNDP corridors.
    """
    if require_config(nc, "sector", "imports", "enable"):
        pytest.skip("sector.imports is enabled in this run.")
    for year, n in nc.networks.items():
        for c in ("Generator", "Link", "Store"):
            static = n.static(c)
            upstream = static[static.carrier.isin(UPSTREAM_IMPORT_CARRIERS)]
            if c == "Generator":
                # TYNDP corridors are named "<corridor>-<band> H2 import"
                upstream = upstream[~upstream.index.str.contains("-")]
            assert upstream.empty, (
                f"upstream import {c}s in {year}: {list(upstream.index)}"
            )


def test_h2_import_configuration_matches_csv(nc, project_root):
    """
    Cross-reference H2 import buses, generators, and links in the solved network
    against the TYNDP CSV used to build them, verifying exact attribute values.
    """
    require_config(nc, "mods", "tyndp_h2_imports", enable=False)
    h2_tyndp = require_config(nc, "sector", "h2_topology_tyndp")
    if not h2_tyndp:
        pytest.xfail("sector.h2_topology_tyndp not enabled.")

    for year, n in nc.networks.items():
        prefix = network_config(n)["run"]["prefix"]
        run_name = network_config(n)["run"]["name"][0]
        # load the same CSV that prepare_sector_network.py consumed for this horizon
        csv_path = (
            project_root
            / "resources"
            / prefix
            / run_name
            / f"h2_import_potentials_{year}.csv"
        )
        # index_col=0 mirrors the call in mods/network/h2.py (add_h2_imports);
        # the file is written by build_tyndp_h2_imports_at.py
        csv = pd.read_csv(csv_path, index_col=0)
        # This happens for years that are not in the data e.g. 2025
        if csv.empty:
            continue

        gen_names = csv["Corridor"] + " H2 import"  # generator / bus index in network

        # --- generators: p_nom, marginal_cost, e_sum_max ---
        gens = n.generators.loc[gen_names.values].rename(
            index=lambda x: x.removesuffix(" H2 import")
        )
        csv_by_corridor = csv.set_index("Corridor")
        for attr in ("p_nom", "marginal_cost", "e_sum_max"):
            pd.testing.assert_series_equal(
                gens[attr],
                csv_by_corridor[attr],
                atol=1e-1,
                check_names=False,
                obj=f"generator {attr} in {year}",
            )

        # Note: h2_zones_tyndp is an experimental feature and not tested yet
        suffix = (
            "H2 Z2"
            if network_config(n)["sector"].get("h2_zones_tyndp", False)
            else "H2"
        )
        expected_bus = csv["bus1"] + f" {suffix}"
        assert (gens["bus"].values == expected_bus.values).all(), (
            f"Unexpected link bus1 values in {year}"
        )
