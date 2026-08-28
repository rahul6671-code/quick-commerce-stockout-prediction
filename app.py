
import streamlit as st
import pandas as pd
import plotly.express as px


# ---------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------

st.set_page_config(
    page_title="Quick-Commerce Stockout Control Tower",
    page_icon="📦",
    layout="wide"
)


# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

@st.cache_data
def load_data():
    data = pd.read_csv(
        "stakeholder_action_dashboard.csv"
    )

    risk_order = ["High", "Medium", "Low"]

    data["risk_level"] = pd.Categorical(
        data["risk_level"],
        categories=risk_order,
        ordered=True
    )

    return data


df = load_data()


# ---------------------------------------------------
# TITLE
# ---------------------------------------------------

st.title(
    "Quick-Commerce Stockout Control Tower"
)

st.caption(
    "ML-based stockout prediction, replenishment "
    "prioritisation and financial exposure monitoring"
)


# ---------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------

st.sidebar.header("Dashboard Filters")

selected_stores = st.sidebar.multiselect(
    "Select Dark Store",
    options=sorted(df["dark_store"].unique()),
    default=sorted(df["dark_store"].unique())
)

selected_skus = st.sidebar.multiselect(
    "Select SKU",
    options=sorted(df["sku"].unique()),
    default=sorted(df["sku"].unique())
)

selected_risks = st.sidebar.multiselect(
    "Select Risk Level",
    options=["High", "Medium", "Low"],
    default=["High", "Medium", "Low"]
)

filtered_df = df[
    df["dark_store"].isin(selected_stores)
    & df["sku"].isin(selected_skus)
    & df["risk_level"].astype(str).isin(selected_risks)
].copy()


# ---------------------------------------------------
# EMPTY FILTER CHECK
# ---------------------------------------------------

if filtered_df.empty:
    st.warning(
        "No records match the selected filters."
    )
    st.stop()


# ---------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------

total_cases = len(filtered_df)

high_risk_cases = (
    filtered_df["risk_level"].astype(str) == "High"
).sum()

act_now_cases = (
    filtered_df["decision_status"] == "ACT NOW"
).sum()

replenishment_units = int(
    filtered_df[
        "recommended_replenishment"
    ].sum()
)

revenue_exposure = filtered_df[
    "potential_revenue_exposure"
].sum()

margin_exposure = filtered_df[
    "potential_margin_exposure"
].sum()


# ---------------------------------------------------
# KPI CARDS
# ---------------------------------------------------

st.subheader("Executive Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Analysed Cases",
    f"{total_cases:,}"
)

col2.metric(
    "High-Risk Cases",
    f"{high_risk_cases:,}"
)

col3.metric(
    "Immediate Actions",
    f"{act_now_cases:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Recommended Units",
    f"{replenishment_units:,}"
)

col5.metric(
    "Potential Revenue Exposure",
    f"₹{revenue_exposure:,.0f}"
)

col6.metric(
    "Potential Margin Exposure",
    f"₹{margin_exposure:,.0f}"
)


# ---------------------------------------------------
# RISK AND STORE CHARTS
# ---------------------------------------------------

st.divider()

left_chart, right_chart = st.columns(2)

with left_chart:

    risk_summary = (
        filtered_df.assign(
            risk_level_text=filtered_df[
                "risk_level"
            ].astype(str)
        )
        .groupby(
            "risk_level_text",
            observed=False
        )
        .size()
        .reset_index(name="cases")
    )

    risk_summary["risk_level_text"] = pd.Categorical(
        risk_summary["risk_level_text"],
        categories=["High", "Medium", "Low"],
        ordered=True
    )

    risk_summary = risk_summary.sort_values(
        "risk_level_text"
    )

    risk_chart = px.bar(
        risk_summary,
        x="risk_level_text",
        y="cases",
        color="risk_level_text",
        title="Cases by Predicted Risk Level",
        labels={
            "risk_level_text": "Risk Level",
            "cases": "Number of Cases"
        },
        color_discrete_map={
            "High": "#D9534F",
            "Medium": "#F0AD4E",
            "Low": "#5CB85C"
        },
        text_auto=True
    )

    risk_chart.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        risk_chart,
        use_container_width=True
    )


