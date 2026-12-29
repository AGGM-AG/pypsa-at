"""Austrian rows of the district-heat share tables (F-HT-03)."""

from types import SimpleNamespace

import pandas as pd
import pytest
from modify_district_heat_share_at import (
    decentral_shares,
    main,
    replace_austrian_shares,
)

COLUMNS = [
    "original district heat share",
    "district fraction of node",
    "urban fraction",
]
SHARES = pd.DataFrame(
    {
        "region": ["AT111", "AT211"] * 2,
        "year": [2025, 2025, 2030, 2030],
        "district": [0.2, 0.3, 0.25, 0.4],
        "urban": [0.6, 0.3, 0.6, 0.4],
    }
)


def table(district=0.1):
    """An upstream table; ``district`` is what PyPSA-DE ``progress`` changes."""
    index = ["AT111", "AT211", "DE1"]
    rows = [[0.2, district, 0.5], [0.2, 0.0, 0.0], [0.2, district, 0.7]]
    return pd.DataFrame(rows, index=index, columns=COLUMNS)


@pytest.mark.parametrize("upstream", [0.0, 0.1, 0.3])
def test_austrian_shares_do_not_depend_on_upstream(upstream):
    """F-HT-03-REQ-02 AC4: ``progress`` and ``potential`` have no effect."""
    result = replace_austrian_shares(table(upstream), SHARES, 2030)
    assert result.loc[["AT111", "AT211"], COLUMNS[1:]].to_numpy().tolist() == [
        [0.25, 0.6],
        [0.4, 0.4],
    ]
    pd.testing.assert_series_equal(result.loc["DE1"], table(upstream).loc["DE1"])


def test_missing_region_fails():
    """F-HT-03-REQ-01 AC3: no Austrian region keeps its upstream share."""
    with pytest.raises(ValueError, match="AT211"):
        replace_austrian_shares(table(), SHARES.query("region != 'AT211'"), 2025)


def test_stock_is_split_like_the_decentral_loads():
    """F-HT-03-REQ-01 AC3: no stock on a bus without urban decentral heat."""
    urban = decentral_shares(SHARES)["urban"]
    assert urban.to_list() == pytest.approx([0.5, 0.0, 0.35 / 0.75, 0.0])


def test_main_keeps_the_other_countries_of_each_table(tmp_path):
    """
    F-HT-03-REQ-01 AC3: only the Austrian rows of both tables change.

    The stock keeps the unmodified German rows, the Loads the modified ones.
    """
    table(0.1).to_csv(tmp_path / "loads.csv")
    table(0.2).to_csv(tmp_path / "stock.csv")
    SHARES.to_csv(tmp_path / "at.csv", index=False)
    output = {
        "district_heat_share": tmp_path / "loads_at.csv",
        "stock": tmp_path / "stock_at.csv",
    }

    class Input(dict):
        district_heat_share_at = tmp_path / "at.csv"

    main(
        SimpleNamespace(
            input=Input(
                district_heat_share=tmp_path / "loads.csv", stock=tmp_path / "stock.csv"
            ),
            output=output,
            wildcards=SimpleNamespace(horizon="2025"),
        )
    )
    loads, stock = (pd.read_csv(path, index_col=0) for path in output.values())
    assert loads.at["DE1", COLUMNS[1]] == 0.1
    assert stock.at["DE1", COLUMNS[1]] == 0.2
    assert loads.at["AT111", COLUMNS[1]] == stock.at["AT111", COLUMNS[1]] == 0.2
