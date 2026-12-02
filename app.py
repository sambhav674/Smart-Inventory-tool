"""app.py - the screen (frontend) of Smart-Inventory-tool.
Run with:  streamlit run app.py
"""
from pathlib import Path
from turtle import pd
import pandas as pd

import streamlit as st

import analysis

MIN_ENTRIES = 20
DEFAULT_FILE = Path(__file__).parent / "data.csv"

st.set_page_config(page_title="Smart Inventory Tool", page_icon="📦", layout="wide")
st.title("📦 Smart Inventory Tool")
st.caption("Sai Krupa Xerox & Stationery: what sells, what earns, what to reorder")

# ---------- 1. Load the data ----------
uploaded = st.sidebar.file_uploader("Upload your data CSV", type="csv")
st.sidebar.write("No upload? The tool reads `data.csv` from this folder.")

try:
    raw = analysis.load_data(uploaded if uploaded else DEFAULT_FILE)
except FileNotFoundError:
    st.error("No data.csv found. Upload a CSV in the sidebar.")
    st.stop()
except ValueError as err:
    st.error(str(err))
    st.stop()

df = analysis.add_metrics(raw)

# ---------- 2. Is there enough real data? ----------
entries = analysis.count_entries(df)
if entries == 0:
    st.info("The data file has no numbers yet. Fill in the shop's real counts and prices, then reload.")
    st.stop()
if entries < MIN_ENTRIES:
    st.warning(f"Only {entries} entries filled. The assessment needs at least {MIN_ENTRIES} real entries.")
else:
    st.success(f"{entries} entries filled (minimum {MIN_ENTRIES} reached).")

# ---------- 3. Summary numbers ----------
total_revenue = df["revenue"].sum()
total_profit = df["profit"].sum()
need_reorder = len(analysis.reorder_list(df))

c1, c2, c3 = st.columns(3)
c1.metric("Total revenue", f"₹{total_revenue:,.0f}")
c2.metric("Total profit", f"₹{total_profit:,.0f}")
c3.metric("Items to reorder", need_reorder)

# ---------- 4. Tabs ----------
tab_search, tab_sell, tab_profit, tab_reorder, tab_data = st.tabs(
    ["🔍 Search", "🔥 Top sellers", "💰 Profit", "⚠️ Reorder", "📋 All data"])

with tab_search:
    # Find the #1 most sold item as default
    best_seller_df = analysis.top_sellers(df, n=1)
    default_name = best_seller_df.iloc[0]["product_name"] if not best_seller_df.empty else ""

    col_input, col_pick = st.columns([2, 2])
    with col_input:
        search_query = st.text_input(
            "Search by product name, ID, or category",
            placeholder="e.g., A4 Paper, Pen, Spiral..."
        )
    with col_pick:
        all_names = df["product_name"].dropna().tolist()
        default_idx = all_names.index(default_name) if default_name in all_names else 0
        selected_product = st.selectbox(
            "Or pick directly (defaults to #1 Most Sold)",
            options=all_names,
            index=default_idx
        )

    # Decide which product(s) to display
    if search_query.strip():
        matches = analysis.search_products(df, search_query)
        if matches.empty:
            st.warning(f"No products found matching '{search_query}'.")
        else:
            st.caption(f"Found {len(matches)} matching item(s)")
            item = matches.iloc[0]
            if len(matches) > 1:
                chosen = st.selectbox("Multiple matches found — select one to inspect:", matches["product_name"].tolist())
                item = matches[matches["product_name"] == chosen].iloc[0]
    else:
        matches = df[df["product_name"] == selected_product]
        item = matches.iloc[0] if not matches.empty else None

    # Render full details for the selected item
    if item is not None:
        st.divider()
        header_col, badge_col = st.columns([4, 1])
        header_col.subheader(f"{item['product_name']}")
        header_col.caption(f"Product ID: `{item['product_id']}`  |  Category: **{item['category']}**")

        if item["status"] == "REORDER":
            badge_col.error("⚠️ REORDER NEEDED")
        elif item["status"] == "OK":
            badge_col.success("✅ STOCK OK")

        # Row 1: Sales & Financial Metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Units Sold", f"{int(item['units_sold'])}" if pd.notna(item["units_sold"]) else "N/A")
        m2.metric("Total Revenue", f"₹{item['revenue']:,.0f}" if pd.notna(item["revenue"]) else "N/A")
        m3.metric("Total Profit", f"₹{item['profit']:,.0f}" if pd.notna(item["profit"]) else "N/A")
        m4.metric("Profit Margin", f"{item['margin_pct']:.1f}%" if pd.notna(item["margin_pct"]) else "N/A")

        # Row 2: Pricing & Stock Metrics
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Selling Price", f"₹{item['selling_price']:,.2f}" if pd.notna(item["selling_price"]) else "N/A")
        s2.metric("Cost Price", f"₹{item['cost_price']:,.2f}" if pd.notna(item["cost_price"]) else "N/A")
        s3.metric("Current Stock", f"{int(item['current_stock'])}" if pd.notna(item["current_stock"]) else "N/A")
        s4.metric("Reorder Level", f"{int(item['reorder_level'])}" if pd.notna(item["reorder_level"]) else "N/A")



with tab_sell:
    n = st.slider("How many items to show", 5, 30, 10, key="n_sell")
    top = analysis.top_sellers(df, n)
    if top.empty:
        st.info("Fill the units_sold column to see top sellers.")
    else:
        st.bar_chart(top.set_index("product_name")["units_sold"])
        st.dataframe(top[["product_name", "category", "units_sold", "revenue"]],
                     hide_index=True)

with tab_profit:
    n = st.slider("How many items to show", 5, 30, 10, key="n_profit")
    top = analysis.top_profit(df, n)
    if top.empty:
        st.info("Fill selling_price, cost_price and units_sold to see profit.")
    else:
        st.bar_chart(top.set_index("product_name")["profit"])
        st.dataframe(top[["product_name", "selling_price", "cost_price",
                          "units_sold", "profit", "margin_pct"]].round(1),
                     hide_index=True)

with tab_reorder:
    low = analysis.reorder_list(df)
    if low.empty:
        st.success("Nothing needs reordering right now.")
    else:
        st.dataframe(low[["product_name", "current_stock", "reorder_level"]],
                     hide_index=True)

with tab_data:
    st.dataframe(df, hide_index=True)