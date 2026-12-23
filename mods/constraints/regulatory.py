# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Common rules of the regulatory constraints (F-RG-08).

Every regulatory constraint has its own block under ``mods`` (``rg_*``) with
``enable`` first and ``targets``, a mapping of start year to value
(F-RG-08-REQ-01). A target applies from the first planning horizon at or after
its start year and in every later horizon; several targets of one constraint all
apply (F-RG-08-REQ-04, :func:`target_horizons`).

The floors on one quantity (generation per technology, electrolysis capacity)
reach the model as rows of the corridor register (F-SC-02,
:func:`regulatory_rows`). Their ``origin`` is the configuration key of the
target, e.g. ``mods.rg_generation_solar.targets.2030``. The corridor engine
treats these rows by the RG rules: an enabled row that finds no component stops
the run (F-RG-08-REQ-01 criterion 3), a row binds in the base year as well, and a
target above the largest value the model can reach stops the run before the
solve, except for the targets in :data:`MAY_FALL_SHORT`, which are reported
(F-RG-08-REQ-03).

The shares between quantities (renewable balance, domestic fuels, F-RG-01) are
named constraints in :mod:`mods.constraints.eag`; they use
:func:`active_targets` for the same start-year rule.
"""

import logging
import math
from collections.abc import Iterable

import pandas as pd

from mods.constants import UNITS
from mods.constraints.corridor_register import KEY_COLUMNS, validate_register

logger = logging.getLogger(__name__)

# The region of the Austrian regulatory targets.
LOCATION = "AT"
# Origins of regulatory rows start with this prefix.
RG_ORIGIN_PREFIX = "mods.rg_"
# F-RG-08-REQ-03: targets that may stay below what the model can reach. The gap
# is reported, not an error: the national hydro target in a dry year
# (F-RG-02-REQ-02). The EABG targets (F-RG-19) join when they are built.
MAY_FALL_SHORT = ("mods.rg_generation_hydro.",)

# Register floors: block -> how its rows are written. ``carriers`` lists the
# candidates in the order of the register cell; only those the run models are
# written (see :func:`modelled_carriers`).
REGISTER_FLOORS = {
    "rg_generation_solar": {
        "component": "Generator",
        "carriers": ["solar", "solar-hsat", "solar rooftop"],
        "bus_carrier": "",
        "accessor": "supply",
        "unit": "TWh",
    },
    "rg_generation_wind": {
        "component": "Generator",
        "carriers": ["onwind", "offwind-ac", "offwind-dc", "offwind-float"],
        "bus_carrier": "",
        "accessor": "supply",
        "unit": "TWh",
    },
    # F-HY-10-REQ-01: run-of-river plus the efficiency-weighted natural inflow
    # of reservoirs and pumped storage, without generation from pumped water
    "rg_generation_hydro": {
        "component": "Generator",
        "carriers": ["ror", "hydro inflow", "PHS inflow"],
        "bus_carrier": "",
        "accessor": "natural_inflow",
        "unit": "TWh",
    },
    # electricity from solid biomass CHPs; in horizons where rg_domestic_fuels
    # covers the whole gas for electricity with domestic renewable gas, the gas
    # plants count as well (F-RG-01-REQ-02 criterion 5)
    "rg_generation_biomass": {
        "component": "Link",
        "carriers": [
            "urban central solid biomass CHP",
            "urban central solid biomass CHP CC",
        ],
        "domestic_fuel_carriers": [
            "OCGT",
            "CCGT",
            "urban central gas CHP",
            "urban central gas CHP CC",
        ],
        "bus_carrier": "AC",
        "accessor": "supply",
        "unit": "TWh",
    },
    # F-RG-03: electric input capacity of electrolysis, measured at port 0
    "rg_electrolysis": {
        "component": "Link",
        "carriers": ["H2 Electrolysis"],
        "bus_carrier": "",
        "accessor": "capacity",
        "unit": "GW",
    },
}
# Carriers that exist only under a condition of the configuration.
# run-of-river and the inflows of reservoirs and pumped storage come with the
# renewable carrier ``hydro`` (renewable.hydro.carriers)
_HYDRO_CARRIERS = {"ror", "hydro inflow", "PHS inflow"}
_DISTRIBUTION_CARRIERS = {"solar rooftop"}
_RENEWABLE_CARRIERS = {
    "solar",
    "solar-hsat",
    "onwind",
    "offwind-ac",
    "offwind-dc",
    "offwind-float",
}


def target_horizons(start_year: int, horizons: Iterable[int]) -> list[int]:
    """
    The planning horizons in which a target applies (F-RG-08-REQ-04).

    The start year is inclusive. If it is not a horizon of the run, the target
    applies from the next later horizon, never earlier, and then in every later
    horizon. No horizon is added.

    Parameters
    ----------
    start_year
        First year of the target.
    horizons
        The planning horizons of the run.

    Returns
    -------
    :
        The horizons at or after the start year, sorted.
    """
    return sorted(int(h) for h in horizons if int(h) >= int(start_year))


def checked_targets(block: str, cfg: dict) -> dict[int, float]:
    """
    The targets of an enabled block, checked (F-RG-08-REQ-01 and REQ-03).

    Parameters
    ----------
    block
        Name of the block in ``mods``, for the error message.
    cfg
        The configuration ``mods.<block>``.

    Returns
    -------
    :
        Start year -> value.

    Raises
    ------
    ValueError
        If the block has no target, or a target value is not a finite number;
        either would drop the constraint without a trace.
    """
    targets = cfg.get("targets") or {}
    if not targets:
        raise ValueError(
            f"Regulatory constraint mods.{block} is enabled but has no targets. "
            f"Add mods.{block}.targets or set mods.{block}.enable: false."
        )
    checked = {}
    for year, value in targets.items():
        try:
            number = float(value)
        except (TypeError, ValueError):
            number = float("nan")
        if not math.isfinite(number):
            raise ValueError(
                f"mods.{block}.targets.{year} is {value!r}; a target must be a "
                "finite number."
            )
        checked[int(year)] = number
    return checked


def active_targets(targets: dict, horizon: int) -> dict[int, float]:
    """
    The targets of one constraint that apply in a horizon (F-RG-08-REQ-04).

    Parameters
    ----------
    targets
        Start year -> value, as configured.
    horizon
        The planning horizon.

    Returns
    -------
    :
        Every target whose start year is at or before ``horizon``; all of them
        apply side by side.
    """
    return {
        int(year): float(value)
        for year, value in targets.items()
        if int(year) <= int(horizon)
    }


def fuels_count_as_renewable(cfg: dict, horizon: int) -> bool:
    """
    Whether electricity from the domestic fuels counts as renewable in a horizon.

    It counts only where ``mods.rg_domestic_fuels`` covers the whole use of the
    fuels for electricity, i.e. a target with share 1 applies (F-RG-01-REQ-02
    criterion 5, decision D7 on PR #274).

    Parameters
    ----------
    cfg
        The configuration ``mods.rg_domestic_fuels``.
    horizon
        The planning horizon.

    Returns
    -------
    :
        True if the block is enabled and an active target has share 1 or more.
    """
    if not cfg.get("enable"):
        return False
    targets = checked_targets("rg_domestic_fuels", cfg)
    return any(share >= 1.0 for share in active_targets(targets, horizon).values())


def modelled_carriers(
    block: str,
    renewable_carriers: Iterable[str],
    distribution_grid: bool,
    domestic_fuels: bool,
) -> list[str]:
    """
    The carriers of a register floor that the run models.

    The register accepts only carriers of the network (F-SC-02-REQ-03 criterion
    4). Renewable carriers exist when ``electricity.renewable_carriers`` lists
    them, ``ror``, ``hydro inflow`` and ``PHS inflow`` when it lists ``hydro``, and
    ``solar rooftop`` when the electricity distribution grid is modelled.

    Parameters
    ----------
    block
        Name of the block, a key of :data:`REGISTER_FLOORS`.
    renewable_carriers
        ``electricity.renewable_carriers``.
    distribution_grid
        ``sector.electricity_distribution_grid``.
    domestic_fuels
        Whether electricity from the domestic fuels counts as renewable in the
        horizon, see :func:`fuels_count_as_renewable`.

    Returns
    -------
    :
        The carriers, in the order of :data:`REGISTER_FLOORS`.
    """
    spec = REGISTER_FLOORS[block]
    renewable = set(renewable_carriers)
    candidates = list(spec["carriers"])
    if domestic_fuels:
        candidates += spec.get("domestic_fuel_carriers", [])
    carriers = []
    for carrier in candidates:
        if carrier in _RENEWABLE_CARRIERS and carrier not in renewable:
            continue
        if carrier in _HYDRO_CARRIERS and "hydro" not in renewable:
            continue
        if carrier in _DISTRIBUTION_CARRIERS and not distribution_grid:
            continue
        carriers.append(carrier)
    return carriers


def regulatory_rows(
    mods: dict,
    horizons: Iterable[int],
    renewable_carriers: Iterable[str],
    distribution_grid: bool,
) -> pd.DataFrame:
    """
    Register rows of the enabled regulatory floors (F-RG-08, F-SC-02-REQ-01).

    Each target is one row with origin ``mods.<block>.targets.<start year>``.
    Its cells hold the value from the first horizon at or after the start year
    on and are empty before (a step function, not interpolated). A disabled
    block writes no row.

    Parameters
    ----------
    mods
        The ``mods`` configuration.
    horizons
        The planning horizons of the run.
    renewable_carriers
        ``electricity.renewable_carriers``.
    distribution_grid
        ``sector.electricity_distribution_grid``.

    Returns
    -------
    :
        Validated register rows, values in MWh or MW.

    Raises
    ------
    ValueError
        If an enabled block has no carrier the run models (F-RG-08-REQ-01
        criterion 3), no target, or a target that is not a finite number.
    """
    horizons = [int(year) for year in horizons]
    fuels_cfg = mods.get("rg_domestic_fuels", {})
    fuels_count = {h: fuels_count_as_renewable(fuels_cfg, h) for h in horizons}
    rows = []
    for block, spec in REGISTER_FLOORS.items():
        cfg = mods[block]
        if not cfg["enable"]:
            logger.info(f"Regulatory constraint mods.{block} is disabled.")
            continue
        # the carriers can differ per horizon: the plants of the domestic fuels
        # count only where those fuels count as renewable (F-RG-01-REQ-02 crit. 5)
        carriers_in = {
            h: modelled_carriers(
                block, renewable_carriers, distribution_grid, fuels_count[h]
            )
            for h in horizons
        }
        if not any(carriers_in.values()):
            raise ValueError(
                f"Regulatory constraint mods.{block} is enabled, but the run models "
                f"none of its carriers {spec['carriers']}. Set mods.{block}.enable: "
                "false or model the carriers."
            )
        for start_year, value in checked_targets(block, cfg).items():
            applies = target_horizons(start_year, horizons)
            if not applies:
                logger.info(
                    f"mods.{block}.targets.{start_year}: no planning horizon at or "
                    f"after {start_year} in {horizons}."
                )
                continue
            magnitude = float(value) * UNITS[spec["unit"]]
            # one row per carrier list; together they form a step function from
            # the first horizon of the target on, not interpolated, no bound before
            groups: dict[tuple[str, ...], list[int]] = {}
            for h in applies:
                groups.setdefault(tuple(carriers_in[h]), []).append(h)
            for carriers, years in groups.items():
                if not carriers:
                    raise ValueError(
                        f"mods.{block}.targets.{start_year}: the run models none of "
                        f"the carriers {spec['carriers']} in {years}."
                    )
                key = {
                    "location": LOCATION,
                    "component": spec["component"],
                    "carrier": "+".join(carriers),
                    "bus_carrier": spec["bus_carrier"],
                    "accessor": spec["accessor"],
                    "basis": "total",
                    "scope": "horizon",
                    "sense": "min",
                    "origin": f"mods.{block}.targets.{start_year}",
                }
                rows.append(
                    key
                    | {
                        str(h): magnitude if h in years else float("nan")
                        for h in horizons
                    }
                )
    columns = KEY_COLUMNS + [str(h) for h in horizons]
    return validate_register(pd.DataFrame(rows, columns=columns), horizons)


def is_regulatory(origin: str) -> bool:
    """
    Whether a register row belongs to a regulatory constraint (F-RG-08).

    Parameters
    ----------
    origin
        The ``origin`` column of the register row.

    Returns
    -------
    :
        True for the rows that :func:`regulatory_rows` writes.
    """
    return str(origin).startswith(RG_ORIGIN_PREFIX)


def may_fall_short(origin: str) -> bool:
    """
    Whether a regulatory row may stay below its target and is only reported.

    Parameters
    ----------
    origin
        The ``origin`` column of the register row.

    Returns
    -------
    :
        True for the hydro target (F-RG-08-REQ-03, decision D3 on PR #274).
    """
    return str(origin).startswith(MAY_FALL_SHORT)
