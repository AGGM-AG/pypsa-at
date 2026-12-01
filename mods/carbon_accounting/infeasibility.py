# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""Report the infeasibilities of a model within a time limit."""

from logging import getLogger

import gurobipy
import linopy

logger = getLogger(__name__)

# seconds Gurobi may search for an IIS
IIS_TIME_LIMIT = 1800


def report_infeasibilities(model: linopy.Model) -> None:
    """
    Log an irreducible infeasible subsystem (IIS), searched for half an hour at most.

    The time limit is set on the Gurobi model after the solve, so that it does
    not limit the solve itself. A search that hits the limit returns a
    non-minimal subsystem, which can be most of the model, or none: only its
    size is logged then. Other solvers have no time limit here.

    Parameters
    ----------
    model
        The model of an infeasible solve.
    """
    solver_model = model.solver_model
    limited = isinstance(solver_model, gurobipy.Model)
    if limited:
        solver_model.setParam("TimeLimit", IIS_TIME_LIMIT)
    try:
        labels = model.compute_infeasibilities()
    except gurobipy.GurobiError as error:
        if error.errno != gurobipy.GRB.Error.DATA_NOT_AVAILABLE:
            raise
        logger.warning(f"No IIS found within {IIS_TIME_LIMIT} s.")
        return
    if limited and not solver_model.IISMinimal:
        logger.warning(
            f"The IIS search stopped after {IIS_TIME_LIMIT} s with a non-minimal "
            f"subsystem of {len(labels)} constraints."
        )
        return
    logger.info(f"Labels:\n{labels}")
    logger.info(model.constraints.format_labels(labels))
