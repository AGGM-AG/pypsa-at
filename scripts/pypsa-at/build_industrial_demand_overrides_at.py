# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build Austrian industry demand on the gate boundary per model region.

The base year comes from the NEA (energetic final use of *Produzierender
Bereich*) plus two Energiebilanz items of the gate boundary (F-IN-01-REQ-07,
F-IN-07-REQ-01):

- non-energy use, without bitumen and lubricants, booked to *Chemie und
  Petrochemie*;
- blast-furnace input, booked to *Eisen- und Stahlerzeugung*.

Items produced behind the gate (Gichtgas, Kokereigas, ambient heat) are left
out. Coke enters the coal carrier in coal equivalent with the factor of
upstream ``add_industry``.

Every later horizon takes the national energy per sector and carrier from the
configured NEFI scenario (F-IN-05-REQ-01). NEFI steel coal already contains the
input of coke ovens and blast furnaces, and NEFI chemical gas the feedstock, so
neither is added again. One factor per sector scales the scenario to the
statistics of the base year, so a difference in level between the two sources is
no change of demand. Each Bundesland keeps its base-year share.

Every Bundesland total is distributed to model regions with the site key of its
NEA sector. The build stops on unmapped carriers or sectors, on a Bundesland
without key (unless a fallback key is configured), on a scenario or horizon
NEFI does not have and when the distribution changes a carrier total.

Rule
----
build_industrial_demand_overrides_at

Input
-----
nea_at : csv
    Nutzenergieanalyse per Bundesland, from ``build_nea_at``.
energiebilanz_at : csv
    Energiebilanz per Bundesland, from ``build_energiebilanz_at``.
nefi : csv
    NEFI scenarios of Austrian industry in IAMC layout, in the repository.
industrial_distribution_key : csv
    Regional site keys, from ``build_industrial_distribution_key``.

Params
------
planning_horizons : list
    Horizons of the run.
settings : dict
    Configuration block ``mods.demand.annual_demand_overrides``.

Output
------
industrial_demand_overrides : csv
    Energy in TWh per horizon, region, sector and carrier, read by
    ``compose_network_at``.
excluded : csv
    Source rows that enter no Load, with the reason.
nefi_comparison : csv
    Statistics against NEFI in the base year with the scaling factor of the
    sector, and the change of each later horizon split into the difference that
    remains per carrier and the scaled NEFI path.
steel_routes : csv
    Steel production per route, the energy it takes and the announced electric
    arc furnaces.
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import NUTS2_CODES
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

# Upstream ``add_industry`` (scripts/prepare_sector_network.py) converts coke
# to coal with this factor; a test pins both to the same value.
MWH_COAL_PER_MWH_COKE = 1.366

# The 13 NEA industry sectors (Standarddokumentation NEA, Table 4) are the
# PyPSA-AT industry sectors (F-IN-01-REQ-08). Columns: name in the
# Energiebilanz, name in the NEFI table and the column of the industrial
# distribution key.
SECTORS = pd.DataFrame(
    [
        (
            "Eisen- und Stahlerzeugung",
            "Eisen- und Stahlerzeugung",
            "Iron and Steel",
            "Iron and steel",
        ),
        (
            "Chemie und Petrochemie",
            "Chemie und Petrochemie",
            "Chemicals",
            "Chemical industry",
        ),
        (
            "Nicht-Eisen Metalle",
            "Nicht Eisen Metalle",
            "Non-Ferrous Metals",
            "Non-ferrous metals",
        ),
        (
            "Steine und Erden, Glas",
            "Steine und Erden, Glas",
            "Non-Metallic Minerals",
            "Other non-classified",
        ),
        ("Fahrzeugbau", "Fahrzeugbau", "Transport Equipment", "Other non-classified"),
        ("Maschinenbau", "Maschinenbau", "Machinery", "Other non-classified"),
        ("Bergbau", "Bergbau", "Mining", "Other non-classified"),
        (
            "Nahrungs- und Genussmittel, Tabak",
            "Nahrungs- und Genußmittel, Tabak",
            "Food and Beverages",
            "Other non-classified",
        ),
        (
            "Papier und Druck",
            "Papier und Druck",
            "Pulp and Paper",
            "Paper and printing",
        ),
        ("Holzverarbeitung", "Holzverarbeitung", "Wood", "Other non-classified"),
        ("Bau", "Bau", "Construction", "Other non-classified"),
        ("Textil und Leder", "Textil und Leder", "Textiles", "Other non-classified"),
        (
            "Sonstiger Produzierender Bereich",
            "Sonst. Produzierender Bereich",
            "Non-Specified",
            "Other non-classified",
        ),
    ],
    columns=["sector", "energiebilanz", "nefi", "distribution_key"],
).set_index("sector")

