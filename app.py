import pandas as pd
import plotly.express as px
import streamlit as st
from prep import load_data

st.set_page_config(page_title="Sales Profitability Analysis", layout="wide")
df = st.cache_data(load_data)()

st.title("Sales Profitability Analysis")
st.caption("Where does the business make and lose money?")

regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()))
cats = st.sidebar.multiselect("Category", sorted(df["Category"].unique()))
lo, hi = df["Order Date"].min().date(), df["Order Date"].max().date()
dates = st.sidebar.date_input("Order date", (lo, hi), min_value=lo, max_value=hi)

f = df
if regions:
    f = f[f["Region"].isin(regions)]
if cats:
    f = f[f["Category"].isin(cats)]
if len(dates) == 2:
    f = f[f["Order Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if f.empty:
    st.warning("No data for these filters.")
    st.stop()

revenue, profit = f["Sales"].sum(), f["Profit"].sum()
a, b, c, d = st.columns(4)
a.metric("Revenue", f"${revenue:,.0f}")
b.metric("Profit", f"${profit:,.0f}")
c.metric("Orders", f"{f['Order ID'].nunique():,}")
d.metric("Profit margin", f"{profit / revenue:.1%}")

monthly = f.groupby(f["Order Date"].dt.to_period("M"))[["Sales", "Profit"]].sum()
monthly.index = monthly.index.to_timestamp()
st.plotly_chart(px.line(monthly, title="Monthly sales and profit"))

def bar(col, title):
    g = f.groupby(col, as_index=False)[["Sales", "Profit"]].sum()
    return px.bar(g, x=col, y=["Sales", "Profit"], barmode="group", title=title)

left, right = st.columns(2)
left.plotly_chart(bar("Category", "By category"))
right.plotly_chart(bar("Region", "By region"))

st.subheader("Where are we losing money?")
sub = f.groupby("Sub-Category", as_index=False)["Profit"].sum().sort_values("Profit")
st.plotly_chart(px.bar(sub, x="Sub-Category", y="Profit", title="Profit by sub-category"))
band = pd.cut(f["Discount"], [-0.01, 0, 0.2, 1], labels=["No discount", "Up to 20%", "Above 20%"])
disc = f.groupby(band, observed=False)["Profit"].sum().reset_index()
st.plotly_chart(px.bar(disc, x="Discount", y="Profit", title="Profit by discount level"))

top = f.groupby("Product Name", as_index=False)["Sales"].sum().nlargest(10, "Sales")
fig = px.bar(top, x="Sales", y="Product Name", orientation="h", title="Top 10 products by sales")
fig.update_yaxes(autorange="reversed")
st.plotly_chart(fig)

st.subheader("Insights for the current selection")
high = f[f["Discount"] > 0.2]
st.write(f"- Total profit from order lines discounted above 20%: **{high['Profit'].sum():,.0f}** dollars.")
st.write(f"- Weakest sub-category: **{sub.iloc[0]['Sub-Category']}** (\\${sub.iloc[0]['Profit']:,.0f}).")
st.write(f"- Strongest sub-category: **{sub.iloc[-1]['Sub-Category']}** (\\${sub.iloc[-1]['Profit']:,.0f}).")
