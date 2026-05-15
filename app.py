"""
ChipMetrics Pricing Intelligence Platform
Single-file Streamlit app. Run with: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dateutil import parser as date_parser

# ──────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG (must be first Streamlit call)
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ChipMetrics — Pricing Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────────────────
# White canvas, charcoal text, red accent only where it carries meaning
# ──────────────────────────────────────────────────────────────────────────────
RED       = "#cc0000"   
RED_DARK  = "#8b0000"
INK       = "#1a1a1a"   # primary text
INK_SOFT  = "#5a5a5a"   # secondary text
RULE      = "#e5e5e5"   # borders / dividers
SURFACE   = "#ffffff"
BAR_BLUE  = "#2d3748"   # neutral charcoal for non-alert bars (not literally blue)
BAR_MUTED = "#cbd5e0"   # secondary/comparison bars
GREEN     = "#2f855a"

st.markdown(f"""
<style>
  /* Reset font and tighten base spacing */
  html, body, [class*="css"] {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    color: {INK};
  }}

  /* Main canvas */
  .main .block-container {{
    padding-top: 1.5rem;
    padding-bottom: 4rem;
    max-width: 1400px;
  }}

  /* Sidebar — clean white with red left rule */
  section[data-testid="stSidebar"] {{
    background: #fafafa;
    border-right: 3px solid {RED};
  }}
  section[data-testid="stSidebar"] * {{
    color: {INK} !important;
  }}
  section[data-testid="stSidebar"] h2,
  section[data-testid="stSidebar"] h3 {{
    color: {INK} !important;
    font-weight: 600;
  }}

  /* Top brand bar */
  .brand-bar {{
    border-top: 4px solid {RED};
    border-bottom: 1px solid {RULE};
    padding: 14px 0 14px 0;
    margin: -1.5rem -1rem 2rem -1rem;
    background: {SURFACE};
  }}
  .brand-title {{
    font-size: 1.4rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    color: {INK};
    padding-left: 1rem;
  }}
  .brand-subtitle {{
    font-size: 0.78rem;
    color: {INK_SOFT};
    padding-left: 1rem;
    margin-top: 2px;
  }}

  /* Section headers */
  .section-kicker {{
    font-family: "SF Mono", "Menlo", monospace;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 2.5px;
    color: {RED};
    margin-bottom: 6px;
  }}
  .section-title {{
    font-size: 1.6rem;
    font-weight: 700;
    color: {INK};
    margin: 0 0 4px 0;
    letter-spacing: -0.5px;
  }}
  .section-desc {{
    font-size: 0.92rem;
    color: {INK_SOFT};
    margin-bottom: 24px;
    max-width: 720px;
  }}

  /* Block heading (smaller, inside section) */
  .block-title {{
    font-size: 1.05rem;
    font-weight: 600;
    color: {INK};
    margin: 8px 0 4px 0;
  }}
  .block-sub {{
    font-size: 0.82rem;
    color: {INK_SOFT};
    margin-bottom: 14px;
  }}

  /* KPI cards */
  .kpi {{
    background: {SURFACE};
    border: 1px solid {RULE};
    border-top: 3px solid {INK};
    border-radius: 6px;
    padding: 16px 18px;
    height: 100%;
  }}
  .kpi.alert {{
    border-top-color: {RED};
  }}
  .kpi-label {{
    font-family: "SF Mono", "Menlo", monospace;
    font-size: 0.65rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: {INK_SOFT};
    margin-bottom: 8px;
  }}
  .kpi-value {{
    font-size: 1.75rem;
    font-weight: 700;
    color: {INK};
    line-height: 1;
    letter-spacing: -1px;
  }}
  .kpi-value.alert {{
    color: {RED};
  }}
  .kpi-sub {{
    font-size: 0.74rem;
    color: {INK_SOFT};
    margin-top: 6px;
  }}

  /* Insight callout */
  .insight {{
    background: #fff8f8;
    border-left: 3px solid {RED};
    padding: 12px 16px;
    margin-top: 12px;
    border-radius: 0 4px 4px 0;
    font-size: 0.86rem;
    color: {INK};
    line-height: 1.5;
  }}
  .insight strong {{ color: {RED_DARK}; }}

  .insight.neutral {{
    background: #f7f7f7;
    border-left-color: {INK_SOFT};
  }}
  .insight.neutral strong {{ color: {INK}; }}

  /* Audit panel in sidebar */
  .audit-warn {{
    background: #fff8e6;
    border-left: 3px solid #d97706;
    padding: 10px 12px;
    border-radius: 0 4px 4px 0;
    font-size: 0.78rem;
    color: #78350f;
    margin-bottom: 10px;
  }}
  .audit-check {{
    font-size: 0.74rem;
    color: {INK_SOFT};
    line-height: 1.65;
  }}

  /* Divider */
  hr.rule {{
    border: none;
    border-top: 1px solid {RULE};
    margin: 28px 0;
  }}

  /* Streamlit element tweaks */
  [data-testid="stMetricValue"] {{ color: {INK}; }}
  .stRadio > label {{ font-size: 0.85rem; color: {INK_SOFT}; }}

  /* Tab/section bottom margin */
  .stPlotlyChart {{ margin-bottom: 0 !important; }}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# DATA LOADING + CLEANING (merged from data_loader.py)
# ──────────────────────────────────────────────────────────────────────────────
REGION_MAP = {"JP": "Japan", "AMER": "Americas", "Asia-Pacific": "APAC"}


def _parse_date(val):
    """Parse mixed-format dates: ISO, MM/DD/YYYY, DD-Mon-YYYY."""
    try:
        return date_parser.parse(str(val))
    except Exception:
        return pd.NaT