STEEL = "Eisen- und Stahlerzeugung"
CHEMICALS = "Chemie und Petrochemie"

# NEA carrier -> carrier of the demand table (keys of
# mods.demand.annual_demand_overrides.carrier_to_load_mapping); None: left out.
NEA_CARRIERS = {
    "Elektrische Energie": "electricity",
    "Erdgas": "methane",
    "Biogene Brenn- und Treibstoffe": "solid biomass",
    "Scheitholz": "solid biomass",
    "Brennbare Abfälle": "waste",
    "Fernwärme": "low-temperature heat",
    "Steinkohle": "coal",
    "Braunkohle": "coal",
    "Brenntorf": "coal",
    "Petrolkoks": "coal",
    "Koks": "coke",
    "Benzin": "naphtha",
    "Diesel": "naphtha",
    "Flüssiggas": "naphtha",
    "Gasöl für Heizzwecke": "naphtha",
    "Heizöl": "naphtha",
    "Petroleum": "naphtha",
    "Gichtgas": None,
    "Kokereigas": None,
    "Umgebungswärme etc.": None,
}
BEHIND_THE_GATE = "produced behind the gate (F-IN-07-REQ-01)"

# Energiebilanz carrier -> carrier of the demand table for the gate items;
# None: in no Load. A carrier missing here stops the build when it carries
# energy in a gate item.
ENERGIEBILANZ_CARRIERS = {
    "Steinkohle": "coal",
    "Braunkohle": "coal",
    "Brenntorf": "coal",
    "Petrolkoks": "coal",
    "Koks": "coke",
    "Erdöl": "naphtha",
    "Sonstiger Raffinerieeinsatz": "naphtha",
    "Benzin": "naphtha",
    "Petroleum": "naphtha",
    "Diesel": "naphtha",
    "Gasöl für Heizzwecke": "naphtha",
    "Heizöl": "naphtha",
    "Flüssiggas": "naphtha",
    "Naphta": "naphtha",
    "Sonstige": "naphtha",
    "Raffinerie-Restgas": "naphtha",
    "Wasserstoff": "hydrogen",
    "Erdgas": "methane",
    "Biogene Brenn- u  Treibstoffe": "solid biomass",
    "Brennbare Abfälle": "waste",
    "Bitumen": None,
    "Schmiermittel": None,
}
NOT_BURNED = "mostly not burned (F-IN-07-REQ-01)"

# Energiebilanz item -> NEA sector it is booked to
GATE_ITEMS = {
    "Nichtenergetischer Verbrauch": CHEMICALS,
    "Umwandlungseinsatz Hochofen": STEEL,
}


# NEFI carrier -> carrier of the demand table; None: in no Load. Waste is burnt
# behind the gate, but the base year counts it, and every horizon needs the same
# boundary.
NEFI_CARRIERS = {
    "Electricity": "electricity",
    "Methane": "methane",
    "Hydrogen": "hydrogen",
    "Biomass": "solid biomass",
    "Waste": "waste",
    "District Heating": "low-temperature heat",
    "Coal and Coke": "coal",
    "Oil": "naphtha",
    "Oil Feedstock": "naphtha",
    "Solar Thermal": None,
}
OIL_FEEDSTOCK = "Oil Feedstock"
# NEFI reports the oil feedstock only for this scenario; the others use it too.
FEEDSTOCK_SCENARIO = "POI"

# Announced electric arc furnaces at the two voestalpine steel sites (1.6 and
# 0.85 Mt/a), start in the first half of 2027 (press releases of 2026-09-21 and
# 2026-10-12).
ANNOUNCED_EAF_MT = 1.6 + 0.85
ANNOUNCED_EAF_YEAR = 2027


