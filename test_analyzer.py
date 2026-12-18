# Import packages
import numpy as np
import pandas as pd
import pytest

from io import BytesIO

from get_data import WEIGHTS, get_changes, read_world_bank
from investor import (bond_price, compare_methods, duration_convexity, exact_change,
                      monthly_returns, worst_months)
from regressions import DRIVERS, same_month


# Made-up months
def months(count, start="2020-01"):
    return pd.period_range(start, periods=count, freq="M")


# Made-up levels
def made_up_levels(count=3):
    return pd.DataFrame({
        "VIX": [20.0] * count, "US rate": [4.0] * count, "Rand": [18.0] * count,
        "SA yield": [10.0] * count, "US 3-month": [4.0] * count, "SA 3-month": [7.0] * count,
        "Oil": [80.0] * count, "Gold": [2000.0] * count, "Platinum": [1000.0] * count,
        "Coal": [100.0] * count, "Iron ore": [100.0] * count,
    }, index=months(count))


# Weights add up
def test_weights_add_up():
    assert sum(WEIGHTS.values()) == pytest.approx(1)


# Monthly changes
def test_changes():
    levels = made_up_levels()
    levels.loc[levels.index[1], "Oil"] = 88.0
    levels.loc[levels.index[1], "SA yield"] = 10.3
    levels.loc[levels.index[1], "Gold"] = 2200.0
    changes = get_changes(levels)
    assert changes["Oil"].iloc[0] == pytest.approx(10)
    assert changes["SA yield"].iloc[0] == pytest.approx(0.3)
    assert changes["Export prices"].iloc[0] == pytest.approx(10 * WEIGHTS["Gold"])


# Par bond
def test_par_bond():
    assert bond_price(10, 10) == pytest.approx(100)


# Zero-coupon bond
def test_zero_coupon():
    assert bond_price(10, 0) == pytest.approx(100 / 1.05 ** 20)
    duration, _ = duration_convexity(10, 0)
    assert duration == pytest.approx(10 / 1.05)


# Shortcut works for small moves
def test_shortcut_small_moves():
    table = compare_methods(10, moves=(0.1, -0.1))
    assert table["Gap"].abs().max() < 0.001


# Regression finds known sensitivities
def test_regression():
    rng = np.random.default_rng(0)
    changes = pd.DataFrame(rng.normal(size=(500, 4)), columns=DRIVERS)
    changes["Rand"] = 0.2 * changes["Oil"] - 0.5 * changes["Export prices"]
    table, r_squared = same_month(changes, "Rand")
    assert table.loc["Oil", "Sensitivity"] == pytest.approx(0.2)
    assert table.loc["Export prices", "Sensitivity"] == pytest.approx(-0.5)
    assert r_squared == pytest.approx(1)


# Quiet month returns
def test_quiet_month():
    returns = monthly_returns(made_up_levels(2))
    assert returns["Without protection"].iloc[0] == pytest.approx(10 / 12)
    assert returns["With protection"].iloc[0] == pytest.approx(10 / 12 - 3 / 12)


# Weaker rand hurts
def test_weaker_rand():
    levels = made_up_levels(2)
    levels.loc[levels.index[1], "Rand"] = 19.8
    returns = monthly_returns(levels)
    expected = ((1 + 10 / 1200) / 1.1 - 1) * 100
    assert returns["Without protection"].iloc[0] == pytest.approx(expected)
    assert returns["With protection"].iloc[0] == pytest.approx(10 / 12 - 3 / 12)


# Higher yield lowers price
def test_higher_yield():
    assert exact_change(10, 1) < 0
    assert exact_change(10, -1) > 0


# Worst months
def test_worst_months():
    returns = pd.DataFrame({"Test": np.arange(1, 101, dtype=float)})
    table = worst_months(returns)
    assert table.loc["Test", "Worst ever"] == 1
    assert table.loc["Test", "Average of worst"] == pytest.approx(3)


# World Bank file layout
def test_read_world_bank():
    names = [None, "Crude oil, average", "Crude oil, Brent", "Coal, South African **",
             "Iron ore, cfr spot", "Gold", "Platinum"]
    rows = [["World Bank Commodity Price Data"] + [None] * 6, [None] * 7, names,
            [None, "($/bbl)", "($/bbl)", "($/mt)", "($/dmtu)", "($/troy oz)", "($/troy oz)"]]
    rows += [["1999M12", 25, 25, 30, 12, 290, 440], ["2000M01", 26, 27, 31, 13, 285, ".."],
             ["2000M02", 28, 29, 32, 14, 300, 500]]
    file = BytesIO()
    pd.DataFrame(rows).to_excel(file, sheet_name="Monthly Prices", header=False, index=False)
    file.seek(0)
    prices = read_world_bank(file)
    assert list(prices.index.astype(str)) == ["2000-01", "2000-02"]
    assert prices.loc["2000-02", "Oil"] == 29
    assert prices.loc["2000-01", "Coal"] == 31
    assert pd.isna(prices.loc["2000-01", "Platinum"])


# Dashboard wording
def test_dashboard_words():
    from dashboard import money, rand_words
    assert rand_words(1.5) == "1.5% weaker"
    assert rand_words(-2.0) == "2.0% stronger"
    assert money(-2.43) == "-$2.43m"
    assert money(0.001) == "$0.00m"
