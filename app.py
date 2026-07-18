# import numpy as np
# import pandas as pd
# import plotly.express as px
# import plotly.graph_objects as go
# import streamlit as st

# # ---------------------------------------------------------
# # Page Config (must be the first Streamlit call)
# # ---------------------------------------------------------
# st.set_page_config(
#     page_title="World Population Dashboard",
#     page_icon="🌍",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# # ---------------------------------------------------------
# # Custom CSS for a more polished, interactive-feeling UI
# # ---------------------------------------------------------
# st.markdown("""
#     <style>
#         .main { background-color: #0e1117; }
#         div[data-testid="stMetric"] {
#             background: linear-gradient(135deg, #1f2937, #111827);
#             border: 1px solid #2d3748;
#             border-radius: 12px;
#             padding: 15px 10px;
#             box-shadow: 0 4px 10px rgba(0,0,0,0.3);
#             transition: transform 0.2s ease;
#         }
#         div[data-testid="stMetric"]:hover {
#             transform: translateY(-3px);
#             border-color: #3b82f6;
#         }
#         div[data-testid="stMetricValue"] { color: #60a5fa; }
#         h1, h2, h3 { color: #e5e7eb; }
#         .stTabs [data-baseweb="tab-list"] { gap: 8px; }
#         .stTabs [data-baseweb="tab"] {
#             border-radius: 8px 8px 0 0;
#             padding: 8px 16px;
#             background-color: #1f2937;
#         }
#         .stTabs [aria-selected="true"] {
#             background-color: #3b82f6 !important;
#             color: white !important;
#         }
          
#     </style>
# """, unsafe_allow_html=True)

# PLOTLY_TEMPLATE = "plotly_dark"

# # ---------------------------------------------------------
# # Data Load + Clean
# # ---------------------------------------------------------
# DATA_PATH = "population_by_country_2020.csv"


# @st.cache_data
# def load_data(path):
#     df = pd.read_csv(path, encoding="latin1")

#     # Fix mojibake column names caused by the encoding
#     df.rename(columns={
#         "Density (P/KmÂ²)": "Density (P/Km²)",
#         "Land Area (KmÂ²)": "Land Area (Km²)"
#     }, inplace=True)

#     # Clean percentage columns (strip "%" and convert to float)
#     for col in ["Yearly Change", "Urban Pop %", "World Share"]:
#         if col in df.columns:
#             df[col] = pd.to_numeric(
#                 df[col].astype(str).str.replace("%", "", regex=False),
#                 errors="coerce"
#             )

#     # Convert numeric columns
#     for col in ["Fert. Rate", "Med. Age", "Migrants (net)", "Population (2020)",
#                 "Density (P/Km²)", "Land Area (Km²)"]:
#         if col in df.columns:
#             df[col] = pd.to_numeric(df[col], errors="coerce")

#     # Fill missing values
#     if "Med. Age" in df.columns:
#         df["Med. Age"] = df["Med. Age"].fillna(df["Med. Age"].median())
#     if "Migrants (net)" in df.columns:
#         df["Migrants (net)"] = df["Migrants (net)"].fillna(0)

#     # Feature engineering
#     df["Density Label"] = np.where(
#         df["Density (P/Km²)"] > 500, "High Density", "Low Density"
#     )

#     df["Density Category"] = pd.cut(
#         df["Density (P/Km²)"],
#         bins=[0, 100, 300, 1000, float("inf")],
#         labels=["Low", "Medium", "High", "Very High"]
#     )

#     df["Log Population"] = np.log(df["Population (2020)"].replace(0, np.nan))

#     return df


# df = load_data(DATA_PATH)

# country_col = "Country (or dependency)"

# # ---------------------------------------------------------
# # Sidebar Filters
# # ---------------------------------------------------------
# st.sidebar.header("🔍 Filters")

# countries = sorted(df[country_col].dropna().unique().tolist())
# selected_countries = st.sidebar.multiselect(
#     "Country", options=countries, default=countries
# )

# density_categories = df["Density Category"].cat.categories.tolist()
# selected_density = st.sidebar.multiselect(
#     "Density Category", options=density_categories, default=density_categories
# )

# min_pop = int(df["Population (2020)"].min())
# max_pop = int(df["Population (2020)"].max())
# pop_range = st.sidebar.slider(
#     "Population Range", min_value=min_pop, max_value=max_pop,
#     value=(min_pop, max_pop)
# )

