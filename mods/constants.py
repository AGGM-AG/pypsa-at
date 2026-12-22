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
