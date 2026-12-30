# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Find unmarked PyPSA-AT edits in upstream files (F-EQ-08-REQ-02).

The check compares every upstream file with the upstream commit recorded in
``data/pypsa-at/upstream/upstream.yaml`` and fails if a difference lies
outside a block (F-EQ-08-REQ-01)

    # --- START: Block Maintained by PyPSA-AT ---
    # <reason>
    ...
    # --- END: Block Maintained by PyPSA-AT ---

With ``--blocks-from`` it also
compares the marked blocks with those of a git reference, for example ``main``
before an upstream merge, so a marked block that the merge dropped is found
(F-EQ-05-REQ-01 criterion 4).

The PyPSA-DE layer (``pypsa_de.paths`` in the settings) is compared as a whole
with the imported PyPSA-DE commit: a layer file that PyPSA-DE does not have, and
a PyPSA-DE file that is neither imported nor listed under ``not_imported``, are
problems too (F-EQ-11-REQ-01).

The check runs by hand in every upstream update and weekly
(``.github/workflows/upstream-edits.yaml``), not in the pull request CI.

Usage::

    pixi run check-upstream-edits                          # fetches upstream
    pixi run check-upstream-edits --blocks-from origin/main  # during a merge
"""

from __future__ import annotations

import difflib
import fnmatch
import re
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

import click
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_DIR = Path("data/pypsa-at/upstream")
SETTINGS_FILE = UPSTREAM_DIR / "upstream.yaml"

# Built from parts, so that this file holds no marker of its own.
_MARKER = "Block Maintained by " + "PyPSA-AT"
START_RE = re.compile(rf"^\s*# --- START: {_MARKER} ---\s*$")
END_RE = re.compile(rf"^\s*# --- END: {_MARKER} ---\s*$")
COMMENT_RE = re.compile(r"^\s*#\s*(?P<text>\S.*?)\s*$")
GIT_TIMEOUT = 600  # seconds; a stalled fetch fails the check instead of hanging


@dataclass(frozen=True)
class Block:
    """One marked PyPSA-AT block."""

    path: str
    line: int  # 1-based line of the START marker
    reason: str
    code: int = 0  # lines in the block that are neither blank nor comments


def parse_blocks(
    path: str, lines: list[str]
) -> tuple[list[bool], list[Block], list[str]]:
    """
    Find the marked PyPSA-AT blocks of one file.

    Parameters
    ----------
    path
        Repository-relative path, used in the messages.
    lines
        The lines of the file, without line endings.

    Returns
    -------
    :
        Per line whether it lies inside a block, including the marker lines;
        the blocks found; and the
        style problems: an unclosed or unopened block, a block without reason
        line, or another spelling of the marker.
    """
    covered = [False] * len(lines)
    blocks: list[Block] = []
    problems: list[str] = []
    start: int | None = None
    for i, line in enumerate(lines):
        if START_RE.match(line):
            if start is not None:
                problems.append(
                    f"{path}:{i + 1}: block opened inside the block of line {start + 1}"
                )
            start = i
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            comment = COMMENT_RE.match(nxt)
            if comment is None or END_RE.match(nxt) or START_RE.match(nxt):
                problems.append(f"{path}:{i + 1}: block has no reason line after START")
                reason = ""
            else:
                reason = comment.group("text")
            blocks.append(Block(path, i + 1, reason))
            covered[i] = True
            continue
        if END_RE.match(line):
            if start is None:
                problems.append(f"{path}:{i + 1}: END without START")
            else:
                body = lines[start + 1 : i]
                code = sum(1 for b in body if b.strip() and not COMMENT_RE.match(b))
                blocks[-1] = replace(blocks[-1], code=code)
            covered[i] = True
            start = None
            continue
        if _MARKER in line:
            problems.append(f"{path}:{i + 1}: marker in another style: {line.strip()}")
        if start is not None:
            covered[i] = True
    if start is not None:
        problems.append(f"{path}:{start + 1}: block is not closed")
    return covered, blocks, problems


def unmarked_differences(
    path: str, upstream: list[str], current: list[str], covered: list[bool]
) -> list[str]:
    """
    Return the differences to upstream that lie outside marked blocks.

    Added or changed lines must be marked. Deleted upstream lines, also those
    replaced by blank lines, must lie inside a block: the lines on both sides
    of the gap are marked, or the one existing side at the start or end of the
    file. Lines that hold only whitespace are ignored otherwise, because
    formatters add them around blocks.

    Parameters
    ----------
    path
        Repository-relative path, used in the messages.
    upstream
        Lines of the file at the recorded upstream commit.
    current
        Lines of the file in PyPSA-AT.
    covered
        Result of :func:`parse_blocks` for ``current``.

    Returns
    -------
    :
        One message per unmarked difference.
    """
    problems = []
    matcher = difflib.SequenceMatcher(None, upstream, current, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        for j in range(j1, j2):
            if current[j].strip() and not covered[j]:
                problems.append(
                    f"{path}:{j + 1}: unmarked PyPSA-AT line: {current[j].strip()}"
                )
        if tag == "delete" or not any(line.strip() for line in current[j1:j2]):
            deleted = [line for line in upstream[i1:i2] if line.strip()]
            before = covered[j1 - 1] if j1 > 0 else None
            after = covered[j2] if j2 < len(current) else None
            sides = [side for side in (before, after) if side is not None]
            inside = bool(sides) and all(sides)
            if deleted and not inside:
                problems.append(
                    f"{path}:{j1}: upstream lines {i1 + 1}-{i2} deleted outside a block: "
                    f"{deleted[0].strip()}"
                )
    return problems


def check_file(path: str, upstream_text: str, current_text: str) -> list[str]:
    """Style problems and unmarked differences of one upstream file."""
    current = current_text.splitlines()
    covered, _, problems = parse_blocks(path, current)
    return problems + unmarked_differences(
        path, upstream_text.splitlines(), current, covered
    )


def is_exempt(path: str, exempt: list[dict]) -> bool:
    """Whether a path matches one of the exempt patterns (``*`` spans folders)."""
    return any(fnmatch.fnmatchcase(path, entry["pattern"]) for entry in exempt)


def load_settings(root: Path = REPO_ROOT) -> dict:
    """Read the recorded upstream commits and the exempt patterns."""
    return yaml.safe_load((root / SETTINGS_FILE).read_text(encoding="utf-8"))


def marker_paths(root: Path, settings: dict, ref: str | None = None) -> list[str]:
    """
    Files with marked blocks, in the working tree or in a git reference.

    Files that only quote the marker (``marker_scan_exclude`` in the
    settings) and exempt files, which are merged by hand (F-WF-14), are left
    out.
    """
    args = ["grep", "-l", "-F", _MARKER]
    try:
        found = _git(root, *args, *([ref] if ref else [])).splitlines()
    except subprocess.CalledProcessError as error:
        if error.returncode != 1:  # 1: no match; anything else, e.g. a bad ref
            raise
        found = []
    paths = [line.split(":", 1)[1] if ref else line for line in found]
    skip = settings["marker_scan_exclude"]
    exempt = settings.get("exempt", [])
    return [
        p
        for p in paths
        if not any(fnmatch.fnmatchcase(p, s) for s in skip) and not is_exempt(p, exempt)
    ]


def scan_blocks(
    root: Path, paths: list[str], ref: str | None = None
) -> tuple[list[Block], list[str]]:
    """Blocks and style problems of text files in the working tree or a reference."""
    blocks, problems = [], []
    for path in paths:
        try:
            if ref:
                text = _git(root, "show", f"{ref}:{path}")
            else:
                text = (root / path).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        _, found, issues = parse_blocks(path, text.splitlines())
        blocks += found
        problems += issues
    return blocks, problems


def dropped_blocks(before: list[Block], after: list[Block]) -> list[str]:
    """
    Files that have fewer marked blocks, or fewer blocks with code, than in ``before``.

    Blocks are counted per file, so a moved block or a reworded reason line is
    no drop. A block that held code and now holds only comments counts as
    emptied.
    """
    count_after = Counter(b.path for b in after)
    code_after = Counter(b.path for b in after if b.code)
    code_before = Counter(b.path for b in before if b.code)
    problems = []
    for path, n in Counter(b.path for b in before).items():
        reasons = [b.reason for b in before if b.path == path]
        if count_after[path] < n:
            problems.append(
                f"{path}: {n - count_after[path]} marked block(s) gone; "
                f"reason lines before: {reasons}"
            )
        elif code_after[path] < code_before[path]:
            problems.append(
                f"{path}: {code_before[path] - code_after[path]} marked block(s) "
                f"emptied; reason lines before: {reasons}"
            )
    return problems


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        timeout=GIT_TIMEOUT,
    ).stdout


def _git_bytes(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        timeout=GIT_TIMEOUT,
    ).stdout


def fetch(store: Path, url: str, commit: str) -> None:
    """Fetch one upstream commit into a bare object store, without refs."""
    _git(store, "fetch", "--quiet", "--no-tags", "--depth=1", url, commit)


def release_mismatch(store: Path, url: str, release: str, commit: str) -> list[str]:
    """A problem if the release tag does not point to the recorded commit."""
    refs = _git(
        store, "ls-remote", url, f"refs/tags/{release}", f"refs/tags/{release}^{{}}"
    )
    shas = dict(line.split("\t")[::-1] for line in refs.splitlines())
    tagged = shas.get(f"refs/tags/{release}^{{}}", shas.get(f"refs/tags/{release}"))
    if tagged == commit:
        return []
    return [
        f"{SETTINGS_FILE}: release {release} is {tagged or 'not found'}, not {commit}"
    ]


def layer_files(repo: Path, de: dict, commit: str | None = None) -> list[str]:
    """
    Files of the PyPSA-DE layer, of a commit or tracked in the working tree.

    Parameters
    ----------
    repo
        Repository or object store.
    de
        The ``pypsa_de`` settings.
    commit
        Commit to list; ``None`` lists the tracked files.
    """
    if commit:
        found = _git(repo, "ls-tree", "-r", "--name-only", commit, "--", *de["paths"])
    else:
        found = _git(repo, "ls-files", "--", *de["paths"])
    return found.splitlines()


def layer_problems(de: dict, upstream: set[str], current: list[str]) -> list[str]:
    """Files that only one side of the PyPSA-DE layer has, except the listed ones."""
    skipped = {entry["path"] for entry in de["not_imported"]}
    current = set(current)
    return (
        [
            f"{path}: not in PyPSA-DE; PyPSA-AT code belongs into an AT-owned path"
            for path in sorted(current - upstream)
        ]
        + [
            f"{path}: neither imported from PyPSA-DE nor listed under not_imported"
            for path in sorted(upstream - current - skipped)
        ]
        + [
            f"{path}: listed under not_imported, but imported or gone from PyPSA-DE"
            for path in sorted(skipped - (upstream - current))
        ]
    )


def compare_with_upstream(root: Path, settings: dict) -> list[str]:
    """
    Compare every upstream file with its recorded upstream commit.

    An upstream file that PyPSA-AT does not have is a problem unless an exempt
    pattern or, for the PyPSA-DE layer, the ``not_imported`` list covers it.
    """
    eur, de = settings["pypsa_eur"], settings["pypsa_de"]
    exempt = settings["exempt"]
    tracked = set(_git(root, "ls-files").splitlines())
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp)
        _git(store, "init", "--quiet", "--bare")
        problems, targets = [], []  # targets: (path, commit)
        if "release" in eur:
            problems += release_mismatch(
                store, eur["url"], eur["release"], eur["commit"]
            )
        fetch(store, eur["url"], eur["commit"])
        upstream_paths = _git(store, "ls-tree", "-r", "--name-only", eur["commit"])
        for path in upstream_paths.splitlines():
            if is_exempt(path, exempt):
                continue
            if path in tracked and (root / path).is_file():
                targets.append((path, eur["commit"]))
            else:
                problems.append(
                    f"{path}: upstream file deleted outside the exempt list"
                )
        fetch(store, de["url"], de["commit"])
        imported = set(layer_files(store, de, de["commit"]))
        problems += layer_problems(de, imported, layer_files(root, de))
        targets += [(path, de["commit"]) for path in sorted(imported & tracked)]
        return problems + [
            problem
            for path, commit in targets
            for problem in _compare_one(root, store, path, commit)
        ]


def _compare_one(root: Path, store: Path, path: str, commit: str) -> list[str]:
    """Problems of one file compared with its upstream commit."""
    upstream = _git_bytes(store, "show", f"{commit}:{path}")
    current = (root / path).read_bytes()
    if upstream == current:
        return []
    try:
        return check_file(path, upstream.decode(), current.decode())
    except UnicodeDecodeError:
        return [f"{path}: binary file differs from upstream"]


@click.command(help=__doc__.split("\n\n")[0])
@click.option(
    "--blocks-from",
    "ref",
    metavar="REF",
    help="Git reference, e.g. origin/main before an upstream merge, whose marked "
    "blocks must all still be present.",
)
def main(ref: str | None) -> None:
    """Run the check and exit with 1 if it finds a problem."""
    settings = load_settings(REPO_ROOT)
    blocks, problems = scan_blocks(REPO_ROOT, marker_paths(REPO_ROOT, settings))
    if ref:
        try:
            _git(REPO_ROOT, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        except subprocess.CalledProcessError as error:
            raise click.BadParameter(
                f"git cannot resolve {ref!r}", param_hint="--blocks-from"
            ) from error
        before, _ = scan_blocks(REPO_ROOT, marker_paths(REPO_ROOT, settings, ref), ref)
        problems += dropped_blocks(before, blocks)
    click.echo("Comparing upstream files with the recorded commits ...")
    try:
        problems += compare_with_upstream(REPO_ROOT, settings)
    except subprocess.TimeoutExpired as error:
        problems.append(f"git timed out after {error.timeout} s: {' '.join(error.cmd)}")
    for problem in dict.fromkeys(problems):
        click.secho(problem, fg="red", err=True)
    if problems:
        click.secho(
            f"{len(set(problems))} problems found (F-EQ-08).", fg="red", err=True
        )
        sys.exit(1)
    click.secho("Every upstream edit is marked.", fg="green")


if __name__ == "__main__":
    main()
