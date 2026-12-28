# SPDX-FileCopyrightText: Contributors to PyPSA-Eur <https://github.com/pypsa/pypsa-eur>
#
# SPDX-License-Identifier: MIT

from pathlib import Path
import yaml
from os.path import normpath, exists, join
from shutil import copyfile, move, rmtree
from dotenv import load_dotenv
from snakemake.utils import min_version

load_dotenv()

min_version("8.11")

from scripts._helpers import (
    get_rdir,
    get_scenarios,
    get_shadow,
    path_provider,
    script_path_provider,
)
from scripts.lib.validation.config import (
    migrate_deprecated_keys,
    normalize_config,
    validate_config,
    validate_scenarios,
)


configfile: "config/config.default.yaml"
configfile: "config/plotting.default.yaml"


if Path("config/config.yaml").exists() and yaml.safe_load(
    Path("config/config.yaml").read_text()
):

    configfile: "config/config.yaml"


# --- START: Block Maintained by PyPSA-AT ---
# Config stack: PyPSA-DE layer, AT10 default configuration, then the AT
# tech_colors overlay (last word on plotting).
configfile: "config/config.de.yaml"
configfile: "config/config.at.yaml"
configfile: "config/plotting.at.yaml"


# --- END: Block Maintained by PyPSA-AT ---


migrate_deprecated_keys(config)
validated = validate_config(config)
normalize_config(config, validated)

run = config["run"]
scenarios = get_scenarios(run)

validate_scenarios(config, scenarios)

RDIR = get_rdir(run)
PROJ_DIR = Path(workflow.snakefile).parent

shadow_config = get_shadow(run)

shared_resources = run["shared_resources"]["policy"]
exclude_from_shared = run["shared_resources"]["exclude"]
logs = path_provider("logs/", RDIR, shared_resources, exclude_from_shared)
_benchmark_provider = path_provider(
    "benchmarks/", RDIR, shared_resources, exclude_from_shared
)
resources = path_provider("resources/", RDIR, shared_resources, exclude_from_shared)
scripts = script_path_provider(PROJ_DIR)


def benchmarks(fn):
    """Return a benchmark file path, even if legacy directories already exist."""

    path = Path(_benchmark_provider(fn))
    if path.is_dir():
        # Preserve existing benchmark directories by placing the file inside.
        path = path / "benchmark.tsv"
    elif not path.suffix:
        path = path.with_suffix(".tsv")
    return str(path)


RESULTS = "results/" + RDIR
workflow.default_target = config["run"]["default_target_rule"]


localrules:
    purge,


wildcard_constraints:
    horizon=r"[0-9]{4}",
    # scenario names never contain "/": keeps {run} out of resource subfolders
    run=r"[^/]+",


include: "rules/common.smk"


# Data constants
OSM_DATASET = dataset_version("osm")
# --- START: Block Maintained by PyPSA-AT ---
KLIEN_POTENTIALS = dataset_version("klien_potentials")
NEA_AT = dataset_version("nea-at")
ENERGIEBILANZ_AT = dataset_version("energiebilanz-at")
ANLAGENREGISTER = dataset_version("anlagenregister")
KFZ_BESTAND_AT = dataset_version("kfz-bestand-at")
STATISTIK_AT_REGIONS = dataset_version("statistik-at-regions")
ECONTROL = dataset_version("e-control")
# One E-Control file has the year in its name. A `primary` row has the version
# `unknown` (F-DA-06-REQ-01), so `primary` takes the year of the `build` row.
ECONTROL_YEAR = (
    dataset_version("e-control", source="build", version="latest")["version"]
    if ECONTROL["source"] == "primary"
    else ECONTROL["version"]
)
GEONAMES_POSTAL_CODES_AT = dataset_version("geonames-postal-codes-at")
HEAT_DEMAND_DATASET = dataset_version("heat_demand_at")
FFE_INDUSTRY_LOAD_PROFILES = dataset_version("ffe_industry_load_profiles")
HEAT_DEMAND_DATASETS = {
    "WEM": {year: f"WEM_{year}.tif" for year in (2021, 2030, 2050)},
    "Transition": {year: f"Transition_{year}.tif" for year in (2030, 2050)},
}
WIND_POWER_AT = dataset_version("wind-production-at")
ENERGIEMOSAIK_AT = dataset_version("energiemosaik-at")
TYNDP_2026 = dataset_version("tyndp_2026")
TYNDP_EXTRACT_AT = dataset_version("tyndp-extract-at")
TYNDP_PROJECTS = dataset_version("tyndp-projects")


def repository_file(name: str) -> str:
    """Path of a data source that is a file in this repository (F-DA-01-REQ-01)."""
    return dataset_version(name)["url"].split("/blob/main/")[1]


