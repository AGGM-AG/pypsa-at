"""Constants and carrier mappings used across PyPSA-AT."""

from frozendict import frozendict

# PEMMDB 2.X hydro type -> (model carrier, register variable, sense); pondage
# storage has no model counterpart. Turbine and pump capacities in MW, storage
# volumes in MWh (the vendored PEMMDB parser converts from GWh).
HYDRO_CARRIER_MAPPING = {
    "Run of River - Turbine": ("ror", "Generator-p_nom", "max"),
    "Pondage - Turbine": ("ror", "Generator-p_nom", "max"),
    "Pondage - Reservoir": ("ror", None, None),
    "Reservoir - Turbine": ("hydro discharger", "Link-p_nom", "max"),
    "Reservoir - Reservoir": ("hydro store", "Store-e_nom", "max"),
    "Pump Storage - Turbine": ("PHS discharger", "Link-p_nom", "max"),
    "Pump Storage - Pump": ("PHS charger", "Link-p_nom", "max"),
    "Pump Storage - Reservoir": ("PHS store", "Store-e_nom", "max"),
    "Pure Pump Storage - Turbine": ("PHS discharger", "Link-p_nom", "max"),
    "Pure Pump Storage - Pump": ("PHS charger", "Link-p_nom", "max"),
    "Pure Pump Storage - Reservoir": ("PHS store", "Store-e_nom", "max"),
}
NUTS2_CODES = {
    "Burgenland": "AT11",
    "Niederoesterreich": "AT12",
    "Wien": "AT13",
    "Kaernten": "AT21",
    "Steiermark": "AT22",
    "Oberoesterreich": "AT31",
    "Salzburg": "AT32",
    "Tirol": "AT33",
    "Vorarlberg": "AT34",
}
# (level of AT, level of DE) in clustering.administrative -> clustering name.
# Level 3 for Germany stands for the macro regions: they are written over the
# NUTS3 codes of the shapes, which PyPSA-Eur then clusters at level 3.
CLUSTERING_NAMES = {
    (2, 3): "AT10DE5",
    (2, 1): "AT10DE16",
    (3, 3): "AT35DE5",
    (3, 1): "AT35DE16",
}

# Single source of truth for the DE5 macro-region groupings.
# Maps each DE5 aggregate code to the DE NUTS1 state codes it contains. The
# codes are no NUTS codes, so a region is never mistaken for a federal state.
# Consumed by apply_custom_clustering() and by network update functions that
# need to aggregate DE NUTS1 storage data to DE5 resolution.
DE5_GROUPS = {
    "DEH": ("DE1",),  # Baden-Württemberg
    "DEJ": ("DE2",),  # Bavaria
    "DEK": ("DE7", "DEB", "DEC", "DEA"),  # Midwest: Hesse, RP, Saarland, NRW
    "DEL": (  # Mideast
        "DE3",  # Berlin
        "DE4",  # Brandenburg
        "DE8",  # MV
        "DED",  # Saxony
        "DEE",  # SA
        "DEG",  # Thuringia
    ),
    "DEM": ("DEF", "DE6", "DE9", "DE5"),  # North: SH, Hamburg, Bremen, Lower Saxony
}

DE_NUTS1_TO_DE5: dict[str, str] = {
    nuts1: de5 for de5, nuts1_codes in DE5_GROUPS.items() for nuts1 in nuts1_codes
}

TJ_PER_TWH = 3600.0

UNITS: frozendict = frozendict(
    {
        "W": 1e-6,
        "Wh": 1e-6,
        "KW": 1e-3,
        "kW": 1e-3,  # alias
        "KWh": 1e-3,
        "kWh": 1e-3,  # alias
        "MW": 1,  # model base unit
        "MWh": 1,  # model base unit
        "GW": 1e3,
        "GWh": 1e3,
        "TW": 1e6,
        "TWh": 1e6,
        "PW": 1e9,
        "PWh": 1e9,
        "currency": 1,
        "EUR": 1,  # base currency
        "t_co2": 1,
        "t": 1,  # alias
        "kt_co2": 1e3,
        "Mt_co2": 1e6,
    }
)

# Status of a project in the project register (F-SC-06-REQ-01 criterion 2): the
# status a source publishes -> the normalized status. Upstream PyPSA-Eur
# transmission-projects lists and TYNDP electricity use the snake_case values,
# ENTSOG the capitalized ones; already normalized sources map to themselves.
# "completed" projects are FID; their commissioning year makes them brownfield
# (criterion 6). "confirmed" is the NEP "bestätigt" status (confirmed by
# BNetzA, no FID), built as fixed upstream (owner decision D2 on PR #279).
PROJECT_STATUS_MAP: frozendict = frozendict(
    {
        "FID": "FID",
        "planned": "planned",
        "under_discussion": "under_discussion",
        "completed": "FID",
        "under_construction": "FID",
        "confirmed": "FID",
        "in_permitting": "planned",
        "planned_not_yet_permitting": "planned",
        "in_planning": "planned",
        "under_consideration": "under_discussion",
        "Advanced": "planned",
        "Less-Advanced": "under_discussion",
        # TYNDP 2026 project list (F-EG-05-REQ-01)
        "Under Construction": "FID",
        "In Permitting": "planned",
        "Planned But Not Yet Permitting": "planned",
        "Under Consideration": "under_discussion",
    }
)

