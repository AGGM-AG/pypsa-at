# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Fail when a branch adds or changes a function that is too complex.

Compares the working tree with the merge base of a git reference and measures
the cognitive complexity of every added or changed function in ``mods/``,
``scripts/pypsa-at/`` and ``evals/`` with complexipy. Changes of comments,
docstrings and formatting do not count as a change, nor does a file rename.

Run it with ``pixi run check-complexity``.
"""

import argparse
import ast
import subprocess
import sys
from pathlib import Path

from complexipy import file_complexity

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("mods", "scripts/pypsa-at", "evals")
MAX_COMPLEXITY = 10


def _git(*args: str) -> str:
    """Return the output of a git command run in the repository."""
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return result.stdout


def changed_files(base: str) -> dict[str, str | None]:
    """
    List the Python files that differ from a commit.

    Parameters
    ----------
    base
        Commit to compare the working tree with.

    Returns
    -------
    :
        Path of each file in the working tree and its path in ``base``,
        ``None`` for a new file.
    """
    files: dict[str, str | None] = {}
    diff = _git("diff", "--name-status", "-M", "--diff-filter=d", base, "--", *FOLDERS)
    for line in diff.splitlines():
        status, old, *new = line.split("\t")
        files[new[0] if new else old] = None if status == "A" else old
    untracked = _git("ls-files", "--others", "--exclude-standard", "--", *FOLDERS)
    files |= dict.fromkeys(untracked.splitlines())
    return {new: old for new, old in files.items() if new.endswith(".py")}


def functions(source: str) -> dict[str, tuple[int, str]]:
    """
    Map the functions of a module to their first line and their code.

    Parameters
    ----------
    source
        Source code of the module.

    Returns
    -------
    :
        Line number and code without comments and docstrings, by the name
        complexipy reports (``function`` or ``Class::method``).
    """
    found = {}
    body = ast.parse(source).body
    scopes = [("", body)]
    scopes += [(f"{c.name}::", c.body) for c in body if isinstance(c, ast.ClassDef)]
    for prefix, nodes in scopes:
        for node in nodes:
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            if ast.get_docstring(node) is not None:
                node.body = node.body[1:]
            found[prefix + node.name] = (node.lineno, ast.dump(node))
    return found


def violations(base: str) -> list[str]:
    """
    Find added or changed functions above the complexity limit.

    Parameters
    ----------
    base
        Commit to compare the working tree with.

    Returns
    -------
    :
        One message per function.
    """
    messages = []
    for new, old in changed_files(base).items():
        before = functions(_git("show", f"{base}:{old}")) if old else {}
        after = functions((ROOT / new).read_text())
        for function in file_complexity(str(ROOT / new)).functions:
            line, code = after[function.name]
            unchanged = function.name in before and before[function.name][1] == code
            if function.complexity > MAX_COMPLEXITY and not unchanged:
                messages.append(
                    f"{new}:{line} {function.name} has complexity "
                    f"{function.complexity}, the limit is {MAX_COMPLEXITY}"
                )
    return messages


def main() -> int:
    """
    Run the check for the command line.

    Returns
    -------
    :
        Exit code, 1 when a function is above the limit.
    """
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--base", default="origin/main", help="git reference")
    base = _git("merge-base", parser.parse_args().base, "HEAD").strip()
    messages = violations(base)
    sys.stdout.write(
        "\n".join(messages or ["No added or changed function is too complex."]) + "\n"
    )
    return 1 if messages else 0


if __name__ == "__main__":
    sys.exit(main())
