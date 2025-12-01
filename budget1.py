import streamlit as st
import pandas as pd
import altair as alt
import os

st.title("📊 Ministry-Wise Budget Explorer (2014–2025)")

# ------------------------------------------
# Safe CSV Loader (fixes FileNotFoundError)
# ------------------------------------------
def load_csv_safely():
    possible_names = [
        "Budget 2014-2025.csv",
        "budget 2014-2025.csv",
        "Budget_2014_2025.csv",
        "budget.csv",
        "Budget.csv"
    ]

    for name in possible_names:
        if os.path.exists(name):
            st.success(f"Loaded file: {name}")
            return pd.read_csv(name)

    # If not found, show uploader
    st.warning("⚠ CSV file not found in repo. Upload it below:")
    uploaded = st.file_uploader("Upload your Budget CSV file", type=["csv"])

    if uploaded is not None:
        return pd.read_csv(uploaded)

    return None


df = load_csv_safely()

# If file still missing, stop the app
if df is None:
    st.error("❌ CSV file missing. Add the file to your GitHub repo or upload it.")
    st.stop()

# ------------------------------------------
# Main App Logic
# ------------------------------------------

ministry_list = sorted(df["Ministry Name"].unique())
selected_ministry = st.selectbox("Select Ministry:", ministry_list)

ministry_df = df[df["Ministry Name"] == selected_ministry]

st.subheader(f"📌 Selected Ministry: **{selected_ministry}**")

# Show table
with st.expander("📄 View Data Table"):
    st.dataframe(ministry_df)

# Total Trend
st.subheader("📈 Total Budget Trend")

line_chart = alt.Chart(ministry_df).mark_line(point=True).encode(
    x="Year:O",
    y="Total Plan & Non-Plan:Q",
    tooltip=["Year", "Total Plan & Non-Plan"]
).properties(height=350)

st.altair_chart(line_chart, use_container_width=True)

# Plan vs Non-Plan
st.subheader("🧩 Plan vs Non-Plan Expenditure")

plan_nonplan = ministry_df[["Year", "Total (Plan)", "Total (Non-Plan)"]]
plan_nonplan_melt = plan_nonplan.melt("Year", var_name="Type", value_name="Amount")

bar_chart = alt.Chart(plan_nonplan_melt).mark_bar().encode(
    x="Year:O",
    y="Amount:Q",
    color="Type:N",
    tooltip=["Year", "Type", "Amount"]
).properties(height=350)

st.altair_chart(bar_chart, use_container_width=True)

# Revenue vs Capital
st.subheader("💰 Revenue vs Capital (Plan Only)")

rev_cap = ministry_df[["Year", "Revenue (Plan)", "Capital (Plan)"]]
rev_cap_melt = rev_cap.melt("Year", var_name="Category", value_name="Value")

rev_chart = alt.Chart(rev_cap_melt).mark_line(point=True).encode(
    x="Year:O",
    y="Value:Q",
    color="Category:N",
    tooltip=["Year", "Category", "Value"]
).properties(height=350)

st.altair_chart(rev_chart, use_container_width=True)

# Insights
st.subheader("📌 Key Insights")

highest = ministry_df.loc[ministry_df["Total Plan & Non-Plan"].idxmax()]
lowest = ministry_df.loc[ministry_df["Total Plan & Non-Plan"].idxmin()]

st.markdown(f"""
### 🔼 Highest Budget  
**{highest['Year']} — ₹ {highest['Total Plan & Non-Plan']:,}**

### 🔽 Lowest Budget  
**{lowest['Year']} — ₹ {lowest['Total Plan & Non-Plan']:,}**

### ⭐ Average Annual Budget  
₹ **{ministry_df['Total Plan & Non-Plan'].mean():,.2f}**
""")
