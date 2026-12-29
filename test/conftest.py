# SPDX-FileCopyrightText: Contributors to PyPSA-Eur <https://github.com/pypsa/pypsa-eur>
#
# SPDX-License-Identifier: MIT

import pathlib
import zipfile
from collections.abc import Callable
from functools import reduce
from urllib.request import urlretrieve

import geopandas as gpd
import pandas as pd
import pypsa
import pytest
import yaml

# --- START: Block Maintained by PyPSA-AT ---
# Imports of the AT fixtures below
from pypsa import NetworkCollection

from evals.fileio import read_networks
from evals.utils import get_latest_results_folder
from mods.utils import network_config
from scripts._helpers import get_rdir, get_run_path, load_data_versions
from test.reference_values import REDUCED_NETWORK_RELAXATIONS
from test.workflow_graph import CONFIGS, graph

# --- END: Block Maintained by PyPSA-AT ---


@pytest.fixture(scope="function")
def scigrid_network():
    return pypsa.examples.scigrid_de(from_master=True)


@pytest.fixture(scope="function")
def ac_dc_network():
    return pypsa.examples.ac_dc_meshed(from_master=True)


@pytest.fixture(scope="session")
def config():
    path_config = pathlib.Path(pathlib.Path.cwd(), "config", "config.default.yaml")
    with open(path_config) as file:
        config_dict = yaml.safe_load(file)
    return config_dict


@pytest.fixture(scope="function")
def buses_dataframe():
    return pd.DataFrame(
        {
            "bus_id": [5231, 5232],
            "voltage": [380.0, 380.0],
            "dc": ["f", "f"],
            "symbol": ["Substation", "Substation"],
            "under_construction": ["f", "f"],
            "x": [6.8884, 6.8894],
            "y": [45.6783, 45.6793],
            "country": ["IT", "IT"],
            "geometry": ["POINT (6.8884 45.6783)", "POINT (6.8894 45.6793)"],
        },
        index=[5090, 5091],
    )


@pytest.fixture(scope="function")
def converters_dataframe():
    return pd.DataFrame(
        {
            "converter_id": "convert_5231_5232",
            "bus0": 5231,
            "bus1": 5232,
            "voltage": 380.0,
            "geometry": "'LINESTRING(6.8884 45.6783 ",
            "": "6.8894 45.6793)'",
        },
        index=[0],
    )


@pytest.fixture(scope="function")
def lines_dataframe():
    return pd.DataFrame(
        {
            "line_id": "line_5231_5232",
            "bus0": 5231,
            "bus1": 5232,
            "voltage": 380.0,
            "circuits": 1.0,
            "length": 1000.0,
            "underground": "t",
            "under_construction": "f",
            "geometry": "'LINESTRING(6.8884 45.6783 ",
            "": "6.8894 45.6793)'",
        },
        index=[0],
    )


@pytest.fixture(scope="function")
def links_dataframe():
    return pd.DataFrame(
        {
            "link_id": "link_5231_5232",
            "bus0": 5231,
            "bus1": 5232,
            "voltage": 380.0,
            "p_nom": 600.0,
            "length": 1000.0,
            "underground": "t",
            "under_construction": "f",
            "geometry": "'LINESTRING(6.8884 45.6783 ",
            "": "6.8894 45.6793)'",
        },
        index=[0],
    )


@pytest.fixture(scope="function")
def transformers_dataframe():
    return pd.DataFrame(
        {
            "transformer_id": "transf_5231_5232",
            "bus0": 5231,
            "bus1": 5232,
            "voltage": 380.0,
            "geometry": "'LINESTRING(6.8884 45.6783 ",
            "": "6.8894 45.6793)'",
        },
        index=[0],
    )


@pytest.fixture(scope="function")
def download_natural_earth(tmpdir):
    url = "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_0_countries_deu.zip"
    directory_to_extract_to = pathlib.Path(tmpdir, "folder")
    zipped_filename = "ne_10m_admin_0_countries_deu.zip"
    path_to_zip_file, headers = urlretrieve(url, zipped_filename)
    with zipfile.ZipFile(path_to_zip_file, "r") as zip_ref:
        zip_ref.extractall(directory_to_extract_to)
    natural_earth_shape_file_path = pathlib.Path(
        directory_to_extract_to, "ne_10m_admin_0_countries_deu.shp"
    )
    yield natural_earth_shape_file_path
    pathlib.Path(zipped_filename).unlink(missing_ok=True)
    pathlib.Path(natural_earth_shape_file_path).unlink(missing_ok=True)


