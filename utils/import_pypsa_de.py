# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Import the PyPSA-DE layer from a PyPSA-DE commit (F-EQ-11-REQ-01).

Merges the changes between the last imported commit and the given one into the
paths ``pypsa_de.paths`` of ``data/pypsa-at/upstream/upstream.yaml``, keeps the
marked PyPSA-AT blocks and records the new commit. PyPSA-DE history is not
merged. Afterwards resolve the reported conflicts, add the missing
keep-or-drop records and run ``pixi run check-upstream-edits``.

Usage::

    pixi run import-pypsa-de <full commit hash>
"""

import subprocess
import tempfile
from pathlib import Path

import click
from check_upstream_edits import (
    REPO_ROOT,
    SETTINGS_FILE,
    _git,
    _git_bytes,
    fetch,
    layer_files,
    load_settings,
)


def import_file(path: Path, base: bytes | None, theirs: bytes | None) -> str | None:
    """
    Take over the PyPSA-DE change of one file.

    Parameters
    ----------
    path
        The file in PyPSA-AT; changed in place.
    base, theirs
        Its content at the last and at the new PyPSA-DE commit; ``None`` if the
        commit does not have the file.

    Returns
    -------
    :
        What is left to do by hand, if anything.
    """
    if base == theirs:
        return None
    ours = path.read_bytes() if path.exists() else None
    if theirs is None:
        if ours == base:
            path.unlink()
            return "deleted in PyPSA-DE; update its record"
        return "deleted in PyPSA-DE, but holds PyPSA-AT edits: remove it by hand"
    if ours is None or ours == base:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(theirs)
        return "new file: needs a keep-or-drop record" if base is None else None
    with tempfile.TemporaryDirectory() as tmp:
        sides = [Path(tmp) / "last import", Path(tmp) / "PyPSA-DE"]
        for side, content in zip(sides, (base or b"", theirs)):
            side.write_bytes(content)
        # exit code: number of conflicts, above 127 an error such as a binary file
        code = subprocess.run(["git", "merge-file", path, *sides]).returncode
    if code > 127:
        return "cannot be merged: merge it by hand"
    return f"{code} conflicts: resolve them by hand" if code else None


def changed_patches(store: Path, eur: str, old: str, new: str) -> list[str]:
    """
    PyPSA-Eur files whose PyPSA-DE version changed and differs from PyPSA-Eur.

    The import does not touch them. The list is longer than needed when
    PyPSA-DE is not based on the PyPSA-Eur commit of PyPSA-AT.

    Parameters
    ----------
    store
        Object store with the three commits.
    eur
        The merged PyPSA-Eur commit.
    old, new
        The last and the new PyPSA-DE commit.
    """
    folders = ("--", "scripts", "rules", "config", "data", "Snakefile")
    changed = _git(store, "diff", "--name-only", old, new, *folders).splitlines()
    patched = _git(store, "diff", "--name-only", eur, new, *folders).splitlines()
    return sorted(set(changed) & set(patched))


@click.command(help=__doc__.split("\n\n")[0])
@click.argument("commit")
def main(commit: str) -> None:
    """Import the layer and list what is left to do by hand."""
    settings = load_settings()
    de, eur = settings["pypsa_de"], settings["pypsa_eur"]
    old = de["commit"]
    if _git(REPO_ROOT, "status", "--porcelain", "--", *de["paths"], str(SETTINGS_FILE)):
        raise click.ClickException("Commit or stash the changes in the layer first.")

    skipped = {entry["path"] for entry in de["not_imported"]}
    todo = []
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp)
        _git(store, "init", "--quiet", "--bare")
        for url, sha in (
            (eur["url"], eur["commit"]),
            (de["url"], old),
            (de["url"], commit),
        ):
            fetch(store, url, sha)
        before, after = (set(layer_files(store, de, sha)) for sha in (old, commit))
        for path in sorted((before | after) - skipped):
            base = (
                _git_bytes(store, "show", f"{old}:{path}") if path in before else None
            )
            theirs = (
                _git_bytes(store, "show", f"{commit}:{path}") if path in after else None
            )
            if message := import_file(REPO_ROOT / path, base, theirs):
                todo.append(f"{path}: {message}")
        todo += [
            f"{path}: gone from PyPSA-DE; remove it from not_imported"
            for path in sorted(skipped - after)
        ]
        todo += [
            f"{path}: PyPSA-DE changed its patch; check the record"
            for path in changed_patches(store, eur["commit"], old, commit)
            if path not in before | after
        ]
    file = REPO_ROOT / SETTINGS_FILE
    file.write_text(file.read_text().replace(old, commit))
    click.echo(f"Imported {commit}, last import {old}. Left to do by hand:")
    for line in todo or ["nothing"]:
        click.echo(f"- {line}")


if __name__ == "__main__":
    main()