def nuts2_parent(region: str) -> str:
    """
    Return the Austrian Bundesland code for a model region.

    Parameters
    ----------
    region
        Austrian NUTS2 or NUTS3 region code.

    Returns
    -------
    :
        Austrian NUTS2 code used as the Bundesland identifier.

    Raises
    ------
    ValueError
        If the region is not Austrian.
    """
    if region == "AT333":
        return "AT33"
    if region.startswith("AT"):
        return region[:4]
    raise ValueError(f"Cannot determine Bundesland for model region {region!r}.")


def map_carriers(
    table: pd.DataFrame, mapping: dict, reason: str, where: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Map source carriers to demand carriers and split off the excluded rows.

    Parameters
    ----------
    table
        Rows with ``source_carrier`` and ``value_TWh``.
    mapping
        Source carrier -> demand carrier, None for excluded carriers.
    reason
        Reason written for the excluded carriers.
    where
        Source name used in the error message.

    Returns
    -------
    :
        Kept rows with a ``carrier`` column, and the excluded rows.

    Raises
    ------
    ValueError
        If a carrier with energy has no mapping (F-IN-01-REQ-04 criterion 1).
    """
    known = table["source_carrier"].isin(mapping)
    unmapped = table.loc[~known & table["value_TWh"].ne(0), "source_carrier"]
    if not unmapped.empty:
        raise ValueError(f"{where} carriers without mapping: {sorted(set(unmapped))}.")
    table = table.loc[known].copy()
    table["carrier"] = table["source_carrier"].map(mapping)
    excluded = table.loc[table["carrier"].isna()].assign(reason=reason)
    return table.loc[table["carrier"].notna()], excluded


def check_year_complete(present: pd.Series, regions: pd.Series, what: str) -> None:
    """
    Stop if a Bundesland of the source has no rows in the selected year.

    Parameters
    ----------
    present
        NUTS-2 codes of the rows in the selected year.
    regions
        NUTS-2 codes of all rows of the source.
    what
        Source and year used in the error message.

    Raises
    ------
    ValueError
        If a Bundesland of the source is missing in the selected year.
    """
    missing = sorted(set(regions) - set(present))
    if missing:
        raise ValueError(f"{what} has no rows for the Bundesländer {missing}.")


def nea_rows(nea: pd.DataFrame, year: int, source_category: str) -> pd.DataFrame:
    """
    Return NEA energetic final use per Bundesland, sector and source carrier.

    Parameters
    ----------
    nea
        Prepared NEA data in long format.
    year
        Data year.
    source_category
        NEA category to include.

    Returns
    -------
    :
        Columns parent, sector, source_carrier, source and value_TWh.

    Raises
    ------
    ValueError
        If the year is missing for any Bundesland or a sector has no mapping.
    """
    category = nea.loc[nea["Kategorie"].eq(source_category)]
    rows = category.loc[category["year"].eq(year)]
    if rows.empty:
        raise ValueError(
            f"The NEA dataset has no {source_category!r} data for {year}. "
            f"Available NEA years: {sorted(nea['year'].unique())}."
        )
    check_year_complete(rows["NUTS-2 Code"], category["NUTS-2 Code"], f"The NEA {year}")
    unmapped = set(rows["Bereich"]) - set(SECTORS.index)
    if unmapped:
        raise ValueError(f"NEA sectors without mapping: {sorted(unmapped)}.")
    rows = (
        rows.groupby(["NUTS-2 Code", "Bereich", "Energieträger"], as_index=False)[
            "value_TWh"
        ]
        .sum()
        .rename(
            columns={
                "NUTS-2 Code": "parent",
                "Bereich": "sector",
                "Energieträger": "source_carrier",
            }
        )
    )
    rows["source"] = "NEA"
    return rows


def gate_rows(energiebilanz: pd.DataFrame, year: int) -> pd.DataFrame:
    """
    Return the Energiebilanz gate items per Bundesland and source carrier.

    Parameters
    ----------
    energiebilanz
        Long Energiebilanz table.
    year
        Data year.

    Returns
    -------
    :
        Columns parent, sector, source_carrier, source and value_TWh.

    Raises
    ------
    ValueError
        If the year is missing for any Bundesland.
    """
    items = energiebilanz.loc[
        energiebilanz["item"].isin(GATE_ITEMS)
        & energiebilanz["nuts"].isin(NUTS2_CODES.values())
    ]
    rows = items.loc[items["year"].eq(year)]
    if rows.empty:
        raise ValueError(f"The Energiebilanz has no Bundesland data for {year}.")
    check_year_complete(rows["nuts"], items["nuts"], f"The Energiebilanz {year}")
    return pd.DataFrame(
        {
            "parent": rows["nuts"],
            "sector": rows["item"].map(GATE_ITEMS),
            "source_carrier": rows["carrier"],
            "source": rows["item"],
            "value_TWh": rows["value_TWh"],
        }
    )


def coke_to_coal(table: pd.DataFrame) -> pd.DataFrame:
    """
    Convert coke to coal equivalent with the upstream ``add_industry`` factor.

    Parameters
    ----------
    table
        Rows with ``carrier`` and ``value_TWh``.

    Returns
    -------
    :
        The rows with coke booked as coal.
    """
    table = table.copy()
    coke = table["carrier"].eq("coke")
    table.loc[coke, "value_TWh"] *= MWH_COAL_PER_MWH_COKE
    table.loc[coke, "carrier"] = "coal"
    return table


def region_keys(distribution_keys: pd.DataFrame) -> pd.DataFrame:
    """
    Normalise the distribution keys to shares within each Bundesland.

    Parameters
    ----------
    distribution_keys
        Regional industrial distribution keys (one column per key).

    Returns
    -------
    :
        Long table region, distribution_key, share, parent; a key without
        weight in a Bundesland has no rows there.
    """
    keys = distribution_keys.loc[distribution_keys.index.str.startswith("AT")]
    parents = keys.index.map(nuts2_parent)
    keys = keys / keys.groupby(parents).transform("sum")
    long = keys.stack().rename("share").reset_index()
    long.columns = ["region", "distribution_key", "share"]
    long["parent"] = long["region"].map(nuts2_parent)
    return long.dropna(subset="share")


def allocate_to_regions(
    parent_totals: pd.DataFrame,
    distribution_keys: pd.DataFrame,
    key_fallback: str | None,
) -> pd.DataFrame:
    """
    Allocate Bundesland totals to model regions with the sector keys.

    Parameters
    ----------
    parent_totals
        Totals per parent, sector and carrier.
    distribution_keys
        Regional industrial distribution keys.
    key_fallback
        Key used where the sector key has no weight in a Bundesland; None
        stops the build instead (F-IN-01-REQ-04 criterion 2).

    Returns
    -------
    :
        Totals per region, sector and carrier.

    Raises
    ------
    ValueError
        If a key has no weight in a Bundesland and no fallback resolves it, or
        if the allocation changes a carrier total (criterion 4).
    """
    keys = region_keys(distribution_keys)
    available = set(zip(keys["parent"], keys["distribution_key"]))

    def lacking(table: pd.DataFrame) -> pd.Series:
        pairs = zip(table["parent"], table["distribution_key"])
        return pd.Series([p not in available for p in pairs], index=table.index) & (
            table["value_TWh"].ne(0)
        )

    totals = parent_totals.copy()
    totals["distribution_key"] = totals["sector"].map(SECTORS["distribution_key"])
    missing = lacking(totals)
    if missing.any():
        pairs = totals.loc[missing, ["parent", "sector", "distribution_key"]]
        pairs = pairs.drop_duplicates().to_string(index=False)
        if key_fallback is None:
            raise ValueError(
                "No distribution key for these Bundesland and sector pairs; set "
                f"mods.demand.annual_demand_overrides.key_fallback to allow one:\n{pairs}"
            )
        logger.info(f"Fallback key {key_fallback!r} for:\n{pairs}")
        totals.loc[missing, "distribution_key"] = key_fallback
        unresolved = lacking(totals)
        if unresolved.any():
            raise ValueError(
                f"The fallback key {key_fallback!r} has no weight in "
                f"{sorted(set(totals.loc[unresolved, 'parent']))}."
            )

    merged = totals.merge(keys, on=["parent", "distribution_key"], how="inner")
    merged["value_TWh"] *= merged["share"]
    result = merged.groupby(["region", "sector", "carrier"], as_index=False)[
        "value_TWh"
    ].sum()

    before = parent_totals.groupby("carrier")["value_TWh"].sum()
    after = result.groupby("carrier")["value_TWh"].sum().reindex(before.index)
    if not ((before - after).abs() <= 1e-9 * before.abs().clip(lower=1)).all():
        raise ValueError(
            "The distribution to regions changes the carrier totals:\n"
            f"{pd.concat([before, after], axis=1, keys=['before', 'after'])}"
        )
    return result


def base_year_totals(
    nea: pd.DataFrame, energiebilanz: pd.DataFrame, year: int, source_category: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build the base-year totals per Bundesland on the gate boundary.

    Parameters
    ----------
    nea
        Prepared NEA data in long format.
    energiebilanz
        Long Energiebilanz table.
    year
        Base year.
    source_category
        NEA category to include.

    Returns
    -------
    :
        Totals per parent, sector and carrier in TWh, and the excluded source
        rows with their reason.
    """
    nea_kept, nea_excluded = map_carriers(
        nea_rows(nea, year, source_category), NEA_CARRIERS, BEHIND_THE_GATE, "NEA"
    )
    gate_kept, gate_excluded = map_carriers(
        gate_rows(energiebilanz, year),
        ENERGIEBILANZ_CARRIERS,
        NOT_BURNED,
        "Energiebilanz",
    )
    totals = coke_to_coal(pd.concat([nea_kept, gate_kept]))
    totals = totals.groupby(["parent", "sector", "carrier"], as_index=False)[
        "value_TWh"
    ].sum()
    return totals, pd.concat([nea_excluded, gate_excluded])


def select_nefi(nefi: pd.DataFrame, scenario: str) -> pd.DataFrame:
    """
    Select the final energy of one NEFI scenario.

    Parameters
    ----------
    nefi
        NEFI table in IAMC layout.
    scenario
        Short name of the scenario.

    Returns
    -------
    :
        TWh per sector and source carrier (columns) and year.

    Raises
    ------
    ValueError
        If the table does not have the scenario or a sector is unknown.
    """
    available = sorted(nefi["scenario"].unique())
    if scenario not in available:
        raise ValueError(
            f"mods.demand.annual_demand_overrides.scenario is {scenario!r}, but the "
            f"NEFI table has only {available}."
        )
    energy = nefi.query("variable.str.startswith('Demand|Industry|')")
    names = energy["variable"].str.split("|", expand=True)
    energy = energy.assign(sector=names[2], source_carrier=names[3])
    own = energy.query("scenario == @scenario & source_carrier != @OIL_FEEDSTOCK")
    feedstock = energy.query(
        "scenario == @FEEDSTOCK_SCENARIO & source_carrier == @OIL_FEEDSTOCK"
    )
    table = pd.concat([own, feedstock])
    nea_names = pd.Series(SECTORS.index, index=SECTORS["nefi"])
    if unknown := sorted(set(table["sector"]) - set(nea_names.index)):
        raise ValueError(f"NEFI sectors without mapping: {unknown}.")
    table["sector"] = table["sector"].map(nea_names)
    years = [column for column in table if column.isdigit()]
    table = table[["sector", "source_carrier", *years]]
    return table.rename(columns={year: int(year) for year in years})


def nefi_totals(energy: pd.DataFrame, year: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Return the national NEFI energy per sector and demand carrier in one year.

    Parameters
    ----------
    energy
        Output of :func:`select_nefi`.
    year
        Year to read.

    Returns
    -------
    :
        Columns sector, carrier and value_TWh, and the excluded rows.

    Raises
    ------
    ValueError
        If NEFI does not have the year.
    """
    if year not in energy:
        years = [column for column in energy if isinstance(column, int)]
        raise ValueError(f"NEFI has no values for the horizon {year}, only {years}.")
    rows = energy[["sector", "source_carrier", year]].rename(
        columns={year: "value_TWh"}
    )
    kept, excluded = map_carriers(rows, NEFI_CARRIERS, BEHIND_THE_GATE, "NEFI")
    kept = kept.groupby(["sector", "carrier"], as_index=False)["value_TWh"].sum()
    return kept, excluded.assign(parent="AT", source="NEFI")


def sector_factors(
    base: pd.DataFrame, energy: pd.DataFrame, base_year: int
) -> pd.Series:
    """
    Return the statistics of the base year relative to NEFI per sector.

    The factor compares the energy of all carriers of a sector. A factor per
    carrier would fail for carriers a sector starts to use later.

    Parameters
    ----------
    base
        Base-year totals per parent, sector and carrier.
    energy
        Output of :func:`select_nefi`.
    base_year
        Year of the statistics.

    Returns
    -------
    :
        Factor per sector of NEFI.

    Raises
    ------
    ValueError
        If a sector has no energy in one of the two sources.
    """
    national, _ = nefi_totals(energy, base_year)
    scenario = national.groupby("sector")["value_TWh"].sum()
    statistics = base.groupby("sector")["value_TWh"].sum().reindex(scenario.index)
    empty = scenario.index[~(scenario.gt(0) & statistics.gt(0))]
    if not empty.empty:
        raise ValueError(
            f"No energy in {base_year} to scale the NEFI sectors {sorted(empty)}."
        )
    return statistics / scenario


def scale_nefi(energy: pd.DataFrame, factors: pd.Series) -> pd.DataFrame:
    """
    Scale every year of the NEFI path with the factor of its sector.

    Parameters
    ----------
    energy
        Output of :func:`select_nefi`.
    factors
        Output of :func:`sector_factors`.

    Returns
    -------
    :
        The table with scaled years.
    """
    years = [column for column in energy if isinstance(column, int)]
    scaled = energy.copy()
    scaled[years] = energy[years].mul(energy["sector"].map(factors), axis=0)
    return scaled


def split_to_bundeslaender(national: pd.DataFrame, base: pd.DataFrame) -> pd.DataFrame:
    """
    Split national sector totals with the base-year shares of the Bundesländer.

    A carrier the sector did not use in the base year takes the share of the
    Bundesland in the total energy of the sector.

    Parameters
    ----------
    national
        National totals per sector and carrier.
    base
        Base-year totals per parent, sector and carrier.

    Returns
    -------
    :
        Totals per parent, sector and carrier.

    Raises
    ------
    ValueError
        If a sector with energy has no base-year energy in any Bundesland.
    """
    energy = base.pivot_table(
        index=["sector", "parent"],
        columns="carrier",
        values="value_TWh",
        aggfunc="sum",
        fill_value=0.0,
    )
    shares = energy / energy.groupby(level="sector").transform("sum")
    total = energy.sum(axis=1)
    sector_share = total / total.groupby(level="sector").transform("sum")
    carriers = sorted(set(national["carrier"]) | set(energy.columns))
    shares = shares.reindex(columns=carriers).apply(lambda c: c.fillna(sector_share))
    shares = shares.stack().rename("share").reset_index()

    lost = national.query("value_TWh > 0 & sector not in @shares.sector")
    if not lost.empty:
        raise ValueError(
            f"No base-year energy to split the NEFI sectors {sorted(set(lost.sector))}."
        )
    merged = national.merge(shares, on=["sector", "carrier"])
    merged["value_TWh"] *= merged["share"]
    return merged[["parent", "sector", "carrier", "value_TWh"]]


def add_unused_carriers(
    regional: pd.DataFrame, distribution_keys: pd.DataFrame
) -> pd.DataFrame:
    """
    Add a zero for every region, sector and carrier without energy.

    Without the zero the Load would keep the upstream value, which follows the
    EU-wide path of the industry.

    Parameters
    ----------
    regional
        Totals per region, sector and carrier.
    distribution_keys
        Regional industrial distribution keys.

    Returns
    -------
    :
        The totals of all Austrian regions, sectors and carriers.

    Raises
    ------
    ValueError
        If a total belongs to none of them.
    """
    regions = distribution_keys.index[distribution_keys.index.str.startswith("AT")]
    carriers = sorted({carrier for carrier in NEFI_CARRIERS.values() if carrier})
    names = ["region", "sector", "carrier"]
    grid = pd.MultiIndex.from_product([regions, SECTORS.index, carriers], names=names)
    values = regional.set_index(names)["value_TWh"]
    if not values.index.isin(grid).all():
        raise ValueError(f"Unknown entries: {values.index.difference(grid).tolist()}.")
    return values.reindex(grid, fill_value=0.0).reset_index()


def build_demand(
    base: pd.DataFrame,
    energy: pd.DataFrame,
    distribution_keys: pd.DataFrame,
    horizons: list[int],
    base_year: int,
    key_fallback: str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build the regional industry totals of every horizon.

    Parameters
    ----------
    base
        Base-year totals per parent, sector and carrier.
    energy
        Output of :func:`scale_nefi`.
    distribution_keys
        Regional industrial distribution keys.
    horizons
        Planning horizons.
    base_year
        Year of the statistics; every later horizon follows NEFI.
    key_fallback
        Key used where a sector key has no weight in a Bundesland, or None.

    Returns
    -------
    :
        Totals per year, region, sector (``industry``), NEA sector and carrier
        in TWh, and the NEFI rows left out.

    Raises
    ------
    ValueError
        If a horizon lies before the base year.
    """
    if min(horizons) < base_year:
        raise ValueError(
            f"The horizon {min(horizons)} lies before the base year {base_year} of "
            "mods.demand.annual_demand_overrides."
        )
    tables, left_out = [], []
    for year in horizons:
        totals = base
        if year > base_year:
            national, excluded = nefi_totals(energy, year)
            totals = split_to_bundeslaender(national, base)
            left_out.append(excluded.assign(year=year))
        regional = allocate_to_regions(totals, distribution_keys, key_fallback)
        regional = add_unused_carriers(regional, distribution_keys)
        tables.append(regional.assign(year=year))
    result = pd.concat(tables, ignore_index=True)
    result = result.rename(columns={"sector": "nea_sector"}).assign(sector="industry")
    columns = ["year", "region", "sector", "nea_sector", "carrier", "value_TWh"]
    return result[columns], pd.concat(left_out) if left_out else pd.DataFrame()


def compare_with_nefi(
    base: pd.DataFrame, energy: pd.DataFrame, horizons: list[int], base_year: int
) -> pd.DataFrame:
    """
    Compare the base year with NEFI and split the change of later horizons.

    The change from the base year to a horizon is the difference between scaled
    NEFI and the statistics in the base year plus the change of the scaled path.
    The differences of a sector add up to zero.

    Parameters
    ----------
    base
        Base-year totals per parent, sector and carrier.
    energy
        Output of :func:`select_nefi`.
    horizons
        Planning horizons.
    base_year
        Year of the statistics.

    Returns
    -------
    :
        One row per NEA sector and carrier, in TWh.
    """
    factors = sector_factors(base, energy, base_year)
    scaled = scale_nefi(energy, factors)

    def national(source: pd.DataFrame, year: int) -> pd.Series:
        table, _ = nefi_totals(source, year)
        return table.set_index(["sector", "carrier"])["value_TWh"]

    table = pd.DataFrame(
        {
            "statistics": base.groupby(["sector", "carrier"])["value_TWh"].sum(),
            "nefi": national(energy, base_year),
            "nefi_scaled": national(scaled, base_year),
        }
    ).fillna(0.0)
    table["factor"] = table.index.get_level_values("sector").map(factors)
    table["level_difference"] = table["nefi_scaled"] - table["statistics"]
    for year in (h for h in horizons if h > base_year):
        path = national(scaled, year).reindex(table.index, fill_value=0.0)
        table[f"path_change_{year}"] = path - table["nefi_scaled"]
    sources = ["statistics", "nefi", "nefi_scaled"]
    table = table.rename(columns={name: f"{name}_{base_year}" for name in sources})
    return table.reset_index()


def steel_routes(
    nefi: pd.DataFrame, energy: pd.DataFrame, scenario: str
) -> pd.DataFrame:
    """
    Report the NEFI steel routes against the announced electric arc furnaces.

    NEFI does not report which primary steel leaves the blast furnace, so the
    report derives it from the coal use of the sector: steel without blast
    furnace is the primary production times the relative fall of coal since the
    first NEFI year.

    Parameters
    ----------
    nefi
        NEFI table in IAMC layout.
    energy
        Output of :func:`scale_nefi`.
    scenario
        Short name of the scenario.

    Returns
    -------
    :
        Columns quantity and unit and one column per NEFI year.
    """
    years = [column for column in energy if isinstance(column, int)]
    prefix = "Production|Industry|Iron and Steel|"
    routes = nefi.query(
        "scenario == @scenario & variable.str.startswith(@prefix)"
    ).set_index("variable")
    routes = routes.rename(index=lambda name: name.removeprefix(prefix))
    routes = routes[[str(year) for year in years]].set_axis(years, axis=1)
    fuels = energy.query("sector == @STEEL").set_index("source_carrier")[years]

    coal = fuels.loc["Coal and Coke"]
    crude = routes.loc["Primary"] + routes.loc["Secondary EAF"]
    announced = pd.Series(
        [ANNOUNCED_EAF_MT * (year >= ANNOUNCED_EAF_YEAR) for year in years], years
    )
    without_furnace = routes.loc["Primary"] * (1 - coal / coal[years[0]])
    megatonnes = {
        **{f"Production {route}": row for route, row in routes.iterrows()},
        "Primary steel without blast furnace (from coal use)": without_furnace,
        "Announced electric arc furnaces": announced,
        "Deviation from the announcement": without_furnace - announced,
    }
    shares = {
        "Share Primary": routes.loc["Primary"] / crude,
        "Share Secondary EAF": routes.loc["Secondary EAF"] / crude,
    }
    loads = {f"Final energy {fuel}": row for fuel, row in fuels.iterrows()}
    parts = [(megatonnes, "Mt/a"), (shares, "1"), (loads, "TWh/a")]
    report = pd.concat([pd.DataFrame(rows).T.assign(unit=unit) for rows, unit in parts])
    return report.rename_axis("quantity").reset_index()[["quantity", "unit", *years]]


def main(snakemake: Snakemake) -> None:
    """
    Write the regional industry totals and the reports on NEFI.

    Parameters
    ----------
    snakemake
        Snakemake workflow object providing inputs, parameters, and outputs.
    """
    settings = snakemake.params.settings
    base_year = settings["base_year"]
    horizons = [int(year) for year in snakemake.params.planning_horizons]
    nefi = pd.read_csv(snakemake.input.nefi)
    energy = select_nefi(nefi, settings["scenario"])

    base, excluded = base_year_totals(
        pd.read_csv(snakemake.input.nea_at),
        pd.read_csv(snakemake.input.energiebilanz_at, keep_default_na=False),
        base_year,
        settings["source_category"],
    )
    scaled = scale_nefi(energy, sector_factors(base, energy, base_year))
    result, left_out = build_demand(
        base,
        scaled,
        pd.read_csv(snakemake.input.industrial_distribution_key, index_col=0),
        horizons,
        base_year,
        settings["key_fallback"],
    )
    excluded = pd.concat([excluded.assign(year=base_year), left_out])
    columns = ["year", "parent", "sector", "source", "source_carrier", "value_TWh"]
    result.to_csv(snakemake.output.industrial_demand_overrides, index=False)
    excluded[[*columns, "reason"]].to_csv(snakemake.output.excluded, index=False)

    comparison = compare_with_nefi(base, energy, horizons, base_year)
    comparison.to_csv(snakemake.output.nefi_comparison, index=False)
    steel = steel_routes(nefi, scaled, settings["scenario"])
    steel.to_csv(snakemake.output.steel_routes, index=False)
    national = result.pivot_table(
        index="carrier", columns="year", values="value_TWh", aggfunc="sum"
    )
    logger.info(f"Austrian industry demand in TWh:\n{national.round(2)}")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "build_industrial_demand_overrides_at", run="AT_KN2040"
        )
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