# Disable because of unreliable data download
# @pytest.fixture(scope="function")
# def download_eez(tmpdir):
#     url = "https://data.pypsa.org/workflows/eur/eez/v12_20231025/World_EEZ_v12_20231025_LR.zip"
#     zipped_filename = "World_EEZ_v12_20231025_LR.zip"
#     zipped_filename_path = pathlib.Path(tmpdir, zipped_filename)
#     urlretrieve(url, zipped_filename_path)
#     unpack_archive(zipped_filename_path, tmpdir)
#     output_path = pathlib.Path(
#         tmpdir, "World_EEZ_v12_20231025_LR", "eez_v12_lowres.gpkg"
#     )
#     yield output_path
#     pathlib.Path(output_path).unlink(missing_ok=True)


@pytest.fixture(scope="function")
def italy_shape(download_natural_earth, tmpdir):
    shape_file = gpd.read_file(download_natural_earth)
    fieldnames = (
        shape_file[x].where(lambda s: s != "-99")
        for x in ("ISO_A2", "WB_A2", "ADM0_A3")
    )
    shape_file["name"] = reduce(
        lambda x, y: x.fillna(y), fieldnames, next(fieldnames)
    ).str[:2]
    italy_shape_file = shape_file.loc[shape_file.name.isin(["IT"])]
    italy_shape_file_path = pathlib.Path(tmpdir, "italy_shape.geojson")
    italy_shape_file.to_file(italy_shape_file_path, driver="GeoJSON")
    yield italy_shape_file_path


# --- START: Block Maintained by PyPSA-AT ---
# AT fixtures: solved networks, configuration and workflow graph
_ABSENT = object()

# mean time step of 1460 segments in a leap year
MAX_MEAN_STEP_HOURS = 8784 / 1460


def _get_config(config, keys, default=_ABSENT):
    """
    Retrieve a nested value from a config dict using a sequence of keys.

    Mirrors get_config() from rules/common.smk.
    """
    value = config
    for key in keys:
        if isinstance(value, list):
            value = value[key]
        else:
            value = value.get(key, default)
        if value == default:
            return default
    return value


# the TYNDP zone table of F-OT-02-REQ-01, read by unit tests without a run
TYNDP_ZONES_CSV = (
    pathlib.Path(__file__).parents[1] / "data" / "pypsa-at" / "tyndp_zones.csv"
)


def tyndp_extract_table(n, root: pathlib.Path, table: str) -> pd.DataFrame:
    """
    Read a table of the TYNDP extract that the run of a network resolved.

    Parameters
    ----------
    n
        A solved network whose ``n.meta`` holds the run config.
    root
        The project root directory.
    table
        The table name, e.g. ``pemmdb_capacities``.

    Returns
    -------
    :
        The rows of the run's TYNDP edition and scenario (F-OT-02-REQ-02).
    """
    from mods.utils import select_tyndp

    config = network_config(n)
    dataset = config["data"]["tyndp-extract-at"]
    versions = load_data_versions(
        *(root / file for file in config["data"]["version_files"])
    )
    rows = versions[
        (versions["dataset"] == "tyndp-extract-at")
        & (versions["source"] == dataset["source"])
        & versions["supported"]
    ]
    if dataset["version"] == "latest":
        rows = rows[rows["latest"]]
    else:
        rows = rows[rows["version"] == str(dataset["version"])]
    folder = root / "data" / "tyndp-extract-at" / dataset["source"]
    path = folder / rows["version"].squeeze() / f"{table}.parquet"
    return select_tyndp(pd.read_parquet(path), config["mods"]["tyndp"], table)


def run_resource_path(n, root: pathlib.Path, filename: str) -> pathlib.Path:
    """
    Return the path of a resource file of the run that produced a network.

    Resolves the path as the workflow's ``resources()`` provider does, with
    the run's ``shared_resources`` policy and the ``{run}`` wildcard of the
    scenario.

    Parameters
    ----------
    n
        A solved network whose ``n.meta`` holds the run config.
    root
        The project root directory.
    filename
        The file name inside the resources folder.

    Returns
    -------
    :
        The path of the resource file.
    """
    config = network_config(n)
    run = config["run"]
    rdir = get_rdir(run).format(run=config["wildcards"].get("run"))
    shared = run["shared_resources"]
    return root / get_run_path(
        filename, "resources/", rdir, shared["policy"], shared["exclude"]
    )


