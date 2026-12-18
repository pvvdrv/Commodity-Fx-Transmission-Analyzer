# Import packages
import os
import re
import sys
from io import BytesIO

import pandas as pd
import requests
from fredapi import Fred

# Start date
START = "2000-01"

# FRED codes
FRED_CODES = {
    "VIX": "VIXCLS",
    "US rate": "GS10",
    "Rand": "EXSFUS",
    "SA yield": "IRLTLT01ZAM156N",
    "US 3-month": "TB3MS",
    "SA 3-month": "IR3TIB01ZAM156N",
}

# World Bank names
WORLD_BANK_NAMES = {
    "Oil": "Crude oil, Brent",
    "Gold": "Gold",
    "Platinum": "Platinum",
    "Coal": "Coal, South African",
    "Iron ore": "Iron ore",
}

# Export weights (2025 exports, US$ billions)
EXPORT_VALUES = {"Platinum": 11.86, "Gold": 9.18, "Iron ore": 6.14, "Coal": 5.54}
WEIGHTS = {name: value / sum(EXPORT_VALUES.values()) for name, value in EXPORT_VALUES.items()}

# World Bank page
WORLD_BANK_PAGE = "https://www.worldbank.org/en/research/commodity-markets"

# Model order
MODEL_SERIES = ["VIX", "US rate", "Oil", "Export prices", "Rand", "SA yield"]

# Series in points
POINT_SERIES = ["VIX", "US rate", "SA yield", "US 3-month", "SA 3-month"]


# Get FRED data
def get_fred():
    key = os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        sys.exit("No FRED key found. Save your key as FRED_API_KEY and try again.")

    fred = Fred(api_key=key)
    table = {}
    for name, code in FRED_CODES.items():
        series = fred.get_series(code, observation_start=f"{START}-01")
        # Monthly averages
        table[name] = series.groupby(series.index.to_period("M")).mean()
    return pd.DataFrame(table)


# Find World Bank file
def find_world_bank_link():
    link = os.environ.get("PINK_SHEET_URL", "").strip()
    if link:
        return link

    page = requests.get(WORLD_BANK_PAGE, timeout=60).text
    found = re.findall(r'href="([^"]*CMO-Historical-Data-Monthly\.xlsx)"', page)
    if not found:
        sys.exit("Could not find the World Bank price file. "
                 "Paste its link into PINK_SHEET_URL and try again.")
    return found[0]


# Get World Bank prices
def get_world_bank():
    response = requests.get(find_world_bank_link(), timeout=120)
    response.raise_for_status()
    return read_world_bank(BytesIO(response.content))


# Read World Bank file
def read_world_bank(file):
    sheet = pd.read_excel(file, sheet_name="Monthly Prices", header=None)

    # Blank cells to text
    sheet = sheet.astype(object).where(sheet.notna(), "")
    text = sheet.map(lambda cell: str(cell).replace("*", "").strip())

    # Find header row
    header_row = text.index[text.eq("Crude oil, Brent").any(axis=1)][0]
    headers = list(text.loc[header_row])

    # Keep month rows
    first_column = text.iloc[:, 0]
    is_month = first_column.str.fullmatch(r"\d{4}M\d{2}")
    data = sheet[is_month.to_numpy()].copy()
    data.columns = range(len(headers))
    data.index = pd.PeriodIndex([f"{m[:4]}-{m[5:]}" for m in first_column[is_month]], freq="M")

    # Pick our columns
    table = {}
    for name, label in WORLD_BANK_NAMES.items():
        matches = [n for n, column in enumerate(headers) if column.startswith(label)]
        if not matches:
            sys.exit(f"Could not find '{label}' in the World Bank file.")
        table[name] = pd.to_numeric(data[matches[0]], errors="coerce")
    return pd.DataFrame(table).loc[START:]


# Combine everything
def get_levels():
    levels = get_fred().join(get_world_bank(), how="inner")

    # Drop unfinished months
    levels = levels.loc[:levels.dropna().index[-1]]

    # Check for gaps
    gaps = [f"{name} {month}" for name in levels for month in levels.index[levels[name].isna()]]
    if gaps:
        sys.exit("Missing numbers: " + ", ".join(gaps))
    return levels


# Monthly changes
def get_changes(levels):
    changes = pd.DataFrame(index=levels.index)
    for name in levels:
        if name in POINT_SERIES:
            changes[name] = levels[name].diff()
        else:
            changes[name] = (levels[name] / levels[name].shift(1) - 1) * 100

    # Export price index
    changes["Export prices"] = sum(weight * changes[name] for name, weight in WEIGHTS.items())
    return changes.dropna()


# Export index level
def export_index(changes):
    return 100 * (1 + changes["Export prices"] / 100).cumprod()


# Compare two halves
def compare_halves(changes):
    middle = len(changes) // 2
    halves = {"First half": changes.iloc[:middle], "Second half": changes.iloc[middle:]}
    rows = {}
    for name in MODEL_SERIES:
        rows[name] = {}
        for label, half in halves.items():
            rows[name][f"{label} average"] = half[name].mean()
            rows[name][f"{label} typical size"] = half[name].std()
    return pd.DataFrame(rows).T


# Show summary
if __name__ == "__main__":
    levels = get_levels()
    changes = get_changes(levels)
    print(f"Data from {changes.index[0]} to {changes.index[-1]} ({len(changes)} months)\n")
    print("Export weights:")
    for name, weight in WEIGHTS.items():
        print(f"  {name}: {weight:.0%}")
    middle = changes.index[len(changes) // 2]
    print(f"\nSteady check (second half starts {middle}):")
    print(compare_halves(changes).round(2).to_string())
