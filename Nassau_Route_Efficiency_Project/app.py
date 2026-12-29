from pathlib import Path
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Nassau Candy Executive Report", page_icon="🍬", layout="wide", initial_sidebar_state="collapsed")

PINK = "#C43D69"
TEAL = "#087E8B"
PURPLE = "#7651A8"
GOLD = "#D58A18"
INK = "#392735"
CREAM = "#FFF8F3"
BORDER = "#D8C6D0"
PAGES = ["Executive Overview", "Product & Regional Performance", "Shipping Analysis"]

st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background: #FFF8F3; color: #392735; }
[data-testid="stMainBlockContainer"], .main .block-container {
    padding: 1.8rem clamp(1rem, 3vw, 3rem) 2rem;
    max-width: 1480px; margin-inline: auto;
}
[data-testid="stHeader"] { background: transparent; }
.nassau-title {font: 700 clamp(1.6rem, 2.5vw, 2.2rem) 'Segoe UI', sans-serif; color:#29252a; margin:0; line-height:1.2;}
.nassau-sub {font: 400 1rem 'Segoe UI', sans-serif; color:#6B473A; margin:.35rem 0 .8rem;}
.nassau-rule {height:5px; background:#C43D69; border-radius:4px; margin-bottom:.4rem;}
.filter-head {font-weight:700; font-size:.9rem; letter-spacing:.06em; margin:.65rem 0 .15rem;}
[data-testid="stHorizontalBlock"]:has(.kpi) {
    gap:1rem !important; margin-top:.45rem; margin-bottom:1rem;
}
[data-testid="stHorizontalBlock"]:has(.panel-title) {
    gap:1rem !important; margin-block:.35rem .65rem;
}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .panel-title) {
    background:#fff; border:1px solid #D8C6D0 !important; border-radius:14px !important;
    padding:1rem 1.15rem !important; gap:.55rem !important; min-width:0;
}
.kpi {box-sizing:border-box; display:flex; flex-direction:column; align-items:center; justify-content:center;
    text-align:center; padding:.75rem .5rem; background:#fff; border:1px solid #D8C6D0;
    border-radius:14px; min-height:98px; gap:.15rem;}
.kpi-label {font-size:.95rem; font-weight:600; color:#392735;}
.kpi-value {font-size:clamp(1.3rem, 2.3vw, 1.9rem); font-weight:650; line-height:1.25; font-variant-numeric:tabular-nums;}
.panel-title {font-size:1.15rem; font-weight:650; color:#392735; line-height:1.3; margin:0;}
.insight-label {color:#A72D56; font-size:.94rem; font-weight:650; margin:.25rem 0 .15rem;}
.insight-text {color:#392735; font-size:.96rem; line-height:1.55; margin:0 0 .3rem;}
.report-table-wrap {width:100%; overflow:auto; border:1px solid #E1D5DC; border-radius:9px; margin:.2rem 0;}
.report-table {width:100%; border-collapse:separate; border-spacing:0; font-size:.84rem; color:#392735;}
.report-table th, .report-table td {padding:.55rem .65rem; border-bottom:1px solid #E9E0E5; text-align:left;}
.report-table th {position:sticky; top:0; background:#F4E9EE; color:#563446; font-weight:650; white-space:nowrap;}
.report-table td {background:#fff; vertical-align:middle;}
.report-table tbody tr:nth-child(even) td {background:#FCF7F9;}
.report-table tbody tr:last-child td {border-bottom:0;}
.report-table .numeric {text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums;}
.report-table .text-cell {min-width:105px;}
[data-testid="stSelectbox"] label, [data-testid="stSelectbox"] label p {color:#392735 !important; font-weight:600;}
[data-testid="stButton"] button {border-radius:8px; font-weight:600;}
[data-testid="stHorizontalBlock"]:has([data-testid="stButton"]) [data-testid="stButton"] button {
    min-height:3rem; height:3rem;
}
[data-testid="stButton"] button[kind="secondary"] {background:#fff; color:#392735; border-color:#D8C6D0;}
[data-testid="stButton"] button[kind="primary"] {background:#C43D69; color:#fff; border-color:#C43D69;}
@media (max-width: 760px) {
    [data-testid="stHorizontalBlock"]:has(.kpi),
    [data-testid="stHorizontalBlock"]:has(.panel-title) {gap:.65rem !important;}
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .panel-title) {padding:.75rem !important;}
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    root = Path(__file__).resolve().parent
    candidates = [root / "02_Raw_Data" / "Nassau Candy Distributor.csv",
                  root / "Nassau Candy Distributor.csv"]
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        raise FileNotFoundError("Nassau Candy Distributor.csv was not found in 02_Raw_Data or beside app.py.")
    data = pd.read_csv(path, dtype={"Order ID": str, "Customer ID": str, "Postal Code": str})
    for col in ["Order Date", "Ship Date"]:
        data[col] = pd.to_datetime(data[col], format="%d-%m-%Y", errors="coerce")
    data["Order Year"] = data["Order Date"].dt.year.astype("Int64").astype("string")
    data["Month Start"] = data["Order Date"].dt.to_period("M").dt.to_timestamp()
    data["Recorded Gap"] = (data["Ship Date"] - data["Order Date"]).dt.days
    return data

try:
    raw = load_data()
except (FileNotFoundError, ValueError) as exc:
    st.error(str(exc))
    st.stop()

def number(value, decimals=0):
    return "—" if pd.isna(value) else f"{value:,.{decimals}f}"

def card(col, label, value, color):
    col.markdown(f'<div class="kpi"><div class="kpi-label">{escape(label)}</div><div class="kpi-value" style="color:{color}">{escape(value)}</div></div>', unsafe_allow_html=True)

def title(text):
    st.markdown(f'<div class="panel-title">{escape(text)}</div>', unsafe_allow_html=True)

def panel():
    # A fixed outer height keeps chart, table and insight panels aligned.
    return st.container(height=400, border=True)

def chart(fig, height=300):
    has_legend = any(getattr(trace, "showlegend", None) is not False for trace in fig.data) and len(fig.data) > 1
    is_pie = any(trace.type == "pie" for trace in fig.data)
    fig.update_layout(template="plotly_white", height=height,
                      margin=dict(l=12, r=16, t=12, b=48 if has_legend or is_pie else 24),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Segoe UI, sans-serif", color=INK, size=12),
                      legend=dict(orientation="h", y=-0.22, x=0, font=dict(color=INK)),
                      hoverlabel=dict(bgcolor="white", font=dict(color=INK)))
    axis_style = dict(gridcolor="#E9DEE4", zeroline=False, automargin=True,
                      tickfont=dict(color=INK, size=12), title_font=dict(color=INK, size=12))
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False})

def insight(label, text):
    st.markdown(f'<div class="insight-label">{escape(label)}</div><div class="insight-text">{escape(text)}</div>', unsafe_allow_html=True)

def report_table(data, columns, max_height=280):
    # Each column specifies its source name, display label and number format.
    headers = []
    for _, label, fmt in columns:
        cls = ' class="numeric"' if fmt is not None else ""
        headers.append(f"<th{cls}>{escape(label)}</th>")
    rows = []
    for _, row in data.iterrows():
        cells = []
        for field, _, fmt in columns:
            value = row[field]
            if pd.isna(value):
                display = "—"
            elif fmt == "percent":
                display = f"{value:.2%}"
            elif fmt is not None:
                display = number(value, fmt)
            else:
                display = str(value)
            cls = "numeric" if fmt is not None else "text-cell"
            cells.append(f'<td class="{cls}">{escape(display)}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    html = (f'<div class="report-table-wrap" style="max-height:{int(max_height)}px">'
            '<table class="report-table"><thead><tr>' + "".join(headers) +
            '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
    st.markdown(html, unsafe_allow_html=True)

def summarize(data, group):
    return data.groupby(group, dropna=False).agg(
        **{"Total Sales": ("Sales", "sum"), "Total Gross Profit": ("Gross Profit", "sum"),
           "Total Units": ("Units", "sum")}).reset_index()

st.markdown('<div class="nassau-title">NASSAU CANDY DISTRIBUTOR</div>', unsafe_allow_html=True)
if "report_page" not in st.session_state:
    st.session_state.report_page = PAGES[0]
def navigate_to(name):
    st.session_state.report_page = name

page = st.session_state.report_page
subtitles = ["Executive Overview | Sales & Profitability | 2024–2025",
             "Product & Regional Performance | Sales, Profit & Units",
             "Shipping Analysis | Recorded Order-to-Ship Date Gaps"]
st.markdown(f'<div class="nassau-sub">{escape(subtitles[PAGES.index(page)])}</div><div class="nassau-rule"></div>', unsafe_allow_html=True)
for col, name in zip(st.columns(3, gap="small"), PAGES):
    col.button(name, key="nav_" + name, type="primary" if name == page else "secondary",
               use_container_width=True, on_click=navigate_to, args=(name,))
st.markdown('<div class="filter-head">REPORT FILTERS</div>', unsafe_allow_html=True)
filter_cols = st.columns(3)
selected = {}
for col, field in zip(filter_cols, ["Region", "Division", "Order Year"]):
    opts = sorted(raw[field].dropna().astype(str).unique().tolist())
    selected[field] = col.selectbox(field, ["All"] + opts, key="filter_" + field)
df = raw.copy()
for field, value in selected.items():
    if value != "All":
        df = df[df[field].astype(str) == value]
if df.empty:
    st.info("No records match these filters. Select All to broaden the selection.")
    st.stop()

sales = df["Sales"].sum()
profit = df["Gross Profit"].sum()
margin = profit / sales if sales else float("nan")

if page == PAGES[0]:
    cols = st.columns(4)
    for col, label, value, color in zip(cols,
        ["Total Sales", "Gross Profit", "Gross Margin", "Total Orders"],
        [number(sales, 2), number(profit, 2), f"{margin:.2%}" if sales else "—", number(df["Order ID"].nunique())],
        [PINK, TEAL, PURPLE, GOLD]):
        card(col, label, value, color)
    left, right = st.columns(2)
    regions = summarize(df, "Region").sort_values("Total Sales", ascending=True)
    with left, panel():
        title("Sales by Region")
        fig = px.bar(regions, x="Total Sales", y="Region", orientation="h",
                     color_discrete_sequence=[PINK], text_auto=".0f")
        fig.update_layout(showlegend=False, yaxis_title=None)
        fig.update_traces(texttemplate="%{x:,.0f}", textposition="inside", insidetextanchor="end")
        fig.update_yaxes(showgrid=False)
        chart(fig)
    with right, panel():
        title("Monthly Sales Trend")
        monthly = df.groupby("Month Start", as_index=False)["Sales"].sum().sort_values("Month Start")
        fig = go.Figure(go.Scatter(x=monthly["Month Start"], y=monthly["Sales"], mode="lines+markers",
                                   line=dict(color=TEAL, width=3), marker=dict(color=PINK, size=6)))
        fig.update_layout(xaxis_title=None, yaxis_title="Sales")
        fig.update_xaxes(showgrid=False, tickformat="%b %Y", nticks=6)
        chart(fig)
    left, right = st.columns(2)
    products = summarize(df, "Product Name").sort_values("Total Sales", ascending=False).head(5)
    with left, panel():
        title("Top 5 Products by Sales")
        fig = px.bar(products.sort_values("Total Sales"), x="Total Sales", y="Product Name",
                     orientation="h", color_discrete_sequence=[PURPLE], text_auto=".0f")
        fig.update_layout(showlegend=False, yaxis_title=None)
        fig.update_traces(texttemplate="%{x:,.0f}", textposition="inside", insidetextanchor="end")
        fig.update_yaxes(showgrid=False, categoryorder="array",
                         categoryarray=products["Product Name"].tolist(), autorange="reversed")
        chart(fig, 300)
    with right, panel():
        title("Executive Insights")
        top_region = regions.iloc[-1]
        top_product = products.iloc[0]
        share = top_region["Total Sales"] / sales if sales else 0
        insight("Regional performance", f'{top_region["Region"]} leads sales at {number(top_region["Total Sales"], 2)}, contributing {share:.1%} of sales in the current selection.')
        insight("Product performance", f'{top_product["Product Name"]} leads product sales at {number(top_product["Total Sales"], 2)}.')
        insight("Recommended action", "Review regional product mix and customer activity to understand sales differences.")

elif page == PAGES[1]:
    cols = st.columns(3)
    for col, label, value, color in zip(cols, ["Total Sales", "Gross Profit", "Total Units"],
        [number(sales, 2), number(profit, 2), number(df["Units"].sum())], [PINK, TEAL, PURPLE]):
        card(col, label, value, color)
    left, right = st.columns(2)
    products = summarize(df, "Product Name").sort_values("Total Sales", ascending=False).head(5)
    with left, panel():
        title("Top 5 Products by Sales and Profit")
        long = products.melt(id_vars="Product Name", value_vars=["Total Sales", "Total Gross Profit"], var_name="Metric", value_name="Amount")
        fig = px.bar(long, x="Amount", y="Product Name", color="Metric", orientation="h", barmode="group",
                     color_discrete_map={"Total Sales": PINK, "Total Gross Profit": TEAL},
                     category_orders={"Product Name": products["Product Name"].tolist()[::-1]})
        fig.update_layout(yaxis_title=None, legend_title_text=None)
        fig.update_yaxes(showgrid=False, categoryorder="array",
                         categoryarray=products["Product Name"].tolist(), autorange="reversed")
        chart(fig, 300)
    with right, panel():
        title("Division Performance · Sales Share")
        divisions = summarize(df, "Division")
        fig = px.pie(divisions, names="Division", values="Total Sales", hole=.60,
                     color_discrete_sequence=[PINK, TEAL, PURPLE, GOLD])
        fig.update_traces(textinfo="percent", textposition="inside")
        chart(fig, 300)
    left, right = st.columns([1.55, 1])
    with left, panel():
        title("Product Performance Details")
        detail = df.groupby(["Product Name", "Division"], as_index=False).agg(
            **{"Total Sales": ("Sales", "sum"), "Total Gross Profit": ("Gross Profit", "sum"), "Total Units": ("Units", "sum")})
        detail["Gross Margin"] = (detail["Total Gross Profit"] / detail["Total Sales"]).where(detail["Total Sales"] != 0)
        detail = detail.sort_values("Total Sales", ascending=False)
        report_table(detail, [("Product Name", "Product", None), ("Division", "Division", None),
                              ("Total Sales", "Sales", 2), ("Total Gross Profit", "Profit", 2),
                              ("Gross Margin", "Margin", "percent"), ("Total Units", "Units", 0)])
    with right, panel():
        title("Profit by Region")
        reg = summarize(df, "Region")
        if (reg["Total Gross Profit"] > 0).all():
            fig = px.treemap(reg, path=["Region"], values="Total Gross Profit", color="Total Gross Profit",
                             color_continuous_scale=["#b9e0e1", TEAL])
            fig.update_layout(coloraxis_showscale=False)
            fig.update_traces(marker=dict(line=dict(color="white", width=2)),
                              textinfo="label+value", texttemplate="%{label}<br>%{value:,.0f}",
                              tiling=dict(pad=2), pathbar=dict(visible=False))
        else:
            fig = px.bar(reg, x="Region", y="Total Gross Profit", color_discrete_sequence=[TEAL])
        chart(fig, 280)

else:
    gap = df["Recorded Gap"].dropna()
    cols = st.columns(3)
    for col, label, value, color in zip(cols, ["Average Gap (Days)", "Minimum Gap (Days)", "Maximum Gap (Days)"],
        [number(gap.mean(), 2), number(gap.min()), number(gap.max())], [GOLD, TEAL, PURPLE]):
        card(col, label, value, color)
    if gap.empty:
        st.info("No valid recorded date gaps are available for this selection.")
    else:
        modes = df.groupby("Ship Mode", as_index=False).agg(
            **{"Order Lines": ("Row ID", "count"), "Average Recorded Gap": ("Recorded Gap", "mean"),
               "Minimum Recorded Gap": ("Recorded Gap", "min"), "Maximum Recorded Gap": ("Recorded Gap", "max")})
        modes = modes.sort_values("Average Recorded Gap", ascending=False)
        left, right = st.columns(2)
        with left, panel():
            title("Recorded Date Gap Distribution")
            bins = ((gap // 90) * 90).astype(int).value_counts().sort_index()
            dist = pd.DataFrame({"Start": bins.index, "Order Lines": bins.values})
            dist["Range"] = dist["Start"].map(lambda n: f"{n:,}–{n+89:,}")
            fig = px.bar(dist, x="Range", y="Order Lines", text="Order Lines", color_discrete_sequence=[GOLD])
            fig.update_layout(xaxis_title="Recorded gap (days, 90-day bins)")
            fig.update_traces(texttemplate="%{y:,.0f}", textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, dist["Order Lines"].max() * 1.18])
            fig.update_xaxes(showgrid=False)
            chart(fig)
        with right, panel():
            title("Average Recorded Gap by Ship Mode")
            fig = go.Figure(go.Scatter(x=modes["Ship Mode"], y=modes["Average Recorded Gap"], mode="markers",
                                       marker=dict(color=GOLD, size=13)))
            fig.update_layout(xaxis_title="Ship Mode", yaxis_title="Average gap (days)")
            fig.update_xaxes(showgrid=False)
            chart(fig)
        left, right = st.columns([1.55, 1])
        with left, panel():
            title("Shipping Mode Details")
            report_table(modes, [("Ship Mode", "Ship mode", None), ("Order Lines", "Lines", 0),
                                 ("Average Recorded Gap", "Avg. days", 2),
                                 ("Minimum Recorded Gap", "Min. days", 0),
                                 ("Maximum Recorded Gap", "Max. days", 0)])
        with right, panel():
            title("Shipping Insights")
            top = modes.iloc[0]
            insight("Recorded date gaps", f"The average recorded gap is {number(gap.mean(), 2)} days, ranging from {number(gap.min())} to {number(gap.max())} days in the current selection.")
            insight("Ship mode performance", f'{top["Ship Mode"]} has the highest average recorded gap at {number(top["Average Recorded Gap"], 2)} days.')
            insight("Data quality recommendation", "Verify source dates before assessing shipping speed.")

st.caption("Nassau Candy Distributor · Report uses recorded source values. Shipping date gaps require validation.")