def require_config(nc, *keys, **condition):
    """
    Extract a config entry from all networks and skip if it matches a condition.

    Navigates n.meta using *keys for every network in nc, then checks the condition
    sub-key against the provided value. Fails hard if the config entry is absent or
    inconsistent across networks. Skips if the condition key equals the condition value.

    Parameters
    ----------
    nc
        Collection of solved networks.
    *keys
        Key path into n.meta, e.g. "mods", "net_zero_electricity".
    **condition
        Single keyword argument specifying the skip condition, e.g. enable=False.

    Returns
    -------
    :
        The config entry found at the key path, shared across all networks.
    """
    if condition == {}:
        cond_key, cond_val = None, None
    elif len(condition) == 1:
        cond_key, cond_val = next(iter(condition.items()))
    elif len(condition) != 1:
        raise ValueError(
            "require_config requires exactly one keyword condition, e.g. enable=False"
        )

    entries = {
        year: _get_config(network_config(n), keys) for year, n in nc.networks.items()
    }

    key_repr = ".".join(keys)

    # fail if key was not found in any config
    if all(v is _ABSENT for v in entries.values()):
        pytest.fail(f"config '{key_repr}' absent in all networks")

    # fail if key was found in one, but not all configs
    absent = [k for k, v in entries.items() if v is _ABSENT]
    if absent:
        pytest.fail(
            f"config '{key_repr}' absent in {absent} but present in other networks"
        )

    # fail if key is set differently across networks
    present = list(entries.values())
    if not all(v == present[0] for v in present[1:]):
        pytest.fail(f"config '{key_repr}' differs across networks: {entries}")

    # this is the desired config entry
    cfg = present[0]

    # make sure the condition key is in the config
    if cond_key is not None and cond_key not in cfg:
        raise ValueError(f"config '{key_repr}' does not contain key '{cond_key}'")

    # the feature under test is switched off
    if cond_key is not None and cfg[cond_key] == cond_val:
        pytest.skip(f"config '{key_repr}.{cond_key}' == {cond_val!r}")

    return cfg


def require_resolution(nc: NetworkCollection) -> None:
    """
    Skip a check of peaks, storage rates, dispatch or prices on a coarse run.

    Such a check needs at least the time steps of ``1460seg``. The mean step
    decides, because single segments are longer than the mean.

    Parameters
    ----------
    nc
        Collection of solved networks.
    """
    for n in nc.networks:
        mean_step = n.snapshot_weightings["generators"].sum() / len(n.snapshots)
        if mean_step > MAX_MEAN_STEP_HOURS:
            pytest.skip(
                f"resolution: the mean time step of {mean_step:.1f} h is coarser "
                "than 1460seg"
            )


@pytest.fixture(scope="session")
def result_path(pytestconfig) -> pathlib.Path:
    """
    The result folder given with ``--result-path``, else the newest one (with a warning).
    """
    import warnings

    result_path = pytestconfig.getoption("result_path")
    if result_path:
        return pathlib.Path(result_path)
    latest = get_latest_results_folder()
    warnings.warn(
        f"No --result-path given; the AT tests use the newest result folder "
        f"{latest}. Pass --result-path to test a specific run.",
        stacklevel=1,
    )
    return latest


@pytest.fixture(scope="session")
def project_root(pytestconfig) -> pathlib.Path:
    return pytestconfig.rootpath


@pytest.fixture(scope="session")
def run_resource(
    project_root: pathlib.Path,
) -> Callable[..., pd.DataFrame]:
    """
    Read a CSV table from the resources folder of the run that produced a network.

    Tables that only tests read are not attached to the solved network
    (F-SC-08-REQ-01); tests read them from the source tree.
    """

    def read(n: pypsa.Network, filename: str, **kwargs) -> pd.DataFrame:
        return pd.read_csv(run_resource_path(n, project_root, filename), **kwargs)

    return read


