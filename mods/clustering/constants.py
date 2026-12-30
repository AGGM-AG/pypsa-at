# SPDX-FileCopyrightText: 2023-2025 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Constants for PyPSA-AT custom administrative clustering."""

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


_DE_NUTS1_TO_DE5: dict[str, str] = {
    nuts1: de5 for de5, nuts1_codes in DE5_GROUPS.items() for nuts1 in nuts1_codes
}
