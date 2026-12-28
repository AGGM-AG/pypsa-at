# SPDX-FileCopyrightText: Contributors to PyPSA-Eur <https://github.com/pypsa/pypsa-eur>
#
# SPDX-License-Identifier: MIT

"""
Config validation update record for PyPSA-EUR.

Any imports included in this file will be automatically registered as config updaters and applied to the base config schema.
See the docs for more details: https://pypsa-eur.readthedocs.io/en/latest/validation_dev/#soft_fork_ext
"""

# --- START: Block Maintained by PyPSA-AT ---
# Registers the model of the AT section `mods` (F-DA-09-REQ-04).
from scripts.lib.validation.config.mods_at import ModsConfigUpdater
# --- END: Block Maintained by PyPSA-AT ---
