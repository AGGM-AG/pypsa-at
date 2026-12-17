# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Run prefix, temporal resolution token and CI switch (F-WF-12).

The run prefix names the result folder. It carries the temporal resolution of
the run as a token (``365H``, ``3H``, ``1H``, ``1460seg``), so the same
scenario can be compared across resolutions. The prefix never decides
behaviour: :func:`check_run_prefix` is its only reader (F-WF-12-REQ-02).
CI special behaviour follows the explicit switch ``mods.ci`` instead.
"""

from pandas.tseries.frequencies import to_offset

from scripts._helpers import get_temporal_resolution

NANOSECONDS_PER_HOUR = 3_600 * 10**9


def resolution_token(temporal: dict) -> str:
    """
    Return the temporal resolution token of a run.

    Parameters
    ----------
    temporal
        The ``clustering.temporal`` block of the configuration.

    Returns
    -------
    :
        ``<N>H`` for averaging over N hours, ``<N>seg`` for segmentation into
        N time steps and ``1H`` without temporal aggregation.

    Raises
    ------
    ValueError
        If the averaging offset is not a whole number of hours, or the run
        uses representative snapshots, which have no token.
    """
    resolution = get_temporal_resolution(temporal)
    if resolution is None:
        return "1H"
    method, value = resolution
    if method == "segmentation":
        return f"{value}seg"
    if method == "averaging":
        hours, remainder = divmod(to_offset(value).nanos, NANOSECONDS_PER_HOUR)
        if remainder or hours < 1:
            raise ValueError(
                f"clustering.temporal.averaging '{value}' is not a whole number "
                "of hours and has no resolution token."
            )
        return f"{hours}H"
    raise ValueError(
        f"clustering.temporal.{method} has no resolution token; "
        "use averaging or segmentation."
    )


def check_run_prefix(config: dict) -> None:
    """
    Fail if ``run.prefix`` does not contain the resolution token of the run.

    The token must be one of the ``-``-separated parts of the prefix, spelled
    exactly as :func:`resolution_token` returns it, for example
    ``feat-gas-storage-365H`` (F-WF-12-REQ-01).

    Parameters
    ----------
    config
        The merged configuration of the run.

    Raises
    ------
    ValueError
        If the prefix lacks the token; the message names both values.
    """
    prefix = str(config["run"]["prefix"])
    token = resolution_token(config["clustering"]["temporal"])
    if token not in prefix.split("-"):
        raise ValueError(
            f"run.prefix '{prefix}' does not contain the temporal resolution "
            f"token '{token}' of the run. Name the result folder "
            f"'<type>-<topic>-{token}' (F-WF-12-REQ-01)."
        )


def normalize_ci_switch(config: dict) -> None:
    """
    Turn the CI switch ``mods.ci`` into a bool, in place.

    Snakemake reads nested ``--config`` values as strings, so
    ``--config 'mods={ci: true}'`` arrives as ``"true"``. Without this step
    ``"false"`` would count as true.

    Parameters
    ----------
    config
        The merged configuration of the run.

    Raises
    ------
    ValueError
        If ``mods.ci`` is neither a bool nor the string ``true`` or ``false``
        in any case.
    """
    value = config["mods"]["ci"]
    if isinstance(value, bool):
        return
    if isinstance(value, str) and value.lower() in ("true", "false"):
        config["mods"]["ci"] = value.lower() == "true"
        return
    raise ValueError(
        f"mods.ci must be true or false, not {value!r}. Switch CI behaviour on "
        "with `--config 'mods={ci: true}'` (F-WF-12-REQ-02)."
    )