GAS_NETWORK_AT = repository_file("gas-network-at")
GAS_STORAGE_AT = repository_file("gas-storage-at")
POSTAL_CODES_NUTS_AT = repository_file("postal-codes-nuts-at")

from mods.data_licences import check_paid_study, result_licence


def run_configs() -> dict[str, dict]:
    """Configuration per run name, scenario overrides included."""
    names = run["name"] if isinstance(run["name"], list) else [run["name"]]
    if not run["scenarios"]["enable"]:
        return {name: config for name in names}
    return {name: scenario_config(name) for name in names if name in scenarios}


# A paid study that reads non-commercial data stops here, before any job
# (F-DA-09-REQ-04).
check_paid_study(run_configs())

from functools import cache

AT_CODE_DIRS = ("mods/", "scripts/pypsa-at/", "evals/")


def _lazy_mods_names() -> dict[str, str]:
    """``_SUBMODULES`` of ``mods/__init__.py``: public name -> defining submodule."""
    import ast

    tree = ast.parse((PROJ_DIR / "mods/__init__.py").read_text())
    for node in tree.body:
        target = node.targets[0] if isinstance(node, ast.Assign) else None
        if isinstance(target, ast.Name) and target.id == "_SUBMODULES":
            return ast.literal_eval(node.value)
    return {}


def _imported_modules(path: Path) -> tuple[str, ...]:
    """Names of the modules a file imports, anywhere in the file."""
    import ast

    lazy = _lazy_mods_names()
    names = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.append(node.module)
            for alias in node.names:
                if node.module == "mods" and alias.name in lazy:
                    names.append(lazy[alias.name])
                else:
                    names.append(f"{node.module}.{alias.name}")
    return tuple(names)


_lazy_mods_names = cache(_lazy_mods_names)
_imported_modules = cache(_imported_modules)


def _module_file(name: str, search_dirs: tuple[Path, ...]) -> Path | None:
    """Source file of a module or package inside the repository, else None."""
    for base in search_dirs:
        path = base.joinpath(*name.split("."))
        if path.with_suffix(".py").is_file():
            return path.with_suffix(".py")
        if (path / "__init__.py").is_file():
            return path / "__init__.py"
    return None


def at_code(entry: str | Path, *loaded_scripts: str | Path) -> list[str]:
    """
    AT code files a rule's script loads, directly or transitively (F-WF-07).

    Snakemake reruns a job when its script changes, but not when a module the
    script imports changes, so rules declare these files as input. The search
    follows imports through all repository modules, upstream ones included,
    with the import path of a script job: the script's folder and the project
    root. ``from mods import X`` resolves to the submodule that defines ``X``
    (``mods/__init__.py`` loads lazily).

    Parameters
    ----------
    entry
        The rule's script.
    loaded_scripts
        Files the script loads by path, such as the custom extra functionality
        of the solve. They are always declared, also outside the AT folders
        or outside the project (then by absolute path).

    Returns
    -------
    :
        Paths relative to the project root, absolute outside of it.
    """
    entry = Path(entry).resolve()
    todo = [(entry, (entry.parent, PROJ_DIR))]
    found = set()
    for path in loaded_scripts:
        path = Path(path).resolve()
        todo.append((path, (path.parent, PROJ_DIR)))
        inside = path.is_relative_to(PROJ_DIR)
        found.add(path.relative_to(PROJ_DIR).as_posix() if inside else str(path))
    seen = set()
    while todo:
        path, search_dirs = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        rel = (
            path.relative_to(PROJ_DIR).as_posix()
            if path.is_relative_to(PROJ_DIR)
            else ""
        )
        if path != entry and rel.startswith(AT_CODE_DIRS):
            found.add(rel)
        for name in _imported_modules(path):
            parts = name.split(".")
            for i in range(1, len(parts) + 1):
                source = _module_file(".".join(parts[:i]), search_dirs)
                if source is not None:
                    todo.append((source, search_dirs))
    return sorted(found)


def custom_clustering_at(w: "snakemake.io.Wildcards") -> str:
    """Name of the AT custom clustering (F-WF-02).

    The AT code needs the name of the custom clustering. Runs without it
    follow once clustering.administrative is its single source (F-WF-08).
    """
    cfg = config_provider("mods", "modify_nuts3_shapes")(w)
    if not cfg["enable"]:
        raise ValueError(
            "mods.modify_nuts3_shapes.enable: false is not supported yet; "
            "the AT rules need the custom clustering."
        )
    return cfg["clustering"]


# --- END: Block Maintained by PyPSA-AT ---


include: "rules/collect.smk"
include: "rules/retrieve.smk"
include: "rules/build_electricity.smk"
include: "rules/build_sector.smk"
include: "rules/compose.smk"
include: "rules/solve.smk"
include: "rules/postprocess.smk"
include: "rules/development.smk"
# --- START: Block Maintained by PyPSA-AT ---
include: "rules/open-tyndp/retrieve.smk"  # raw TYNDP 2026 files for the extract build


