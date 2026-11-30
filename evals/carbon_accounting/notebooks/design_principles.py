# SPDX-FileCopyrightText: 2023-2026 Austrian Gas Grid Management AG
#
# SPDX-License-Identifier: MIT
# For license information, see the LICENSE.txt file in the project root.
"""
Design-principle evaluation notebook (marimo).

Compares the design-principle runs with ``DP_base`` for one country and answers
one question per principle. The standard runs are always evaluated; sensitivity
runs are loaded only when selected in the setup. ``ELEMENTS`` in
``evals/carbon_accounting/design_principles.py`` defines which run is valid input
for which element. All computations live in that module; this file only does UI,
caching and plotting. Run it from the repository root with

    pixi run marimo edit evals/carbon_accounting/notebooks/design_principles.py

Specification: ``docs-ca/explanations/design-principle-eval-spec.md``.
"""

import marimo

__generated_with = "0.25.1"
app = marimo.App(width="full", app_title="Design-principle evaluation")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    REPO = Path(__file__).resolve().parents[3]
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))

    from evals.carbon_accounting import accounting as ca
    from evals.carbon_accounting import design_principles as dp
    from evals.carbon_accounting import sensitivities as sens

    return REPO, ca, dp, go, make_subplots, mo, pd, px, sens


@app.cell
def _(mo):
    # categorical slots in fixed order; a scenario keeps its colour across selections
    PALETTE = [
        "#2a78d6",
        "#eb6834",
        "#1baf7a",
        "#eda100",
        "#e87ba4",
        "#008300",
        "#6250d6",
        "#e34948",
    ]
    # runs on demand, distinct from the slots of the standard runs
    DEMAND_PALETTE = [
        "#7f7f7f",
        "#17becf",
        "#8c564b",
        "#bcbd22",
        "#9edae5",
        "#c49c94",
        "#f7b6d2",
        "#98df8a",
        "#ad494a",
        "#393b79",
    ]
    ICONS = {"ok": "✓", "warn": "⚠", "fail": "✗"}
    KINDS = {"ok": "success", "warn": "warn", "fail": "danger"}

    def badge(check) -> mo.Html:
        """Return a callout with the status icon, name and message of a check."""
        text = mo.md(f"**{ICONS[check.status]} {check.name}** — {check.message}")
        return mo.callout(text, kind=KINDS[check.status])

    def step_status(checks) -> str:
        """Return the worst status of several checks."""
        statuses = {c.status for c in checks}
        return next((s for s in ("fail", "warn") if s in statuses), "ok")

    def layout(fig, title: str, yaxis: str):
        fig.update_layout(
            title=title,
            template="plotly_white",
            bargap=0.3,
            legend=dict(orientation="h", y=-0.25),
            hovermode="closest",
            margin=dict(t=60, b=40),
        )
        fig.update_yaxes(title_text=yaxis, zeroline=True, zerolinecolor="#c3c2b7")
        return fig

    def table(frame, digits: int = 3, label: str = ""):
        """Return a rounded, flat marimo table."""
        return mo.ui.table(
            frame.round(digits).reset_index(), selection=None, label=label
        )

    return DEMAND_PALETTE, ICONS, PALETTE, badge, layout, step_status, table


@app.cell
def _(mo):
    mo.md(r"""
    # Design-principle evaluation

    Each DP run differs from the **reference** (`DP_base`, full PyPSA-AT) in one design
    principle (manuscript Sec. 2.2). The notebook answers one question per principle:
    **A** data (P1), **B** resolution (P2), **C** policy (P3). `DP_base` and the DP runs
    are the standard; sensitivity runs join on demand (setup). Specification:
    `docs-ca/explanations/design-principle-eval-spec.md`.
    """)
    return


@app.cell
def _(REPO, mo):
    _production = REPO / "results" / "design-principles"
    _default = (
        _production
        if _production.is_dir()
        else REPO / "results" / "carbon-accounting-test"
    )
    root_input = mo.ui.text(value=str(_default), label="Result root", full_width=True)
    root_input
    return (root_input,)


@app.cell
def _(DEMAND_PALETTE, PALETTE, ca, dp, mo, root_input, sens):
    files = ca.find_scenarios(root_input.value)
    mo.stop(
        not files,
        mo.callout(
            mo.md(f"✗ No solved networks found in `{root_input.value}`."), kind="danger"
        ),
    )
    standard, on_demand = dp.split_runs(files)
    _slots = list(dp.STANDARD_RUNS)
    colours = {s: PALETTE[_slots.index(s) % len(PALETTE)] for s in standard} | {
        s: DEMAND_PALETTE[i % len(DEMAND_PALETTE)] for i, s in enumerate(on_demand)
    }
    paths = {s: str(next(iter(h.values())).parents[1]) for s, h in files.items()}
    scenario_select = mo.ui.multiselect(
        options=standard, value=standard, label="Standard runs"
    )
    sensitivity_select = mo.ui.multiselect(
        options=on_demand, value=[], label="Sensitivity runs (on demand)"
    )
    _references = standard or list(files)
    reference_select = mo.ui.dropdown(
        options=_references,
        value=dp.REFERENCE if dp.REFERENCE in _references else _references[0],
        label="Reference",
    )
    # runs compared with another run than the reference, one choice apart
    references = {**dp.DP_REFERENCES, **sens.SENSITIVITY_REFERENCES}
    differences = {**dp.DP_DIFFERENCES, **sens.SENSITIVITY_DIFFERENCES}
    country_select = mo.ui.dropdown(
        options=["AT"], value="AT", label="Country"
    )  # TODO: add other countries, to be able to evaluate effects of AT on other countries too
    ignore_checks = mo.ui.checkbox(label="Continue despite failed checks")
    return (
        colours,
        country_select,
        differences,
        files,
        ignore_checks,
        paths,
        reference_select,
        references,
        scenario_select,
        sensitivity_select,
        standard,
    )