# top_n = st.sidebar.slider("Top N Countries (charts)", min_value=5, max_value=25, value=10)

# # Apply filters
# mask = (
#     df[country_col].isin(selected_countries) &
#     df["Density Category"].isin(selected_density) &
#     df["Population (2020)"].between(pop_range[0], pop_range[1])
# )
# filtered = df[mask].copy()

# # ---------------------------------------------------------
# # Title
# # ---------------------------------------------------------
# st.title("🌍 World Population Dashboard")
# st.markdown("Interactive view of global population, density, fertility and migration trends (2020). "
#             "Hover over any chart for details, scroll to zoom, and drag to pan.")

# # ---------------------------------------------------------
# # KPI Cards (top metrics row)
# # ---------------------------------------------------------
# total_population = filtered["Population (2020)"].sum()
# total_countries = filtered[country_col].nunique()
# avg_fert_rate = filtered["Fert. Rate"].mean()
# avg_med_age = filtered["Med. Age"].mean()

# col1, col2, col3, col4 = st.columns(4)
# col1.metric("Total Population", f"{total_population:,.0f}")
# col2.metric("Countries", f"{total_countries:,}")
# col3.metric("Avg Fertility Rate", f"{avg_fert_rate:,.2f}")
# col4.metric("Avg Median Age", f"{avg_med_age:,.1f}")

# st.markdown("---")

# # ---------------------------------------------------------
# # Tabs for organized, interactive navigation
# # ---------------------------------------------------------
# tab1, tab2, tab3, tab4 = st.tabs(
#     ["📊 Overview", "🏙️ Density & Fertility", "🔗 Correlations", "✈️ Migration & Extremes"]
# )

# # ---------------- TAB 1: Overview ----------------
# with tab1:
#     row1_col1, row1_col2 = st.columns(2)

#     with row1_col1:
#         st.subheader("Population Distribution")
#         fig = px.histogram(
#             filtered, x="Population (2020)", nbins=30,
#             template=PLOTLY_TEMPLATE, color_discrete_sequence=["#60a5fa"],
#             marginal="box", hover_data=[country_col]
#         )
#         fig.update_layout(bargap=0.05, height=420)
#         st.plotly_chart(fig, use_container_width=True)

#     with row1_col2:
#         st.subheader(f"Top {top_n} Countries by Population")
#         top_n_df = filtered.nlargest(top_n, "Population (2020)").sort_values("Population (2020)")
#         fig = px.bar(
#             top_n_df, x="Population (2020)", y=country_col, orientation="h",
#             template=PLOTLY_TEMPLATE, color="Population (2020)",
#             color_continuous_scale="Blues", hover_data=["Fert. Rate", "Med. Age"]
#         )
#         fig.update_layout(height=420, coloraxis_showscale=False)
#         st.plotly_chart(fig, use_container_width=True)

#     st.subheader("🥧 Population Share (Top Countries)")
#     fig = px.pie(
#         top_n_df, names=country_col, values="Population (2020)",
#         template=PLOTLY_TEMPLATE, hole=0.45
#     )
#     fig.update_traces(textinfo="percent+label")
#     fig.update_layout(height=480)
#     st.plotly_chart(fig, use_container_width=True)

# # ---------------- TAB 2: Density & Fertility ----------------
# with tab2:
#     row2_col1, row2_col2 = st.columns(2)

#     with row2_col1:
#         st.subheader("Countries by Density Category")
#         density_counts = (
#             filtered["Density Category"].value_counts()
#             .reindex(density_categories).reset_index()
#         )
#         density_counts.columns = ["Density Category", "Count"]
#         fig = px.bar(
#             density_counts, x="Density Category", y="Count",
#             template=PLOTLY_TEMPLATE, color="Density Category",
#             color_discrete_sequence=px.colors.sequential.Viridis
#         )
#         fig.update_layout(height=420, showlegend=False)
#         st.plotly_chart(fig, use_container_width=True)

#     with row2_col2:
#         st.subheader("Population vs Fertility Rate")
#         fig = px.scatter(
#             filtered, x="Fert. Rate", y="Population (2020)",
#             color="Density Category", size="Population (2020)",
#             hover_name=country_col, template=PLOTLY_TEMPLATE,
#             size_max=40
#         )
#         fig.update_layout(height=420)
#         st.plotly_chart(fig, use_container_width=True)

