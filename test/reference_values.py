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

# test function name -> how the reduced test network relaxes it
REDUCED_NETWORK_RELAXATIONS: dict[str, str] = {
    "test_custom_clustering": (
        "Expected to fail: the CI configuration models fewer countries, so the "
        "region counts of the custom clustering do not apply."
    ),
    "test_gas_storage_update": (
        "Compares only the regions present in the reduced CI network."
    ),
}
