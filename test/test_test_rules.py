# SPDX-FileCopyrightText: 2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Rules for the tests themselves (F-EQ-01)."""

import ast
import re
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pypsa
import pytest

from test.conftest import pytest_report_header, require_resolution

TEST_FILES = sorted(Path(__file__).parent.rglob("*.py"))

# an expected failure names a requirement or feature, or an issue
FINDING = re.compile(r"F-[A-Z0-9]+-\d+|#\d+")

# Upstream tests that only check that no error is raised; upstream files stay unedited
WITHOUT_ASSERTION = {
    "test_accepts_compatible_override",
    "test_empty_oetc_section_from_former_default_is_accepted",
    "test_versions_csv",
    "test_check_tech_colors_all_present",
}


def _name(call: ast.Call) -> str:
    return ast.unparse(call.func)


def _calls(tree: ast.AST) -> list[ast.Call]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.Call)]


def _asserts(function: ast.FunctionDef, functions: dict[str, ast.FunctionDef]) -> bool:
    """Whether a function asserts, itself or through a helper of its module."""
    if any(isinstance(node, ast.Assert) for node in ast.walk(function)):
        return True
    for call in _calls(function):
        name = _name(call).rsplit(".", 1)[-1]
        if name in {"raises", "warns", "fail"} or name.startswith("assert_"):
            return True
        helper = functions.get(name)
        if helper not in (None, function) and _asserts(helper, functions):
            return True
    return False


def _breaks_expected_failure_rule(call: ast.Call) -> bool:
    """Whether an ``xfail`` mark is not strict, has no finding or no version."""
    keywords = {k.arg: ast.unparse(k.value) for k in call.keywords}
    condition = ast.unparse(call.args[0]) if call.args else ""
    return not (
        keywords.get("strict") == "True"
        and FINDING.search(keywords.get("reason", ""))
        and re.fullmatch(r"PYPSA_AT_VERSION == '[^']+'", condition)
    )


def _expected_failures(tree: ast.AST) -> list[int]:
    """Lines of the ``xfail`` marks and calls that break the rule."""
    marks = {
        call.func: call for call in _calls(tree) if _name(call) == "pytest.mark.xfail"
    }
    return [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and ast.unparse(node) in {"pytest.mark.xfail", "pytest.xfail"}
        and (node not in marks or _breaks_expected_failure_rule(marks[node]))
    ]


def test_expected_failures_are_strict_and_bound_to_a_version():
    """
    An expected failure is strict, names its finding and holds for one version.

    With another version in ``CITATION.cff`` the condition is false and the test
    fails again. Verifies F-EQ-01-REQ-05.
    """
    broken = [
        f"{path}:{line}"
        for path in TEST_FILES
        for line in _expected_failures(ast.parse(path.read_text(encoding="utf-8")))
    ]
    assert not broken, (
        "Use pytest.mark.xfail(PYPSA_AT_VERSION == '<version>', strict=True, "
        f"reason='<finding>: ...'), or pytest.skip: {broken}"
    )


@pytest.mark.parametrize(
    ("source", "breaks"),
    [
        (
            "pytest.mark.xfail(PYPSA_AT_VERSION == '1', strict=True, reason='#1')",
            False,
        ),
        ("pytest.mark.xfail(PYPSA_AT_VERSION == '1', reason='#1')", True),
        (
            "pytest.mark.xfail(PYPSA_AT_VERSION == '1', strict=True, reason='late')",
            True,
        ),
        ("pytest.mark.xfail(strict=True, reason='#1')", True),
        ("pytest.mark.xfail", True),
        ("pytest.xfail('#1')", True),
    ],
)
def test_expected_failure_rule(source, breaks):
    """The rule finds marks without strict, finding or version (F-EQ-01-REQ-05)."""
    assert bool(_expected_failures(ast.parse(source))) is breaks


def test_every_test_asserts_something():
    """No test passes without an assertion or expected exception (F-EQ-01-REQ-05)."""
    silent = []
    for path in TEST_FILES:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        functions = {
            n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
        }
        silent += [
            f"{path}:{function.lineno} {name}"
            for name, function in functions.items()
            if name.startswith("test_")
            and name not in WITHOUT_ASSERTION
            and not _asserts(function, functions)
        ]
    assert not silent, f"Tests without an assertion: {silent}"


def test_output_names_the_result_folder():
    """The header of the test output names the result folder (F-EQ-01-REQ-03)."""
    config = SimpleNamespace(getoption={"result_path": "results/prefix/run"}.get)
    assert "results/prefix/run" in pytest_report_header(config)


def _collection(step_hours: list[float]) -> SimpleNamespace:
    n = pypsa.Network()
    n.set_snapshots(pd.RangeIndex(len(step_hours)))
    n.snapshot_weightings["generators"] = step_hours
    return SimpleNamespace(networks=pd.Series({"2025": n}))


@pytest.mark.parametrize(
    "step_hours",
    [[3.0] * 2920, [1.0, 11.0] * 730],
    ids=["3H", "1460seg"],
)
def test_fine_runs_carry_checks_over_time(step_hours):
    """A check of peaks or dispatch runs at 3H and 1460seg (F-EQ-01-REQ-02)."""
    assert require_resolution(_collection(step_hours)) is None


@pytest.mark.parametrize("step_hours", [[24.0] * 7, [365.0] * 24], ids=["AT10", "365H"])
def test_coarse_runs_skip_checks_over_time(step_hours):
    """A check of peaks or dispatch skips on a coarser run (F-EQ-01-REQ-02)."""
    with pytest.raises(pytest.skip.Exception, match="^resolution"):
        require_resolution(_collection(step_hours))
