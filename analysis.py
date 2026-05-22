import pandas as pd
import plotly.express as px
import json

def load_data(file):
    ext = file.name.split(".")[-1].lower()
    if ext == "csv":
        return pd.read_csv(file)
    elif ext in ["xlsx", "xls"]:
        return pd.read_excel(file)
    elif ext == "json":
        return pd.read_json(file)
    else:
        raise ValueError("Unsupported file type. Use CSV, Excel, or JSON.")

def get_summary(df):
    summary = {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "numeric_cols": list(df.select_dtypes(include="number").columns),
        "categorical_cols": list(df.select_dtypes(include="object").columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
    }
    return summary

def get_stats(df):
    return df.describe(include="all").T

def get_insights(df, summary):
    insights = []
    if summary["missing_values"] > 0:
        insights.append(f"⚠️ {summary['missing_values']} missing values found across the dataset.")
    if summary["duplicates"] > 0:
        insights.append(f"🔁 {summary['duplicates']} duplicate rows detected.")
    for col in summary["numeric_cols"]:
        skew = df[col].skew()
        if abs(skew) > 1:
            direction = "right (positively)" if skew > 0 else "left (negatively)"
            insights.append(f"📊 `{col}` is {direction} skewed (skewness: {skew:.2f}).")
        corr_cols = df[summary["numeric_cols"]].corr()[col].drop(col)
        high_corr = corr_cols[abs(corr_cols) > 0.7]
        for other, val in high_corr.items():
            insights.append(f"🔗 Strong correlation between `{col}` and `{other}` ({val:.2f}).")
    if not insights:
        insights.append("✅ No major data quality issues detected.")
    return list(dict.fromkeys(insights))  # deduplicate

def get_recommendations(summary):
    recs = []
    if summary["missing_values"] > 0:
        recs.append("🛠 Handle missing values via imputation or removal.")
    if summary["duplicates"] > 0:
        recs.append("🗑 Drop duplicate rows before modeling.")
    if len(summary["numeric_cols"]) >= 2:
        recs.append("📈 Consider correlation analysis or regression modeling.")
    if len(summary["categorical_cols"]) > 0:
        recs.append("🔢 Encode categorical columns for ML workflows.")
    if len(summary["numeric_cols"]) > 5:
        recs.append("🔍 Apply PCA or feature selection for dimensionality reduction.")
    recs.append("📦 Normalize/standardize numeric features before modeling.")
    return recs

def make_charts(df, summary):
    charts = {}
    num_cols = summary["numeric_cols"]
    cat_cols = summary["categorical_cols"]

    # Bar Chart – top categorical column value counts
    if cat_cols:
        col = cat_cols[0]
        vc = df[col].value_counts().reset_index()
        vc.columns = [col, "count"]
        charts["bar"] = px.bar(vc.head(15), x=col, y="count",
                                title=f"Bar Chart: {col} Frequency",
                                color="count", color_continuous_scale="Blues")

    # Pie Chart – second categorical or first if only one
    if cat_cols:
        col = cat_cols[min(1, len(cat_cols)-1)]
        vc = df[col].value_counts().reset_index().head(8)
        vc.columns = [col, "count"]
        charts["pie"] = px.pie(vc, names=col, values="count",
                                title=f"Pie Chart: {col} Distribution")

    # Column Chart – mean of numeric columns
    if num_cols:
        means = df[num_cols].mean().reset_index()
        means.columns = ["Column", "Mean"]
        charts["column"] = px.bar(means, x="Column", y="Mean",
                                   title="Column Chart: Mean of Numeric Features",
                                   color="Mean", color_continuous_scale="Teal")

    # Line Chart – first numeric column trend over index
    if num_cols:
        col = num_cols[0]
        charts["line"] = px.line(df.reset_index(), x="index", y=col,
                                  title=f"Line Chart: {col} Trend")

    return charts