@app.cell
def _(ca, files, mo, paths):
    def stamp(scenario: str) -> tuple:
        """Return the files of a scenario with size and mtime, the cache key."""
        return tuple(
            (str(p), p.stat().st_size, p.stat().st_mtime_ns)
            for p in files[scenario].values()
        )

    @mo.cache
    def load(path: str, state: tuple) -> dict:
        """Load the solved networks of one scenario, once per file state."""
        return ca.load_networks(path)

    def networks(scenarios) -> dict:
        return {s: load(paths[s], stamp(s)) for s in scenarios}

    return networks, stamp


@app.cell
def _(dp, mo, networks, stamp):
    # own cell: mo.cache cannot hash a function of the same cell (``networks``) and
    # fails with a KeyError on private variables of the cells it depends on
    @mo.cache
    def per_scenario(name: str, scenario: str, country: str, state: tuple):
        """Apply a per-run function of ``dp`` to one scenario, once."""
        return getattr(dp, name)(networks([scenario]), country)

    @mo.cache
    def cached_pair(name: str, reference: str, other: str, country: str, states, *args):
        """Apply a function of ``dp`` to the common horizons of two runs, once."""
        nets = dp.common_horizons(networks([reference, other]))
        return getattr(dp, name)(nets, country, *args)

    def pair(name: str, reference: str, other: str, country: str, *args):
        """Call :func:`cached_pair` keyed by the file state of both runs."""
        states = (stamp(reference), stamp(other))
        return cached_pair(name, reference, other, country, states, *args)

    return pair, per_scenario


@app.cell(expand_output=True)
def _(
    country_select,
    dp,
    files,
    mo,
    pd,
    reference_select,
    scenario_select,
    sensitivity_select,
    standard,
    table,
):
    _info = pd.DataFrame(
        [(s, h, str(p)) for s, hs in files.items() for h, p in hs.items()],
        columns=["scenario", "horizon", "file"],
    ).set_index(["scenario", "horizon"])
    selected = list(
        dict.fromkeys(
            [reference_select.value, *scenario_select.value, *sensitivity_select.value]
        )
    )
    reference = reference_select.value
    country = country_select.value
    others = [s for s in selected if s != reference]
    _missing = [s for s in dp.STANDARD_RUNS if s not in standard]
    mo.vstack(
        [
            mo.md("## 0 Setup"),
            mo.hstack(
                [scenario_select, reference_select, country_select],
                justify="start",
                gap=2,
            ),
            sensitivity_select,
            mo.callout(
                mo.md(
                    f"⚠ Standard runs without solved networks: {', '.join(_missing)}"
                ),
                kind="warn",
            )
            if _missing
            else mo.md(""),
            table(_info.loc[selected], label="Networks per scenario and horizon"),
            mo.accordion(
                {
                    "Valid runs per element (`ELEMENTS`)": mo.ui.table(
                        dp.validity_table(selected).reset_index(), selection=None
                    )
                }
            ),
        ]
    )
    return country, others, reference, selected


@app.cell(expand_output=True)
def _(
    ICONS,
    badge,
    country,
    differences,
    dp,
    files,
    ignore_checks,
    mo,
    networks,
    reference,
    references,
    selected,
    step_status,
):
    _checks = dp.checks(
        {s: files[s] for s in selected},
        networks(selected),
        reference,
        country,
        differences,
        references,
    )
    _status = step_status(_checks)
    _view = mo.vstack(
        [
            mo.md(f"## 1 Checks {ICONS[_status]}"),
            *[badge(c) for c in _checks],
            mo.accordion(
                {
                    c.name: mo.ui.table(c.details.reset_index(), selection=None)
                    for c in _checks
                    if not c.details.empty
                }
            ),
            ignore_checks,
        ]
    )
    mo.output.replace(_view)
    # mo.stop replaces the cell output; pass the view so the checks stay visible
    mo.stop(_status == "fail" and not ignore_checks.value, _view)
    checked = True
    return (checked,)


@app.cell
def _(checked, country, mo, pd, per_scenario, selected, stamp):
    assert checked
    _frames = {}
    for _scenario in mo.status.progress_bar(
        selected, title="Evaluating scenarios", remove_on_exit=True
    ):
        _frames[_scenario] = {
            name: per_scenario(name, _scenario, country, stamp(_scenario))
            for name in (
                "global_constraints",
                "costs",
                "potential_summary",
                "transmission_table",
            )
        }
    constraints = pd.concat([f["global_constraints"] for f in _frames.values()])
    cost = pd.concat([f["costs"] for f in _frames.values()])
    potential = pd.concat([f["potential_summary"] for f in _frames.values()])
    grid = pd.concat([f["transmission_table"] for f in _frames.values()])
    return constraints, cost, grid, potential


@app.cell
def _(constraints, mo):
    group_select = mo.ui.dropdown(
        options=["all", *sorted(constraints.group.unique())],
        value="national policy",
        label="Group",
    )
    return (group_select,)


