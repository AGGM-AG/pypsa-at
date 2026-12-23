# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests of the upstream-edit check (F-EQ-08, F-EQ-05-REQ-01 criterion 4)."""

import re
import subprocess
from pathlib import Path

import pytest

from utils.check_upstream_edits import (
    REPO_ROOT,
    Block,
    check_file,
    compare_with_upstream,
    dropped_blocks,
    load_settings,
    marker_paths,
    parse_blocks,
    scan_blocks,
)

# Built from parts, so that this file holds no marker of its own.
_MARKER = "Block Maintained by " + "PyPSA-AT"
START = f"# --- START: {_MARKER} ---"
END = f"# --- END: {_MARKER} ---"

UPSTREAM = ["import os", "", "def f():", "    return 1", "", "x = f()"]


def lines(text: str) -> list[str]:
    return text.splitlines()


class TestParseBlocks:
    def test_block_lines_are_covered(self):
        current = ["a", START, "# why", "b", END, "c"]
        covered, blocks, problems = parse_blocks("x.py", current)
        assert covered == [False, True, True, True, True, False]
        assert blocks == [Block("x.py", 2, "why")]
        assert problems == []

    def test_block_without_reason_line_is_a_problem(self):
        _, _, problems = parse_blocks("x.py", [START, "b = 1", END])
        assert problems == ["x.py:1: block has no reason line after START"]

    def test_other_marker_style_is_a_problem(self):
        _, _, problems = parse_blocks("x.py", [START + "-------", "# why", END])
        assert any("another style" in p for p in problems)

    def test_unclosed_block_is_a_problem(self):
        _, _, problems = parse_blocks("x.py", [START, "# why", "b"])
        assert problems == ["x.py:1: block is not closed"]

    def test_end_without_start_is_a_problem(self):
        _, _, problems = parse_blocks("x.py", ["a", END])
        assert problems == ["x.py:2: END without START"]


class TestCheckFile:
    """A difference outside a marked block makes the check fail (F-EQ-08-REQ-02 c2)."""

    def test_identical_file_passes(self):
        assert check_file("x.py", "\n".join(UPSTREAM), "\n".join(UPSTREAM)) == []

    def test_unmarked_added_line_fails(self):
        current = UPSTREAM[:4] + ["    y = 2"] + UPSTREAM[4:]
        problems = check_file("x.py", "\n".join(UPSTREAM), "\n".join(current))
        assert problems == ["x.py:5: unmarked PyPSA-AT line: y = 2"]

    def test_marked_added_lines_pass(self):
        current = UPSTREAM[:4] + [START, "# why", "y = 2", END] + UPSTREAM[4:]
        assert check_file("x.py", "\n".join(UPSTREAM), "\n".join(current)) == []

    def test_unmarked_changed_line_fails(self):
        current = [*UPSTREAM[:3], "    return 2", *UPSTREAM[4:]]
        problems = check_file("x.py", "\n".join(UPSTREAM), "\n".join(current))
        assert problems == ["x.py:4: unmarked PyPSA-AT line: return 2"]

    def test_deletion_outside_a_block_fails(self):
        current = [line for line in UPSTREAM if line != "    return 1"]
        problems = check_file("x.py", "\n".join(UPSTREAM), "\n".join(current))
        assert len(problems) == 1
        assert "deleted outside a block" in problems[0]

    def test_deletion_inside_a_block_passes(self):
        current = [*UPSTREAM[:3], START, "# not needed in AT", END, *UPSTREAM[4:]]
        assert check_file("x.py", "\n".join(UPSTREAM), "\n".join(current)) == []

    def test_blank_lines_are_ignored(self):
        current = [*UPSTREAM[:2], "", *UPSTREAM[2:]]
        assert check_file("x.py", "\n".join(UPSTREAM), "\n".join(current)) == []