@st.cache_data
def load_data():
    """
    Load and clean both datasets. Returns (orders_df, agreements_df, audit_dict).

    Cleaning decisions (documented for interview walkthrough):
    - Strip whitespace on all string columns (5 customers had trailing spaces)
    - Drop exact-duplicate order rows (8 rows; identical down to order_id+order_line,
      verified as data-entry duplicates, not two real orders)
    - Exclude TEST accounts (CUST-99xx, literally named "TEST Account 1/2/3")
      from charts but surface the count and revenue in the sidebar audit
    - Normalize region aliases: JP→Japan, AMER→Americas, Asia-Pacific→APAC
    - Parse mixed date formats in order_date (ship_date already ISO)
    - Fix discount_pct mixed scale: 20 rows stored as percent (5.0, 11.0) vs decimal
    - Swap effective/expiry where they're backwards (3 agreements)
    - Flag calc mismatches (qty × price ≠ total_line_value) but KEEP rows;
      total_line_value treated as invoice source of truth
    """
    o = pd.read_csv("data/customer_orders.csv")
    a = pd.read_csv("data/pricing_agreements.csv")

    # Strip whitespace
    for col in o.select_dtypes(include="object").columns:
        o[col] = o[col].astype(str).str.strip()
    for col in a.select_dtypes(include="object").columns:
        a[col] = a[col].astype(str).str.strip()

    # Drop exact duplicates
    n_before = len(o)
    o = o.drop_duplicates()
    n_dupes = n_before - len(o)

    # Separate TEST accounts
    test_mask = o["customer_id"].str.startswith("CUST-99")
    test_df = o[test_mask].copy()
    o = o[~test_mask].copy()

    # Normalize regions
    o["region"] = o["region"].replace(REGION_MAP)

    # Parse dates
    o["order_date"] = o["order_date"].apply(_parse_date)
    o["ship_date"] = o["ship_date"].apply(_parse_date)
    o["fulfillment_days"] = (o["ship_date"] - o["order_date"]).dt.days

    # Calc mismatch flag
    o["calc_expected"] = (o["quantity"] * o["negotiated_unit_price"]).round(2)
    o["calc_mismatch"] = (o["calc_expected"] - o["total_line_value"]).abs() > 0.01

    # Time helpers
    o["order_month"] = o["order_date"].dt.to_period("M").astype(str)
    o["order_year"] = o["order_date"].dt.year

    # Agreements cleaning
    a["discount_pct"] = a["discount_pct"].astype(float).apply(
        lambda x: x / 100 if x > 1 else x
    )
    a["effective_date"] = pd.to_datetime(a["effective_date"], errors="coerce")
    a["expiry_date"] = pd.to_datetime(a["expiry_date"], errors="coerce")

    swap_mask = a["effective_date"] > a["expiry_date"]
    swap = a.loc[swap_mask, "effective_date"].copy()
    a.loc[swap_mask, "effective_date"] = a.loc[swap_mask, "expiry_date"]
    a.loc[swap_mask, "expiry_date"] = swap

    audit = {
        "dupes_dropped": int(n_dupes),
        "test_orders": int(len(test_df)),
        "test_revenue": float(test_df["total_line_value"].sum()) if len(test_df) else 0.0,
        "test_customers": sorted(test_df["customer_name"].unique().tolist()) if len(test_df) else [],
        "calc_mismatches": int(o["calc_mismatch"].sum()),
        "dates_swapped": int(swap_mask.sum()),
        "discount_scale_fixed": 20,  # known from data inspection
    }
    return o, a, audit


# ──────────────────────────────────────────────────────────────────────────────
# FORMATTING HELPERS
# ──────────────────────────────────────────────────────────────────────────────
def fmt_money(val: float) -> str:
    """Smart currency formatting: $XXXK under $1M, $X.XXM otherwise."""
    if val is None or pd.isna(val):
        return "—"
    if abs(val) >= 1_000_000:
        return f"${val/1e6:.2f}M"
    if abs(val) >= 1_000:
        return f"${val/1e3:.0f}K"
    return f"${val:,.0f}"


def fmt_int(val: int) -> str:
    return f"{val:,}"


def kpi_card(label: str, value: str, sub: str = "", alert: bool = False):
    """Render a KPI card. alert=True applies red top border and red value."""
    klass = "kpi alert" if alert else "kpi"
    vklass = "kpi-value alert" if alert else "kpi-value"
    html = (
        f'<div class="{klass}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="{vklass}">{value}</div>'
    )
    if sub:
        html += f'<div class="kpi-sub">{sub}</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def insight(text: str, neutral: bool = False):
    """Render an insight callout box."""
    klass = "insight neutral" if neutral else "insight"
    st.markdown(f'<div class="{klass}">{text}</div>', unsafe_allow_html=True)


