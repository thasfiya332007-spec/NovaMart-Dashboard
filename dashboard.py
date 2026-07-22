import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
st.set_page_config(
    page_title="NovaMart Dashboard",
    page_icon="📊",
    layout="wide"
)
st.title("NovaMart Dashboard - Thasfiya Thasneem")
st.markdown("### Version 3 - Discount Impact & Profitability Alerts")
@st.cache_data
def load_data():
    df = pd.read_csv("novamart_clean.csv")
    return df

df = load_data()
st.sidebar.header("Filters")
category = st.sidebar.multiselect(
    "Select Category",
    df["category"].unique(),
    default=df["category"].unique()
)
discount_band = st.sidebar.multiselect(
    "Discount Band",
    df["discount_band"].unique(),
    default=df["discount_band"].unique()
)
min_profit = st.sidebar.slider(
    "Minimum Profit",
    int(df["profit"].min()),
    int(df["profit"].max()),
    int(df["profit"].min())
)
filtered = df[
    (df["category"].isin(category)) &
    (df["discount_band"].isin(discount_band)) &
    (df["profit"] >= min_profit)
]# KPI Calculations
total_profit = filtered["profit"].sum()

avg_margin = filtered["profit_margin_pct"].mean()

loss_orders = filtered[filtered["profit"] < 0].shape[0]
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("💰 Total Profit", f"${total_profit:,.2f}")

with col2:
    st.metric("📈 Average Margin %", f"{avg_margin:.2f}%")

with col3:
    st.metric("❌ Loss-making Orders", loss_orders)
st.subheader("Sales vs Profit")

fig = px.scatter(
    filtered,
    x="sales",
    y="profit",
    color="category",
    hover_data=["sub_category"],
    title="Sales vs Profit by Category"
)

st.plotly_chart(fig, use_container_width=True)    
st.subheader("Average Margin % by Discount Band")

margin = (
    filtered.groupby("discount_band")["profit_margin_pct"]
    .mean()
    .reset_index()
)

st.bar_chart(
    margin.set_index("discount_band")
)
st.subheader("Profit Share by Category")

profit_share = (
    filtered.groupby("category")["profit"]
    .sum()
    .reset_index()
)

fig2 = px.pie(
    profit_share,
    values="profit",
    names="category",
    hole=0.5,
    title="Profit Share by Category"
)

st.plotly_chart(fig2, use_container_width=True)
st.subheader("Outlier Analysis")

st.subheader("Monthly Profit")

monthly = filtered.groupby("order_month")["profit"].sum()

fig3, ax = plt.subplots(figsize=(8,4))

ax.plot(monthly.index, monthly.values, marker="o")
ax.set_title("Monthly Profit Trend")   # Add a title
ax.set_xlabel("Month")
ax.set_ylabel("Profit")

st.pyplot(fig3)

# Calculate Z-Score
mean_sales = np.mean(filtered["sales"])
std_sales = np.std(filtered["sales"])

if std_sales != 0:
    filtered["z_score"] = (filtered["sales"] - mean_sales) / std_sales
else:
    filtered["z_score"] = 0

outliers = filtered[np.abs(filtered["z_score"]) > 2]

st.write(f"Number of Outlier Orders: {len(outliers)}")
if avg_margin < 10:
    st.error(f"Average Margin is only {avg_margin:.2f}%")

elif avg_margin < 20:
    st.warning(f"Average Margin is {avg_margin:.2f}%")

else:
    st.success(f"Excellent! Average Margin is {avg_margin:.2f}%")
 
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="filtered_data.csv",
    mime="text/csv"
)