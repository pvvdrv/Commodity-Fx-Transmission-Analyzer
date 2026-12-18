# Import packages
import pandas as pd
import statsmodels.api as sm
from statsmodels.regression.rolling import RollingOLS

from get_data import get_changes, get_levels

# Regression settings
DRIVERS = ["Oil", "Export prices", "US rate", "VIX"]
TARGETS = ["Rand", "SA yield"]
WINDOW = 60


# Same-month regression
def same_month(changes, target):
    model = sm.OLS(changes[target], sm.add_constant(changes[DRIVERS])).fit()
    table = pd.DataFrame({"Sensitivity": model.params, "p-value": model.pvalues}).drop("const")
    return table, model.rsquared


# Rolling regression
def rolling(changes, target):
    model = RollingOLS(changes[target], sm.add_constant(changes[DRIVERS]), window=WINDOW).fit()
    return model.params[DRIVERS].dropna()


# Show results
if __name__ == "__main__":
    changes = get_changes(get_levels())
    for target in TARGETS:
        table, r_squared = same_month(changes, target)
        print(f"\n{target} change, same month (R² = {r_squared:.0%}):")
        print(table.round(3).to_string())

        path = rolling(changes, target)
        print(f"\n{target}: rolling {WINDOW}-month sensitivities, lowest and highest:")
        print(pd.DataFrame({"Lowest": path.min(), "Highest": path.max(),
                            "Latest": path.iloc[-1]}).round(3).to_string())