#     st.subheader("Density Box Plot (by Category)")
#     fig = px.box(
#         filtered, x="Density Category", y="Density (P/Km²)",
#         color="Density Category", template=PLOTLY_TEMPLATE,
#         points="all", hover_name=country_col
#     )
#     fig.update_layout(height=450, showlegend=False)
#     st.plotly_chart(fig, use_container_width=True)

# # ---------------- TAB 3: Correlations ----------------
# with tab3:
#     row3_col1, row3_col2 = st.columns(2)

#     with row3_col1:
#         st.subheader("Correlation Heatmap")
#         corr = filtered.corr(numeric_only=True)
#         fig = px.imshow(
#             corr, text_auto=".2f", color_continuous_scale="RdBu_r",
#             template=PLOTLY_TEMPLATE, aspect="auto"
#         )
#         fig.update_layout(height=500)
#         st.plotly_chart(fig, use_container_width=True)

#     with row3_col2:
#         st.subheader("Fertility Rate vs Median Age")
#         fig = px.scatter(
#             filtered, x="Fert. Rate", y="Med. Age", trendline="ols",
#             hover_name=country_col, template=PLOTLY_TEMPLATE,
#             color_discrete_sequence=["#f97316"]
#         )
#         fig.update_layout(height=500)
#         st.plotly_chart(fig, use_container_width=True)

# # ---------------- TAB 4: Migration & Extremes ----------------
# with tab4:
#     row4_col1, row4_col2 = st.columns(2)

#     with row4_col1:
#         st.subheader("Positive vs Negative Migrants")
#         positive = (filtered["Migrants (net)"] > 0).sum()
#         negative = (filtered["Migrants (net)"] < 0).sum()
#         neutral = (filtered["Migrants (net)"] == 0).sum()
#         migrant_summary = pd.DataFrame({
#             "Type": ["Positive", "Negative", "Zero"],
#             "Count": [positive, negative, neutral]
#         })
#         fig = px.bar(
#             migrant_summary, x="Type", y="Count", color="Type",
#             template=PLOTLY_TEMPLATE,
#             color_discrete_map={"Positive": "#22c55e", "Negative": "#ef4444", "Zero": "#6b7280"}
#         )
#         fig.update_layout(height=420, showlegend=False)
#         st.plotly_chart(fig, use_container_width=True)

#     with row4_col2:
#         st.subheader("Extremes: Fertility & Median Age")
#         if not filtered.empty:
#             highest_fertility = filtered.loc[filtered["Fert. Rate"].idxmax()]
#             highest_age = filtered.loc[filtered["Med. Age"].idxmax()]
#             st.success(f"**Highest Fertility Rate:** {highest_fertility[country_col]} "
#                        f"({highest_fertility['Fert. Rate']:.2f})")
#             st.info(f"**Highest Median Age:** {highest_age[country_col]} "
#                     f"({highest_age['Med. Age']:.1f})")
#         else:
#             st.warning("No data for the current filter selection.")

#         st.subheader("Countries with Urban Population > 90%")
#         urban90 = filtered[filtered["Urban Pop %"] > 90][[country_col, "Urban Pop %"]]
#         st.dataframe(
#             urban90.sort_values("Urban Pop %", ascending=False),
#             use_container_width=True, height=250
#         )

# st.markdown("---")

