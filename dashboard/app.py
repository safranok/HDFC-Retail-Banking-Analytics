import base64
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# -----------------------------------------------------------------------------
# Page Config & Paths
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="HDFC Bank | Products Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT_DIR = Path(__file__).resolve().parent.parent
LOGO_LIGHT_PATH = Path(__file__).resolve().parent / "assets" / "hdfc_logo_light.svg"

HDFC_NAVY = "#004C8F"
HDFC_DARK = "#0F172A"
HDFC_RED = "#E11D48"
PALETTE = [
    "#004C8F",
    "#0EA5E9",
    "#0D9488",
    "#6366F1",
    "#F59E0B",
    "#E11D48",
    "#8B5CF6",
    "#10B981",
    "#64748B",
]


def get_db_path() -> Path:
    """Locate the HDFC SQLite database (full local DB or lightweight deploy DB)."""
    candidates = [
        ROOT_DIR / "data" / "raw" / "hdfc.db",
        ROOT_DIR / "Materials" / "hdfc.db",
        Path(__file__).resolve().parent / "data" / "hdfc_products.db",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "Could not find hdfc.db or dashboard/data/hdfc_products.db."
    )


def get_logo_data_uri() -> str:
    """Return base64 SVG data URI for the light-surface HDFC Bank logo."""
    svg_bytes = LOGO_LIGHT_PATH.read_bytes()
    b64 = base64.b64encode(svg_bytes).decode("utf-8")
    return f"data:image/svg+xml;base64,{b64}"


