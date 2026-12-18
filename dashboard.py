# Import packages
from pathlib import Path
from string import Template

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from get_data import export_index, get_changes, get_levels
from investor import monthly_returns, shocks_in_dollars, worst_months
from model import SHOCKS, after_a_year, fit_model, follow_shocks, shock_sizes, yield_breakdown
from regressions import rolling

# File locations
TEMPLATE = Path("template.html")
PAGE = Path("docs/index.html")

# Plain colours
BLACK = "#111111"
GREY = "#8c8c8c"
BLUE = "#2f5fb3"
BAND = "rgba(0, 0, 0, 0.12)"

# Shock labels
SHOCK_NAMES = {"Oil": "Oil jump", "Export prices": "Export price jump",
               "US rate": "US rate jump", "VIX": "Global fear jump"}
SHOCK_SIZES = {"Oil": "oil", "Export prices": "export prices",
               "US rate": "US rate", "VIX": "global fear"}
SHOCK_UNITS = {"Oil": "%", "Export prices": "%", "US rate": " points", "VIX": " points"}


# Month names
def long_month(month):
    return month.strftime("%B %Y")


# Months to dates
def dates(index):
    return index.to_timestamp()


# Table rows
def table_row(cells, tag="td", numbers=False):
    style = ' class="number"' if numbers else ""
    first, *rest = cells
    return f"<tr><{tag}>{first}</{tag}>" + "".join(f"<{tag}{style}>{cell}</{tag}>" for cell in rest) + "</tr>"


# Plain chart style
def style_chart(chart, height, **layout):
    chart.update_layout(
        height=height, margin={"l": 8, "r": 8, "t": 30, "b": 8},
        paper_bgcolor="white", plot_bgcolor="white",
        font={"family": "Arial, Helvetica, sans-serif", "size": 13, "color": "#333"},
        hoverlabel={"bgcolor": "white", "font": {"color": "#111"}},
        legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom"}, **layout)
    chart.update_xaxes(fixedrange=True, automargin=True, showgrid=False, linecolor=BLACK)
    chart.update_yaxes(fixedrange=True, automargin=True, gridcolor="#e5e5e5")


# Chart to HTML
def chart_html(chart, name, first=False):
    return chart.to_html(full_html=False, include_plotlyjs="cdn" if first else False,
                         div_id=name, config={"displayModeBar": False, "responsive": True})


# Prices chart
def make_prices_chart(levels, changes):
    exports = export_index(changes)
    oil = levels["Oil"].loc[changes.index] / levels["Oil"].loc[changes.index[0]] * 100
    chart = go.Figure()
    chart.add_scatter(x=dates(exports.index), y=exports, name="Export prices", line={"color": BLACK, "width": 2},
                      hovertemplate="%{y:.0f}")
    chart.add_scatter(x=dates(oil.index), y=oil, name="Oil", line={"color": GREY, "width": 2},
                      hovertemplate="%{y:.0f}")
    style_chart(chart, 360, hovermode="x unified")
    chart.update_xaxes(hoverformat="%B %Y")
    return chart


# Rand and yields chart
def make_markets_chart(levels):
    chart = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                          subplot_titles=["Rand per US dollar",
                                          "10-year bond yields (%): South Africa in black, US in grey"])
    x = dates(levels.index)
    chart.add_scatter(x=x, y=levels["Rand"], name="Rand per dollar", line={"color": BLACK, "width": 2},
                      hovertemplate="R%{y:.2f}", showlegend=False, row=1, col=1)
    chart.add_scatter(x=x, y=levels["SA yield"], name="South Africa", line={"color": BLACK, "width": 2},
                      hovertemplate="%{y:.2f}%", row=2, col=1)
    chart.add_scatter(x=x, y=levels["US rate"], name="United States", line={"color": GREY, "width": 2},
                      hovertemplate="%{y:.2f}%", row=2, col=1)
    style_chart(chart, 520, hovermode="x unified")
    chart.update_xaxes(hoverformat="%B %Y")
    chart.update_annotations(font={"size": 14, "color": BLACK}, x=0, xanchor="left")
    chart.update_layout(showlegend=False)
    return chart


