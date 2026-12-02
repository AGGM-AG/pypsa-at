# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Peak memory and run time per Snakemake benchmark of one run prefix.

Reads the benchmark files of all runs of a prefix (``benchmarks/<prefix>/`` for
the build rules, ``results/<prefix>/*/benchmarks/`` for solve and compose) and
prints a Markdown table for docs-ca/how-to-guides/slurm-resources.md. Run it
from the repository root with

    pixi run python evals/carbon_accounting/scripts/benchmark_peaks.py design-principles
"""

import argparse
import re
from pathlib import Path

import pandas as pd


def read_benchmarks(prefix: str) -> pd.DataFrame:
    """Return one row per benchmark file with its name, run, peak and run time."""
    files = [
        *Path("benchmarks", prefix).rglob("*"),
        *Path("results", prefix).glob("*/benchmarks/**/*"),
    ]
    rows = []
    for f in files:
        if not f.is_file():
            continue
        try:
            b = pd.read_csv(f, sep="\t")
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            continue
        if b.empty or "max_rss" not in b:
            continue
        # file name without horizon suffix and extension, e.g. solve_network_2030.log
        name = re.sub(r"(_\d{4})?(\.tsv|\.log)?$", "", f.name)
        rows.append(
            {
                "benchmark": name,
                "max_rss_mb": pd.to_numeric(b["max_rss"].iloc[0], errors="coerce"),
                "seconds": pd.to_numeric(b["s"].iloc[0], errors="coerce"),
            }
        )
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame, min_mb: float) -> pd.DataFrame:
    """Aggregate per benchmark name; keep only peaks above ``min_mb``."""
    out = df.groupby("benchmark").agg(
        n=("max_rss_mb", "size"),
        peak_gb=("max_rss_mb", "max"),
        max_minutes=("seconds", "max"),
    )
    out = out[out["peak_gb"] >= min_mb]
    out["peak_gb"] = (out["peak_gb"] / 1024).round(2)
    out["max_minutes"] = (out["max_minutes"] / 60).round(1)
    return out.sort_values("peak_gb", ascending=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("prefix", help="run prefix, e.g. design-principles")
    parser.add_argument(
        "--min-mb", type=float, default=1000, help="hide benchmarks below this peak"
    )
    args = parser.parse_args()
    df = read_benchmarks(args.prefix)
    table = summarise(df, args.min_mb)
    print(f"{len(df)} benchmark files, {df['benchmark'].nunique()} names")
    print(f"max peak below {args.min_mb:.0f} MB for all others\n")
    print(table.to_markdown())
