from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
from pypsa import Network, NetworkCollection

from mods.constants import HYDRO_CARRIER_MAPPING
from mods.utils import network_config, resolve_tyndp_locations
from scripts._helpers import load_costs, load_data_versions
from scripts.add_electricity import load_and_aggregate_powerplants
from test.conftest import require_config, run_resource_path

AT_ROR_MAX = ("AT", "ror", "Generator-p_nom", "max")


def _reverse_dict(d: dict[Any, Any]) -> dict[Any, list[Any]]:
    rev = defaultdict(list)
    for key, value in d.items():
        rev[value].append(key)
    return dict(rev)


def _uses_klien_ror_corridor(n: Network, year: int) -> bool:
    """
    Whether the AT ror upper bound for ``year`` comes from the KLIEN corridor.

    The base planning horizon always keeps its PEMMDB row.
    """
    enabled = network_config(n)["mods"]["update_hydro_capacities_AT"]["enable"]
    return enabled and year != min(network_config(n)["planning_horizons"])


def _is_at_ror_max(df: pd.DataFrame, region: str) -> pd.Series:
    """Mask selecting the AT ror p_nom_max row of a (carrier, variable, sense) frame."""
    at, carrier, variable, sense = AT_ROR_MAX
    return (
        (region == at)
        & (df["carrier"] == carrier)
        & (df["variable"] == variable)
        & (df["sense"] == sense)
    )


def _aggregated_powerplants(n: Network, root: Path) -> pd.DataFrame:
    """The power plants of the run, aggregated as the AT hydro update reads them."""
    config = network_config(n)
    cost_year = config["costs"].get("year") or config["planning_horizons"][-1]
    clustering = config["clustering"]
    return load_and_aggregate_powerplants(
        run_resource_path(n, root, "powerplants.csv"),
        load_costs(run_resource_path(n, root, f"costs_{cost_year}_processed.csv")),
        clustering["consider_efficiency_classes"],
        clustering["aggregation_strategies"],
        clustering["exclude_carriers"],
    )


def _tyndp_folder(n: Network, root: Path) -> Path:
    """The data folder of the TYNDP dataset the run resolved."""
    config = network_config(n)["data"]
    dataset = config["tyndp"]
    versions = load_data_versions(*(root / file for file in config["version_files"]))
    rows = versions[
        (versions["dataset"] == "tyndp")
        & (versions["source"] == dataset["source"])
        & versions["supported"]
    ]
    if dataset["version"] == "latest":
        rows = rows[rows["latest"]]
    else:
        rows = rows[rows["version"] == dataset["version"]]
    return root / "data" / "tyndp" / dataset["source"] / rows["version"].squeeze()