class TestRecordedCommits:
    """The check compares against the commits recorded in the repository (c1)."""

    def test_recorded_pypsa_eur_release_and_commit(self):
        eur = load_settings()["pypsa_eur"]
        assert re.fullmatch(r"v\d{4}\.\d{1,2}\.\d+", eur["release"])
        assert re.fullmatch(r"[0-9a-f]{40}", eur["commit"])

    def test_recorded_pypsa_de_commit_and_files_exist(self):
        de = load_settings()["pypsa_de"]
        assert re.fullmatch(r"[0-9a-f]{40}", de["commit"])
        assert all((REPO_ROOT / path).is_file() for path in de["files"])

    @pytest.fixture
    def repos(self, tmp_path):
        """A fake upstream repository and a PyPSA-AT checkout that changed one file."""

        def git(cwd, *args):
            return subprocess.run(
                ["git", "-C", str(cwd), *args],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

        upstream, at = tmp_path / "upstream", tmp_path / "at"
        for repo in (upstream, at):
            repo.mkdir()
            git(repo, "init", "--quiet")
            git(repo, "config", "user.email", "test@example.org")
            git(repo, "config", "user.name", "test")
            (repo / "x.py").write_text("\n".join(UPSTREAM) + "\n")
            (repo / "same.py").write_text("a = 1\n")
        git(upstream, "add", ".")
        git(upstream, "commit", "--quiet", "-m", "upstream")
        (upstream / "x.py").write_text("changed later upstream\n")
        git(upstream, "commit", "--quiet", "-am", "later")
        recorded = git(upstream, "rev-parse", "HEAD~1")
        (at / "x.py").write_text("\n".join([*UPSTREAM, "y = 2"]) + "\n")
        git(at, "add", ".")
        settings = {
            "pypsa_eur": {"url": f"file://{upstream}", "commit": recorded},
            "pypsa_de": {"url": "", "commit": "", "files": []},
            "exempt": [],
        }
        return at, settings

    def test_compares_with_the_recorded_commit(self, repos):
        at, settings = repos
        problems = compare_with_upstream(at, settings)
        assert problems == ["x.py:7: unmarked PyPSA-AT line: y = 2"]

    def test_exempt_files_are_skipped(self, repos):
        at, settings = repos
        settings["exempt"] = [{"pattern": "x.py", "reason": "test"}]
        assert compare_with_upstream(at, settings) == []


class TestDroppedBlocks:
    """A marked block that an upstream merge dropped is found (F-EQ-05-REQ-01 c4)."""

    def test_a_dropped_block_is_found(self):
        before = [Block("x.py", 3, "why")]
        assert dropped_blocks(before, []) == [
            "x.py: 1 marked block(s) gone; reason lines before: ['why']"
        ]

    def test_a_moved_block_is_not_dropped(self):
        before = [Block("x.py", 3, "why")]
        assert dropped_blocks(before, [Block("x.py", 40, "why")]) == []

    def test_a_reworded_reason_is_not_dropped(self):
        before = [Block("x.py", 3, "why")]
        assert dropped_blocks(before, [Block("x.py", 3, "because")]) == []

    def test_a_new_block_is_fine(self):
        assert dropped_blocks([], [Block("x.py", 3, "why")]) == []

    def test_blocks_of_a_git_reference_are_compared(self, tmp_path):
        def git(*args):
            subprocess.run(["git", "-C", str(tmp_path), *args], check=True)

        git("init", "--quiet")
        git("config", "user.email", "test@example.org")
        git("config", "user.name", "test")
        (tmp_path / "x.py").write_text("\n".join(["a", START, "# why", "b", END]))
        git("add", ".")
        git("commit", "--quiet", "-m", "before the merge")
        (tmp_path / "x.py").write_text("a\nb\n")
        settings = {"marker_scan_exclude": []}
        before, _ = scan_blocks(
            tmp_path, marker_paths(tmp_path, settings, "HEAD"), "HEAD"
        )
        after, _ = scan_blocks(tmp_path, marker_paths(tmp_path, settings))
        assert dropped_blocks(before, after) == [
            "x.py: 1 marked block(s) gone; reason lines before: ['why']"
        ]


def test_settings_file_is_in_the_repository():
    assert Path(REPO_ROOT / "data/pypsa-at/upstream/upstream.yaml").is_file()
