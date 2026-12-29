# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Check a release tag and the version information of the release.

A release tag has the form ``vYYYY.0M.MICRO``, is annotated and points to a
commit of ``main``, patch releases excepted. ``CITATION.cff``, ``README.md``
and ``CHANGELOG.AT.md`` name the version. Before the tag exists, the check
reports the missing tag next to the other findings.

Run it with ``pixi run check-release <tag>``.
"""

import re
import subprocess
import sys
from pathlib import Path

import click

ROOT = Path(__file__).resolve().parents[1]
TAG = re.compile(r"v(?P<version>\d{4}\.(?:0[1-9]|1[0-2])\.(?P<micro>0|[1-9]\d*))")
DATE = r"\d{4}-\d{2}-\d{2}"


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    """Run a git command in the repository without raising on failure."""
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )


def tag_findings(tag: str, micro: int) -> list[str]:
    """
    Check the tag object.

    Parameters
    ----------
    tag
        Name of the tag.
    micro
        Patch counter of the version.

    Returns
    -------
    :
        One message per finding.
    """
    kind = _git("cat-file", "-t", f"refs/tags/{tag}")
    if kind.returncode:
        return [f"The tag {tag} does not exist."]
    findings = []
    if kind.stdout.strip() != "tag":
        findings.append(f"{tag} is not annotated; create it with `git tag -a`.")
    on_main = _git("merge-base", "--is-ancestor", f"refs/tags/{tag}", "origin/main")
    if micro == 0 and on_main.returncode:
        findings.append(f"{tag} does not point to a commit of main.")
    return findings


def version_findings(version: str) -> list[str]:
    """
    Check the files that state the version of the release.

    Parameters
    ----------
    version
        Version without the leading ``v``.

    Returns
    -------
    :
        One message per finding.
    """
    number = re.escape(version)
    expected = {
        "CITATION.cff": {
            f"version: {version}": rf"^version: [\"']?{number}[\"']?$",
            "date-released: YYYY-MM-DD": rf"^date-released: [\"']?{DATE}[\"']?$",
            f"PyPSA-AT {version} in the title": rf"^title: .*PyPSA-AT {number}\b",
        },
        "README.md": {
            f"Version {version} (YYYY-MM-DD)": rf"Version {number} \({DATE}\)"
        },
        "CHANGELOG.AT.md": {
            f"## [{version}] - YYYY-MM-DD": rf"^## \[{number}\] - {DATE}$"
        },
    }
    return [
        f"{file} does not state `{text}`."
        for file, patterns in expected.items()
        for text, pattern in patterns.items()
        if not re.search(pattern, (ROOT / file).read_text(), re.MULTILINE)
    ]


@click.command()
@click.argument("tag")
def main(tag: str) -> None:
    """
    Check the release tag TAG and the version information of the release.

    TAG has the form vYYYY.0M.MICRO, for example v2027.03.0. The check exits
    with 1 and lists every finding when the tag is malformed, missing, not
    annotated or not on main, or when CITATION.cff, README.md or
    CHANGELOG.AT.md does not state the version.
    """
    match = TAG.fullmatch(tag)
    if match is None:
        raise click.BadParameter(
            f"{tag} does not have the form vYYYY.0M.MICRO, for example v2027.03.0.",
            param_hint="TAG",
        )
    findings = tag_findings(tag, int(match["micro"]))
    findings += version_findings(match["version"])
    for finding in findings:
        click.secho(finding, fg="red", err=True)
    if findings:
        sys.exit(1)
    click.secho(f"{tag} is a valid release.", fg="green")


if __name__ == "__main__":
    main()