# --- END: Block Maintained by PyPSA-AT ---


# Define output categories based on foresight mode
# This follows the same pattern as postprocess.smk for consistency

# Core outputs that always run
CORE_OUTPUTS = [
    RESULTS + "graphs/costs.pdf",
    RESULTS + "graphs/energy.pdf",
    RESULTS + "graphs/balances_energy.pdf",
]

# Network and timeseries plots (excluded for perfect foresight)
if config["foresight"] != "perfect":
    NETWORK_PLOT_OUTPUTS = [
        resources("maps/base_network.pdf"),
        resources("maps/clustered_network.pdf"),
        RESULTS + "maps/static/power_network_{horizon}.pdf",
    ]
    if config["sector"]["enabled"]:
        NETWORK_PLOT_OUTPUTS.append(RESULTS + "graphs/cop_profiles_{horizon}.html")
    TIMESERIES_OUTPUTS = [
        RESULTS + "graphs/balance_timeseries_{horizon}",
        RESULTS + "graphs/heatmap_timeseries_{horizon}",
    ]
else:
    NETWORK_PLOT_OUTPUTS = []
    TIMESERIES_OUTPUTS = []

# Myopic-specific outputs
if config["foresight"] == "myopic":
    MYOPIC_OUTPUTS = [RESULTS + "csvs/cumulative_costs.csv"]
else:
    MYOPIC_OUTPUTS = []


# --- START: Block Maintained by PyPSA-AT ---
include: "rules/pypsa-de/retrieve.smk"
include: "rules/pypsa-de/modifications.smk"


resources_shared = path_provider("resources/", RDIR, True, [])
logs_shared = path_provider("logs/", RDIR, True, [])
benchmarks_shared = path_provider("benchmarks/", RDIR, True, [])


# Each rules/pypsa-at/<name>.smk extends or overrides the upstream rules/<name>.smk
# and must be included after it.
include: "rules/pypsa-at/retrieve.smk"  # PyPSA-AT specific data retrieval
include: "rules/pypsa-at/build_electricity.smk"  # PyPSA-AT electricity build rules and overrides
include: "rules/pypsa-at/build_sector.smk"  # PyPSA-AT sector build rules and overrides
include: "rules/pypsa-at/compose.smk"  # PyPSA-AT inputs and params for compose_network
include: "rules/pypsa-at/solve.smk"  # PyPSA-AT specific solve rule extensions
include: "rules/pypsa-at/collect.smk"  # PyPSA-AT specific collect rules


# --- END: Block Maintained by PyPSA-AT ---


rule all:
    input:
        expand(CORE_OUTPUTS, run=config["run"]["name"]),
        (
            expand(
                NETWORK_PLOT_OUTPUTS,
                run=config["run"]["name"],
                horizon=config["planning_horizons"],
            )
            if NETWORK_PLOT_OUTPUTS
            else []
        ),
        (
            expand(
                TIMESERIES_OUTPUTS,
                run=config["run"]["name"],
                horizon=config["planning_horizons"],
            )
            if TIMESERIES_OUTPUTS
            else []
        ),
        (expand(MYOPIC_OUTPUTS, run=config["run"]["name"]) if MYOPIC_OUTPUTS else []),
        sector_network_plot_paths,
        balance_map_paths,


rule create_scenarios:
    output:
        config["run"]["scenarios"]["file"],
    script:
        "config/create_scenarios.py"


# fmt: off[next]
rule purge:
    run:
        import builtins

        do_purge = builtins.input(
            "Do you really want to delete all generated files?\n"
            "\t* resources\n"
            "\t* results\n"
            "\t* docs\n"
            "Downloaded files are kept.\n"
            "Delete all files in the folders above? [y/N] "
        )
        if do_purge == "y":

            # Remove the directories and recreate them with .gitkeep
            for dir_path in ["resources/", "results/"]:
                rmtree(dir_path, ignore_errors=True)
                Path(dir_path).mkdir(parents=True, exist_ok=True)
                (Path(dir_path) / ".gitkeep").touch()

            rmtree("doc/_build", ignore_errors=True)
            print(
                "Purging all generated resources, results and docs. Downloads are kept."
            )
        else:
            raise Exception(f"Input {do_purge}. Aborting purge.")


rule dump_graph_config:
    """Dump the current Snakemake configuration to a YAML file for graph generation."""
    output:
        config_file=temp(resources("dag_final_config.yaml")),
    run:
        import yaml

        with open(output.config_file, "w") as f:
            yaml.dump(config, f)


