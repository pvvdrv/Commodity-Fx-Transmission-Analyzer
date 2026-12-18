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
