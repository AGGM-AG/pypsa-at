# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Reference values for the Austrian heat-demand path (F-HT-01-REQ-01 AC3, AC4).

Temporary: this module is replaced by the shared reference module of F-VC-05
(F-VC-05-REQ-01) or by the heat validation of F-HT-11, whichever comes first.

UBA REP-0995 (AC3)
    Umweltbundesamt, *Energie- und Treibhausgas-Szenarien 2025*, REP-0995,
    Wien 2025, https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0995.pdf,
    retrieved 2026-12-21. Tab. 14 (p. 56): final energy of the sector
    *Gebäude* (households and services), PJ, converted to TWh by / 3.6.
    The 2023 value is the energy balance; WAM 2025 equals WAM NEKP 2024.

    Energy-basis difference: UBA is **final energy over all building end
    uses** (appliances and lighting included, ambient heat in *Wärme*). The
    model's Austrian heat Loads are space heat and hot water on the Heat Map
    path. Only relative paths are compared: the model ratio to 2025 next to
    the UBA ratio to 2023, as a plausibility band that is reported and never
    fails (F-VC-05-REQ-02, kind "optimised result of a horizon after the base
    year against a plan or projection").

    ÖNIP 2024 (households and services) is an optional comparison and is not
    included.

Population path behind the Heat Map (AC4, inspection)
    The Heat Map (BMK 2024, *Umfassende Bewertung des Potenzials für eine
    effiziente Wärme- und Kälteversorgung*,
    https://www.austrian-heatmap.gv.at/fileadmin/user_upload/FW_KWK_Endbericht.pdf,
    §2.3 p. 30) takes its WEM and Transition paths from UBA REP-0882
    (Krutzler et al. 2023,
    https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep0882.pdf).
    REP-0882 (p. 24, Tab. 1 p. 25) uses the Statistik Austria
    Bevölkerungsprognose 2021, Hauptvariante. The Heat Map does not state the
    population itself; the link is inferred through REP-0882.

    The latest prognosis, Bevölkerungsprognose 2026, Hauptszenario
    (Statistik Austria, ``Oesterreich_Hauptszenario_2026.ods``, sheet
    ``3_Bev_struktur_absolut_1``, mid-year,
    https://www.statistik.at/statistiken/bevoelkerung-und-soziales/bevoelkerung/demographische-prognosen/bevoelkerungsprognosen-fuer-oesterreich-und-die-bundeslaender,
    retrieved 2026-12-21) is lower from 2040 on: the Heat Map path assumes
    about 1 % more people in 2040 and about 3 % more in 2050. The deviation is
    documented here and not corrected by a separate factor.
"""

PJ_TO_TWH = 1 / 3.6

# Austrian Heat Map, assessment report 2024, Table 3 p. 35: useful heat of
# households (55.6 TWh) and services (16.4 TWh) in 2021 (F-HT-02-REQ-06 AC3)
HEAT_MAP_2021_USEFUL_HEAT_TWH = 72.0

# FGW, Gas und Fernwärme in Österreich - Zahlenspiegel 2025 (August 2025), retrieved
# 2026-10-27: share of dwellings with district heat in 2024 (F-HT-03-REQ-01 AC4).
# The model has no dwellings; it gives the share of useful heat, services included.
FGW_2024_DWELLINGS_SHARE = 0.29

# UBA REP-0995 Tab. 14 p. 56, final energy of the sector Gebäude, PJ
UBA_REP0995_BUILDINGS_PJ: dict[str, dict[int, float]] = {
    "WEM": {2023: 374.0, 2030: 369.0, 2040: 364.0, 2050: 361.0},
    "WAM": {2023: 374.0, 2030: 365.0, 2040: 348.0, 2050: 337.0},
}
UBA_REP0995_BASE_YEAR = 2023

# Austrian population, million inhabitants
POPULATION_MILLION: dict[str, dict[int, float]] = {
    # Bevölkerungsprognose 2021, Hauptvariante, via UBA REP-0882 Tab. 1 p. 25
    "Prognose 2021 (Heat Map)": {2030: 9.25, 2040: 9.47, 2050: 9.63},
    # Bevölkerungsprognose 2026, Hauptszenario, mid-year
    "Prognose 2026": {2025: 9.204461, 2030: 9.282972, 2040: 9.353797, 2050: 9.330849},
}


def uba_ratios(scenario: str) -> dict[int, float]:
    """UBA building final energy per year relative to the UBA base year 2023."""
    values = UBA_REP0995_BUILDINGS_PJ[scenario]
    return {
        year: value / values[UBA_REP0995_BASE_YEAR] for year, value in values.items()
    }
