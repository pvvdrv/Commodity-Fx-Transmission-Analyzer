# Import packages
import numpy as np
import pandas as pd

from get_data import get_changes, get_levels
from model import HORIZON, fit_model, follow_shocks

# Investor settings
AMOUNT = 100_000_000
YEARS = 10
PAYMENTS_PER_YEAR = 2
WORST_SHARE = 0.05


# Bond price
def bond_price(yield_pct, coupon_pct, years=YEARS, per_year=PAYMENTS_PER_YEAR, face=100.0):
    r = yield_pct / 100 / per_year
    n = int(years * per_year)
    payment = coupon_pct / 100 * face / per_year
    times = np.arange(1, n + 1)
    return np.sum(payment / (1 + r) ** times) + face / (1 + r) ** n


# Duration and convexity
def duration_convexity(yield_pct, coupon_pct, years=YEARS, per_year=PAYMENTS_PER_YEAR):
    r = yield_pct / 100 / per_year
    n = int(years * per_year)
    payment = coupon_pct / per_year
    times = np.arange(1, n + 1)
    flows = np.full(n, payment)
    flows[-1] += 100
    values = flows / (1 + r) ** times
    price = values.sum()

    # Modified duration in years
    duration = (times * values).sum() / price / per_year / (1 + r)
    convexity = (times * (times + 1) * values).sum() / price / (per_year ** 2) / (1 + r) ** 2
    return duration, convexity


# Shortcut price change
def shortcut_change(change_points, duration, convexity):
    dy = change_points / 100
    return (-duration * dy + 0.5 * convexity * dy ** 2) * 100


# Exact price change
def exact_change(yield_pct, change_points, coupon_pct=None):
    coupon_pct = yield_pct if coupon_pct is None else coupon_pct
    before = bond_price(yield_pct, coupon_pct)
    after = bond_price(yield_pct + change_points, coupon_pct)
    return (after / before - 1) * 100


# Compare both methods
def compare_methods(yield_pct, moves=(-3, -2, -1, -0.5, 0.5, 1, 2, 3)):
    duration, convexity = duration_convexity(yield_pct, yield_pct)
    rows = {}
    for move in moves:
        exact = exact_change(yield_pct, move)
        shortcut = shortcut_change(move, duration, convexity)
        rows[move] = {"Exact": exact, "Shortcut": shortcut, "Gap": shortcut - exact}
    return pd.DataFrame(rows).T.rename_axis("Yield move (points)")


# Monthly dollar returns
def monthly_returns(levels):
    last_yield = levels["SA yield"].shift(1)
    rows = {}
    for month in levels.index[1:]:
        start, end = last_yield[month], levels.loc[month, "SA yield"]
        interest = start / 12
        price = exact_change(start, end - start)
        local = interest + price

        # Rand move
        rand = (levels.loc[month, "Rand"] / levels["Rand"].shift(1)[month] - 1) * 100
        unprotected = ((1 + local / 100) / (1 + rand / 100) - 1) * 100

        # Cost of protection
        gap = levels["SA 3-month"].shift(1)[month] - levels["US 3-month"].shift(1)[month]
        protected = local - gap / 12

        rows[month] = {"Bond in rand": local, "Without protection": unprotected,
                       "With protection": protected}
    return pd.DataFrame(rows).T


# Worst months
def worst_months(returns):
    rows = {}
    for name in returns:
        cutoff = returns[name].quantile(WORST_SHARE)
        rows[name] = {
            "Average month": returns[name].mean(),
            "Worst 1 in 20": cutoff,
            "Average of worst": returns[name][returns[name] <= cutoff].mean(),
            "Worst ever": returns[name].min(),
        }
    return pd.DataFrame(rows).T


# Shocks in dollars
def shocks_in_dollars(paths, yield_pct):
    last = paths.iloc[HORIZON]
    rows = {}
    for shock in last.index.get_level_values(0).unique():
        rand = last[(shock, "Rand", "Effect")]
        change = last[(shock, "SA yield", "Effect")]
        price = exact_change(yield_pct, change)
        unprotected = ((1 + price / 100) / (1 + rand / 100) - 1) * 100
        rows[shock] = {
            "Yield move (points)": change,
            "Rand move (%)": rand,
            "Bond price (%)": price,
            "Dollar result ($m)": unprotected / 100 * AMOUNT / 1e6,
            "Protected result ($m)": price / 100 * AMOUNT / 1e6,
        }
    return pd.DataFrame(rows).T


# Show results
if __name__ == "__main__":
    levels = get_levels()
    latest = levels["SA yield"].iloc[-1]
    duration, convexity = duration_convexity(latest, latest)
    print(f"Latest SA yield: {latest:.2f}%  Duration: {duration:.2f}  Convexity: {convexity:.1f}")

    print("\nPrice change (%), exact against shortcut:")
    print(compare_methods(latest).round(3).to_string())

    paths = follow_shocks(fit_model(get_changes(levels)), bands=False)
    print("\nTypical shocks after 12 months, on $100m (interest not included):")
    print(shocks_in_dollars(paths, latest).round(2).to_string())

    returns = monthly_returns(levels)
    print("\nMonthly returns since 2000 (%):")
    print(worst_months(returns).round(2).to_string())