# Sector of a project technology (F-SC-06-REQ-03 criterion 5): the carrier
# family whose configuration (mods.projects.sectors.<sector>) decides the
# bounds and the inclusion of under_discussion projects. A register technology
# missing here fails the build.
PROJECT_SECTORS: frozendict = frozendict(
    {
        # grid carriers (F-SC-06-REQ-02)
        "AC": "electricity",
        "DC": "electricity",
        "gas pipeline": "methane",
        "H2 pipeline": "hydrogen",
        "H2 pipeline retrofitted": "hydrogen",
        "CO2 pipeline": "co2",
        # non-grid technologies (F-SC-06-REQ-03)
        "nuclear": "electricity",
        "ror": "electricity",
        "hydro discharger": "electricity",
        "hydro store": "electricity",
        "PHS charger": "electricity",
        "PHS discharger": "electricity",
        "PHS store": "electricity",
        "gas": "methane",
        "H2 Electrolysis": "hydrogen",
        "H2 Store": "hydrogen",
    }
)

# Corridors without a last restricted year (F-SC-06-REQ-03 criterion 5): their
# project bound applies in every horizon. (technology, location prefix); an
# empty prefix is every location.
PROJECT_BOUND_EVERY_HORIZON: tuple[tuple[str, str], ...] = (
    ("hydro discharger", "AT"),
    ("hydro store", "AT"),
    ("PHS charger", "AT"),
    ("PHS discharger", "AT"),
    ("PHS store", "AT"),
    ("gas", ""),  # underground gas storage (F-GG-06-REQ-01)
)

# Corridors the register never bounds (F-SC-06-REQ-03 criterion 5): Austrian
# electrolysis expands freely above its floor (F-H2-05-REQ-01).
PROJECT_UNBOUNDED: tuple[tuple[str, str], ...] = (("H2 Electrolysis", "AT"),)

#: Carriers of the Loads the electricity base load is split into.
BASE_LOAD_CARRIERS = (
    "electricity for residential",
    "electricity for services",
    "electricity for road",
    "electricity for rail",
    "agriculture electricity",
)

#: NEA energy carrier label for electricity.
NEA_ELECTRICITY = "Elektrische Energie"

#: NEA useful energy category holding space heating, hot water and cooling.
NEA_HEAT_USE = "Raumklima und Warmwasser"

#: NEA useful energy categories for process heat.
NEA_PROCESS_HEAT_USES = ("Prozesswärme <200 °C", "Prozesswärme >200 °C")

#: NEA useful energy categories without heat.
NEA_OTHER_USES = (
    "Beleuchtung und EDV",
    "Elektrochemie",
    "Standmotoren",
    "Verkehr",
)

#: NEA sectors ("Bereich") mapped onto the base-load carriers. Industry
#: belongs to the industry override, "Sonstiger Landverkehr" to the road
#: transport override and "Transport in Rohrfernleitungen" is endogenous
#: gas pipeline compression.
NEA_BASE_LOAD_SECTORS = {
    "electricity for residential": "Private Haushalte",
    "electricity for services": "Offentliche und Private Dienstleistungen",
    "agriculture electricity": "Landwirtschaft",
    "electricity for rail": "Eisenbahn",
}

# Sectors with building heat: NEA name -> sector of the model
NEA_HEAT_SECTORS = {
    "Private Haushalte": "households",
    "Offentliche und Private Dienstleistungen": "services",
}
NEA_AGRICULTURE = "Landwirtschaft"

# NEA carrier -> existing boiler that burns it; ``None``: delivered 1:1 as heat.
# A heat pump delivers its electricity plus its ambient heat, so both count 1:1.
NEA_BOILERS: dict[str, str | None] = {
    "Elektrische Energie": None,
    "Fernwärme": None,
    "Umgebungswärme etc.": None,
    "Erdgas": "gas",
    "Gichtgas": "gas",
    "Kokereigas": "gas",
    "Benzin": "oil",
    "Diesel": "oil",
    "Flüssiggas": "oil",
    "Gasöl für Heizzwecke": "oil",
    "Heizöl": "oil",
    "Petroleum": "oil",
    # coal counts as oil
    "Braunkohle": "oil",
    "Brenntorf": "oil",
    "Koks": "oil",
    "Petrolkoks": "oil",
    "Steinkohle": "oil",
    "Biogene Brenn- und Treibstoffe": "biomass",
    "Brennbare Abfälle": "biomass",
    "Scheitholz": "biomass",
}

# Austrian space-cooling electricity in TWh, which the NEA reports inside
# "Raumklima und Warmwasser". JRC-IDEES 2023, Austria, year 2023.
NEA_COOLING_TWH = {"households": 0.007, "services": 0.255}

# Load carriers of the Austrian heat demand; the district-heat Load is named
# like its bus carrier.
AGRICULTURE_HEAT = "agriculture heat"
INDUSTRY_HEAT = "low-temperature heat for industry"
DISTRICT_HEAT = "urban central heat"

# Carrier of the Austrian low-pressure gas buses (mods/network/gas_distribution.py)
GAS_LOW_PRESSURE = "gas low pressure"

# Carriers of the buses that hold methane of either pressure level
GAS_BUS_CARRIERS = ["gas", GAS_LOW_PRESSURE]
