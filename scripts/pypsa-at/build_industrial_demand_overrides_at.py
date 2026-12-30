# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Build Austrian industry demand on the gate boundary per model region.

The base year comes from the NEA (energetic final use of *Produzierender
Bereich*) plus the Energiebilanz items of the gate boundary (F-IN-01-REQ-07,
F-IN-07-REQ-01):

- non-energy use, without bitumen and lubricants, booked to *Chemie und
  Petrochemie*;
- coal and coke that reach the steel sites, booked to *Eisen- und
  Stahlerzeugung*: coking coal of the coke ovens plus coal and coke of the blast
  furnaces, less the coke made on the site.

Items produced behind the gate (Gichtgas, Kokereigas, ambient heat) are left
out. Coke enters the coal carrier with its energy content: the coking coal of
the Austrian ovens is counted itself, so the factor of upstream ``add_industry``
for coke-oven losses would count them twice. Every Bundesland total is distributed to model
regions with the site key of its NEA sector. The build stops on unmapped
carriers or sectors, on a Bundesland without key (unless a fallback key is
configured) and when the distribution changes a carrier total.
"""

import logging

import pandas as pd
from snakemake.script import Snakemake

from mods import NUTS2_CODES
from scripts._helpers import configure_logging, set_scenario_config

logger = logging.getLogger(__name__)

# The 13 NEA industry sectors (Standarddokumentation NEA, Table 4) are the
# PyPSA-AT industry sectors (F-IN-01-REQ-08). Columns: name in the
# Energiebilanz, name in NEFI and the column of the industrial distribution key.
# NEFI reports the same 13 sectors; its labels are taken as the NEA names until
# the NEFI archive of F-IN-11 confirms them.
SECTORS = pd.DataFrame(
    [
        (
            "Eisen- und Stahlerzeugung",
            "Eisen- und Stahlerzeugung",
            "Eisen- und Stahlerzeugung",
            "Iron and steel",
        ),
        (
            "Chemie und Petrochemie",
            "Chemie und Petrochemie",
            "Chemie und Petrochemie",
            "Chemical industry",
        ),
        (
            "Nicht-Eisen Metalle",
            "Nicht Eisen Metalle",
            "Nicht-Eisen Metalle",
            "Non-ferrous metals",
        ),
        (
            "Steine und Erden, Glas",
            "Steine und Erden, Glas",
            "Steine und Erden, Glas",
            "Other non-classified",
        ),
        ("Fahrzeugbau", "Fahrzeugbau", "Fahrzeugbau", "Other non-classified"),
        ("Maschinenbau", "Maschinenbau", "Maschinenbau", "Other non-classified"),
        ("Bergbau", "Bergbau", "Bergbau", "Other non-classified"),
        (
            "Nahrungs- und Genussmittel, Tabak",
            "Nahrungs- und Genußmittel, Tabak",
            "Nahrungs- und Genussmittel, Tabak",
            "Other non-classified",
        ),
        (
            "Papier und Druck",
            "Papier und Druck",
            "Papier und Druck",
            "Paper and printing",
        ),
        (
            "Holzverarbeitung",
            "Holzverarbeitung",
            "Holzverarbeitung",
            "Other non-classified",
        ),
        ("Bau", "Bau", "Bau", "Other non-classified"),
        (
            "Textil und Leder",
            "Textil und Leder",
            "Textil und Leder",
            "Other non-classified",
        ),
        (
            "Sonstiger Produzierender Bereich",
            "Sonst. Produzierender Bereich",
            "Sonstiger Produzierender Bereich",
            "Other non-classified",
        ),
    ],
    columns=["sector", "energiebilanz", "nefi", "distribution_key"],
).set_index("sector")

STEEL = "Eisen- und Stahlerzeugung"
CHEMICALS = "Chemie und Petrochemie"

# NEA carrier -> carrier of the demand table (keys of
# demand.carrier_to_load_mapping.industry); None: left out.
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
    "Koks": "coal",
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
    "Koks": "coal",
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
    "Umwandlungseinsatz Kokerei": STEEL,
    "Umwandlungseinsatz Hochofen": STEEL,
    "Verbrauch des Sektors Energie Hochofen": STEEL,
    "Umwandlungsausstoß Kokerei": STEEL,
}
# Items of the steel sites that count for coal and coke only: the other fuels of
# the furnaces are energy sector own use, which is no Load.
STEEL_FUELS = ["Steinkohle", "Braunkohle", "Koks"]
COKE_OUTPUT = "Umwandlungsausstoß Kokerei"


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

    The coke made on the steel sites is negative: it is part of the coke the
    furnaces use but does not cross the gate.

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
        If the year is missing for any Bundesland or an item is not in the table.
    """
    if missing := sorted(set(GATE_ITEMS) - set(energiebilanz["item"])):
        raise ValueError(
            f"The Energiebilanz table lacks the items {missing}. It may be an old "
            "copy from the download cache: delete the cached file and the data "
            "folder of the dataset."
        )
    items = energiebilanz.loc[
        energiebilanz["item"].isin(GATE_ITEMS)
        & energiebilanz["nuts"].isin(NUTS2_CODES.values())
    ]
    rows = items.loc[items["year"].eq(year)]
    if rows.empty:
        raise ValueError(f"The Energiebilanz has no Bundesland data for {year}.")
    check_year_complete(rows["nuts"], items["nuts"], f"The Energiebilanz {year}")
    sector = rows["item"].map(GATE_ITEMS)
    rows = rows.assign(sector=sector).query(
        "sector != @STEEL | carrier in @STEEL_FUELS"
    )
    sign = rows["item"].eq(COKE_OUTPUT).map({True: -1, False: 1})
    return pd.DataFrame(
        {
            "parent": rows["nuts"],
            "sector": rows["sector"],
            "source_carrier": rows["carrier"],
            "source": rows["item"],
            "value_TWh": rows["value_TWh"] * sign,
        }
    )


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
                f"industry.annual_demand_overrides.key_fallback to allow one:\n{pairs}"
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


