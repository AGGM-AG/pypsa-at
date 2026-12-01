# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Tests of the IIS report (mods/carbon_accounting/infeasibility.py)."""

import logging
from unittest.mock import MagicMock

import gurobipy
import pytest

from mods.carbon_accounting import report_infeasibilities
from mods.carbon_accounting.infeasibility import IIS_TIME_LIMIT


@pytest.fixture
def model() -> MagicMock:
    """Return a model solved with Gurobi, with a minimal IIS of two constraints."""
    model = MagicMock()
    model.solver_model = MagicMock(spec=gurobipy.Model, IISMinimal=1)
    model.compute_infeasibilities.return_value = [3, 7]
    model.constraints.format_labels.return_value = "constraint 3 and 7"
    return model


def test_limit_is_half_an_hour():
    assert IIS_TIME_LIMIT == 30 * 60


def test_time_limit_is_set_before_the_search(model):
    def search():
        model.solver_model.setParam.assert_called_once_with("TimeLimit", 1800)
        return [3, 7]

    model.compute_infeasibilities.side_effect = search
    report_infeasibilities(model)
    # upstream searches twice
    model.compute_infeasibilities.assert_called_once()


def test_minimal_iis_is_logged(model, caplog):
    with caplog.at_level(logging.INFO):
        report_infeasibilities(model)
    assert "constraint 3 and 7" in caplog.text


def test_non_minimal_iis_is_not_printed(model, caplog):
    model.solver_model.IISMinimal = 0
    report_infeasibilities(model)
    assert "non-minimal subsystem of 2 constraints" in caplog.text
    model.constraints.format_labels.assert_not_called()


def test_no_iis_within_the_limit(model, caplog):
    error = gurobipy.GurobiError(gurobipy.GRB.Error.DATA_NOT_AVAILABLE, "no IIS")
    model.compute_infeasibilities.side_effect = error
    report_infeasibilities(model)
    assert "No IIS found" in caplog.text


def test_other_gurobi_errors_raise(model):
    error = gurobipy.GurobiError(gurobipy.GRB.Error.NO_LICENSE, "no license")
    model.compute_infeasibilities.side_effect = error
    with pytest.raises(gurobipy.GurobiError):
        report_infeasibilities(model)


def test_other_solvers_have_no_limit(model, caplog):
    model.solver_model = object()
    with caplog.at_level(logging.INFO):
        report_infeasibilities(model)
    assert "constraint 3 and 7" in caplog.text
