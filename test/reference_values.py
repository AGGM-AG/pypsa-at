# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Shared module of the reference values and check rules of the AT tests.

F-VC-05-REQ-01 places the reference values of the validation checks here.
For now it holds the one list of checks that the CI run may relax
(F-VC-03-REQ-02 criterion 4). A test receives the relaxation through the
``ci_relaxed`` fixture of ``test/conftest.py``, which is true only on a run
with ``mods.ci`` switched on and only for a test listed here
(F-WF-12-REQ-02).
"""

# test function name -> how the CI run relaxes it
CI_RELAXED_CHECKS: dict[str, str] = {
    "test_custom_clustering": (
        "Expected to fail: the CI configuration models fewer countries, so the "
        "region counts of the custom clustering do not apply."
    ),
    "test_gas_storage_update": (
        "Compares only the regions present in the reduced CI network."
    ),
    "test_tyndp_trajectory_ceilings": (
        "Compares only the (location, carrier) pairs present in the reduced CI network."
    ),
}
