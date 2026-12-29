# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Configuration models of the ``mods`` section of PyPSA-AT.

Only ``mods.paid_study`` has a model so far. The other blocks are accepted
unchecked.
"""

from pydantic import ConfigDict, Field

from scripts.lib.validation.config._base import ConfigModel, ConfigUpdater
from scripts.lib.validation.config._schema import ConfigSchema


class PaidStudyConfig(ConfigModel):
    """Configuration for `mods.paid_study` settings."""

    model_config = ConfigDict(extra="forbid")

    enable: bool = Field(
        False,
        strict=True,
        description="Marks the run as a paid study (true or false). When true, the tests on the solved networks (rule `validate_pypsa_at`) fail if the run read a data source without permission for commercial use, and name it. The workflow itself does not stop. The tests reject the sources whose column `commercial_use` in the AT registry `data/pypsa-at/versions.csv` is not `yes`, for example Energiemosaik (CC BY-NC-SA) and sources with a requested permission. Datasets of PyPSA-Eur and PyPSA-DE are not checked. The default false is a modelling choice.",
    )


class ModsConfig(ConfigModel):
    """Configuration for `mods` settings (PyPSA-AT)."""

    model_config = ConfigDict(extra="allow")

    paid_study: PaidStudyConfig = Field(
        default_factory=PaidStudyConfig,
        description="Marks a run whose results are sold.",
    )


class ModsConfigUpdater(ConfigUpdater):
    """Adds the ``mods`` section to the upstream schema."""

    # empty: the generated files keep their names
    name = ""
    docs_url = None

    def update(self) -> type[ConfigSchema]:
        """Return the schema with the ``mods`` section."""
        return self._apply_updates(
            mods=(
                ModsConfig,
                Field(
                    default_factory=ModsConfig,
                    description="Model modifications of PyPSA-AT.",
                ),
            )
        )