def inject_executive_theme() -> None:
    """Inject a clean, modern light executive banking theme."""
    bg_svg = """
    <svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
      <defs>
        <pattern id="subtle-dots" width="24" height="24" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1" fill="rgba(0, 76, 143, 0.06)"/>
        </pattern>
      </defs>
      <rect width="240" height="240" fill="url(#subtle-dots)"/>
    </svg>
    """.strip()
    bg_b64 = base64.b64encode(bg_svg.encode("utf-8")).decode("utf-8")

    st.markdown(
        f"""
        <style>
        /* Clean Light Financial Canvas + Subtle HDFC Dot-Grid & Ambient Wash */
        .stApp {{
            background:
                radial-gradient(circle at 88% 6%, rgba(237, 35, 42, 0.05) 0%, transparent 32%),
                radial-gradient(circle at 12% 10%, rgba(0, 76, 143, 0.07) 0%, transparent 38%),
                url("data:image/svg+xml;base64,{bg_b64}"),
                #F4F6FA;
            color: #0F172A;
            font-family: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
        }}

        /* Hide default Streamlit chrome clutter */
        header[data-testid="stHeader"] {{
            background: transparent;
        }}

        /* Crisp Light Sidebar */
        section[data-testid="stSidebar"] {{
            background: #FFFFFF;
            border-right: 1px solid #E2E8F0;
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span {{
            color: #1E293B !important;
        }}

        /* Executive Top Header Card */
        .hdfc-header {{
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #004C8F;
            border-radius: 14px;
            padding: 18px 24px;
            margin-bottom: 18px;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
            position: relative;
            overflow: hidden;
        }}
        .hdfc-header::after {{
            content: "";
            position: absolute;
            top: -4px;
            right: 0;
            width: 140px;
            height: 4px;
            background: #ED232A;
        }}
        .hdfc-title {{
            font-size: 1.35rem;
            font-weight: 700;
            color: #0F172A;
            letter-spacing: -0.02em;
            margin: 0;
        }}
        .hdfc-subtitle {{
            font-size: 0.85rem;
            color: #64748B;
            margin-top: 4px;
        }}
        .hdfc-pill {{
            display: inline-block;
            background: #EFF6FF;
            color: #004C8F;
            border: 1px solid #BFDBFE;
            border-radius: 999px;
            padding: 4px 12px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-left: 6px;
        }}
        .hdfc-pill.red {{
            background: #FFF1F2;
            color: #BE123C;
            border-color: #FECDD3;
        }}

        /* Minimalist KPI Cards */
        .kpi-card {{
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #004C8F;
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-1px);
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.07);
        }}
        .kpi-card.accent-red {{
            border-left-color: #ED232A;
        }}
        .kpi-label {{
            font-size: 0.73rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748B;
            margin-bottom: 6px;
        }}
        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
            line-height: 1.15;
        }}
        .kpi-sub {{
            font-size: 0.76rem;
            color: #64748B;
            margin-top: 5px;
        }}

        /* Chart Card Containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: #FFFFFF;
            border: 1px solid #E2E8F0 !important;
            border-radius: 14px !important;
            padding: 16px 20px 10px 20px !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] h3 {{
            font-size: 1.02rem !important;
            font-weight: 700 !important;
            color: #0F172A !important;
            letter-spacing: -0.01em;
            margin-bottom: 6px !important;
        }}

        /* Tab Bar Styling */
        div[data-baseweb="tab-list"] {{
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 4px 8px;
            gap: 8px;
            margin-bottom: 14px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }}
        button[data-baseweb="tab"] {{
            font-weight: 600 !important;
            color: #475569 !important;
            border-radius: 8px !important;
            padding: 8px 16px !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            background: #EFF6FF !important;
            color: #004C8F !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Data Loading (Aligned with sql/02_total_balance.sql, 03, 04_holdings.sql)
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading HDFC Banking data...")
def load_data():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)

    customers_q = """
        SELECT
            c.customer_id,
            c.join_date,
            c.city,
            c.state,
            c.age_band,
            c.gender,
            c.segment,
            c.income_band,
            c.num_products,
            c.ab_group,
            COALESCE(c.is_churned, 0) AS is_churned,
            c.churn_date,
            COALESCE(a.n_accounts, 0) AS n_accounts,
            COALESCE(a.total_balance_inr, 0) AS total_balance_inr
        FROM customers c
        LEFT JOIN (
            SELECT
                customer_id,
                COUNT(*) AS n_accounts,
                SUM(balance_inr) AS total_balance_inr
            FROM accounts
            GROUP BY customer_id
        ) a ON a.customer_id = c.customer_id
    """
    customers = pd.read_sql_query(customers_q, conn)

    products_q = """
        SELECT
            p.holding_id,
            p.customer_id,
            p.product,
            p.start_date,
            p.status,
            CASE
                WHEN COALESCE(c.is_churned, 0) = 1 AND p.start_date > c.churn_date THEN 1
                ELSE 0
            END AS after_churn,
            CASE
                WHEN p.product IN ('Home Loan', 'Personal Loan', 'Auto Loan') THEN 1
                ELSE 0
            END AS is_loan_row
        FROM products p
        JOIN customers c ON c.customer_id = p.customer_id
    """
    products = pd.read_sql_query(products_q, conn)

    loans_q = """
        SELECT
            l.*,
            CASE
                WHEN COALESCE(c.is_churned, 0) = 1 AND l.disbursal_date > c.churn_date THEN 1
                ELSE 0
            END AS after_churn,
            c.segment,
            c.income_band,
            c.city
        FROM loans l
        JOIN customers c ON c.customer_id = l.customer_id
    """
    loans = pd.read_sql_query(loans_q, conn)
    conn.close()

    products["start_date"] = pd.to_datetime(products["start_date"])
    loans["disbursal_date"] = pd.to_datetime(loans["disbursal_date"])

    holdings = products.merge(
        customers[
            [
                "customer_id",
                "city",
                "state",
                "age_band",
                "gender",
                "segment",
                "income_band",
                "is_churned",
                "total_balance_inr",
                "num_products",
            ]
        ],
        on="customer_id",
        how="left",
    )
    return customers, holdings, loans


def style_fig(fig: go.Figure, height: int = 350) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=24, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Inter, Segoe UI, Arial, sans-serif",
            color="#334155",
            size=12,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.8)",
        ),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0", tickfont=dict(color="#475569"))
    fig.update_yaxes(gridcolor="#F1F5F9", linecolor="#E2E8F0", tickfont=dict(color="#475569"))
    return fig


# -----------------------------------------------------------------------------
# Main App
# -----------------------------------------------------------------------------
inject_executive_theme()
customers_df, holdings_df, loans_df = load_data()

# Sidebar: Logo & Global Controls
with st.sidebar:
    st.markdown(
        f'<div style="padding: 4px 0 10px 0;">'
        f'<img src="{get_logo_data_uri()}" style="width: 100%; max-width: 230px;" alt="HDFC Bank Logo"/>'
        f"</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("**Global Data Scope**")
    holding_scope = st.radio(
        "SQL Cleaning Rule (`sql/04_holdings.sql`)",
        options=[
            "Clean Holdings (v_holdings: excludes loan rows)",
            "All Raw Products (75,423 rows)",
        ],
        index=0,
        help="v_holdings excludes Home Loan, Personal Loan, and Auto Loan because loans live in the loans table.",
    )
    exclude_after_churn = st.checkbox(
        "Exclude after_churn anomalies",
        value=False,
        help="Filter out product holdings whose start_date is after the customer's churn_date.",
    )

    min_date = holdings_df["start_date"].min().date()
    max_date = holdings_df["start_date"].max().date()
    date_range = st.date_input(
        "Product Start Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    st.markdown("---")
    st.caption(
        "Synthetic classroom dataset (`hdfc.db`). Views aligned with `sql/02_total_balance.sql`, `sql/03_loans_after_churn.sql`, and `sql/04_holdings.sql`."
    )

# Apply global filters
filtered_holdings = holdings_df.copy()
if holding_scope.startswith("Clean Holdings"):
    filtered_holdings = filtered_holdings[filtered_holdings["is_loan_row"] == 0]
if exclude_after_churn:
    filtered_holdings = filtered_holdings[filtered_holdings["after_churn"] == 0]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered_holdings = filtered_holdings[
        (filtered_holdings["start_date"] >= start_d)
        & (filtered_holdings["start_date"] <= end_d)
    ]

# Top Header
st.markdown(
    f"""
    <div class="hdfc-header">
        <div style="display:flex; align-items:center; gap:18px;">
            <img src="{get_logo_data_uri()}" style="height:52px;" alt="HDFC Bank Logo"/>
        </div>
        <div style="text-align:right;">
            <div class="hdfc-title">Products Portfolio &amp; Adoption Dashboard</div>
            <div class="hdfc-subtitle">
                <span class="hdfc-pill">28,000 Customers</span>
                <span class="hdfc-pill">{len(filtered_holdings):,} Holdings</span>
                <span class="hdfc-pill red">Synthetic Data</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["📊 Products Analytics", "🗂️ Data Explorer"])