with right_chart:

    store_summary = (
        filtered_df
        .groupby("dark_store")
        .agg(
            high_risk_cases=(
                "risk_level",
                lambda x: (
                    x.astype(str) == "High"
                ).sum()
            ),
            recommended_units=(
                "recommended_replenishment",
                "sum"
            )
        )
        .reset_index()
        .sort_values(
            "high_risk_cases",
            ascending=False
        )
    )

    store_chart = px.bar(
        store_summary,
        x="dark_store",
        y="high_risk_cases",
        color="recommended_units",
        title="High-Risk Cases by Dark Store",
        labels={
            "dark_store": "Dark Store",
            "high_risk_cases": "High-Risk Cases",
            "recommended_units": "Recommended Units"
        },
        text_auto=True,
        color_continuous_scale="Reds"
    )

    st.plotly_chart(
        store_chart,
        use_container_width=True
    )


# ---------------------------------------------------
# FINANCIAL EXPOSURE BY SKU
# ---------------------------------------------------

st.divider()

sku_exposure = (
    filtered_df
    .groupby("sku")
    .agg(
        margin_exposure=(
            "potential_margin_exposure",
            "sum"
        ),
        revenue_exposure=(
            "potential_revenue_exposure",
            "sum"
        ),
        recommended_units=(
            "recommended_replenishment",
            "sum"
        )
    )
    .reset_index()
    .sort_values(
        "margin_exposure",
        ascending=True
    )
)

exposure_chart = px.bar(
    sku_exposure,
    x="margin_exposure",
    y="sku",
    orientation="h",
    color="revenue_exposure",
    title="Potential Financial Exposure by SKU",
    labels={
        "sku": "SKU",
        "margin_exposure": "Potential Margin Exposure (₹)",
        "revenue_exposure": "Revenue Exposure (₹)"
    },
    color_continuous_scale="Oranges"
)

st.plotly_chart(
    exposure_chart,
    use_container_width=True
)


# ---------------------------------------------------
# PRIORITY ACTION TABLE
# ---------------------------------------------------

st.divider()

st.subheader("Priority Replenishment Actions")

priority_table = filtered_df[
    [
        "dark_store",
        "sku",
        "stockout_probability",
        "risk_level",
        "decision_status",
        "inventory_on_hand",
        "inbound_units",
        "baseline_forecast",
        "lead_time_days",
        "supplier_reliability",
        "recommended_replenishment",
        "potential_revenue_exposure",
        "potential_margin_exposure",
        "recommended_action",
        "supplier_escalation",
        "promotion_policy"
    ]
].copy()

priority_table[
    "stockout_probability"
] = (
    priority_table[
        "stockout_probability"
    ] * 100
).round(2)

priority_table[
    "supplier_reliability"
] = (
    priority_table[
        "supplier_reliability"
    ] * 100
).round(2)

priority_table = priority_table.rename(
    columns={
        "dark_store": "Dark Store",
        "sku": "SKU",
        "stockout_probability": "Stockout Probability (%)",
        "risk_level": "Risk Level",
        "decision_status": "Decision Status",
        "inventory_on_hand": "Inventory on Hand",
        "inbound_units": "Inbound Units",
        "baseline_forecast": "Demand Forecast",
        "lead_time_days": "Lead Time (Days)",
        "supplier_reliability": "Supplier Reliability (%)",
        "recommended_replenishment": "Recommended Quantity",
        "potential_revenue_exposure": "Revenue Exposure (₹)",
        "potential_margin_exposure": "Margin Exposure (₹)",
        "recommended_action": "Recommended Action",
        "supplier_escalation": "Supplier Action",
        "promotion_policy": "Promotion Policy"
    }
)

priority_table = priority_table.sort_values(
    [
        "Risk Level",
        "Margin Exposure (₹)"
    ],
    ascending=[
        True,
        False
    ]
)

st.dataframe(
    priority_table,
    use_container_width=True,
    hide_index=True
)


# ---------------------------------------------------
# DOWNLOAD BUTTON
# ---------------------------------------------------

csv_data = priority_table.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered Recommendations",
    data=csv_data,
    file_name="filtered_stockout_actions.csv",
    mime="text/csv"
)


# ---------------------------------------------------
# POLICY EXPLANATION
# ---------------------------------------------------

st.divider()

st.subheader("Decision Policy")

st.markdown(
    """
- **High risk:** Immediate inventory and supplier review.
- **Medium risk:** Monitor closely and confirm inbound supply.
- **Low risk:** Continue routine monitoring.
- Recommendations remain subject to MOQ, pack size, shelf capacity,
  expiry risk and planner approval.
"""
)

st.caption(
    "Prototype results are based on synthetic data and are intended "
    "for demonstration and learning."
)
