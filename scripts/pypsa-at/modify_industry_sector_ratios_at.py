# SPDX-FileCopyrightText: Contributors to PyPSA-DE <https://github.com/pypsa/pypsa-de>
#
# SPDX-License-Identifier: MIT
"""
Split industrial steam supply between biomass, hydrogen and electricity.

PyPSA-Eur supplies the steam processes of light industry (paper, food,
transport and machinery equipment, textiles, wood and other industrial
sectors) entirely with biomass. PyPSA-DE splits the useful steam energy by
``industry: steam_biomass_fraction``, ``steam_hydrogen_fraction`` and
``steam_electricity_fraction``, with DEA boiler efficiencies.

This step was formerly a PyPSA-DE patch of ``build_industry_sector_ratios.py``.
It now post-processes the upstream ``industry_sector_ratios.csv``: for every
steam term it removes the upstream biomass contribution and adds the split.

Rule
----
``modify_industry_sector_ratios_at``

Input
-----
industry_sector_ratios : csv
    Energy use per tonne and sector, from ``build_industry_sector_ratios``.
idees : directory
    JRC-IDEES sector tables, from ``retrieve_jrc_idees``.

Params
------
industry : dict
    Reference year and steam fractions of the ``industry`` configuration.

Output
------
industry_sector_ratios : csv
    Ratios with the split steam supply, read by
    ``build_industry_sector_ratios_intermediate_at``.
"""

import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd

from scripts._helpers import configure_logging, set_scenario_config
from scripts.build_industry_sector_ratios import load_idees_data, toe_to_MWh

logger = logging.getLogger(__name__)

EFFICIENCY = {
    "biomass": 0.89,  # following DEA data for solid biomass boiler steam
    "hydrogen": 1.0,  # following DEA data for direct firing gas
    "elec": 0.99,  # following DEA data for electric boiler steam
}


@dataclass(frozen=True)
class SteamTerm:
    """
    One steam process in ``build_industry_sector_ratios.py``.

    Slices are positional on the IDEES sheets, as in the upstream functions.
    ``efficiency_slice`` is the slice upstream takes the biomass efficiency
    from; ``None`` means upstream uses final energy without efficiency change.
    """

    sector: str
    idees_sector: str
    process: str
    process_slice: slice
    efficiency_slice: slice | None
    output_slice: slice


STEAM_TERMS = [
    SteamTerm(
        "Paper production",
        "Pulp, paper and printing",
        "Paper: Paper machine - Steam use",
        slice(55, 66),
        slice(55, 66),
        slice(9, 10),
    ),
    SteamTerm(
        "Paper production",
        "Pulp, paper and printing",
        "Paper: Product finishing - Steam use",
        slice(68, 79),
        slice(68, 79),
        slice(9, 10),
    ),
    SteamTerm(
        "Food, beverages and tobacco",
        "Food, beverages and tobacco",
        "Food: Steam processing",
        slice(3, 79),
        None,
        slice(3, 4),
    ),
    SteamTerm(
        "Transport equipment",
        "Transport equipment",
        "Trans. Eq.: Steam processing",
        slice(3, 46),
        slice(3, 46),
        slice(3, 4),
    ),
    SteamTerm(
        "Machinery equipment",
        "Machinery equipment",
        "Mach. Eq.: Steam processing",
        slice(3, 46),
        slice(3, 46),
        slice(3, 4),
    ),
    SteamTerm(
        "Textiles and leather",
        "Textiles and leather",
        "Textiles: Pretreatment with steam",
        slice(3, 58),
        slice(18, 29),  # [3:58][15:26]
        slice(3, 4),
    ),
    SteamTerm(
        "Textiles and leather",
        "Textiles and leather",
        "Textiles: Wet processing with steam",
        slice(3, 58),
        slice(18, 29),  # [3:58][15:26]
        slice(3, 4),
    ),
    SteamTerm(
        "Wood and wood products",
        "Wood and wood products",
        "Wood: Specific processes with steam",
        slice(3, 47),
        slice(18, 28),  # [3:47][15:25]
        slice(3, 4),
    ),
    SteamTerm(
        "Other industrial sectors",
        "Other industrial sectors",
        "Other Industrial sectors: Steam processing",
        slice(3, 68),
        slice(18, 28),  # [3:68][15:25]
        slice(3, 4),
    ),
]