@app.cell(expand_output=True)
def _(constraints, dp, group_select, layout, mo, px, selected, table):
    _rows = constraints.loc[dp.element_runs("constraints", selected)]
    _group = None if group_select.value == "all" else group_select.value
    _mu = dp.binding_matrix(_rows, _group)
    _shown = _rows if _group is None else _rows[_rows.group == _group]
    if len(_mu):
        _heat = px.imshow(
            _mu.set_axis([f"{s} {h}" for s, h in _mu.columns], axis=1),
            color_continuous_scale="RdBu",
            color_continuous_midpoint=0,
            aspect="auto",
            text_auto=".3g",
        )
        layout(_heat, "Duals of the binding constraints (mu)", "")
        _heat.update_layout(height=max(300, 40 * len(_mu) + 120))
        _plot = mo.ui.plotly(_heat)
    else:
        _plot = mo.md("No binding constraint.")
    mo.vstack(
        [
            mo.md(
                "## 4 Binding constraints\n\n"
                "A global constraint binds if `|mu| > 1e-3`. TYNDP constraints are summed "
                "per type (`count`, `binding` = number of binding ones). Potential caps "
                "(`p_nom_max`) have no stored dual; see A."
            ),
            group_select,
            _plot,
            mo.accordion(
                {
                    "All constraints": table(
                        _shown.reset_index().set_index(["scenario", "horizon", "name"])
                    )
                }
            ),
        ]
    )
    return


@app.cell(expand_output=True)
def _(colours, cost, dp, go, layout, mo, others, reference, table):
    _others = dp.element_runs("cost", others)
    _cost = dp.add_deltas(cost.loc[[reference, *_others]], reference)
    _fig = go.Figure()
    for _scenario in _others:
        _rows = _cost.xs(_scenario, level="scenario")
        _fig.add_trace(
            go.Bar(
                x=_rows.index,
                y=_rows["Δ total"],
                name=_scenario,
                marker_color=colours[_scenario],
            )
        )
    layout(_fig, f"Cost in the country, Δ vs {reference}", "bn EUR")
    mo.vstack(
        [
            mo.md(
                "## 5 Cost in the country\n\n"
                "Capex and opex of the assets in the country plus the net trade value "
                "(`country_cost`). The EU system cost is the objective and differs "
                "little between the runs."
            ),
            mo.ui.plotly(_fig),
            table(_cost),
        ]
    )
    return


@app.cell
def _(dp, mo, others):
    def run_select(*elements: str) -> mo.ui.dropdown:
        """Return a dropdown of the valid runs of some elements, on the default run."""
        options = [s for s in others if any(dp.element_runs(e, [s]) for e in elements)]
        # only the run of the panel's principle; no substitute from another one
        default = dp.ELEMENTS[elements[0]].default
        return mo.ui.dropdown(
            options=options, value=default if default in options else None, label="Run"
        )

    def require(element: str, run: str) -> None:
        """Stop the cell if the run is not valid input for the element."""
        mo.stop(
            not dp.element_runs(element, [run]),
            mo.md(f"**{dp.ELEMENTS[element].title}**: `{run}` is not valid input."),
        )

    a_select = run_select("potentials")
    b_select = run_select("regions", "transmission")
    c_select = run_select("policy_targets", "energy_supply", "replacement")
    return a_select, b_select, c_select, require