def add_unused_carriers(
    regional: pd.DataFrame, distribution_keys: pd.DataFrame
) -> pd.DataFrame:
    """
    Add a zero for every region, sector and carrier without energy.

    Without the zero the Load would keep the upstream value.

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
    mapped = {*NEA_CARRIERS.values(), *ENERGIEBILANZ_CARRIERS.values()}
    carriers = sorted(carrier for carrier in mapped if carrier)
    names = ["region", "sector", "carrier"]
    grid = pd.MultiIndex.from_product([regions, SECTORS.index, carriers], names=names)
    values = regional.set_index(names)["value_TWh"]
    if not values.index.isin(grid).all():
        raise ValueError(f"Unknown entries: {values.index.difference(grid).tolist()}.")
    return values.reindex(grid, fill_value=0.0).reset_index()


def build_demand(
    nea: pd.DataFrame,
    energiebilanz: pd.DataFrame,
    distribution_keys: pd.DataFrame,
    target_years: list[int],
    source_category: str,
    key_fallback: str | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build regional industry totals on the gate boundary.

    Parameters
    ----------
    nea
        Prepared NEA data in long format.
    energiebilanz
        Long Energiebilanz table.
    distribution_keys
        Regional industrial distribution keys.
    target_years
        Model years to create from the data of the same year.
    source_category
        NEA category to include.
    key_fallback
        Key used where a sector key has no weight in a Bundesland, or None.

    Returns
    -------
    :
        Totals per year, region, sector (``industry``), NEA sector and carrier
        in TWh, and the excluded source rows with their reason.
    """
    totals = []
    excluded = []
    for year in target_years:
        nea_kept, nea_excluded = map_carriers(
            nea_rows(nea, year, source_category), NEA_CARRIERS, BEHIND_THE_GATE, "NEA"
        )
        gate_kept, gate_excluded = map_carriers(
            gate_rows(energiebilanz, year),
            ENERGIEBILANZ_CARRIERS,
            NOT_BURNED,
            "Energiebilanz",
        )
        parent_totals = pd.concat([nea_kept, gate_kept])
        parent_totals = parent_totals.groupby(
            ["parent", "sector", "carrier"], as_index=False
        )["value_TWh"].sum()
        allocated = allocate_to_regions(parent_totals, distribution_keys, key_fallback)
        allocated = add_unused_carriers(allocated, distribution_keys)
        allocated.insert(0, "year", year)
        totals.append(allocated)
        excluded.append(
            pd.concat([nea_excluded, gate_excluded]).assign(year=year)[
                [
                    "year",
                    "parent",
                    "sector",
                    "source",
                    "source_carrier",
                    "value_TWh",
                    "reason",
                ]
            ]
        )

    result = pd.concat(totals, ignore_index=True)
    result = result.rename(columns={"sector": "nea_sector"})
    result["sector"] = "industry"
    return (
        result[["year", "region", "sector", "nea_sector", "carrier", "value_TWh"]],
        pd.concat(excluded, ignore_index=True),
    )


def main(snakemake: Snakemake) -> None:
    """
    Read NEA and Energiebilanz inputs and write regional industry totals.

    Parameters
    ----------
    snakemake
        Snakemake workflow object providing inputs, parameters, and outputs.
    """
    result, excluded = build_demand(
        pd.read_csv(snakemake.input.nea_at),
        pd.read_csv(snakemake.input.energiebilanz_at, keep_default_na=False),
        pd.read_csv(snakemake.input.industrial_distribution_key, index_col=0),
        [int(year) for year in snakemake.params.target_years],
        snakemake.params.source_category,
        snakemake.params.key_fallback,
    )
    result.to_csv(snakemake.output.industrial_demand_overrides, index=False)
    excluded.to_csv(snakemake.output.excluded, index=False)
    logger.info(f"Wrote {len(result)} annual regional industry totals")


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake(
            "build_industrial_demand_overrides_at", run="AT_KN2040"
        )
    configure_logging(snakemake)
    set_scenario_config(snakemake)
    main(snakemake)
