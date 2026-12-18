# Import packages
import numpy as np
import pandas as pd
from statsmodels.tsa.api import VAR

from get_data import MODEL_SERIES, get_changes, get_levels

# Model settings
MAX_MONTHS_BACK = 6
HORIZON = 12
SHOCKS = ["Oil", "Export prices", "US rate", "VIX"]
RESPONSES = ["Rand", "SA yield"]
OTHER_ORDER = ["Oil", "Export prices", "VIX", "US rate", "Rand", "SA yield"]


# Fit the model
def fit_model(changes, order=MODEL_SERIES):
    model = VAR(changes[order])
    months_back = max(model.select_order(MAX_MONTHS_BACK).aic, 1)
    return model.fit(months_back)


# Follow the shocks
def follow_shocks(results, bands=True):
    names = list(results.names)
    shocks = results.irf(HORIZON)

    # Running totals
    paths = shocks.orth_cum_effects
    if bands:
        lower, upper = shocks.cum_errband_mc(orth=True, repl=1000, signif=0.05,
                                             rng=np.random.default_rng(1))

    table = {}
    for shock in SHOCKS:
        for response in RESPONSES:
            s, r = names.index(shock), names.index(response)
            table[(shock, response, "Effect")] = paths[:, r, s]
            if bands:
                table[(shock, response, "Low")] = lower[:, r, s]
                table[(shock, response, "High")] = upper[:, r, s]
    return pd.DataFrame(table, index=pd.RangeIndex(HORIZON + 1, name="Months after"))


# Shock sizes
def shock_sizes(results):
    sizes = np.sqrt(np.diag(results.sigma_u))
    return pd.Series(sizes, index=results.names)[SHOCKS]


# What moves the yield
def yield_breakdown(results):
    names = list(results.names)
    shares = results.fevd(HORIZON).decomp[names.index("SA yield")][-1]
    return pd.Series(shares * 100, index=names).sort_values(ascending=False)


# Summary after 12 months
def after_a_year(paths):
    last = paths.iloc[-1].unstack()
    last["Clear?"] = (last["Low"] > 0) | (last["High"] < 0)
    return last


# Show results
if __name__ == "__main__":
    changes = get_changes(get_levels())
    results = fit_model(changes)
    print(f"Months back chosen: {results.k_ar}")
    print("\nTypical surprise size:")
    print(shock_sizes(results).round(2).to_string())

    paths = follow_shocks(results)
    print("\nAfter 12 months (rand in %, yield in points). Clear? = range excludes zero:")
    print(after_a_year(paths).round(3).to_string())

    print("\nSame month as the shock:")
    print(paths.iloc[0].unstack()["Effect"].unstack().round(3).to_string())

    print("\nShare of SA yield surprises after 12 months (%):")
    print(yield_breakdown(results).round(1).to_string())

    other = follow_shocks(fit_model(changes, OTHER_ORDER), bands=False)
    print("\nOther order, after 12 months:")
    print(other.iloc[-1].unstack().round(3).to_string())