@app.cell(expand_output=True)
def _(a_select, colours, dp, go, layout, mo, potential, reference, table):
    mo.stop(
        a_select.value is None,
        mo.vstack([mo.md("## A Data (P1)"), mo.md("Select a P1 run."), a_select]),
    )
    _runs = [reference, a_select.value]
    _rows = dp.add_deltas(potential, reference, ["capacity", "production"]).loc[_runs]
    _fig = go.Figure()
    for _scenario in _runs:
        _r = _rows.xs(_scenario, level="scenario").reset_index()
        _x = [_r.group, _r.horizon]
        _fig.add_trace(
            go.Bar(
                x=_x,
                y=_r.capacity,
                name=f"{_scenario} capacity",
                marker_color=colours[_scenario],
                offsetgroup=_scenario,
            )
        )
        _fig.add_trace(
            go.Scatter(
                x=_x,
                y=_r.potential,
                name=f"{_scenario} potential",
                mode="markers",
                marker=dict(symbol="line-ew-open", size=22, color=colours[_scenario]),
            )
        )
    layout(_fig, "Capacity and potential per carrier group", "GW")
    _prod = go.Figure()
    for _scenario in _runs:
        _r = _rows.xs(_scenario, level="scenario").reset_index()
        _prod.add_trace(
            go.Bar(
                x=[_r.group, _r.horizon],
                y=_r.production,
                name=_scenario,
                marker_color=colours[_scenario],
            )
        )
    layout(_prod, "Production per carrier group", "TWh")
    mo.vstack(
        [
            mo.md(
                "## A Data (P1): do the potentials make a difference?\n\n"
                "Potential = `p_nom_max` of the extendable generators (headroom after "
                "the brownfield deduction) + existing capacity; ground PV shares the "
                "`solar` potential with `solar-hsat`. A bus is *binding* if its "
                "capacity reaches the potential, *forced* if the trajectory floor "
                "(`p_nom_min`) fills it. Curtailment needs hourly resolution."
            ),
            a_select,
            mo.ui.plotly(_fig),
            mo.ui.plotly(_prod),
            mo.md(
                "`Δ capacity` (GW) and `Δ production` (TWh) are the run minus "
                f"{reference} (zero for the reference)."
            ),
            table(_rows),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    a_sensitivity_switch = mo.ui.checkbox(
        value=False, label="A Data (P1): include sensitivities (KLIEN potentials)"
    )
    a_sensitivity_switch
    return (a_sensitivity_switch,)


@app.cell(expand_output=True)
def _(
    a_select,
    a_sensitivity_switch,
    badge,
    colours,
    country,
    differences,
    dp,
    files,
    go,
    ignore_checks,
    layout,
    make_subplots,
    mo,
    networks,
    pd,
    per_scenario,
    potential,
    reference,
    references,
    sens,
    stamp,
    step_status,
    table,
):
    # the runs of this view only, independent of the runs selected in the setup
    mo.stop(not a_sensitivity_switch.value or a_select.value is None)
    _labels = dp.ELEMENTS["potentials"].sensitivities
    _added = [s for s in _labels if s in files]
    _runs = list(dict.fromkeys([reference, a_select.value, *_added]))
    _names = {s: f"{_labels[s]} ({s})" if s in _labels else s for s in _runs}
    _checks = dp.checks(
        {s: files[s] for s in _runs},
        networks(_runs),
        reference,
        country,
        differences,
        references,
    )
    _status = step_status(_checks)
    _notes = [f"`{s}` has no solved networks." for s in _labels if s not in files]
    for _scenario in _runs:
        for _horizon in sorted(set(files[reference]) - set(files[_scenario])):
            _cause = sens.DOCUMENTED_CAUSES.get((_scenario, _horizon), "not solved")
            _notes.append(f"`{_scenario}` {_horizon}: {_cause}.")
    _head = mo.vstack(
        [
            mo.md("### A Data (P1) with sensitivities: KLIEN potentials"),
            *[badge(c) for c in _checks if c.status != "ok"],
            mo.callout(mo.md("\n".join(f"- {n}" for n in _notes)), kind="warn")
            if _notes
            else mo.md(""),
        ]
    )
    mo.stop(_status == "fail" and not ignore_checks.value, _head)

    _summary = pd.concat(
        [
            potential.loc[[s]]
            if s in potential.index.unique("scenario")
            else per_scenario("potential_summary", s, country, stamp(s))
            for s in _runs
        ]
    )
    _rows = dp.add_deltas(_summary, reference, ["capacity", "production"])
    _plot = _rows.join(dp.mark_potentials(_summary))
    _groups = sorted(_plot.index.unique("group"))
    _horizons = sorted(_plot.index.unique("horizon"))

    def _panels(title: str, yaxis: str):
        """Return a figure with one panel per carrier group, each with its own axis."""
        fig = make_subplots(
            rows=2,
            cols=-(-len(_groups) // 2),
            subplot_titles=_groups,
            vertical_spacing=0.14,
        )
        layout(fig, title, yaxis)
        fig.update_layout(
            height=720, scattermode="group", legend=dict(y=-0.08), bargap=0.2
        )
        fig.update_xaxes(
            type="category", categoryorder="array", categoryarray=_horizons
        )
        return fig

    _fig = _panels("Capacity and potential per carrier group", "GW")
    _prod = _panels("Production per carrier group", "TWh")
    _cols = -(-len(_groups) // 2)
    for _i, _group in enumerate(_groups):
        _at = dict(row=_i // _cols + 1, col=_i % _cols + 1)
        _panel = _plot.xs(_group, level="group")
        _fig.update_yaxes(range=[0, _panel.limit.max() * 1.05], **_at)
        for _scenario in _runs:
            if _scenario not in _panel.index.unique("scenario"):
                continue
            _r = _panel.xs(_scenario, level="scenario").reset_index()
            _style = dict(
                x=_r.horizon,
                name=_names[_scenario],
                legendgroup=_scenario,
                offsetgroup=_scenario,
                showlegend=_i == 0,
            )
            _fig.add_trace(
                go.Bar(
                    y=_r.capacity,
                    marker_color=colours[_scenario],
                    customdata=_r[["potential", "Δ capacity"]],
                    hovertemplate="%{x}: %{y:.2f} GW (potential "
                    "%{customdata[0]:.2f} GW, Δ %{customdata[1]:+.2f} GW)",
                    **_style,
                ),
                **_at,
            )
            _fig.add_trace(
                go.Scatter(
                    **{**_style, "showlegend": False},
                    y=_r.marker,
                    mode="markers",
                    marker=dict(
                        symbol=[
                            "triangle-up" if b else "line-ew-open" for b in _r.beyond
                        ],
                        size=[11 if b else 18 for b in _r.beyond],
                        color=colours[_scenario],
                        line_width=2,
                    ),
                    customdata=_r[["potential"]],
                    hovertemplate="%{x}: potential %{customdata[0]:.2f} GW",
                    cliponaxis=False,
                ),
                **_at,
            )
            _prod.add_trace(
                go.Bar(
                    y=_r.production,
                    marker_color=colours[_scenario],
                    customdata=_r[["Δ production"]],
                    hovertemplate="%{x}: %{y:.2f} TWh (Δ %{customdata[0]:+.2f} TWh)",
                    **_style,
                ),
                **_at,
            )
    mo.vstack(
        [
            _head,
            mo.md(
                "Bars: capacity, lines: potential. Each panel has its own axis, which "
                "includes all capacities and potentials; only the KLIEN technical "
                "potential of ground PV lies beyond it (▲, value on hover and in the "
                "table). `KLIEN technical` is `DP3_with_national_policy`: "
                "`DP_base` with the KLIEN technical potentials, all policies "
                "unchanged. KLIEN low and high also change the run-of-river corridor, "
                "KLIEN technical does not (it stays at medium)."
            ),
            mo.ui.plotly(_fig),
            mo.ui.plotly(_prod),
            mo.md(
                "`Δ capacity` (GW) and `Δ production` (TWh) are the run minus "
                f"{reference} (zero for the reference)."
            ),
            table(_rows),
        ]
    )
    return


@app.cell
def _(b_select, mo):
    # stays visible when the run is valid for only one of the B elements
    mo.vstack(
        [
            mo.md("## B Resolution (P2)"),
            mo.md("Select a P2 run.") if b_select.value is None else mo.md(""),
            b_select,
        ]
    )
    return


@app.cell
def _(b_select, country, dp, mo, pair, reference, require):
    mo.stop(b_select.value is None)
    require("regions", b_select.value)
    regional = pair(
        "regional_comparison",
        reference,
        b_select.value,
        country,
        reference,
        b_select.value,
    )
    shift = dp.regional_shift(regional)
    technology_select = mo.ui.dropdown(
        options=sorted(regional.index.unique("technology")),
        value="onwind",
        label="Technology",
    )
    _horizons = sorted(regional.index.unique("horizon"))
    horizon_select = mo.ui.dropdown(
        options=_horizons, value=_horizons[-1], label="Horizon"
    )
    return horizon_select, regional, shift, technology_select


@app.cell(expand_output=True)
def _(
    b_select,
    colours,
    go,
    horizon_select,
    layout,
    mo,
    reference,
    regional,
    shift,
    table,
    technology_select,
):
    mo.stop(b_select.value is None)
    _rows = regional.xs(
        (horizon_select.value, technology_select.value),
        level=["horizon", "technology"],
    )
    _fig = go.Figure()
    for _column, _scenario in [("reference", reference), ("other", b_select.value)]:
        _fig.add_trace(
            go.Bar(
                x=_rows.index,
                y=_rows[_column],
                name=_scenario,
                marker_color=colours[_scenario],
            )
        )
    layout(
        _fig,
        f"{technology_select.value} per NUTS 2 region, {horizon_select.value}",
        "GW (GWh for batteries)",
    )
    mo.vstack(
        [
            mo.md(
                "### B i Capacities per NUTS 2 region\n\n"
                "The finer run is summed to NUTS 2. `Δ total` says whether the "
                "resolution changes *how much* is built, `shift` "
                "(`Σ |Δ| / total of the reference`) *where* it is built."
            ),
            mo.hstack([horizon_select, technology_select], justify="start", gap=2),
            mo.ui.plotly(_fig),
            table(shift, label="AT total and regional shift"),
            mo.accordion({"Per region": table(regional)}),
        ]
    )
    return


@app.cell
def _(b_select, country, dp, files, mo, pair, pd, reference, require):
    mo.stop(b_select.value is None)
    require("transmission", b_select.value)
    # flows between NUTS 2 regions on the corridor lengths of LENGTH_RUN
    region_flows = region_rows = None
    if dp.LENGTH_RUN in files:
        region_flows = pd.concat(
            [
                pair("cross_region_flows", dp.LENGTH_RUN, s, country, dp.LENGTH_RUN, s)
                for s in dict.fromkeys([reference, b_select.value])
            ]
        )
        region_rows = dp.cross_region_transmission(region_flows)
    return region_flows, region_rows


@app.cell(expand_output=True)
def _(
    b_select,
    colours,
    dp,
    go,
    grid,
    layout,
    mo,
    reference,
    region_rows,
    table,
):
    _runs = list(dict.fromkeys([reference, b_select.value]))
    _rows = grid.loc[_runs].xs("all", level="view")
    _crossing = grid.loc[_runs].xs("cross-region", level="view")
    _fig = go.Figure()
    for _scenario in _runs:
        _bars = [(_rows.xs(_scenario, level="scenario"), f"{_scenario} total", "")]
        # a run with one node per region has no second bar: all its branches cross
        if (
            region_rows is not None
            and (
                _rows.branches.loc[_scenario] != _crossing.branches.loc[_scenario]
            ).any()
        ):
            _bars.append(
                (
                    region_rows.xs(_scenario, level="scenario"),
                    f"{_scenario} between NUTS 2 regions ({dp.LENGTH_RUN} lengths)",
                    "/",
                )
            )
        for _frame, _name, _pattern in _bars:
            _r = _frame.reset_index()
            _fig.add_trace(
                go.Bar(
                    x=[_r.carrier, _r.horizon],
                    y=_r["transport work"],
                    name=_name,
                    marker=dict(color=colours[_scenario], pattern_shape=_pattern),
                )
            )
    layout(_fig, "Transmission total: gross transport work", "TWh·km")
    mo.vstack(
        [
            mo.md(
                "### B ii Total transmission inside the country\n\n"
                "Full bars: all branches between regions of the run, weighted with "
                "their **own length** (NUTS 3 distances in a NUTS 3 run). Striped "
                "bars: only the branches crossing NUTS 2 borders, weighted with the "
                f"corridor lengths of **`{dp.LENGTH_RUN}`**; compare them with the "
                f"full bar of `{dp.LENGTH_RUN}`, whose branches all cross NUTS 2 "
                "borders. A striped bar is not a part of the full bar (other lengths) "
                "and can exceed it. Gross: no netting of directions, snapshots or "
                "branches. `energy` (TWh) counts a flow once per branch it passes, so "
                "a finer network shows more; `transport work` (TWh·km) does not "
                "depend on how a route is split. Loading and time at the limit need "
                "hourly resolution."
            ),
            mo.ui.plotly(_fig),
            table(_rows),
        ]
    )
    return


@app.cell(expand_output=True)
def _(
    b_select,
    colours,
    dp,
    go,
    layout,
    mo,
    reference,
    region_flows,
    region_rows,
    table,
):
    mo.stop(
        region_rows is None,
        mo.callout(
            mo.md(
                f"⚠ Transmission between NUTS 2 regions needs the lengths of "
                f"`{dp.LENGTH_RUN}`, which has no solved networks."
            ),
            kind="warn",
        ),
    )
    _fig = go.Figure()
    for _scenario in dict.fromkeys([reference, b_select.value]):
        _r = region_rows.xs(_scenario, level="scenario").reset_index()
        _fig.add_trace(
            go.Bar(
                x=[_r.carrier, _r.horizon],
                y=_r["transport work"],
                name=_scenario,
                marker_color=colours[_scenario],
            )
        )
    layout(_fig, "Transmission between NUTS 2 regions: gross transport work", "TWh·km")
    mo.vstack(
        [
            mo.md(
                "### B ii Transmission between NUTS 2 regions\n\n"
                "Only branches crossing NUTS 2 borders. Every flow counts with the "
                f"length of its **corridor in `{dp.LENGTH_RUN}`**, so a flow between "
                "two NUTS 2 regions has the same weight in both runs. `own work` uses "
                "the lengths of the run itself and is not comparable. `source`: "
                "length of the same `carrier`, of the carrier `group`, or the centroid "
                f"`distance` × {dp.LENGTH_FACTOR} where `{dp.LENGTH_RUN}` has no such "
                "corridor (`energy on estimated lengths`, TWh)."
            ),
            mo.ui.plotly(_fig),
            table(region_rows),
            mo.accordion({"Per corridor": table(region_flows)}),
        ]
    )
    return


@app.cell
def _(c_select, files, mo, reference, references):
    mo.stop(
        c_select.value is None,
        mo.vstack([mo.md("## C Policy (P3)"), mo.md("Select a P3 run."), c_select]),
    )
    c_other = c_select.value
    c_reference = references.get(c_other, reference)
    _view = mo.vstack(
        [
            mo.md(
                "## C Policy (P3): are the policy goals binding, and what replaces "
                "them?\n\n"
                f"Compares {c_other} with its reference {c_reference}. The standard "
                "pair is DP3_no_national_policy against DP3_with_national_policy: the "
                "policies act on the national build-up; without them the model may "
                "meet the same demand from abroad instead."
            ),
            c_select,
        ]
    )
    mo.stop(
        c_reference not in files,
        mo.vstack([_view, mo.md(f"✗ The reference `{c_reference}` is not solved.")]),
    )
    _view
    return c_other, c_reference


@app.cell(expand_output=True)
def _(
    c_other,
    c_reference,
    colours,
    country,
    dp,
    go,
    make_subplots,
    mo,
    pair,
    require,
    table,
):
    require("policy_targets", c_other)
    _ref, _other = c_reference, c_other
    _runs = [_ref, _other]
    _status = pair("policy_status", _ref, _other, country, _ref)
    _attain = dp.policy_attainment(_status, country)
    _attain = _attain[_attain.groupby("label").value.transform("count") > 0]
    mo.stop(
        _attain.empty,
        mo.md(f"**C1 Target attainment.** {_ref} has no national policy constraint."),
    )
    _outcomes = dp.add_deltas(
        pair("policy_outcomes", _ref, _other, country, _ref), _ref
    )

    # C1: one panel per policy, value of both runs against the reference target
    _labels = list(dict.fromkeys(_attain.label))
    _cols = 5
    _rows = -(-len(_labels) // _cols)
    _units = _attain.groupby("label").unit.first()
    _goal = make_subplots(
        rows=_rows,
        cols=_cols,
        subplot_titles=[f"{_l} ({_units[_l]})" for _l in _labels],
        vertical_spacing=0.16,
        horizontal_spacing=0.05,
    )
    for _i, _label in enumerate(_labels):
        _row, _col = _i // _cols + 1, _i % _cols + 1
        _p = _attain[_attain.label == _label]
        _t = _p[_p.scenario == _ref]
        _goal.add_trace(
            go.Scatter(
                x=_t.horizon,
                y=_t.target,
                name=f"target ({_ref})",
                legendgroup="target",
                showlegend=_i == 0,
                mode="lines+markers",
                line=dict(color="#6b6a63", dash="dash", width=2),
                marker=dict(symbol="line-ew-open", size=14, color="#6b6a63"),
                hovertemplate="target %{y:.2f}<extra></extra>",
            ),
            row=_row,
            col=_col,
        )
        for _scenario in _runs:
            _s = _p[_p.scenario == _scenario]
            _goal.add_trace(
                go.Scatter(
                    x=_s.horizon,
                    y=_s.value,
                    name=_scenario,
                    legendgroup=_scenario,
                    showlegend=_i == 0,
                    mode="lines+markers",
                    line=dict(color=colours[_scenario], width=2),
                    marker=dict(
                        size=10,
                        color=colours[_scenario],
                        symbol=["circle" if _b else "circle-open" for _b in _s.binding],
                        line=dict(width=2, color=colours[_scenario]),
                    ),
                    customdata=_s[["target", "slack", "mu"]].to_numpy(),
                    hovertemplate=(
                        f"<b>{_scenario}</b> %{{x}}<br>value %{{y:.2f}}"
                        "<br>target %{customdata[0]:.2f}"
                        "<br>slack %{customdata[1]:.2f}<br>mu %{customdata[2]:.3g}"
                        "<extra></extra>"
                    ),
                ),
                row=_row,
                col=_col,
            )
    _goal.update_xaxes(type="category")
    _goal.update_yaxes(zeroline=True, zerolinecolor="#c3c2b7", rangemode="tozero")
    _goal.update_layout(
        title="Policy value per horizon vs the target of the reference "
        "(filled marker: constraint binds)",
        template="plotly_white",
        height=330 * _rows + 80,
        legend=dict(orientation="h", y=-0.08),
        margin=dict(t=90, b=40),
    )

    mo.vstack(
        [
            mo.md(
                "**C1 Target attainment.** One panel per national policy constraint: "
                "its value (the constraint expression re-evaluated on the solved "
                f"network, with the formulas of {_ref}) and the target "
                f"(constant of {_ref}). Filled marker: the constraint binds "
                "(`|mu| > 1e-3`); a run without it has open markers. A line of the "
                "run below the target (above, for the CO2 budget) means it misses "
                "the policy goal."
            ),
            mo.ui.plotly(_goal),
            mo.accordion(
                {
                    "C1 table: value, target, slack and dual": table(_status, digits=1),
                    "C1 table: outcomes on the policy elements, Δ vs the reference": (
                        table(_outcomes)
                    ),
                }
            ),
        ]
    )
    return


@app.cell(expand_output=True)
def _(
    c_other,
    c_reference,
    colours,
    country,
    dp,
    go,
    make_subplots,
    mo,
    pair,
    require,
    table,
):
    require("energy_supply", c_other)
    _runs = [c_reference, c_other]
    _supply = pair("energy_supply_table", c_reference, c_other, country)

    # C2: produced in the country and net import per energy carrier
    _carriers = list(dp.ENERGY_CARRIERS)
    _flow = make_subplots(
        rows=1,
        cols=len(_carriers),
        subplot_titles=_carriers,
        horizontal_spacing=0.04,
        shared_yaxes=False,
    )
    _parts = [
        ("produced", "", f"produced in {country}"),
        ("net import", "/", "net import"),
    ]
    for _j, _carrier in enumerate(_carriers):
        for _scenario in _runs:
            _r = _supply.xs((_scenario, _carrier), level=["scenario", "carrier"])
            for _part, _pattern, _name in _parts:
                _flow.add_trace(
                    go.Bar(
                        x=list(_r.index),
                        y=_r[_part],
                        name=f"{_scenario} {_name}",
                        legendgroup=f"{_scenario} {_part}",
                        showlegend=_j == 0,
                        offsetgroup=_scenario,
                        marker=dict(
                            color=colours[_scenario],
                            pattern=dict(
                                shape=_pattern, fgcolor="white", solidity=0.45
                            ),
                            line=dict(width=1, color="white"),
                        ),
                        hovertemplate=(
                            f"<b>{_scenario}</b> %{{x}}<br>{_name} %{{y:.1f}} TWh"
                            "<extra></extra>"
                        ),
                    ),
                    row=1,
                    col=_j + 1,
                )
    _flow.update_xaxes(type="category")
    _flow.update_yaxes(zeroline=True, zerolinecolor="#6b6a63")
    _flow.update_yaxes(title_text="TWh", row=1, col=1)
    _flow.update_layout(
        title=f"Energy supply of {country}: produced in {country} (solid) and net "
        "import (hatched, < 0 = net export)",
        template="plotly_white",
        barmode="relative",
        bargap=0.25,
        bargroupgap=0.08,
        height=460,
        legend=dict(orientation="h", y=-0.15),
        margin=dict(t=90, b=40),
    )

    mo.vstack(
        [
            mo.md(
                f"**C2 Energy supply.** How each carrier reaches {country}: produced "
                f"by generators and conversion plants in {country}, or net imported "
                f"(cross-border grids and pipelines, the EU oil and methanol copper "
                f"plates, import generators). Storage and grids inside {country} are "
                "transfers, hydro counts its inflow. The shift between the two parts "
                "shows how the policies trade national build-up for imports."
            ),
            mo.ui.plotly(_flow),
            mo.accordion({"C2 table: energy supply (TWh)": table(_supply, digits=2)}),
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    c2_sensitivity_switch = mo.ui.checkbox(
        value=False, label="C2 Energy supply (P3): include policy sensitivities"
    )
    c2_sensitivity_switch
    return (c2_sensitivity_switch,)


@app.cell(expand_output=True)
def _(
    badge,
    c2_sensitivity_switch,
    colours,
    country,
    differences,
    dp,
    files,
    go,
    ignore_checks,
    make_subplots,
    mo,
    networks,
    pd,
    per_scenario,
    reference,
    references,
    sens,
    stamp,
    step_status,
    table,
):
    # the P3 pair and its sensitivities, independent of the runs selected above
    mo.stop(not c2_sensitivity_switch.value)
    _element = dp.ELEMENTS["energy_supply"]
    _no = _element.default
    _with = references[_no]
    _labels = {_with: "with policy", _no: "no policy", **_element.sensitivities}
    # from all policies over the two halves of the P3 change to none, then the EU cap
    _runs = [
        s
        for s in (
            _with,
            "DP3S_targets_only",
            "DP3S_embedding_only",
            _no,
            "DP3S_eu_cap_at_path_with_policy",
            "DP3S_eu_cap_at_path_no_policy",
        )
        if s in files
    ]
    _names = {s: f"{_labels[s]} ({s})" for s in _runs}
    _checked = list(dict.fromkeys([reference, *_runs]))
    _checks = dp.checks(
        {s: files[s] for s in _checked},
        networks(_checked),
        reference,
        country,
        differences,
        references,
    )
    # a config difference is shown, not blocking: the 2025 networks of two runs were
    # solved before `tyndp_lower_bounds.years: []`, which has no effect in 2025
    _status = step_status([c for c in _checks if c.name != "Config diff"])
    _notes = [f"`{s}` has no solved networks." for s in _labels if s not in files]
    for _scenario in _runs:
        for _horizon in sorted(set(files[reference]) - set(files[_scenario])):
            _cause = sens.DOCUMENTED_CAUSES.get((_scenario, _horizon), "not solved")
            _notes.append(f"`{_scenario}` {_horizon}: {_cause}.")
    _head = mo.vstack(
        [
            mo.md("**C2 Energy supply with policy sensitivities**"),
            *[badge(c) for c in _checks if c.status != "ok"],
            mo.accordion(
                {
                    c.name: mo.ui.table(c.details.reset_index(), selection=None)
                    for c in _checks
                    if c.status != "ok" and not c.details.empty
                }
            ),
            mo.callout(mo.md("\n".join(f"- {n}" for n in _notes)), kind="warn")
            if _notes
            else mo.md(""),
        ]
    )
    mo.stop(_status == "fail" and not ignore_checks.value, _head)
    mo.stop(_with not in files or _no not in files, _head)

    _supply = pd.concat(
        [per_scenario("energy_supply_table", s, country, stamp(s)) for s in _runs]
    )
    _supply["total"] = _supply["produced"] + _supply["net import"]
    _supply = dp.add_deltas(_supply, _with)

    # one panel per carrier, the last of the six cells stays free
    _carriers = list(dp.ENERGY_CARRIERS)
    _horizons = sorted(_supply.index.unique("horizon"))
    _cols = 3
    _fig = make_subplots(
        rows=-(-len(_carriers) // _cols),
        cols=_cols,
        subplot_titles=_carriers,
        vertical_spacing=0.12,
        horizontal_spacing=0.05,
    )
    _parts = [
        ("produced", "", f"produced in {country}"),
        ("net import", "/", "net import"),
    ]
    for _i, _carrier in enumerate(_carriers):
        _at = dict(row=_i // _cols + 1, col=_i % _cols + 1)
        for _scenario in _runs:
            _r = _supply.xs((_scenario, _carrier), level=["scenario", "carrier"])
            for _part, _pattern, _name in _parts:
                _fig.add_trace(
                    go.Bar(
                        x=list(_r.index),
                        y=_r[_part],
                        name=_names[_scenario],
                        legendgroup=_scenario,
                        showlegend=_i == 0 and _part == "produced",
                        offsetgroup=_scenario,
                        marker=dict(
                            color=colours[_scenario],
                            pattern=dict(
                                shape=_pattern, fgcolor="white", solidity=0.45
                            ),
                            line=dict(width=1, color=colours[_scenario]),
                        ),
                        customdata=_r[["total", f"Δ {_part}"]].to_numpy(),
                        hovertemplate=(
                            f"<b>{_names[_scenario]}</b> %{{x}}<br>{_name} "
                            "%{y:.1f} TWh (Δ %{customdata[1]:+.1f})"
                            "<br>total %{customdata[0]:.1f} TWh<extra></extra>"
                        ),
                    ),
                    **_at,
                )
        _fig.update_yaxes(title_text="TWh" if _i % _cols == 0 else "", **_at)
    _fig.update_xaxes(type="category", categoryorder="array", categoryarray=_horizons)
    _fig.update_yaxes(zeroline=True, zerolinecolor="#6b6a63")
    _fig.update_layout(
        title=f"Energy supply of {country} in the policy sensitivities: produced in "
        f"{country} (solid) and net import (hatched, < 0 = net export)",
        template="plotly_white",
        barmode="relative",
        bargap=0.2,
        bargroupgap=0.05,
        height=800,
        hovermode="closest",
        legend=dict(x=0.7, y=0.4, xanchor="left", yanchor="top"),
        margin=dict(t=90, b=40),
    )

    mo.vstack(
        [
            _head,
            mo.md(
                f"The P3 pair `{_with}` and `{_no}` with the sensitivities. "
                "*Targets removed* (`DP3S_targets_only`) and *embedding removed* "
                "(`DP3S_embedding_only`) each remove one half of what "
                f"`{_no}` removes, the other half stays. The EU cap runs replace the "
                "EU CO2 cap by the AT budget path, on top of the run with or without "
                "policy. Compare them with that run, and with each other for the P3 "
                "effect under this cap. Same definitions as C2 above."
            ),
            mo.ui.plotly(_fig),
            mo.md(f"`Δ` (TWh) is the run minus `{_with}`."),
            mo.accordion(
                {"C2 table: energy supply with sensitivities (TWh)": table(_supply, 2)}
            ),
        ]
    )
    return


@app.cell(expand_output=True)
def _(c_other, c_reference, country, mo, pair, require, table):
    require("replacement", c_other)
    _replace = pair(
        "replacement_table", c_reference, c_other, country, c_reference, c_other
    )
    mo.vstack(
        [
            mo.md(
                "**C3** constraints that bind the same elements: CO2 prices, binding "
                "potential buses (A), biomass potential used, electrolysis at its "
                "bound, net imports."
            ),
            table(_replace),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