def test_build_trajectories_capacity(nc: NetworkCollection, project_root: Path) -> None:
    """
    Tests whether the values of the trajectories_{cluster}.csv resource file match the PEMMDB input data.

    The AT ``ror`` upper bound is excluded when it comes from the KLIEN corridor; that
    row is covered by ``test_build_trajectories_klien_ror_at``.
    """
    require_config(nc, "mods", "trajectories", enable=False)
    for year, n in nc.networks.items():
        # resolve the location mapping for the run's clustering configuration
        location_mapping = resolve_tyndp_locations(
            network_config(n)["clustering"]["administrative"],
            network_config(n)["mods"]["modify_nuts3_shapes"]["clustering"],
        )
        PYPSA_TO_TYNDP_LOCATIONS = _reverse_dict(location_mapping)
        trajectories = pd.read_csv(
            run_resource_path(n, project_root, "trajectories.csv")
        )
        powerplants = _aggregated_powerplants(n, project_root)
        trajectories = trajectories[trajectories["year"] == int(year)]
        input_path = _tyndp_folder(n, project_root) / "Hydro Inflows" / year
        for (region,), actual in trajectories.groupby(["region"]):
            if (actual["value"] == 0).all():
                continue
            if region not in PYPSA_TO_TYNDP_LOCATIONS:
                # the regional AT ror rows of the KLIEN corridor have no PEMMDB
                # counterpart; they are covered by test_build_trajectories_klien_ror_at
                assert _uses_klien_ror_corridor(n, int(year)) and region.startswith(
                    "AT"
                )
                continue
            actual = actual[["carrier", "variable", "sense", "value"]].reset_index(
                drop=True
            )

            input_files = []
            for tyndp_region in PYPSA_TO_TYNDP_LOCATIONS[region]:
                input_files = [
                    *input_files,
                    *list(
                        input_path.glob(
                            f"PEMMDB_{tyndp_region}*_Hydro_Inflows_{year}.xlsx"
                        )
                    ),
                ]
            if len(input_files) == 0:
                raise ValueError(
                    f"Found no input data file for region {region} and year {year}"
                )
            market_data_list = []
            for file in input_files:
                market_data_list.append(
                    pd.read_excel(
                        file, sheet_name="MarketNodeInfo", header=5, index_col=0
                    )
                )
            expected_df = sum(market_data_list)
            expected_df = expected_df.reset_index()
            expected_df.columns = ["technology", "value"]
            expected_df[["carrier", "variable", "sense"]] = pd.DataFrame(
                expected_df["technology"].map(HYDRO_CARRIER_MAPPING).tolist(),
                index=expected_df.index,
            )
            expected_df = expected_df.dropna()
            expected_df = (
                expected_df.groupby(["carrier", "variable", "sense"])["value"]
                .sum()
                .abs()
                .reset_index()
            )
            # PEMMDB storage volumes are GWh, the network's Store-e_nom is MWh
            is_volume = expected_df["variable"] == "Store-e_nom"
            expected_df.loc[is_volume, "value"] *= 1e3
            ppl_filtered = powerplants[
                powerplants["bus"].str.startswith(region)
                & powerplants["carrier"].isin(
                    set(expected_df["carrier"].str.split(" ", n=1).str[0])
                )
            ]
            expected_df = expected_df[
                expected_df["carrier"]
                .str.split(" ", n=1)
                .str[0]
                .isin(ppl_filtered["carrier"])
            ]
            if _uses_klien_ror_corridor(n, int(year)):
                expected_df = expected_df[~_is_at_ror_max(expected_df, region)]
                actual = actual[~_is_at_ror_max(actual, region)]
            pd.testing.assert_frame_equal(
                expected_df.reset_index(drop=True),
                actual.reset_index(drop=True),
                check_dtype=False,
            )


def test_build_trajectories_klien_ror_at(nc: NetworkCollection, run_resource) -> None:
    """
    Tests whether the AT ror upper bounds in trajectories_{cluster}.csv match the KLIEN corridor.

    The corridor is the klien_ror_trajectory.csv resource file built by
    ``build_klien_hydro_trajectory_at``, one row per Austrian region and horizon. The
    base planning horizon keeps its national PEMMDB row and is therefore not compared.
    """
    require_config(nc, "mods", "update_hydro_capacities_AT", enable=False)
    for year, n in nc.networks.items():
        if not _uses_klien_ror_corridor(n, int(year)):
            continue
        corridor = run_resource(n, "klien_ror_trajectory.csv")
        corridor = corridor[corridor["year"] == int(year)].set_index("region")
        trajectories = run_resource(n, "trajectories.csv")
        trajectories = trajectories[trajectories["year"] == int(year)].set_index(
            ["region", "carrier", "variable", "sense"]
        )
        assert not corridor.empty, f"KLIEN corridor has no entry for {year}"
        assert AT_ROR_MAX not in trajectories.index, (
            f"national AT ror p_nom_max row still present in {year}"
        )
        for region, row in corridor.iterrows():
            key = (region, "ror", "Generator-p_nom", "max")
            assert key in trajectories.index, (
                f"{region} ror p_nom_max row missing {year}"
            )
            assert trajectories.loc[key, "value"] == pytest.approx(row["value"]), (
                f"{region} ror p_nom_max {year}: trajectories "
                f"{trajectories.loc[key, 'value']} != KLIEN corridor {row['value']}"
            )
            # the corridor must grow from the calibrated fleet, never shrink it
            assert row["value"] >= row["existing_ror_mw"]


