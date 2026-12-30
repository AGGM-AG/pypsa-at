# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Reference values and check rules of the AT tests.

Holds the tests that relax on a reduced test network
(``mods.full_network.enable: false``); they request the
``reduced_network_relaxed`` fixture of ``test/conftest.py``.
"""

from pathlib import Path

import yaml

# Condition of the expected-failure marks of known defects
PYPSA_AT_VERSION: str = yaml.safe_load(
    (Path(__file__).parents[1] / "CITATION.cff").read_text(encoding="utf-8")
)["version"]

# test function name -> how the reduced test network relaxes it
REDUCED_NETWORK_RELAXATIONS: dict[str, str] = {
    "test_gas_storage_update": (
        "Compares only the regions present in the reduced CI network."
    ),
}

# Regions of the clusterings; the macro regions with their federal states
AT35 = {
    *("AT111", "AT112", "AT113", "AT121", "AT122", "AT123", "AT124", "AT125"),
    *("AT126", "AT127", "AT130", "AT211", "AT212", "AT213", "AT221", "AT222"),
    *("AT223", "AT224", "AT225", "AT226", "AT311", "AT312", "AT313", "AT314"),
    *("AT315", "AT321", "AT322", "AT323", "AT331", "AT332", "AT333", "AT334"),
    *("AT335", "AT341", "AT342"),
}
# the nine NUTS2 regions and Osttirol
AT10 = {
    *("AT11", "AT12", "AT13", "AT21", "AT22", "AT31", "AT32", "AT33", "AT34"),
    "AT333",
}
DE16 = {f"DE{digit}" for digit in "123456789ABCDEFG"}
MACRO_REGIONS = {
    "DEH": {"DE1"},
    "DEJ": {"DE2"},
    "DEK": {"DE7", "DEA", "DEB", "DEC"},
    "DEL": {"DE3", "DE4", "DE8", "DED", "DEE", "DEG"},
    "DEM": {"DE5", "DE6", "DE9", "DEF"},
}
