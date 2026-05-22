import streamlit as st
import pandas as pd
from analysis import load_data, get_summary, get_stats, get_insights, get_recommendations, make_charts

st.set_page_config(page_title="DataLens – Auto Analysis", layout="wide", page_icon="🔍")

st.markdown("""
<style>
    .block-container { padding-top: 2rem; }
    h1 { color: #1a73e8; }
    .stAlert { border-radius: 10px; }
    .metric-card { background: #f0f4ff; padding: 1rem; border-radius: 10px; text-align: center; }
</style>
""", unsafe_allow_html=True)

st.title("🔍 DataLens — Instant Data Analysis")
st.caption("Upload any dataset and get a full automated report: stats, insights, charts & recommendations.")

uploaded_file = st.file_uploader("📂 Upload your dataset (CSV, Excel, or JSON)", type=["csv", "xlsx", "xls", "json"])

if uploaded_file:
    try:
        df = load_data(uploaded_file)
        summary = get_summary(df)

        st.success(f"✅ Dataset loaded: **{summary['rows']} rows × {summary['columns']} columns**")

        # ── Overview Metrics ──────────────────────────────────────────────
        st.subheader("📋 Dataset Overview")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rows", summary["rows"])
        c2.metric("Columns", summary["columns"])
        c3.metric("Missing Values", summary["missing_values"])
        c4.metric("Duplicates", summary["duplicates"])

        with st.expander("🗂 Preview Raw Data"):
            st.dataframe(df.head(50), use_container_width=True)

        # ── Statistical Summary ───────────────────────────────────────────
        st.subheader("📊 Statistical Summary")
        st.dataframe(get_stats(df), use_container_width=True)

        # ── Insights ─────────────────────────────────────────────────────
        st.subheader("💡 Insights")
        for insight in get_insights(df, summary):
            st.info(insight)

        # ── Recommendations ───────────────────────────────────────────────
        st.subheader("✅ Recommendations")
        for rec in get_recommendations(summary):
            st.success(rec)

        # ── Charts ────────────────────────────────────────────────────────
        st.subheader("📈 Auto-Generated Charts")
        charts = make_charts(df, summary)

        if not charts:
            st.warning("No suitable columns found for chart generation.")
        else:
            col1, col2 = st.columns(2)
            chart_items = list(charts.items())
            for i, (name, fig) in enumerate(chart_items):
                target = col1 if i % 2 == 0 else col2
                target.plotly_chart(fig, use_container_width=True)

        # ── Download Analysed Data ────────────────────────────────────────
        st.subheader("⬇️ Download Analysed Data")
        csv = df.describe(include="all").T.to_csv().encode("utf-8")
        st.download_button("📥 Download Statistical Summary as CSV", csv, "analysis_summary.csv", "text/csv")

    except Exception as e:
        st.error(f"❌ Error: {e}")
else:
    st.info("👆 Upload a file above to get started. Supports CSV, Excel (.xlsx), and JSON.")
    st.markdown("""
    **What you'll get automatically:**
    - 📋 Dataset overview (rows, columns, missing values)
    - 📊 Full statistical summary (mean, std, min, max, percentiles)
    - 💡 Data quality insights (skewness, correlations, missing data)
    - ✅ Actionable recommendations for data processing
    - 📈 Bar, Pie, Column & Line charts
    - ⬇️ Downloadable analysis report
    """)