def steam_energy(term: SteamTerm, idees: dict) -> tuple[float, float]:
    """
    Return the steam energy of one term in MWh per unit of output.

    Parameters
    ----------
    term
        The steam process.
    idees
        JRC-IDEES sheets of its sector.

    Returns
    -------
    upstream_biomass
        Biomass the upstream function adds for this process.
    steam
        Steam energy PyPSA-DE splits between the carriers: useful energy,
        or final energy where upstream uses no efficiency change.
    """
    fec = idees["fec"][term.process_slice]
    ued = idees["ued"][term.process_slice]
    output = idees["out"][term.output_slice].iloc[0]
    scale = toe_to_MWh / output

    if term.efficiency_slice is None:
        steam = fec[term.process]
        return steam * scale, steam * scale

    eff_fec = idees["fec"][term.efficiency_slice]
    eff_ued = idees["ued"][term.efficiency_slice]
    eff_bio = eff_ued["Biomass and waste"] / eff_fec["Biomass and waste"]
    steam = ued[term.process]
    return steam / eff_bio * scale, steam * scale


def apply_steam_split(
    ratios: pd.DataFrame,
    terms: pd.DataFrame,
    fractions: dict[str, float],
    use_efficiency: pd.Series,
) -> pd.DataFrame:
    """
    Replace the upstream biomass steam supply by the configured split.

    Parameters
    ----------
    ratios
        Upstream sector ratios, carriers as rows and sectors as columns.
    terms
        One row per steam term with columns ``sector``, ``upstream_biomass``
        and ``steam``, all in MWh per unit of output.
    fractions
        Shares of steam energy per carrier (``biomass``, ``hydrogen``,
        ``elec``), summing to one.
    use_efficiency
        Per term, whether the DEA boiler efficiencies apply.

    Returns
    -------
    :
        A modified copy of ``ratios``.

    Raises
    ------
    ValueError
        If the fractions do not sum to one.
    """
    if not np.isclose(sum(fractions.values()), 1):
        raise ValueError(
            "Fractions for steam processing do not sum to 1! Please check "
            "config[industry][steam_biomass_fraction], "
            "config[industry][steam_hydrogen_fraction] and "
            "config[industry][steam_electricity_fraction]!"
        )

    df = ratios.copy()
    for i, term in terms.iterrows():
        df.loc["biomass", term.sector] -= term.upstream_biomass
        for carrier, fraction in fractions.items():
            efficiency = EFFICIENCY[carrier] if use_efficiency[i] else 1.0
            df.loc[carrier, term.sector] += term.steam * fraction / efficiency
    return df


def build_steam_terms(idees_dir: str, year: int) -> pd.DataFrame:
    """
    Compute the steam terms of all light industry sectors from JRC IDEES.

    Parameters
    ----------
    idees_dir
        Folder of the JRC-IDEES tables.
    year
        Reference year.

    Returns
    -------
    :
        One row per steam process.
    """
    idees = {}
    rows = []
    for term in STEAM_TERMS:
        if term.idees_sector not in idees:
            idees[term.idees_sector] = load_idees_data(
                term.idees_sector, idees_dir, year
            )
        upstream_biomass, steam = steam_energy(term, idees[term.idees_sector])
        rows.append(
            {
                "sector": term.sector,
                "process": term.process,
                "upstream_biomass": upstream_biomass,
                "steam": steam,
                "use_efficiency": term.efficiency_slice is not None,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if "snakemake" not in globals():
        from scripts._helpers import mock_snakemake

        snakemake = mock_snakemake("modify_industry_sector_ratios_at")
    configure_logging(snakemake)
    set_scenario_config(snakemake)

    params = snakemake.params.industry
    fractions = {
        "biomass": params["steam_biomass_fraction"],
        "hydrogen": params["steam_hydrogen_fraction"],
        "elec": params["steam_electricity_fraction"],
    }
    logger.info(
        f"Steam processing fractions set to {fractions['biomass']} biomass, "
        f"{fractions['hydrogen']} hydrogen and {fractions['elec']} electricity."
    )

    ratios = pd.read_csv(snakemake.input.industry_sector_ratios, index_col=0)
    terms = build_steam_terms(snakemake.input.idees, params["reference_year"])
    df = apply_steam_split(ratios, terms, fractions, terms["use_efficiency"])

    df.index.name = ratios.index.name
    df.to_csv(snakemake.output.industry_sector_ratios)