rule rulegraph:
    """Generates Rule DAG in DOT, PDF, PNG, and SVG formats using the final configuration."""
    input:
        config_file=rules.dump_graph_config.output.config_file,
    output:
        dot=resources("dag_rulegraph.dot"),
        pdf=resources("dag_rulegraph.pdf"),
        png=resources("dag_rulegraph.png"),
        svg=resources("dag_rulegraph.svg"),
    params:
        default_target=workflow.default_target,  # track default target to ensure rule is re-triggered
    message:
        "Creating RULEGRAPH dag in multiple formats using the final configuration."
    shell:
        r"""
        # Generate DOT file using nested snakemake with the dumped final config
        echo "[Rule rulegraph] Using final config file: {input.config_file}"
        snakemake --rulegraph --configfile {input.config_file} --quiet | sed -n "/digraph/,\$p" >{output.dot}

        # Generate visualizations from the DOT file
        if [ -s {output.dot} ]; then

            echo "[Rule rulegraph] Generating PDF from DOT"
            dot -Tpdf -o {output.pdf} {output.dot} || {{ echo "Error: Failed to generate PDF. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule rulegraph] Generating PNG from DOT"
            dot -Tpng -o {output.png} {output.dot} || {{ echo "Error: Failed to generate PNG. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule rulegraph] Generating SVG from DOT"
            dot -Tsvg -o {output.svg} {output.dot} || {{ echo "Error: Failed to generate SVG. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule rulegraph] Successfully generated all formats."
        else
            echo "[Rule rulegraph] Error: Failed to generate valid DOT content." >&2
            exit 1
        fi
        """


rule filegraph:
    """Generates File DAG in DOT, PDF, PNG, and SVG formats using the final configuration."""
    input:
        config_file=rules.dump_graph_config.output.config_file,
    output:
        dot=resources("dag_filegraph.dot"),
        pdf=resources("dag_filegraph.pdf"),
        png=resources("dag_filegraph.png"),
        svg=resources("dag_filegraph.svg"),
    params:
        default_target=workflow.default_target,  # track default target to ensure rule is re-triggered
    message:
        "Creating FILEGRAPH dag in multiple formats using the final configuration."
    shell:
        r"""
        # Generate DOT file using nested snakemake with the dumped final config
        echo "[Rule filegraph] Using final config file: {input.config_file}"
        snakemake --filegraph all --configfile {input.config_file} --quiet | sed -n "/digraph/,\$p" >{output.dot}

        # Generate visualizations from the DOT file
        if [ -s {output.dot} ]; then
            echo "[Rule filegraph] Generating PDF from DOT"
            dot -Tpdf -o {output.pdf} {output.dot} || {{ echo "Error: Failed to generate PDF. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule filegraph] Generating PNG from DOT"
            dot -Tpng -o {output.png} {output.dot} || {{ echo "Error: Failed to generate PNG. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule filegraph] Generating SVG from DOT"
            dot -Tsvg -o {output.svg} {output.dot} || {{ echo "Error: Failed to generate SVG. Is graphviz installed?" >&2; exit 1; }}

            echo "[Rule filegraph] Successfully generated all formats."
        else
            echo "[Rule filegraph] Error: Failed to generate valid DOT content." >&2
            exit 1
        fi
        """


# --- START: Block Maintained by PyPSA-AT ---
# The PyPSA-AT site is built with MkDocs from specs/ (see mkdocs.yml).
rule doc:
    output:
        directory("build/html"),
    message:
        "Build documentation."
    shell:
        "pixi run mkdocs build -d {output}"


# --- END: Block Maintained by PyPSA-AT ---


rule sync:
    params:
        cluster=f"{config['remote']['ssh']}:{config['remote']['path']}",
    shell:
        """
        rsync -uvarh --ignore-missing-args --files-from=.sync-send . {params.cluster}
        rsync -uvarh --no-g {params.cluster}/resources . || echo "No resources directory, skipping rsync"
        rsync -uvarh --no-g {params.cluster}/results . || echo "No results directory, skipping rsync"
        rsync -uvarh --no-g {params.cluster}/logs . || echo "No logs directory, skipping rsync"
        """


rule sync_dry:
    params:
        cluster=f"{config['remote']['ssh']}:{config['remote']['path']}",
    shell:
        """
        rsync -uvarh --ignore-missing-args --files-from=.sync-send . {params.cluster} -n
        rsync -uvarh --no-g {params.cluster}/resources . -n || echo "No resources directory, skipping rsync"
        rsync -uvarh --no-g {params.cluster}/results . -n || echo "No results directory, skipping rsync"
        rsync -uvarh --no-g {params.cluster}/logs . -n || echo "No logs directory, skipping rsync"
        """


# use the one-line rule docstrings as job messages
for r in workflow.rules:
    if r.message is None and r.docstring:
        r.message = r.docstring