with tab1:
    # KPI Row
    total_holdings = len(filtered_holdings)
    unique_cust = filtered_holdings["customer_id"].nunique()
    avg_products_per_cust = total_holdings / unique_cust if unique_cust else 0.0
    cust_churn_rate = (
        filtered_holdings.drop_duplicates("customer_id")["is_churned"].mean() * 100
        if unique_cust
        else 0.0
    )
    after_churn_count = int(filtered_holdings["after_churn"].sum())

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Product Holdings</div>
            <div class="kpi-value">{total_holdings:,}</div>
            <div class="kpi-sub">{filtered_holdings['product'].nunique()} active product lines</div>
        </div>""",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Customers Covered</div>
            <div class="kpi-value">{unique_cust:,}</div>
            <div class="kpi-sub">of {len(customers_df):,} total customers</div>
        </div>""",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Avg Holdings / Customer</div>
            <div class="kpi-value">{avg_products_per_cust:.2f}</div>
            <div class="kpi-sub">Cross-sell depth</div>
        </div>""",
        unsafe_allow_html=True,
    )
    k4.markdown(
        f"""<div class="kpi-card accent-red">
            <div class="kpi-label">Customer Churn Rate</div>
            <div class="kpi-value">{cust_churn_rate:.1f}%</div>
            <div class="kpi-sub">Among filtered holders</div>
        </div>""",
        unsafe_allow_html=True,
    )
    k5.markdown(
        f"""<div class="kpi-card accent-red">
            <div class="kpi-label">After-Churn Flags</div>
            <div class="kpi-value">{after_churn_count:,}</div>
            <div class="kpi-sub">start_date &gt; churn_date</div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------------
    # Row 1: Chart 1 (Product Distribution) & Chart 2 (Demographic Adoption)
    # -----------------------------------------------------------------------------
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("1. Product Holdings Distribution")
            c1_f1, c1_f2 = st.columns([2, 1])
            seg_options = ["All Segments"] + sorted(customers_df["segment"].unique().tolist())
            c1_segment = c1_f1.selectbox("Filter by Segment", seg_options, key="c1_seg")
            c1_sort = c1_f2.selectbox("Order", ["Highest First", "Lowest First"], key="c1_sort")

            df_c1 = filtered_holdings
            if c1_segment != "All Segments":
                df_c1 = df_c1[df_c1["segment"] == c1_segment]

            prod_counts = (
                df_c1.groupby("product", as_index=False)
                .agg(holdings=("holding_id", "count"), customers=("customer_id", "nunique"))
                .sort_values("holdings", ascending=(c1_sort == "Lowest First"))
            )
            fig1 = px.bar(
                prod_counts,
                x="holdings",
                y="product",
                orientation="h",
                text="holdings",
                color="product",
                color_discrete_sequence=PALETTE,
                hover_data={"customers": ":,", "holdings": ":,"},
            )
            fig1.update_traces(texttemplate="%{text:,}", textposition="outside", showlegend=False)
            fig1.update_layout(yaxis_title="", xaxis_title="Number of Holdings")
            st.plotly_chart(style_fig(fig1), width="stretch")

    with col2:
        with st.container(border=True):
            st.subheader("2. Product Adoption by Demographics")
            c2_f1, c2_f2 = st.columns(2)
            c2_dim = c2_f1.selectbox(
                "Group By",
                ["income_band", "age_band", "gender"],
                format_func=lambda x: {"income_band": "Income Band", "age_band": "Age Band", "gender": "Gender"}[x],
                key="c2_dim",
            )
            all_prods = sorted(filtered_holdings["product"].unique().tolist())
            c2_prods = c2_f2.multiselect(
                "Filter Products",
                options=all_prods,
                default=all_prods[:4] if len(all_prods) >= 4 else all_prods,
                key="c2_prods",
            )

            df_c2 = filtered_holdings[filtered_holdings["product"].isin(c2_prods)] if c2_prods else filtered_holdings
            demo_counts = (
                df_c2.groupby([c2_dim, "product"], as_index=False)["holding_id"]
                .count()
                .rename(columns={"holding_id": "holdings"})
            )
            fig2 = px.treemap(
                demo_counts,
                path=[c2_dim, "product"],
                values="holdings",
                color="product",
                color_discrete_sequence=PALETTE,
            )
            fig2.update_traces(textinfo="label+value+percent parent")
            st.plotly_chart(style_fig(fig2), width="stretch")

    # -----------------------------------------------------------------------------
    # Row 2: Chart 3 (Monthly/Quarterly Trend) & Chart 4 (Churn vs Balance by Product)
    # -----------------------------------------------------------------------------
    col3, col4 = st.columns(2)

    with col3:
        with st.container(border=True):
            st.subheader("3. Product Onboarding Trend Over Time")
            c3_f1, c3_f2 = st.columns([2, 1])
            c3_prods = c3_f1.multiselect(
                "Select Products to Compare",
                options=all_prods,
                default=all_prods[:3] if len(all_prods) >= 3 else all_prods,
                key="c3_prods",
            )
            c3_freq = c3_f2.selectbox("Granularity", ["Month", "Quarter", "Year"], key="c3_freq")

            df_c3 = filtered_holdings[filtered_holdings["product"].isin(c3_prods)] if c3_prods else filtered_holdings
            freq_map = {"Month": "ME", "Quarter": "QE", "Year": "YE"}
            trend_df = (
                df_c3.set_index("start_date")
                .groupby("product")
                .resample(freq_map[c3_freq])["holding_id"]
                .count()
                .reset_index()
                .rename(columns={"holding_id": "new_holdings"})
            )
            fig3 = px.line(
                trend_df,
                x="start_date",
                y="new_holdings",
                color="product",
                markers=True,
                color_discrete_sequence=PALETTE,
            )
            fig3.update_layout(xaxis_title="Start Date", yaxis_title="New Holdings", legend_title="")
            st.plotly_chart(style_fig(fig3), width="stretch")

    with col4:
        with st.container(border=True):
            st.subheader("4. Churn Rate & Avg Balance by Product")
            c4_f1, c4_f2 = st.columns(2)
            top_cities = ["All Cities"] + (
                customers_df["city"].value_counts().head(12).index.tolist()
            )
            c4_city = c4_f1.selectbox("Filter by City", top_cities, key="c4_city")
            c4_labels = c4_f2.selectbox(
                "Point Labels",
                ["Show Product Names", "Hide Labels"],
                key="c4_labels",
            )

            df_c4 = filtered_holdings
            if c4_city != "All Cities":
                df_c4 = df_c4[df_c4["city"] == c4_city]

            prod_perf = (
                df_c4.groupby("product", as_index=False)
                .agg(
                    churn_rate=("is_churned", lambda s: s.mean() * 100),
                    avg_balance=("total_balance_inr", "mean"),
                    holders=("customer_id", "nunique"),
                )
                .sort_values("churn_rate", ascending=False)
            )
            fig4 = px.scatter(
                prod_perf,
                x="avg_balance",
                y="churn_rate",
                size="holders",
                color="product",
                text="product" if c4_labels == "Show Product Names" else None,
                size_max=46,
                color_discrete_sequence=PALETTE,
                hover_data={"holders": ":,", "churn_rate": ":.2f", "avg_balance": ":,.0f"},
            )
            if c4_labels == "Show Product Names":
                fig4.update_traces(textposition="top center")
            fig4.update_layout(
                xaxis_title="Avg Customer Balance (INR)",
                yaxis_title="Customer Churn Rate (%)",
                showlegend=False,
            )
            st.plotly_chart(style_fig(fig4), width="stretch")

    # -----------------------------------------------------------------------------
    # Row 3: Chart 5 (Cross-Sell / Co-occurrence) & Chart 6 (Loans & Data Quality)
    # -----------------------------------------------------------------------------
    col5, col6 = st.columns(2)

    with col5:
        with st.container(border=True):
            st.subheader("5. Product Cross-Sell & Co-Occurrence")
            c5_f1, c5_f2 = st.columns(2)
            c5_seg = c5_f1.selectbox("Customer Segment", seg_options, key="c5_seg")
            c5_inc = c5_f2.selectbox(
                "Income Band",
                ["All Income Bands"] + sorted(customers_df["income_band"].unique().tolist()),
                key="c5_inc",
            )

            df_c5 = filtered_holdings
            if c5_seg != "All Segments":
                df_c5 = df_c5[df_c5["segment"] == c5_seg]
            if c5_inc != "All Income Bands":
                df_c5 = df_c5[df_c5["income_band"] == c5_inc]

            if not df_c5.empty:
                mat = pd.crosstab(df_c5["customer_id"], df_c5["product"]).clip(upper=1)
                co_occ = mat.T.dot(mat)
                fig5 = px.imshow(
                    co_occ,
                    text_auto=True,
                    color_continuous_scale=["#F8FAFC", "#93C5FD", "#004C8F"],
                    aspect="auto",
                )
                fig5.update_layout(xaxis_title="", yaxis_title="")
                st.plotly_chart(style_fig(fig5, height=370), width="stretch")
            else:
                st.info("No holdings match the selected segment and income band.")

    with col6:
        with st.container(border=True):
            st.subheader("6. Loan Products & Data Quality Flags")
            c6_f1, c6_f2 = st.columns(2)
            c6_view = c6_f1.selectbox(
                "Analysis View",
                ["Loan Portfolio (loans table)", "After-Churn Anomalies (products)"],
                key="c6_view",
            )
            loan_types = ["All Loan Types"] + sorted(loans_df["loan_type"].unique().tolist())
            c6_loan = c6_f2.selectbox(
                "Filter Loan Type (for Loan Portfolio)",
                loan_types,
                key="c6_loan",
            )

            if c6_view.startswith("Loan Portfolio"):
                df_c6 = loans_df if c6_loan == "All Loan Types" else loans_df[loans_df["loan_type"] == c6_loan]
                loan_summary = (
                    df_c6.groupby("loan_type", as_index=False)
                    .agg(
                        loans=("loan_id", "count"),
                        avg_principal=("principal_inr", "mean"),
                        default_rate=("default_flag", lambda s: s.mean() * 100),
                    )
                    .sort_values("loans", ascending=False)
                )
                fig6 = px.pie(
                    loan_summary,
                    names="loan_type",
                    values="loans",
                    hole=0.48,
                    color_discrete_sequence=PALETTE,
                    hover_data={"avg_principal": ":,.0f", "default_rate": ":.2f"},
                )
                fig6.update_traces(textposition="inside", textinfo="percent+label")
                st.plotly_chart(style_fig(fig6, height=370), width="stretch")
            else:
                anom = (
                    holdings_df[holdings_df["after_churn"] == 1]
                    .groupby("product", as_index=False)["holding_id"]
                    .count()
                    .rename(columns={"holding_id": "after_churn_rows"})
                    .sort_values("after_churn_rows", ascending=False)
                )
                fig6 = px.pie(
                    anom,
                    names="product",
                    values="after_churn_rows",
                    hole=0.48,
                    color_discrete_sequence=PALETTE,
                )
                fig6.update_traces(textposition="inside", textinfo="percent+value")
                st.plotly_chart(style_fig(fig6, height=370), width="stretch")