# Shock panels
def make_shock_chart(paths):
    titles = []
    for shock in SHOCKS:
        titles += [f"{SHOCK_NAMES[shock]}: rand (%)", f"{SHOCK_NAMES[shock]}: SA yield (points)"]
    chart = make_subplots(rows=len(SHOCKS), cols=2, subplot_titles=titles,
                          vertical_spacing=0.07, horizontal_spacing=0.1)

    for row, shock in enumerate(SHOCKS, start=1):
        for col, response in enumerate(["Rand", "SA yield"], start=1):
            # Flip rand so up is stronger
            sign = -1 if response == "Rand" else 1
            line = sign * paths[(shock, response, "Effect")]
            low = sign * paths[(shock, response, "Low")]
            high = sign * paths[(shock, response, "High")]
            steps = list(paths.index)
            chart.add_scatter(x=steps + steps[::-1], y=list(high) + list(low[::-1]), fill="toself",
                              fillcolor=BAND, line={"width": 0}, hoverinfo="skip", showlegend=False,
                              row=row, col=col)
            chart.add_scatter(x=steps, y=line, mode="lines", line={"color": BLACK, "width": 2}, showlegend=False,
                              hovertemplate="Month %{x}: %{y:.2f}<extra></extra>", row=row, col=col)
            chart.add_hline(y=0, line={"color": GREY, "width": 1}, row=row, col=col)

    style_chart(chart, 200 * len(SHOCKS) + 40)
    chart.update_annotations(font={"size": 13, "color": BLACK})
    chart.update_xaxes(dtick=3)
    chart.update_xaxes(title="Months after the shock", row=len(SHOCKS))
    return chart


# Yield breakdown chart
def make_breakdown_chart(shares):
    shares = shares.sort_values()
    names = {"SA yield": "The yield itself", "Rand": "Rand", "VIX": "Global fear",
             "US rate": "US rate", "Export prices": "Export prices", "Oil": "Oil"}
    chart = go.Figure(go.Bar(x=shares, y=[names[name] for name in shares.index], orientation="h",
                             marker_color=BLACK, text=[f"{share:.1f}%" for share in shares],
                             textposition="outside", cliponaxis=False, hoverinfo="skip"))
    style_chart(chart, 300)
    chart.update_xaxes(ticksuffix="%", range=[0, shares.max() * 1.2], showgrid=True, gridcolor="#e5e5e5")
    chart.update_yaxes(showgrid=False)
    return chart


# Rolling chart
def make_rolling_chart(changes):
    # Flip so up is stronger
    rand = -rolling(changes, "Rand")
    bonds = rolling(changes, "SA yield")
    chart = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                          subplot_titles=["Rand: export prices in black, oil in grey",
                                          "South African yield: US rate"])
    chart.add_scatter(x=dates(rand.index), y=rand["Export prices"], name="Export prices",
                      line={"color": BLACK, "width": 2}, hovertemplate="%{y:.2f}", row=1, col=1)
    chart.add_scatter(x=dates(rand.index), y=rand["Oil"], name="Oil",
                      line={"color": GREY, "width": 2}, hovertemplate="%{y:.2f}", row=1, col=1)
    chart.add_scatter(x=dates(bonds.index), y=bonds["US rate"], name="US rate",
                      line={"color": BLUE, "width": 2}, hovertemplate="%{y:.2f}", row=2, col=1)
    for row in (1, 2):
        chart.add_hline(y=0, line={"color": GREY, "width": 1}, row=row, col=1)
    style_chart(chart, 520, hovermode="x unified", showlegend=False)
    chart.update_xaxes(hoverformat="%B %Y")
    chart.update_annotations(font={"size": 14, "color": BLACK}, x=0, xanchor="left")
    return chart


# Growth of $100
def make_growth_chart(returns):
    chart = go.Figure()
    styles = {"Without protection": {"color": BLACK, "width": 2}, "With protection": {"color": BLUE, "width": 2}}
    for name, style in styles.items():
        value = 100 * (1 + returns[name] / 100).cumprod()
        chart.add_scatter(x=dates(value.index), y=value, name=name, line=style, hovertemplate="$%{y:,.0f}")
    style_chart(chart, 380, hovermode="x unified")
    chart.update_xaxes(hoverformat="%B %Y")
    chart.update_yaxes(tickprefix="$", rangemode="tozero")
    return chart


# Returns table
def make_returns_table(table):
    rows = [table_row(["", "Average month", "Worst 1 in 20", "Average of worst", "Worst ever"], "th", True)]
    for name, row in table.loc[["Without protection", "With protection"]].iterrows():
        rows.append(table_row([name] + [f"{row[column]:.2f}%" for column in table.columns], numbers=True))
    return f"<table>{''.join(rows)}</table>"