@pytest.fixture(scope="session")
def eval_path(result_path: pathlib.Path) -> pathlib.Path:
    """Retrieve the evaluation path from CLI argument."""
    return pathlib.Path(result_path) / "evaluation"


@pytest.fixture(scope="session")
def json_path(eval_path: pathlib.Path) -> pathlib.Path:
    """Build the JSON result path."""
    return eval_path / "JSON"


@pytest.fixture(scope="session")
def nc(result_path: pathlib.Path) -> NetworkCollection:
    """Load the networks."""
    return read_networks(result_path)


# --- END: Block Maintained by PyPSA-AT ---


def pytest_addoption(parser):
    # --- START: Block Maintained by PyPSA-AT ---
    # Result folder of the solved run for AT tests
    parser.addoption(
        "--result-path", action="store", help="Path to the ESM results folder."
    )
    # --- END: Block Maintained by PyPSA-AT ---
    parser.addoption(
        "--fix",
        action="store_true",
        help="Attempt fix of issues in the data versions layer CSV files and the default config YAML & schema JSON.",
    )
    parser.addoption(
        "--validate-config",
        nargs="+",
        default=[],
        metavar="CONFIGFILE",
        help="Config files to check for keys that are not part of the config schema.",
    )


# --- START: Block Maintained by PyPSA-AT ---
# AT marker and its automatic use for tests of solved networks
def pytest_report_header(config) -> str | None:
    """Name the result folder of the AT tests at the top of the test output."""
    if result_path := config.getoption("result_path"):
        return f"AT tests run on the results in {result_path}"
    return None


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers",
        "AT: integration test that loads solved networks via --result-path "
        "(auto-applied to any test using the `nc` fixture)",
    )
    config.addinivalue_line(
        "markers",
        "upstream_contract(domain, behaviour, at_code): pins upstream behaviour "
        "PyPSA-AT relies on (F-EQ-05-REQ-01)",
    )
    config.addinivalue_line(
        "markers",
        "upstream_workaround(domain, upstream, location, removal): fails when a "
        "workaround of an upstream defect stops working (F-EQ-05-REQ-02)",
    )


UPSTREAM_MARKER_ARGS = {
    "upstream_contract": {"domain", "behaviour", "at_code"},
    "upstream_workaround": {"domain", "upstream", "location", "removal"},
}


def check_upstream_markers(items):
    """Fail the collection if an upstream marker lacks one of its arguments."""
    for item in items:
        for name, required in UPSTREAM_MARKER_ARGS.items():
            for mark in item.iter_markers(name):
                given = {k for k, v in mark.kwargs.items() if str(v).strip()}
                if missing := required - given:
                    raise pytest.UsageError(
                        f"{item.nodeid}: {name} lacks {sorted(missing)}"
                    )


def pytest_collection_modifyitems(config, items):
    """Auto-apply the AT mark to any test that (transitively) requests the `nc` fixture."""
    for item in items:
        if "nc" in getattr(item, "fixturenames", ()):
            item.add_marker(pytest.mark.AT)
    check_upstream_markers(items)


@pytest.fixture(scope="session")
def reduced_network(nc) -> bool:
    """Whether the networks come from a run with ``mods.full_network.enable: false``."""
    return any(
        not network_config(n)
        .get("mods", {})
        .get("full_network", {})
        .get("enable", True)
        for n in nc
    )


@pytest.fixture
def reduced_network_relaxed(request, reduced_network) -> bool:
    """
    Whether the requesting test runs relaxed for a reduced test network.

    Unlisted tests in ``test/reference_values.py`` still relax, with a warning.
    """
    import warnings

    name = request.node.originalname
    if reduced_network and name not in REDUCED_NETWORK_RELAXATIONS:
        warnings.warn(
            f"{name} relaxes for the reduced network but is not listed in "
            "REDUCED_NETWORK_RELAXATIONS of "
            "test/reference_values.py; add it with the reason.",
            stacklevel=1,
        )
    return reduced_network


@pytest.fixture(scope="session", params=list(CONFIGS))
def workflow_graph(request):
    """
    The ``all_at`` job graph per configuration in ``CONFIGS``, built once per run.

    Maps each graph test module to its summary, see ``test/workflow_graph.py``.
    """
    return graph(*CONFIGS[request.param])


# --- END: Block Maintained by PyPSA-AT ---