# # ---------------------------------------------------------
# # Raw Data (optional expandable section)
# # ---------------------------------------------------------
# with st.expander("📄 Raw Filtered Data"):
#     st.dataframe(filtered, use_container_width=True)

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------
# Page Config (must be the first Streamlit call)
# ---------------------------------------------------------
st.set_page_config(
    page_title="World Population Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# Custom CSS — dark theme, nav menu, hero card, status badges
# ---------------------------------------------------------
st.markdown("""
    <style>
        .main {
            background: linear-gradient(135deg, #0b1120 0%, #0f172a 60%, #0b1120 100%);
        }
        [data-testid="stSidebar"] {
            background: #0b1120;
            border-right: 1px solid #1e293b;
        }
        [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

        .nav-title {
            font-size: 1.4rem;
            font-weight: 800;
            color: #2dd4bf !important;
            text-align: center;
            margin-bottom: 0.2rem;
        }
        .nav-sub {
            color: #94a3b8 !important;
            font-size: 0.85rem;
            margin-bottom: 0.6rem;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label {
            background: transparent;
            border-radius: 8px;
            padding: 6px 8px;
            margin-bottom: 2px;
            transition: background 0.15s ease;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: #1e293b;
        }

        /* Hero card */
        .hero-card {
            background: linear-gradient(135deg, #111827, #0f172a);
            border: 1px solid #1e293b;
            border-radius: 18px;
            padding: 40px 44px;
            margin-bottom: 26px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.35);
        }
        .hero-title {
            font-size: 2.6rem;
            font-weight: 800;
            background: linear-gradient(90deg, #2dd4bf, #38bdf8, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 6px;
        }
        .hero-sub {
            color: #94a3b8;
            font-size: 1.05rem;
        }

        /* Hero banner (illustration in place of a photo) */
        .hero-banner {
            border-radius: 18px;
            height: 320px;
            background: linear-gradient(120deg, #0ea5e9 0%, #22d3ee 30%, #4ade80 55%, #facc15 80%, #f97316 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.4);
            margin-bottom: 12px;
            position: relative;
            overflow: hidden;
        }
        .hero-banner span {
            font-size: 8rem;
            filter: drop-shadow(0 6px 14px rgba(0,0,0,0.35));
        }

        /* Status cards */
        .status-card {
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 10px;
            font-weight: 600;
        }
        .status-ready {
            background: linear-gradient(135deg, #14532d, #166534);
            color: #86efac !important;
        }
        .status-info {
            background: linear-gradient(135deg, #1e293b, #0f172a);
            color: #7dd3fc !important;
            border: 1px solid #334155;
        }

        div[data-testid="stMetric"] {
            background: linear-gradient(135deg, #1e293b, #0f172a);
            border: 1px solid #334155;
            border-radius: 14px;
            padding: 16px 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }
        div[data-testid="stMetricValue"] { color: #2dd4bf !important; font-weight: 700; }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px 10px 0 0;
            padding: 10px 18px;
            background: #1e293b;
            color: #cbd5e1;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #2dd4bf, #38bdf8) !important;
            color: #0b1120 !important;
            font-weight: 700;
        }
    </style>
""", unsafe_allow_html=True)

PLOTLY_TEMPLATE = "plotly_dark"
VIVID_COLORS = ["#ec4899", "#f97316", "#facc15", "#4ade80", "#22d3ee",
                "#818cf8", "#a78bfa", "#f43f5e", "#34d399", "#38bdf8"]
VIVID_SCALE = "Turbo"

# ---------------------------------------------------------
# Data Load + Clean
# ---------------------------------------------------------
DATA_PATH = "population_by_country_2020.csv"


@st.cache_data
def load_data(path):
    df = pd.read_csv(path, encoding="latin1")

    df.rename(columns={
        "Density (P/KmÂ²)": "Density (P/Km²)",
        "Land Area (KmÂ²)": "Land Area (Km²)"
    }, inplace=True)

    for col in ["Yearly Change", "Urban Pop %", "World Share"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace("%", "", regex=False),
                errors="coerce"
            )

    for col in ["Fert. Rate", "Med. Age", "Migrants (net)", "Population (2020)",
                "Density (P/Km²)", "Land Area (Km²)"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "Med. Age" in df.columns:
        df["Med. Age"] = df["Med. Age"].fillna(df["Med. Age"].median())
    if "Migrants (net)" in df.columns:
        df["Migrants (net)"] = df["Migrants (net)"].fillna(0)

    df["Density Label"] = np.where(
        df["Density (P/Km²)"] > 500, "High Density", "Low Density"
    )
    df["Density Category"] = pd.cut(
        df["Density (P/Km²)"],
        bins=[0, 100, 300, 1000, float("inf")],
        labels=["Low", "Medium", "High", "Very High"]
    )
    df["Log Population"] = np.log(df["Population (2020)"].replace(0, np.nan))

    return df


df = load_data(DATA_PATH)
country_col = "Country (or dependency)"

# ---------------------------------------------------------
# Sidebar — Nav Menu
# ---------------------------------------------------------
st.sidebar.markdown('<div class="nav-title">🌍 Population Explorer</div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="nav-sub">Select a Page</div>', unsafe_allow_html=True)

page = st.sidebar.radio(
    "Select a Page",
    ["🏠 Home", "📁 Dataset", "🧹 Data Cleaning", "📊 Exploratory Data Analysis",
     "💡 Insights", "ℹ️ About"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

with st.sidebar.expander("🔍 Filters", expanded=False):
    countries = sorted(df[country_col].dropna().unique().tolist())
    selected_countries = st.multiselect("Country", options=countries, default=countries)

    density_categories = df["Density Category"].cat.categories.tolist()
    selected_density = st.multiselect("Density Category", options=density_categories, default=density_categories)

    min_pop = int(df["Population (2020)"].min())
    max_pop = int(df["Population (2020)"].max())
    pop_range = st.slider("Population Range", min_value=min_pop, max_value=max_pop, value=(min_pop, max_pop))

    top_n = st.slider("Top N Countries (charts)", min_value=5, max_value=25, value=10)

mask = (
    df[country_col].isin(selected_countries) &
    df["Density Category"].isin(selected_density) &
    df["Population (2020)"].between(pop_range[0], pop_range[1])
)
filtered = df[mask].copy()

# ---------------------------------------------------------
# Sidebar — Dashboard Status
# ---------------------------------------------------------
st.sidebar.markdown("### Dashboard Status")
st.sidebar.markdown('<div class="status-card status-ready">✅ Data Loaded</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    f'<div class="status-card status-info">🌐 Countries Shown: {filtered[country_col].nunique():,}</div>',
    unsafe_allow_html=True
)
st.sidebar.markdown(
    f'<div class="status-card status-info">👥 Total Population: {filtered["Population (2020)"].sum():,.0f}</div>',
    unsafe_allow_html=True
)

# ===========================================================
# PAGE: HOME
# ===========================================================
if page == "🏠 Home":
    st.markdown("""
        <div class="hero-card">
            <div class="hero-title">🌍 World Population Dashboard</div>
            <div class="hero-sub">An end-to-end data analysis pipeline exploring global population,
            density, fertility and migration trends for 2020.</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="hero-banner"><span>🌍</span></div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Population", f"{filtered['Population (2020)'].sum():,.0f}")
    col2.metric("Countries", f"{filtered[country_col].nunique():,}")
    col3.metric("Avg Fertility Rate", f"{filtered['Fert. Rate'].mean():,.2f}")
    col4.metric("Avg Median Age", f"{filtered['Med. Age'].mean():,.1f}")

    st.markdown("Use the **Nav Menu** on the left to explore the dataset, cleaning steps, "
                "exploratory charts, and key insights.")

# ===========================================================
# PAGE: DATASET
# ===========================================================
elif page == "📁 Dataset":
    st.header("📁 Dataset")
    st.markdown("Raw population data for 2020, filtered by your sidebar selections.")
    st.write(f"**Shape:** {filtered.shape[0]} rows × {filtered.shape[1]} columns")
    st.dataframe(filtered, use_container_width=True, height=500)

    with st.expander("Column Summary"):
        st.dataframe(filtered.describe(include="all").transpose(), use_container_width=True)

# ===========================================================
# PAGE: DATA CLEANING
# ===========================================================
elif page == "🧹 Data Cleaning":
    st.header("🧹 Data Cleaning")
    st.markdown("""
    Steps applied to the raw CSV before analysis:
    - Fixed mojibake column names (`Density (P/KmÂ²)` → `Density (P/Km²)`)
    - Stripped `%` from `Yearly Change`, `Urban Pop %`, `World Share` and converted to numeric
    - Converted `Fert. Rate`, `Med. Age`, `Migrants (net)`, `Population (2020)`, `Density (P/Km²)` to numeric
    - Filled missing `Med. Age` with the column median
    - Filled missing `Migrants (net)` with 0
    - Engineered `Density Label`, `Density Category`, and `Log Population`
    """)

    st.subheader("Missing Values After Cleaning")
    st.dataframe(filtered.isnull().sum().rename("Missing Count"), use_container_width=True)

# ===========================================================
# PAGE: EXPLORATORY DATA ANALYSIS
# ===========================================================
elif page == "📊 Exploratory Data Analysis":
    st.header("📊 Exploratory Data Analysis")

    tab1, tab2, tab3 = st.tabs(["Overview", "Density & Fertility", "Correlations"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Population Distribution")
            fig = px.histogram(filtered, x="Population (2020)", nbins=30,
                                template=PLOTLY_TEMPLATE, color_discrete_sequence=["#ec4899"],
                                marginal="box", hover_data=[country_col])
            fig.update_layout(bargap=0.05, height=420)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            st.subheader(f"Top {top_n} Countries by Population")
            top_n_df = filtered.nlargest(top_n, "Population (2020)").sort_values("Population (2020)")
            fig = px.bar(top_n_df, x="Population (2020)", y=country_col, orientation="h",
                         template=PLOTLY_TEMPLATE, color="Population (2020)",
                         color_continuous_scale=VIVID_SCALE, hover_data=["Fert. Rate", "Med. Age"])
            fig.update_layout(height=420, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Population Share (Top Countries)")
        fig = px.pie(top_n_df, names=country_col, values="Population (2020)",
                     template=PLOTLY_TEMPLATE, hole=0.45, color_discrete_sequence=VIVID_COLORS)
        fig.update_traces(textinfo="percent+label")
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Countries by Density Category")
            density_counts = filtered["Density Category"].value_counts().reindex(density_categories).reset_index()
            density_counts.columns = ["Density Category", "Count"]
            fig = px.bar(density_counts, x="Density Category", y="Count", template=PLOTLY_TEMPLATE,
                         color="Density Category", color_discrete_sequence=VIVID_COLORS)
            fig.update_layout(height=420, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            st.subheader("Population vs Fertility Rate")
            fig = px.scatter(filtered, x="Fert. Rate", y="Population (2020)", color="Density Category",
                             size="Population (2020)", hover_name=country_col, template=PLOTLY_TEMPLATE,
                             size_max=40, color_discrete_sequence=VIVID_COLORS)
            fig.update_layout(height=420)
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Density Box Plot (by Category)")
        fig = px.box(filtered, x="Density Category", y="Density (P/Km²)", color="Density Category",
                     template=PLOTLY_TEMPLATE, points="all", hover_name=country_col,
                     color_discrete_sequence=VIVID_COLORS)
        fig.update_layout(height=450, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Correlation Heatmap")
            corr = filtered.corr(numeric_only=True)
            fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="Turbo",
                            template=PLOTLY_TEMPLATE, aspect="auto")
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            st.subheader("Fertility Rate vs Median Age")
            fig = px.scatter(filtered, x="Fert. Rate", y="Med. Age", trendline="ols",
                             hover_name=country_col, template=PLOTLY_TEMPLATE,
                             color_discrete_sequence=["#facc15"])
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

# ===========================================================
# PAGE: INSIGHTS
# ===========================================================
elif page == "💡 Insights":
    st.header("💡 Insights")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Extremes: Fertility & Median Age")
        if not filtered.empty:
            highest_fertility = filtered.loc[filtered["Fert. Rate"].idxmax()]
            highest_age = filtered.loc[filtered["Med. Age"].idxmax()]
            st.success(f"**Highest Fertility Rate:** {highest_fertility[country_col]} "
                       f"({highest_fertility['Fert. Rate']:.2f})")
            st.info(f"**Highest Median Age:** {highest_age[country_col]} "
                    f"({highest_age['Med. Age']:.1f})")
        else:
            st.warning("No data for the current filter selection.")

        st.subheader("Migration Overview")
        positive = (filtered["Migrants (net)"] > 0).sum()
        negative = (filtered["Migrants (net)"] < 0).sum()
        neutral = (filtered["Migrants (net)"] == 0).sum()
        migrant_summary = pd.DataFrame({"Type": ["Positive", "Negative", "Zero"],
                                         "Count": [positive, negative, neutral]})
        fig = px.bar(migrant_summary, x="Type", y="Count", color="Type", template=PLOTLY_TEMPLATE,
                     color_discrete_map={"Positive": "#4ade80", "Negative": "#f43f5e", "Zero": "#a78bfa"})
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Countries with Urban Population > 90%")
        urban90 = filtered[filtered["Urban Pop %"] > 90][[country_col, "Urban Pop %"]]
        st.dataframe(urban90.sort_values("Urban Pop %", ascending=False), use_container_width=True, height=250)

        st.subheader("Bottom 10 Countries by Population")
        bottom10 = filtered.nsmallest(10, "Population (2020)")[[country_col, "Population (2020)"]]
        st.dataframe(bottom10, use_container_width=True, height=250)

    st.markdown("---")
    with st.expander("📄 Raw Filtered Data"):
        st.dataframe(filtered, use_container_width=True)

# ===========================================================
# PAGE: ABOUT
# ===========================================================
elif page == "ℹ️ About":
    st.header("ℹ️ About")
    st.markdown("""
    **World Population Dashboard**

    Built with Streamlit, Pandas, NumPy, and Plotly to explore the
    `population_by_country_2020.csv` dataset.

    - **Home** — dashboard overview and key metrics
    - **Dataset** — browse the filtered raw data
    - **Data Cleaning** — steps used to prepare the data
    - **Exploratory Data Analysis** — interactive charts and correlations
    - **Insights** — notable extremes and migration patterns
    """)