# Shock table
def make_shock_table(table):
    rows = [table_row(["Shock", "Without protection", "With protection"], "th", True)]
    for shock, row in table.iterrows():
        rows.append(table_row([SHOCK_NAMES[shock], money(row["Dollar result ($m)"]),
                               money(row["Protected result ($m)"])], numbers=True))
    return f"<table>{''.join(rows)}</table>"


# Money format
def money(millions):
    sign = "" if round(millions, 2) == 0 else "-" if millions < 0 else "+"
    return f"{sign}${abs(millions):.2f}m"


# Rand words
def rand_words(effect):
    return f"{abs(effect):.1f}% {'weaker' if effect > 0 else 'stronger'}"


# What we found
def describe_findings(year, shares, returns_table, dollars):
    clear = lambda shock, response: " This is clear." if year.loc[(shock, response), "Clear?"] else " This is not clear."
    commodity_share = shares[["Oil", "Export prices"]].sum()
    money_share = shares[["US rate", "VIX"]].sum()
    unprotected, protected = returns_table.loc["Without protection"], returns_table.loc["With protection"]
    cost = (unprotected["Average month"] - protected["Average month"]) * 12
    costliest = dollars["Dollar result ($m)"].idxmin()

    exports_clear = year.loc[("Export prices", "Rand"), "Clear?"]
    oil_effect = year.loc[("Oil", "Rand"), "Effect"]
    findings = [
        ("The trade road moves the rand." if exports_clear else "The trade road's pull on the rand is not clear.",
         f"A typical jump in export prices left the rand "
         f"{rand_words(year.loc[('Export prices', 'Rand'), 'Effect'])} a year later."
         + clear("Export prices", "Rand")),
        ("The money road moves the bonds." if money_share > commodity_share else "Commodities matter more for the bonds.",
         f"US rates and global fear explain {money_share:.0f}% of the surprises in the South African yield. "
         f"Commodities explain {commodity_share:.0f}%."),
        ("Oil does not behave like an import bill." if oil_effect < 0 else "Oil behaves like an import bill.",
         f"A typical oil jump left the rand {rand_words(oil_effect)} a year later." + clear("Oil", "Rand")
         + (" Oil tends to rise when the world economy is doing well, which also helps South Africa."
            if oil_effect < 0 else "")),
        ("Global fear is the costliest shock." if costliest == "VIX" else f"The costliest shock is the {SHOCK_NAMES[costliest].lower()}.",
         f"Without protection, a typical {SHOCK_SIZES[costliest]} jump costs about "
         f"${abs(dollars.loc[costliest, 'Dollar result ($m)']):.1f} million on $100 million."),
        ("The rand is the bigger risk for a dollar investor.",
         f"Protection cut the worst 1-in-20 month from {unprotected['Worst 1 in 20']:.1f}% "
         f"to {protected['Worst 1 in 20']:.1f}%, but cost about {cost:.1f}% a year in average return."),
    ]
    return "<ul>" + "".join(f"<li><strong>{title}</strong> {text}</li>" for title, text in findings) + "</ul>"


# Build the page
def build_page(levels):
    changes = get_changes(levels)
    results = fit_model(changes)
    paths = follow_shocks(results)
    year = after_a_year(paths)
    shares = yield_breakdown(results)
    returns = monthly_returns(levels).loc[changes.index[0]:]
    returns_table = worst_months(returns)
    latest = levels["SA yield"].iloc[-1]
    dollars = shocks_in_dollars(paths, latest)
    sizes = shock_sizes(results)

    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        month=long_month(levels.index[-1]),
        first_month=long_month(changes.index[0]),
        prices_chart=chart_html(make_prices_chart(levels, changes), "prices", first=True),
        markets_chart=chart_html(make_markets_chart(levels.loc[changes.index[0]:]), "markets"),
        shock_chart=chart_html(make_shock_chart(paths), "shocks"),
        shock_sizes=", ".join(f"{SHOCK_SIZES[name]} {size:.1f}{SHOCK_UNITS[name]}"
                              for name, size in sizes.items()),
        breakdown_chart=chart_html(make_breakdown_chart(shares), "breakdown"),
        rolling_chart=chart_html(make_rolling_chart(changes), "rolling"),
        growth_chart=chart_html(make_growth_chart(returns), "growth"),
        returns_table=make_returns_table(returns_table),
        shock_table=make_shock_table(dollars),
        latest_yield=f"{latest:.2f}%",
        findings=describe_findings(year, shares, returns_table, dollars),
    )


# Save the page
if __name__ == "__main__":
    page = build_page(get_levels())
    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(page, encoding="utf-8")
    print(f"Saved {PAGE}")
