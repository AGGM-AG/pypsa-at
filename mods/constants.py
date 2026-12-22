from frozendict import frozendict

HYDRO_CARRIER_MAPPING = {
    "Run of River - MW": ("ror", "Generator-p_nom", "max"),
    "Pondage - MW": ("ror", "Generator-p_nom", "max"),
    "Pondage - GWh": ("ror", None, None),
    "Reservoir - MW": ("hydro discharger", "Link-p_nom", "max"),
    "Reservoir - GWh": ("hydro store", "Store-e_nom", "max"),
    "PS Open (turbine) - MW": ("PHS discharger", "Link-p_nom", "max"),
    "PS Open (pump) - MW": ("PHS charger", "Link-p_nom", "max"),
    "PS Open - GWh": ("PHS store", "Store-e_nom", "max"),
    "PS Closed (turbine) - MW": ("PHS discharger", "Link-p_nom", "max"),
    "PS Closed (pump) - MW": ("PHS charger", "Link-p_nom", "max"),
    "PS Closed - GWh": ("PHS store", "Store-e_nom", "max"),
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
