# SPDX-FileCopyrightText: Contributors to PyPSA-AT <https://github.com/AGGM-AG/pypsa-at>
#
# SPDX-License-Identifier: MIT
"""
MkDocs hook: page "Data sources", generated from the AT dataset registry.

The page lists every data source PyPSA-AT adds, one line per dataset
(F-DA-04-REQ-01). It is built from ``data/pypsa-at/versions.csv`` at
documentation build time and never committed. The ``doc`` environment has no
pandas, so this module uses the standard library and MkDocs only.
"""

from __future__ import annotations

import csv
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mkdocs.config.defaults import MkDocsConfig
    from mkdocs.structure.files import Files

REGISTRY = Path(__file__).parent.parent / "data" / "pypsa-at" / "versions.csv"
PAGE = "data-sources.md"

INTRO = """\
# Data sources

Data sources that PyPSA-AT adds to those of PyPSA-Eur and PyPSA-DE. This page is
generated from the dataset registry `data/pypsa-at/versions.csv`.

"""
HEADER = [
    "Dataset, version",
    "Description",
    "Owner, party",
    "Licence",
    "Attribution",
    "Archive",
    "Kind",
]


def read_registry(path: Path = REGISTRY) -> list[dict[str, str]]:
    """Read the rows of the AT dataset registry."""
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def _unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def _link(text: str, url: str) -> str:
    # The registry points to the files of a Zenodo record; readers want the record.
    return f"[{text}]({url.removesuffix('/files')})"


def _line(rows: list[dict[str, str]]) -> list[str]:
    """Combine the supported registry rows of one dataset into one table line."""
    first = rows[0]
    archives = [row for row in rows if row["source"] == "archive"]
    sources = _unique([row["url"] for row in rows if row["source"] != "archive"])
    versions = _unique([row["version"] for row in rows if row["version"] != "unknown"])

    # A dataset without a source URL (osm) is linked to its archive.
    url = sources[0] if sources else archives[0]["url"]
    version = ", ".join(versions) or "current download"

    licence = first["license"]
    if first["commercial_use"] == "no":
        licence += "<br>no commercial use"
    if first["licence_passes_on"] == "yes":
        licence += "<br>applies to results"

    status = first["archive_status"]
    return [
        f"{_link(first['dataset'], url)}<br>{version}",
        first["description"],
        f"{first['owner']}<br>{first['party']}",
        licence,
        first["attribution"],
        ", ".join(_link(status, row["url"]) for row in archives) or status,
        first["kind"],
    ]


def build_page(rows: list[dict[str, str]]) -> str:
    """
    Build the Markdown page from the registry rows.

    Parameters
    ----------
    rows
        Rows of the AT registry, sorted by dataset. Rows without the tag
        ``supported`` are left out.

    Returns
    -------
    :
        The page with one table line per dataset.
    """
    supported = [row for row in rows if "supported" in row["tags"].split()]
    lines = [HEADER, ["---"] * len(HEADER)]
    lines += [
        [cell.replace("|", "\\|") for cell in _line(list(group))]
        for _, group in groupby(supported, key=lambda row: row["dataset"])
    ]
    return INTRO + "".join(f"| {' | '.join(line)} |\n" for line in lines)


def on_files(files: Files, config: MkDocsConfig) -> Files:
    """Add the generated page to the site (MkDocs event)."""
    from mkdocs.structure.files import File

    files.append(File.generated(config, PAGE, content=build_page(read_registry())))
    return files