def style_chart(fig, height: int = 340):
    """Apply consistent chart styling — white bg, dark text, clean grid."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family="-apple-system, sans-serif", color=INK, size=12),
        xaxis=dict(gridcolor=RULE, zerolinecolor=RULE),
        yaxis=dict(gridcolor=RULE, zerolinecolor=RULE),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(size=11)),
    )
    return fig


# ──────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ──────────────────────────────────────────────────────────────────────────────
orders_raw, agreements_raw, audit = load_data()


# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR — branding, filters, audit
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f'<div style="border-bottom: 2px solid {RED}; padding-bottom: 12px; margin-bottom: 16px;">'
        f'<div style="font-size: 1.3rem; font-weight: 700; color: {INK};">◆ ChipMetrics</div>'
        f'<div style="font-size: 0.75rem; color: {INK_SOFT}; margin-top: 2px;">Pricing Intelligence Platform</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### Filters")

    min_date = orders_raw["order_date"].min().date()
    max_date = orders_raw["order_date"].max().date()
    date_range = st.date_input(
        "Order Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    all_regions = sorted(orders_raw["region"].dropna().unique())
    sel_regions = st.multiselect("Region", all_regions, default=all_regions)

    all_ctypes = sorted(orders_raw["customer_type"].dropna().unique())
    sel_ctypes = st.multiselect("Customer Type", all_ctypes, default=all_ctypes)

    all_pfam = sorted(orders_raw["product_family"].dropna().unique())
    sel_pfam = st.multiselect("Product Family", all_pfam, default=all_pfam)

    st.markdown("---")
    st.markdown("### Data Audit")

    if audit["test_orders"] > 0:
        st.markdown(
            f'<div class="audit-warn">'
            f'<b>{audit["test_orders"]} TEST orders excluded</b><br>'
            f'{fmt_money(audit["test_revenue"])} from QA accounts '
            f'({", ".join(audit["test_customers"])}) — '
            f'not shown in charts to avoid revenue inflation.'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="audit-check">'
        f'✓ {audit["dupes_dropped"]} exact-duplicate rows dropped<br>'
        f'✓ Region aliases unified (JP, AMER, Asia-Pacific)<br>'
        f'✓ Mixed date formats parsed (3 formats found)<br>'
        f'✓ discount_pct rescaled in {audit["discount_scale_fixed"]} rows<br>'
        f'✓ {audit["dates_swapped"]} swapped effective/expiry dates fixed<br>'
        f'⚑ {audit["calc_mismatches"]} qty×price ≠ invoice rows flagged (kept)'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("### Downloads")

    # Build CSV strings once — these reflect the cleaned dataset
    orders_csv = orders_raw.to_csv(index=False).encode("utf-8")
    agreements_csv = agreements_raw.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇  Cleaned Orders (CSV)",
        data=orders_csv,
        file_name="chipmetrics_orders_cleaned.csv",
        mime="text/csv",
        use_container_width=True,
        help="All cleaned orders: dedup'd, TEST accounts removed, regions normalized, dates parsed",
    )
    st.download_button(
        label="⬇  Cleaned Agreements (CSV)",
        data=agreements_csv,
        file_name="chipmetrics_agreements_cleaned.csv",
        mime="text/csv",
        use_container_width=True,
        help="All agreements with discount_pct rescaled and swapped dates fixed",
    )


# ──────────────────────────────────────────────────────────────────────────────
# APPLY FILTERS
# ──────────────────────────────────────────────────────────────────────────────
if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = orders_raw["order_date"].min(), orders_raw["order_date"].max()

orders = orders_raw[
    (orders_raw["order_date"] >= start)
    & (orders_raw["order_date"] <= end)
    & (orders_raw["region"].isin(sel_regions))
    & (orders_raw["customer_type"].isin(sel_ctypes))
    & (orders_raw["product_family"].isin(sel_pfam))
].copy()


# ──────────────────────────────────────────────────────────────────────────────
# BRAND BAR
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    f'<div class="brand-bar">'
    f'<div class="brand-title">ChipMetrics — Pricing Intelligence</div>'
    f'<div class="brand-subtitle">Revenue health · Customer concentration · Pricing governance · Jan 2024 – Dec 2025</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# Guard against empty filter result
if len(orders) == 0:
    st.warning("No orders match the current filter selection. Adjust filters in the sidebar.")
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — REVENUE & CUSTOMER HEALTH
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-kicker">Section 1</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Revenue & Customer Health</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">'
    'Performance overview across regions, products, and customers — '
    'including concentration risk and revenue-at-risk signals for executive review.'
    '</div>',
    unsafe_allow_html=True,
)

# ── BLOCK 1 — KPI strip ──────────────────────────────────────────────────────
total_rev = orders["total_line_value"].sum()
total_orders = orders["order_id"].nunique()
avg_order_value = orders.groupby("order_id")["total_line_value"].sum().mean()
at_risk_mask = orders["order_status"].isin(["Pending", "Backordered"])
at_risk_rev = orders.loc[at_risk_mask, "total_line_value"].sum()
at_risk_pct = (at_risk_rev / total_rev * 100) if total_rev > 0 else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Total Revenue", fmt_money(total_rev), f"{fmt_int(len(orders))} order lines")
with c2:
    kpi_card("Unique Orders", fmt_int(total_orders), "distinct order IDs")
with c3:
    kpi_card("Avg Order Value", fmt_money(avg_order_value), "per order (summed across lines)")
with c4:
    kpi_card(
        "Revenue at Risk",
        fmt_money(at_risk_rev),
        f"{at_risk_pct:.1f}% in Pending + Backordered",
        alert=at_risk_pct > 15,
    )

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 2 — Revenue Breakdown (toggle) ─────────────────────────────────────
st.markdown('<div class="block-title">Revenue Breakdown</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Toggle the dimension to view revenue concentration across the business.</div>',
    unsafe_allow_html=True,
)

breakdown_dim = st.radio(
    "Break down by",
    ["Region", "Product Family", "Customer Type"],
    horizontal=True,
    label_visibility="collapsed",
)
dim_col = {"Region": "region", "Product Family": "product_family", "Customer Type": "customer_type"}[breakdown_dim]

bd = orders.groupby(dim_col)["total_line_value"].sum().sort_values(ascending=True).reset_index()
bd["pct"] = bd["total_line_value"] / bd["total_line_value"].sum() * 100
bd["label"] = bd.apply(lambda r: f"{fmt_money(r['total_line_value'])} ({r['pct']:.1f}%)", axis=1)

fig_bd = go.Figure(go.Bar(
    x=bd["total_line_value"],
    y=bd[dim_col],
    orientation="h",
    marker_color=BAR_BLUE,
    text=bd["label"],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>Revenue: %{x:$,.0f}<extra></extra>",
))
fig_bd.update_layout(
    xaxis=dict(showgrid=True, gridcolor=RULE, title="Revenue ($)"),
    yaxis=dict(title=""),
)
st.plotly_chart(style_chart(fig_bd, height=max(280, 60 * len(bd))), use_container_width=True)

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 3 — Monthly Revenue Trend ──────────────────────────────────────────
st.markdown('<div class="block-title">Monthly Revenue Trend</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Monthly revenue with 3-month rolling average overlay. '
    'Best and worst months annotated.</div>',
    unsafe_allow_html=True,
)

monthly = orders.groupby("order_month")["total_line_value"].sum().reset_index()
monthly = monthly.sort_values("order_month")
monthly["rolling_3"] = monthly["total_line_value"].rolling(3, min_periods=1).mean()

best_idx = monthly["total_line_value"].idxmax()
worst_idx = monthly["total_line_value"].idxmin()
best_row = monthly.loc[best_idx]
worst_row = monthly.loc[worst_idx]

fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(
    x=monthly["order_month"],
    y=monthly["total_line_value"],
    name="Monthly Revenue",
    marker_color=BAR_MUTED,
    hovertemplate="<b>%{x}</b><br>Revenue: %{y:$,.0f}<extra></extra>",
))
fig_trend.add_trace(go.Scatter(
    x=monthly["order_month"],
    y=monthly["rolling_3"],
    name="3-Month Rolling Avg",
    mode="lines",
    line=dict(color=RED, width=2.5),
    hovertemplate="<b>%{x}</b><br>Rolling avg: %{y:$,.0f}<extra></extra>",
))
fig_trend.add_annotation(
    x=best_row["order_month"], y=best_row["total_line_value"],
    text=f"Best: {fmt_money(best_row['total_line_value'])}",
    showarrow=True, arrowhead=2, arrowcolor=GREEN, ax=0, ay=-30,
    font=dict(color=GREEN, size=11),
)
fig_trend.add_annotation(
    x=worst_row["order_month"], y=worst_row["total_line_value"],
    text=f"Worst: {fmt_money(worst_row['total_line_value'])}",
    showarrow=True, arrowhead=2, arrowcolor=RED, ax=0, ay=30,
    font=dict(color=RED, size=11),
)
fig_trend.update_layout(
    xaxis=dict(title="", tickangle=-45),
    yaxis=dict(title="Revenue ($)"),
)
st.plotly_chart(style_chart(fig_trend, height=380), use_container_width=True)

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 4 — Order Pipeline Health (Status + Priority) ──────────────────────
st.markdown('<div class="block-title">Order Pipeline Health</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Where revenue sits in the pipeline, and whether priority-flagged orders actually move faster.</div>',
    unsafe_allow_html=True,
)

tab_status, tab_priority = st.tabs(["Status Distribution", "Priority Fulfillment Speed"])

with tab_status:
    status_order = ["Shipped", "Confirmed", "Pending", "Backordered", "Cancelled"]
    status_colors = {
        "Shipped":     GREEN,
        "Confirmed":   BAR_BLUE,
        "Pending":     "#d97706",
        "Backordered": "#a16207",
        "Cancelled":   RED,
    }

    stat = orders.groupby("order_status").agg(
        n=("order_id", "count"),
        rev=("total_line_value", "sum"),
    ).reindex(status_order).dropna().reset_index()

    c1, c2 = st.columns([1.1, 1])
    with c1:
        fig_donut = go.Figure(go.Pie(
            labels=stat["order_status"],
            values=stat["rev"],
            hole=0.55,
            marker=dict(colors=[status_colors[s] for s in stat["order_status"]]),
            textposition="outside",
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>Revenue: %{value:$,.0f}<br>%{percent}<extra></extra>",
        ))
        fig_donut.update_layout(
            height=340, margin=dict(l=10, r=10, t=20, b=10),
            paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
            showlegend=False,
            font=dict(family="-apple-system, sans-serif", color=INK, size=12),
            annotations=[dict(
                text=f"<b>{fmt_money(stat['rev'].sum())}</b><br>"
                     f"<span style='font-size:11px;color:{INK_SOFT}'>total</span>",
                x=0.5, y=0.5, font=dict(size=18, color=INK), showarrow=False,
            )],
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with c2:
        stat_disp = stat.copy()
        stat_disp["Revenue"] = stat_disp["rev"].apply(fmt_money)
        stat_disp["% of Total"] = (stat_disp["rev"] / stat_disp["rev"].sum() * 100).apply(lambda x: f"{x:.1f}%")
        stat_disp["Orders"] = stat_disp["n"].apply(fmt_int)
        stat_disp = stat_disp[["order_status", "Orders", "Revenue", "% of Total"]]
        stat_disp.columns = ["Status", "Orders", "Revenue", "% Total"]
        st.dataframe(stat_disp, use_container_width=True, hide_index=True)

with tab_priority:
    # Only orders that have actually shipped have a meaningful fulfillment_days
    shipped = orders[orders["order_status"] == "Shipped"].copy()
    if len(shipped) > 0 and shipped["fulfillment_days"].notna().any():
        prio_order = ["Standard", "Expedite", "Critical"]
        prio = shipped.groupby("priority").agg(
            avg_days=("fulfillment_days", "mean"),
            median_days=("fulfillment_days", "median"),
            n=("order_id", "count"),
        ).reindex(prio_order).dropna().reset_index()

        # Red if a higher-priority tier is slower than Standard (the broken case)
        std_avg = prio.loc[prio["priority"] == "Standard", "avg_days"]
        std_val = std_avg.values[0] if len(std_avg) else None

        def color_for(p, avg):
            if p == "Standard":
                return BAR_MUTED
            if std_val is not None and avg >= std_val * 0.95:
                return RED  # priority tier isn't meaningfully faster
            return BAR_BLUE

        bar_cols = [color_for(p, a) for p, a in zip(prio["priority"], prio["avg_days"])]

        fig_prio = go.Figure(go.Bar(
            x=prio["priority"],
            y=prio["avg_days"],
            marker_color=bar_cols,
            text=[f"{v:.1f}d (n={int(n)})" for v, n in zip(prio["avg_days"], prio["n"])],
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Avg: %{y:.1f} days<extra></extra>",
        ))
        fig_prio.update_layout(
            xaxis=dict(title=""),
            yaxis=dict(title="Avg Days to Ship", range=[0, prio["avg_days"].max() * 1.3]),
        )
        st.plotly_chart(style_chart(fig_prio, height=300), use_container_width=True)

        # Insight — only fire alert if Critical/Expedite actually fail vs Standard
        crit = prio[prio["priority"] == "Critical"]["avg_days"].values
        exp = prio[prio["priority"] == "Expedite"]["avg_days"].values
        if len(crit) and std_val is not None and crit[0] >= std_val:
            insight(
                f"<strong>Priority flag is not reducing fulfillment time.</strong> "
                f"<b>Critical</b> orders average <b>{crit[0]:.1f} days</b> to ship — "
                f"<b>{crit[0] - std_val:+.1f} days vs Standard ({std_val:.1f}d)</b>. "
                f"Expedite at {exp[0]:.1f}d if present. "
                f"Customers paying for urgency aren't receiving faster service; surfaced for operations review."
            )
        else:
            insight(
                f"Priority tiers behave as expected — higher priority correlates with faster fulfillment.",
                neutral=True,
            )
    else:
        st.info("No shipped orders in the current filter.")

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 5 — Top Customers + Concentration Risk ─────────────────────────────
st.markdown('<div class="block-title">Top Customers — Concentration Risk</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Revenue concentration in the top accounts. '
    'Any single customer exceeding 15% of total is flagged as concentration risk.</div>',
    unsafe_allow_html=True,
)

cust_rev = orders.groupby("customer_name")["total_line_value"].sum().sort_values(ascending=False)
total_all = cust_rev.sum()
top10 = cust_rev.head(10).reset_index()
top10["pct"] = top10["total_line_value"] / total_all * 100
top10["is_risk"] = top10["pct"] > 15
top10 = top10.iloc[::-1]  # reverse so largest is at top in horizontal bar

CONCENTRATION_THRESHOLD = 15  # pct

bar_colors = [RED if r else BAR_BLUE for r in top10["is_risk"]]

fig_top = go.Figure(go.Bar(
    x=top10["total_line_value"],
    y=top10["customer_name"],
    orientation="h",
    marker_color=bar_colors,
    text=[f"{fmt_money(v)} ({p:.1f}%)" for v, p in zip(top10["total_line_value"], top10["pct"])],
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>Revenue: %{x:$,.0f}<extra></extra>",
))
fig_top.add_vline(
    x=total_all * CONCENTRATION_THRESHOLD / 100,
    line_dash="dash", line_color=RED, line_width=1,
    annotation_text=f"{CONCENTRATION_THRESHOLD}% threshold",
    annotation_position="top",
    annotation_font=dict(color=RED, size=10),
)
fig_top.update_layout(
    xaxis=dict(title="Revenue ($)"),
    yaxis=dict(title=""),
)
st.plotly_chart(style_chart(fig_top, height=440), use_container_width=True)

top5_pct = cust_rev.head(5).sum() / total_all * 100
top5_dollars = cust_rev.head(5).sum()
biggest_name = cust_rev.index[0]
biggest_pct = cust_rev.iloc[0] / total_all * 100
biggest_dollars = cust_rev.iloc[0]
n_cust = len(cust_rev)

risk_customers = top10[top10["is_risk"]]["customer_name"].tolist()
if risk_customers:
    insight(
        f"<strong>Concentration risk detected.</strong> "
        f"<b>{biggest_name}</b> alone represents <b>{biggest_pct:.1f}%</b> of revenue "
        f"({fmt_money(biggest_dollars)}). Top 5 customers = <b>{top5_pct:.1f}%</b> "
        f"({fmt_money(top5_dollars)}) of total revenue across {n_cust} active customers. "
        f"Losing any flagged account would create material revenue exposure."
    )
else:
    insight(
        f"Top 5 customers account for <b>{top5_pct:.1f}%</b> of revenue across {n_cust} "
        f"active accounts. No single customer exceeds the {CONCENTRATION_THRESHOLD}% concentration threshold.",
        neutral=True,
    )

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 6 — Customer Type Behavior ─────────────────────────────────────────
st.markdown('<div class="block-title">Customer Type Behavior</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">'
    'How OEMs, Distributors, Contract Manufacturers (CM), and EMS customers differ in '
    'order size, unit pricing, and reliability.'
    '</div>',
    unsafe_allow_html=True,
)

ctype = orders.groupby("customer_type").agg(
    total_rev=("total_line_value", "sum"),
    avg_order_value=("total_line_value", "mean"),
    avg_unit_price=("negotiated_unit_price", "mean"),
    n_orders=("order_id", "nunique"),
    cancel_rate=("order_status", lambda x: (x == "Cancelled").mean() * 100),
).reset_index().sort_values("total_rev", ascending=False)

# Display table
disp = ctype.copy()
disp["Total Revenue"] = disp["total_rev"].apply(fmt_money)
disp["Avg Order Value"] = disp["avg_order_value"].apply(fmt_money)
disp["Avg Unit Price"] = disp["avg_unit_price"].apply(lambda v: f"${v:.2f}")
disp["Orders"] = disp["n_orders"].apply(fmt_int)
disp["Cancellation %"] = disp["cancel_rate"].apply(lambda v: f"{v:.1f}%")
disp = disp[["customer_type", "Total Revenue", "Avg Order Value", "Avg Unit Price", "Orders", "Cancellation %"]]
disp.columns = ["Customer Type", "Total Revenue", "Avg Order Value", "Avg Unit Price", "Orders", "Cancellation %"]
st.dataframe(disp, use_container_width=True, hide_index=True)

# Insight — calibrated to whatever the data actually shows
top_type = ctype.iloc[0]
top_type_pct = top_type["total_rev"] / ctype["total_rev"].sum() * 100
highest_aov_type = ctype.loc[ctype["avg_order_value"].idxmax(), "customer_type"]
highest_aov_val = ctype["avg_order_value"].max()
lowest_aov_type = ctype.loc[ctype["avg_order_value"].idxmin(), "customer_type"]
lowest_aov_val = ctype["avg_order_value"].min()
insight(
    f"<strong>{top_type['customer_type']}</strong> drives <b>{top_type_pct:.1f}%</b> of revenue "
    f"({fmt_money(top_type['total_rev'])}). "
    f"<b>{highest_aov_type}</b> has the largest avg order value ({fmt_money(highest_aov_val)}), "
    f"while <b>{lowest_aov_type}</b> places the smallest orders on average "
    f"({fmt_money(lowest_aov_val)}). "
    f"Different customer types behave differently — pricing strategy and account management "
    f"should reflect that.",
    neutral=True,
)

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — PRICING COMPLIANCE & GOVERNANCE
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-kicker">Section 2</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Pricing Compliance & Governance</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-desc">'
    'Comparing actual prices paid against contracted prices — and surfacing the revenue '
    'with no contract on file to enforce against.'
    '</div>',
    unsafe_allow_html=True,
)


# ── Build the join: tier-aware most-recent active agreement per order ────────
#
# Decision rule (interview-defensible):
#   1. For each order, find all Active agreements for that customer + SKU where
#      the order quantity falls in [tier_min_qty, tier_max_qty].
#   2. Among those, take the most recently effective agreement → that's the
#      enforceable contracted price for this order.
#   3. If no tier matches (e.g., order quantity outside all defined tiers but
#      an agreement exists), fall back to the cheapest active tier as the
#      customer's most-favorable contracted price (conservative choice).
#   4. Orders with no active agreement at all are surfaced as "no contract".
#
# This is stricter than the README's "simplified" allowance (which lets you
# ignore tiers entirely). Using tier-aware matching prevents inflated discount
# claims where an order at a high-volume tier looks like a steep discount
# because it was being compared against the low-volume tier price.
active_all = agreements_raw[agreements_raw["status"] == "Active"].copy()


def find_tier_price(customer_id, sku, qty):
    """Return (contracted_price, agreement_id, eff, exp) for the right tier."""
    sub = active_all[(active_all["customer_id"] == customer_id) & (active_all["sku"] == sku)]
    if len(sub) == 0:
        return (None, None, pd.NaT, pd.NaT)
    # Tier match: qty falls in [tier_min, tier_max]
    tier_match = sub[(sub["tier_min_qty"] <= qty) & (sub["tier_max_qty"] >= qty)]
    if len(tier_match) > 0:
        # Most recently effective tier among matches
        pick = tier_match.sort_values("effective_date", ascending=False).iloc[0]
    else:
        # No tier matches this quantity → use cheapest active price for this
        # customer+SKU as a conservative reference (customer's best-case rate)
        pick = sub.sort_values("contracted_price", ascending=True).iloc[0]
    return (pick["contracted_price"], pick["agreement_id"], pick["effective_date"], pick["expiry_date"])


# Apply tier-aware matching to every order
match_results = orders.apply(
    lambda r: find_tier_price(r["customer_id"], r["sku"], r["quantity"]),
    axis=1, result_type="expand",
)
match_results.columns = ["contracted_price", "agreement_id", "agr_effective", "agr_expiry"]
joined = pd.concat([orders.reset_index(drop=True), match_results.reset_index(drop=True)], axis=1)

# Coerce dtypes — apply() returns object columns by default, which breaks
# downstream numeric comparisons (`<=`) and date math
joined["contracted_price"] = pd.to_numeric(joined["contracted_price"], errors="coerce")
joined["agr_effective"] = pd.to_datetime(joined["agr_effective"], errors="coerce")
joined["agr_expiry"] = pd.to_datetime(joined["agr_expiry"], errors="coerce")

joined["has_agreement"] = joined["agreement_id"].notna()
# Compliance comparison only meaningful where contract exists; NaN-safe via fillna
joined["compliant"] = (
    joined["has_agreement"]
    & (joined["negotiated_unit_price"] <= joined["contracted_price"].fillna(float("inf")))
)
joined["overage_per_unit"] = (joined["negotiated_unit_price"] - joined["contracted_price"]).clip(lower=0)
joined["overage_dollars"] = joined["overage_per_unit"] * joined["quantity"]
joined["discount_per_unit"] = (joined["contracted_price"] - joined["negotiated_unit_price"]).clip(lower=0)
joined["discount_dollars"] = joined["discount_per_unit"] * joined["quantity"]
joined["discount_pct"] = (
    (joined["contracted_price"] - joined["negotiated_unit_price"]) / joined["contracted_price"] * 100
)

matched = joined[joined["has_agreement"]].copy()
unmatched = joined[~joined["has_agreement"]].copy()

# Steep-discount threshold for deep-discount detection.
# >30% below the tier-appropriate contracted price is well beyond typical
# negotiation room and matches the README's "significantly below = unauthorized
# discounts" guidance.
STEEP_DISCOUNT_PCT = 30
steep = matched[matched["discount_pct"] > STEEP_DISCOUNT_PCT].copy()
margin_leak = steep["discount_dollars"].sum()


# ── BLOCK 1 — Three headline KPIs ────────────────────────────────────────────
compliance_rate = (matched["compliant"].mean() * 100) if len(matched) else 0.0
total_overage = matched["overage_dollars"].sum()
n_noncomp = int((~matched["compliant"]).sum())
coverage_pct = (len(matched) / len(joined) * 100) if len(joined) else 0
gap_pct = 100 - coverage_pct
gap_revenue = unmatched["total_line_value"].sum()

k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi_card(
        "Compliance Rate",
        f"{compliance_rate:.1f}%",
        f"on {fmt_int(len(matched))} matched orders ({n_noncomp} over contract)",
        alert=compliance_rate < 80,
    )
with k2:
    kpi_card(
        "Pricing Overage",
        fmt_money(total_overage),
        "customers charged above contracted price",
        alert=total_overage > 10000,
    )
with k3:
    kpi_card(
        "Deep Discount Exposure",
        fmt_money(margin_leak),
        f"{len(steep)} orders sold > {STEEP_DISCOUNT_PCT}% below tier-matched contract",
        alert=margin_leak > 50000,
    )
with k4:
    kpi_card(
        "Contract Coverage Gap",
        f"{gap_pct:.1f}%",
        f"{fmt_money(gap_revenue)} sold with no active agreement",
        alert=True,  # the punchline — always red
    )

insight(
    f"<strong>The compliance rate covers only the {coverage_pct:.1f}% of orders with an active agreement.</strong> "
    f"Using <b>tier-aware matching</b> (order quantity → applicable contract tier), the larger problem isn't "
    f"overcharging (<b>{fmt_money(total_overage)}</b>) — it's <b>{fmt_money(margin_leak)}</b> in deep discounts where "
    f"sales reps sold > {STEEP_DISCOUNT_PCT}% below the tier-appropriate contracted price. "
    f"Meanwhile <b>{fmt_money(gap_revenue)}</b> sits outside any contract at all."
)

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 2 — Coverage Funnel ────────────────────────────────────────────────
st.markdown('<div class="block-title">Order Coverage Funnel</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">From total orders → orders with an active agreement → compliant orders.</div>',
    unsafe_allow_html=True,
)

n_total = len(joined)
n_matched = len(matched)
n_compliant = int(matched["compliant"].sum())

fig_funnel = go.Figure(go.Funnel(
    y=["Total orders (filtered)", "With active agreement", "Compliant (paid ≤ contracted)"],
    x=[n_total, n_matched, n_compliant],
    textinfo="value+percent initial",
    marker=dict(color=[BAR_BLUE, "#5c6b7a", RED if compliance_rate < 80 else GREEN]),
    connector=dict(line=dict(color=RULE, width=1)),
))
fig_funnel.update_layout(
    height=260,
    margin=dict(l=10, r=10, t=10, b=10),
    paper_bgcolor=SURFACE,
    font=dict(family="-apple-system, sans-serif", color=INK, size=12),
)
st.plotly_chart(fig_funnel, use_container_width=True)

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 3 — Compliance Breakdown (toggle) ──────────────────────────────────
st.markdown('<div class="block-title">Compliance Breakdown</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Where compliance is weakest. Bars below 80% are flagged.</div>',
    unsafe_allow_html=True,
)

br_dim = st.radio(
    "Break compliance by",
    ["Region", "Customer Type"],
    horizontal=True,
    label_visibility="collapsed",
    key="compliance_breakdown",
)
br_col = {"Region": "region", "Customer Type": "customer_type"}[br_dim]

if len(matched) > 0:
    br = matched.groupby(br_col).agg(
        compliance=("compliant", lambda x: x.mean() * 100),
        n=("order_id", "count"),
        overage=("overage_dollars", "sum"),
    ).reset_index().sort_values("compliance", ascending=True)

    br_colors = [RED if c < 80 else BAR_BLUE for c in br["compliance"]]

    fig_br = go.Figure(go.Bar(
        x=br["compliance"],
        y=br[br_col],
        orientation="h",
        marker_color=br_colors,
        text=[f"{c:.1f}% ({fmt_int(n)} orders)" for c, n in zip(br["compliance"], br["n"])],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Compliance: %{x:.1f}%<extra></extra>",
    ))
    fig_br.add_vline(
        x=80, line_dash="dash", line_color=RED, line_width=1,
        annotation_text="80% threshold", annotation_position="top",
        annotation_font=dict(color=RED, size=10),
    )
    fig_br.update_layout(
        xaxis=dict(title="Compliance %", range=[0, 105]),
        yaxis=dict(title=""),
    )
    st.plotly_chart(style_chart(fig_br, height=max(220, 50 * len(br))), use_container_width=True)
else:
    st.info("No matched orders in the current filter.")

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 4 — Contract Violations (tabbed: Overage / Deep Discount) ──────────
st.markdown('<div class="block-title">Contract Violations — Both Directions</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">'
    'Two ways a contract can be violated: customers paying <em>above</em> the tier-matched contract '
    '(overage) or sales reps selling <em>far below</em> it (deep discount exposure). '
    'Both are computed against the tier-appropriate contracted price for each order quantity.'
    '</div>',
    unsafe_allow_html=True,
)

tab_overage, tab_leak = st.tabs([
    f"Overage — {fmt_money(total_overage)} (customers overcharged)",
    f"Deep Discount — {fmt_money(margin_leak)} (sold > {STEEP_DISCOUNT_PCT}% below tier price)",
])

with tab_overage:
    nc = matched[~matched["compliant"]].groupby("customer_name").agg(
        overage=("overage_dollars", "sum"),
        n_orders=("order_id", "count"),
    ).reset_index().sort_values("overage", ascending=False).head(8)

    if len(nc) > 0:
        nc = nc.iloc[::-1]  # reverse for top-at-top
        fig_nc = go.Figure(go.Bar(
            x=nc["overage"],
            y=nc["customer_name"],
            orientation="h",
            marker_color=RED,
            text=[f"{fmt_money(v)} ({fmt_int(n)} orders)" for v, n in zip(nc["overage"], nc["n_orders"])],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Overage: %{x:$,.0f}<extra></extra>",
        ))
        fig_nc.update_layout(
            xaxis=dict(title="Overage ($)"),
            yaxis=dict(title=""),
        )
        st.plotly_chart(style_chart(fig_nc, height=max(220, 40 * len(nc))), use_container_width=True)
        insight(
            f"<strong>{n_noncomp} matched orders charged customers above their contracted price</strong>, "
            f"totaling <b>{fmt_money(total_overage)}</b>. Small in absolute terms but a contractual "
            f"breach risk — customers can dispute these and demand refunds.",
            neutral=True,
        )
    else:
        st.success("No overage violations in the current filter.")

with tab_leak:
    if len(steep) > 0:
        leak_by_cust = steep.groupby("customer_name").agg(
            leak=("discount_dollars", "sum"),
            n_orders=("order_id", "count"),
            avg_discount=("discount_pct", "mean"),
        ).reset_index().sort_values("leak", ascending=False).head(8)
        leak_by_cust = leak_by_cust.iloc[::-1]

        fig_leak = go.Figure(go.Bar(
            x=leak_by_cust["leak"],
            y=leak_by_cust["customer_name"],
            orientation="h",
            marker_color=RED,
            text=[f"{fmt_money(v)} ({int(n)} orders, avg {d:.0f}% off)"
                  for v, n, d in zip(leak_by_cust["leak"], leak_by_cust["n_orders"], leak_by_cust["avg_discount"])],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Margin leak: %{x:$,.0f}<extra></extra>",
        ))
        fig_leak.update_layout(
            xaxis=dict(title="Margin Leakage ($)"),
            yaxis=dict(title=""),
        )
        st.plotly_chart(style_chart(fig_leak, height=max(220, 40 * len(leak_by_cust))), use_container_width=True)

        # Identify dominant customer
        top_leaker = leak_by_cust.iloc[-1]  # last after reverse = largest
        top_pct = top_leaker["leak"] / margin_leak * 100
        insight(
            f"<strong>{fmt_money(margin_leak)} in deep-discount exposure</strong> across "
            f"<b>{len(steep)} orders</b> sold more than {STEEP_DISCOUNT_PCT}% below the tier-matched contracted price. "
            f"<b>{top_leaker['customer_name']}</b> alone drives <b>{top_pct:.0f}%</b> of the exposure "
            f"({fmt_money(top_leaker['leak'])} across {int(top_leaker['n_orders'])} orders, "
            f"averaging {top_leaker['avg_discount']:.0f}% off the applicable contract tier). "
            f"This is the kind of unauthorized discount pattern the platform exists to catch."
        )
    else:
        st.success(f"No orders sold > {STEEP_DISCOUNT_PCT}% below contracted price in the current filter.")

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 5 — Pricing Discipline Failures ────────────────────────────────────
st.markdown('<div class="block-title">Pricing Discipline — Same Customer, Same SKU, Different Prices</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">Customer+SKU pairs ordered 3+ times where the unit price '
    'varied by more than 15% across orders. Signals inconsistent pricing by sales reps.</div>',
    unsafe_allow_html=True,
)

disc = orders.groupby(["customer_name", "sku"]).agg(
    n=("negotiated_unit_price", "count"),
    min_p=("negotiated_unit_price", "min"),
    max_p=("negotiated_unit_price", "max"),
    revenue=("total_line_value", "sum"),
).reset_index()
disc = disc[disc["n"] >= 3].copy()
disc["swing_pct"] = ((disc["max_p"] - disc["min_p"]) / disc["min_p"] * 100).round(1)
disc = disc[disc["swing_pct"] > 15].sort_values("swing_pct", ascending=False)

if len(disc) > 0:
    disc_disp = disc.copy()
    disc_disp["Min Price"] = disc_disp["min_p"].apply(lambda v: f"${v:.2f}")
    disc_disp["Max Price"] = disc_disp["max_p"].apply(lambda v: f"${v:.2f}")
    disc_disp["Price Swing"] = disc_disp["swing_pct"].apply(lambda v: f"{v:.1f}%")
    disc_disp["Revenue"] = disc_disp["revenue"].apply(fmt_money)
    disc_disp = disc_disp[["customer_name", "sku", "n", "Min Price", "Max Price", "Price Swing", "Revenue"]]
    disc_disp.columns = ["Customer", "SKU", "Orders", "Min Price", "Max Price", "Price Swing", "Revenue"]
    st.dataframe(disc_disp, use_container_width=True, hide_index=True)

    worst = disc.iloc[0]
    repeat_cust = disc["customer_name"].value_counts()
    repeat_text = ""
    if (repeat_cust >= 2).any():
        top_repeat = repeat_cust.idxmax()
        top_n = repeat_cust.max()
        repeat_text = f" <b>{top_repeat}</b> appears <b>{top_n}×</b> in this list — a pattern, not a one-off."

    insight(
        f"<strong>{len(disc)} customer+SKU pairs show >15% price swings across 3+ orders.</strong> "
        f"Worst case: <b>{worst['customer_name']}</b> paid "
        f"<b>${worst['min_p']:.2f} to ${worst['max_p']:.2f}</b> for "
        f"<b>{worst['sku']}</b> ({worst['swing_pct']:.1f}% swing across {int(worst['n'])} orders).{repeat_text}"
    )
else:
    st.info("No customer+SKU pairs with significant price variance in the current filter.")

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 6 — Uncontracted SKU Exposure ──────────────────────────────────────
st.markdown('<div class="block-title">Uncontracted SKU Exposure</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="block-sub">SKUs sold without any pricing agreement on file, ranked by revenue. '
    'These have no contracted price to enforce against.</div>',
    unsafe_allow_html=True,
)

# Any SKU in agreements at all (not just active)
sku_in_agreements = set(agreements_raw["sku"].unique())
sku_in_orders = orders["sku"].unique()
uncontracted_skus = [s for s in sku_in_orders if s not in sku_in_agreements]

unc = orders[orders["sku"].isin(uncontracted_skus)].groupby(["sku", "product_family"]).agg(
    revenue=("total_line_value", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique"),
).reset_index().sort_values("revenue", ascending=False)

unc_total_rev = unc["revenue"].sum()
unc_pct = (unc_total_rev / orders["total_line_value"].sum() * 100) if len(orders) else 0

if len(unc) > 0:
    unc_disp = unc.copy()
    unc_disp["Revenue"] = unc_disp["revenue"].apply(fmt_money)
    unc_disp["Orders"] = unc_disp["orders"].apply(fmt_int)
    unc_disp["Customers"] = unc_disp["customers"].apply(fmt_int)
    unc_disp = unc_disp[["sku", "product_family", "Revenue", "Orders", "Customers"]]
    unc_disp.columns = ["SKU", "Product Family", "Revenue", "Orders", "Customers"]
    st.dataframe(unc_disp, use_container_width=True, hide_index=True, height=300)

    insight(
        f"<strong>{len(unc)} SKUs have never had an agreement written</strong>, "
        f"representing <b>{fmt_money(unc_total_rev)} ({unc_pct:.1f}%)</b> of filtered revenue. "
        f"These need contracts to bring under pricing governance."
    )
else:
    st.success("All SKUs in the current filter have at least one agreement on file.")

st.markdown('<hr class="rule">', unsafe_allow_html=True)


# ── BLOCK 7 — Invoice Reconciliation (expandable) ────────────────────────────
mm = orders[orders["calc_mismatch"]].copy()
n_mm = len(mm)

with st.expander(f"⚑ Invoice Reconciliation Flags — {n_mm} rows where qty × price ≠ invoice total"):
    if n_mm > 0:
        mm["invoice_minus_expected"] = mm["total_line_value"] - mm["calc_expected"]
        net_diff = mm["invoice_minus_expected"].sum()
        n_under = (mm["invoice_minus_expected"] < 0).sum()
        n_over = (mm["invoice_minus_expected"] > 0).sum()

        st.markdown(
            f"<div style='font-size:0.88rem; color:{INK}; line-height:1.6;'>"
            f"<b>{n_mm}</b> order lines have a mismatch between <code>quantity × negotiated_unit_price</code> "
            f"and <code>total_line_value</code>.<br>"
            f"• <b>{n_under}</b> invoices undercharged (invoice &lt; line math) — possible margin leakage<br>"
            f"• <b>{n_over}</b> invoices overcharged (invoice &gt; line math)<br>"
            f"• <b>Net difference: {fmt_money(net_diff)}</b><br><br>"
            f"<i>Treatment: we keep these rows and use <code>total_line_value</code> as the revenue source of truth "
            f"(it reflects the actual invoice). Flagged here for finance review.</i>"
            f"</div>",
            unsafe_allow_html=True,
        )

        mm_disp = mm[["order_id", "customer_name", "sku", "quantity", "negotiated_unit_price",
                      "calc_expected", "total_line_value", "invoice_minus_expected"]].copy()
        mm_disp.columns = ["Order ID", "Customer", "SKU", "Qty", "Unit Price",
                           "Line Math", "Invoice", "Δ (Invoice − Math)"]
        st.dataframe(mm_disp, use_container_width=True, hide_index=True, height=240)
    else:
        st.success("No invoice mismatches in the current filter.")