with tab2:
    with st.container(border=True):
        st.subheader("Project Data Explorer")
        d_f1, d_f2, d_f3, d_f4 = st.columns([2, 1.5, 1.5, 1])
        dataset_choice = d_f1.selectbox(
            "Select Dataset",
            [
                "Product Holdings (Filtered)",
                "Customers (v_customers)",
                "Loans Portfolio (v_loans)",
                "All Raw Products",
            ],
            key="data_choice",
        )

        if dataset_choice == "Product Holdings (Filtered)":
            explore_df = filtered_holdings.copy()
        elif dataset_choice == "Customers (v_customers)":
            explore_df = customers_df.copy()
        elif dataset_choice == "Loans Portfolio (v_loans)":
            explore_df = loans_df.copy()
        else:
            explore_df = holdings_df.copy()

        seg_vals = ["All"] + sorted(explore_df["segment"].dropna().unique().tolist()) if "segment" in explore_df.columns else ["All"]
        d_seg = d_f2.selectbox("Segment", seg_vals, key="data_seg")
        if d_seg != "All" and "segment" in explore_df.columns:
            explore_df = explore_df[explore_df["segment"] == d_seg]

        city_vals = ["All"] + sorted(explore_df["city"].dropna().unique().tolist()) if "city" in explore_df.columns else ["All"]
        d_city = d_f3.selectbox("City", city_vals, key="data_city")
        if d_city != "All" and "city" in explore_df.columns:
            explore_df = explore_df[explore_df["city"] == d_city]

        row_limit = d_f4.selectbox("Rows to Show", [100, 500, 1000, 5000], index=1, key="data_rows")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Matching Rows", f"{len(explore_df):,}")
        m2.metric("Columns", f"{explore_df.shape[1]}")
        m3.metric(
            "Unique Customers",
            f"{explore_df['customer_id'].nunique():,}" if "customer_id" in explore_df.columns else "—",
        )
        m4.metric("Missing Cells", f"{int(explore_df.isna().sum().sum()):,}")

        st.dataframe(explore_df.head(row_limit), width="stretch", height=460)

        csv_bytes = explore_df.head(row_limit).to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"Download {min(len(explore_df), row_limit):,} rows as CSV",
            data=csv_bytes,
            file_name=f"hdfc_{dataset_choice.lower().split(' ')[0]}_export.csv",
            mime="text/csv",
        )