def test_storage_volumes_are_converted_to_mwh():
    from build_capacity_trajectories_at import convert_storage_volumes_to_mwh

    index = pd.MultiIndex.from_tuples(
        [
            (2030, "AT", "hydro store", "Store-e_nom", "max"),
            (2030, "AT", "hydro discharger", "Link-p_nom", "max"),
        ],
        names=["year", "region", "carrier", "variable", "sense"],
    )
    market_info = pd.Series([769.0, 2787.0], index=index, name="value")

    out = convert_storage_volumes_to_mwh(market_info)

    assert out.iloc[0] == pytest.approx(769_000.0)
    assert out.iloc[1] == pytest.approx(2787.0)
    assert market_info.iloc[0] == pytest.approx(769.0)


def _corridor_snakemake(tmp_path, enabled: bool = True):
    from types import SimpleNamespace

    corridor = tmp_path / "klien_ror_trajectory.csv"
    pd.DataFrame(
        {
            "year": [2025, 2025, 2030, 2030],
            "region": ["AT121", "AT130", "AT121", "AT130"],
            "value": [5000.0, 1000.0, 5300.0, 1100.0],
        }
    ).to_csv(corridor, index=False)
    return SimpleNamespace(
        params=SimpleNamespace(
            update_hydro_capacities_AT=enabled, planning_horizons=[2025, 2030]
        ),
        input=SimpleNamespace(klien_ror_trajectory=str(corridor)),
    )


def _trajectories(ror_min_2030: float) -> pd.Series:
    index = pd.MultiIndex.from_tuples(
        [
            ("2025", "AT", "ror", "Generator-p_nom", "max"),
            ("2030", "AT", "ror", "Generator-p_nom", "max"),
            ("2030", "AT", "ror", "Generator-p_nom", "min"),
        ],
        names=["year", "region", "carrier", "variable", "sense"],
    )
    return pd.Series([0.0, 7000.0, ror_min_2030], index=index, name="value")


def test_klien_corridor_replaces_the_national_row_in_later_horizons(tmp_path):
    from build_capacity_trajectories_at import apply_klien_hydro_buildout_at

    out = apply_klien_hydro_buildout_at(
        _trajectories(0.0), _corridor_snakemake(tmp_path)
    )

    # the base year keeps its national PEMMDB row
    assert out[("2025", "AT", "ror", "Generator-p_nom", "max")] == 0.0
    assert ("2025", "AT121", "ror", "Generator-p_nom", "max") not in out.index
    # later horizons carry one row per region and no national row
    assert ("2030", "AT", "ror", "Generator-p_nom", "max") not in out.index
    assert out[("2030", "AT121", "ror", "Generator-p_nom", "max")] == pytest.approx(
        5300.0
    )
    assert out[("2030", "AT130", "ror", "Generator-p_nom", "max")] == pytest.approx(
        1100.0
    )
    assert out.index.names == ["year", "region", "carrier", "variable", "sense"]
    assert out.index.is_monotonic_increasing


def test_klien_corridor_disabled_keeps_the_national_row(tmp_path):
    from build_capacity_trajectories_at import apply_klien_hydro_buildout_at

    out = apply_klien_hydro_buildout_at(
        _trajectories(0.0), _corridor_snakemake(tmp_path, enabled=False)
    )

    assert out[("2030", "AT", "ror", "Generator-p_nom", "max")] == pytest.approx(7000.0)


def test_klien_corridor_below_lower_bound_raises(tmp_path):
    from build_capacity_trajectories_at import apply_klien_hydro_buildout_at

    with pytest.raises(ValueError, match="exceeds the KLIEN corridor"):
        apply_klien_hydro_buildout_at(
            _trajectories(6500.0), _corridor_snakemake(tmp_path)
        )
