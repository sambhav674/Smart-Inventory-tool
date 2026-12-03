"""app.py - the screen (frontend) of Smart-Inventory-tool.
Run with:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import ai_finder
import analysis

MIN_ENTRIES = 20
DEFAULT_FILE = Path(__file__).parent / "data.csv"

st.set_page_config(
    page_title="INTORY a  Smart Inventory Tool",
    page_icon=":material/inventory_2:",
    layout="wide",
)

# Tighten top padding, hide Deploy button, and add theme-adaptive card polish
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@800&display=swap');
    </style>
    <h1 style="margin-bottom: 0.15rem; display: flex; align-items: baseline; gap: 14px;">
        <span style="
            font-family: 'Playfair Display', serif;
            font-size: 2.75rem;
            font-weight: 800;
            letter-spacing: 3px;
            background: linear-gradient(90deg, #7F1D1D, #B91C1C, #991B1B);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        ">INTORY</span>
        <span style="font-size: 1.15rem; font-weight: 500; letter-spacing: 0.5px; opacity: 0.85;">
            — Smart Inventory Tool
        </span>
    </h1>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(ttl=3600, show_spinner=False)
def cached_online_products(query: str, category: str = "") -> pd.DataFrame:
    return ai_finder.fetch_online_products(query, category=category, max_results=6)


# ---------- Sidebar: Data Upload & Status ----------
with st.sidebar:
    st.subheader(":material/upload_file: Data Source")
    uploaded = st.file_uploader("Upload your data CSV", type="csv")
    st.caption("No upload? Reads `data.csv` from the app folder.")
    st.divider()

try:
    raw = analysis.load_data(uploaded if uploaded else DEFAULT_FILE)
except FileNotFoundError:
    st.error("No data.csv found. Upload a CSV in the sidebar.", icon=":material/error:")
    st.stop()
except ValueError as err:
    st.error(str(err), icon=":material/error:")
    st.stop()

df = analysis.add_metrics(raw)

# ---------- Data Completeness Check ----------
entries = analysis.count_entries(df)
if entries == 0:
    st.info(
        "The data file has no numbers yet. Fill in the shop's real counts and prices, then reload.",
        icon=":material/info:",
    )
    st.stop()

with st.sidebar:
    st.subheader(":material/fact_check: Dataset Health")
    if entries < MIN_ENTRIES:
        st.warning(f"Only {entries}/{MIN_ENTRIES} entries filled.", icon=":material/warning:")
    else:
        st.success(f"{entries} entries filled", icon=":material/check_circle:")
    st.metric("Total Products", len(df))

# ---------- Header ----------

st.caption("Sai Krupa Xerox & Stationery — Sales, Margins & Reorder Intelligence")

# ---------- Summary KPI Cards ----------
total_revenue = df["revenue"].sum()
total_profit = df["profit"].sum()
overall_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
need_reorder = len(analysis.reorder_list(df))

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c2.metric("Total Profit", f"₹{total_profit:,.0f}", delta=f"{overall_margin:.1f}% margin")
c3.metric("Catalog Size", f"{len(df)} items")
c4.metric(
    "Items to Reorder",
    need_reorder,
    delta="All stocked" if need_reorder == 0 else f"{need_reorder} low",
    delta_color="normal" if need_reorder == 0 else "inverse",
)

st.write("")

# ---------- Tabs ----------
tab_search, tab_procure, tab_sell, tab_profit, tab_reorder, tab_data = st.tabs([
    ":material/search: Search Product",
    ":material/shopping_bag: Smart Buy & Brands",
    ":material/trending_up: Top Sellers",
    ":material/payments: Profit Analysis",
    ":material/warning: Reorder List",
    ":material/table_chart: All Data",
])

with tab_search:
    best_seller_df = analysis.top_sellers(df, n=1)
    default_name = best_seller_df.iloc[0]["product_name"] if not best_seller_df.empty else ""

    with st.container(border=True):
        col_input, col_pick = st.columns([2, 2])
        with col_input:
            search_query = st.text_input(
                "AI Semantic Search (name, brand, category, or typo-tolerant query)",
                placeholder="e.g., Hauser, Hawser, Spiral, Exam Pens...",
            )
        with col_pick:
            all_names = df["product_name"].dropna().tolist()
            default_idx = all_names.index(default_name) if default_name in all_names else 0
            selected_product = st.selectbox(
                "Or pick directly (defaults to #1 Most Sold)",
                options=all_names,
                index=default_idx,
            )

    if search_query.strip():
        matches = analysis.semantic_search(df, search_query)
        if matches.empty:
            st.warning(f"No products found matching '{search_query}'.", icon=":material/search_off:")
            item = None
        else:
            item = matches.iloc[0]
            if len(matches) > 1:
                match_options = [
                    f"{row['product_name']} ({row['match_score']:.0f}% match)"
                    for _, row in matches.iterrows()
                ]
                chosen_label = st.selectbox(
                    f"Found {len(matches)} semantic matches — select one to inspect:",
                    match_options,
                )
                chosen_idx = match_options.index(chosen_label)
                item = matches.iloc[chosen_idx]
    else:
        matches = df[df["product_name"] == selected_product]
        item = matches.iloc[0] if not matches.empty else None

    if item is not None:
        # 1. Selected Product Detail Card
        with st.container(border=True):
            header_col, badge_col = st.columns([4, 1])
            header_col.subheader(f"{item['product_name']}")
            item_brand = analysis.extract_brand(item["product_name"])
            header_col.caption(
                f"Product ID: `{item['product_id']}`  •  Brand: **{item_brand}**  •  Category: **{item['category']}**"
            )

            if item["status"] == "REORDER":
                badge_col.error("REORDER NEEDED", icon=":material/warning:")
            elif item["status"] == "OK":
                badge_col.success("STOCK OK", icon=":material/check_circle:")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Units Sold", f"{int(item['units_sold'])}" if pd.notna(item["units_sold"]) else "N/A")
            m2.metric("Total Revenue", f"₹{item['revenue']:,.0f}" if pd.notna(item["revenue"]) else "N/A")
            m3.metric("Total Profit", f"₹{item['profit']:,.0f}" if pd.notna(item["profit"]) else "N/A")
            m4.metric("Profit Margin", f"{item['margin_pct']:.1f}%" if pd.notna(item["margin_pct"]) else "N/A")

            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Selling Price", f"₹{item['selling_price']:,.2f}" if pd.notna(item["selling_price"]) else "N/A")
            s2.metric("Cost Price", f"₹{item['cost_price']:,.2f}" if pd.notna(item["cost_price"]) else "N/A")
            s3.metric("Current Stock", f"{int(item['current_stock'])}" if pd.notna(item["current_stock"]) else "N/A")
            s4.metric("Reorder Level", f"{int(item['reorder_level'])}" if pd.notna(item["reorder_level"]) else "N/A")

        # 2. Brand Momentum & Same-Brand / Semantically Related Products
        brand_df = analysis.brand_momentum(df)
        brand_row = brand_df[brand_df["brand"] == item_brand]

        if not brand_row.empty and brand_row.iloc[0]["sales_share_pct"] >= 12.0:
            share = brand_row.iloc[0]["sales_share_pct"]
            brand_units = int(brand_row.iloc[0]["total_units"])
            st.info(
                f"**Fast-Selling Brand Alert ({item_brand}):** `{item_brand}` products account for "
                f"**{share:.1f}%** ({brand_units} units) of total shop sales. Check sibling {item_brand} "
                f"and related items below to bundle or restock.",
                icon=":material/local_fire_department:",
            )

        related = analysis.related_products(df, item["product_name"], top_k=6)
        if not related.empty:
            with st.container(border=True):
                st.markdown(f"**:material/auto_awesome: Other `{item_brand}` & Semantically Similar Products**")
                st.dataframe(
                    related[["product_name", "same_brand", "category", "units_sold", "current_stock", "profit", "match_score"]],
                    hide_index=True,
                    use_container_width=True,
                    column_config={
                        "product_name": "Product",
                        "same_brand": st.column_config.CheckboxColumn("Same Brand"),
                        "category": "Category",
                        "units_sold": st.column_config.NumberColumn("Units Sold", format="%d"),
                        "current_stock": st.column_config.NumberColumn("Stock", format="%d"),
                        "profit": st.column_config.NumberColumn("Profit", format="₹%,.0f"),
                        "match_score": st.column_config.ProgressColumn(
                            "AI Similarity", format="%.0f%%", min_value=0, max_value=100
                        ),
                    },
                )

with tab_procure:
    st.caption(
        "Select a high-profit item or brand to inspect all its products in your store "
        "(ranked most profitable to lowest) and fetch live online models via Gemini + Google Search."
    )

    profit_ranked = df.sort_values("profit", ascending=False).dropna(subset=["product_name"])

    with st.container(border=True):
        col_prod, col_brand = st.columns([2, 1.5])
        with col_prod:
            ranked_labels = [
                f"{row['product_name']} (₹{row['profit']:,.0f} profit)"
                for _, row in profit_ranked.iterrows()
            ]
            chosen_ranked = st.selectbox(
                "1. Pick a product (ordered Most Profitable → Lowest)",
                options=ranked_labels,
                index=0,
                key="procure_prod_select",
            )
            selected_row = profit_ranked.iloc[ranked_labels.index(chosen_ranked)]
            detected_brand = analysis.extract_brand(selected_row["product_name"])

        with col_brand:
            all_brands = sorted(df["product_name"].dropna().apply(analysis.extract_brand).unique().tolist())
            brand_idx = all_brands.index(detected_brand) if detected_brand in all_brands else 0
            active_brand = st.selectbox(
                "2. Or filter directly by Brand",
                options=all_brands,
                index=brand_idx,
                key="procure_brand_select",
            )

    # --- Section A: All Store Products for This Brand (Most Profitable -> Lowest) ---
    brand_catalog = analysis.brand_items_by_profit(df, active_brand)
    with st.container(border=True):
        st.markdown(f"**:material/storefront: All `{active_brand}` Products in Your Shop (Most Profitable First)**")
        if brand_catalog.empty:
            st.info(f"No items found under brand `{active_brand}`.", icon=":material/info:")
        else:
            st.dataframe(
                brand_catalog[
                    ["product_id", "product_name", "category", "profit", "margin_pct", "units_sold", "current_stock", "status"]
                ],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "product_id": "ID",
                    "product_name": "Product",
                    "category": "Category",
                    "profit": st.column_config.NumberColumn("Total Profit", format="₹%,.0f"),
                    "margin_pct": st.column_config.ProgressColumn("Margin %", format="%.1f%%", min_value=0, max_value=100),
                    "units_sold": st.column_config.NumberColumn("Units Sold", format="%d"),
                    "current_stock": st.column_config.NumberColumn("In Stock", format="%d"),
                    "status": "Stock Status",
                },
            )

    # --- Section B: AI Similar Alternatives in Your Catalog ---
    ai_similar = analysis.related_products(df, selected_row["product_name"], top_k=5)
    if not ai_similar.empty:
        with st.container(border=True):
            st.markdown(f"**:material/auto_awesome: AI-Matched Similar Products in Store (`{selected_row['product_name']}`)**")
            st.dataframe(
                ai_similar[["product_name", "category", "profit", "units_sold", "current_stock", "match_score"]],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "product_name": "Product",
                    "category": "Category",
                    "profit": st.column_config.NumberColumn("Total Profit", format="₹%,.0f"),
                    "units_sold": st.column_config.NumberColumn("Units Sold", format="%d"),
                    "current_stock": st.column_config.NumberColumn("In Stock", format="%d"),
                    "match_score": st.column_config.ProgressColumn("AI Similarity", format="%.0f%%", min_value=0, max_value=100),
                },
            )

    # --- Section C: Live Fetched Online Products via Gemini API ---
    with st.container(border=True):
        st.markdown(f"**:material/travel_explore: Fetch `{active_brand}` or Other Brand Models Online (Gemini AI)**")
        col_q, col_cat, col_btn = st.columns([2.5, 1.5, 1])
        with col_q:
            online_brand_input = st.text_input(
                "Brand or product to fetch online",
                value=active_brand,
                key=f"fetch_brand_{active_brand}",
                placeholder="e.g., Hauser, Pentonic, Cello, A4 Copier...",
            )
        with col_cat:
            online_cat_input = st.text_input(
                "Category filter",
                value=str(selected_row["category"]),
                key=f"fetch_cat_{active_brand}",
            )
        with col_btn:
            st.write("")
            st.write("")
            fetch_clicked = st.button(
                "Fetch Online",
                type="primary",
                icon=":material/cloud_download:",
                use_container_width=True,
                key="fetch_online_btn",
            )

        if fetch_clicked:
            cached_online_products.clear()

        try:
            with st.spinner(f"Asking Gemini + Google Search for top `{online_brand_input}` products..."):
                online_df = cached_online_products(online_brand_input, online_cat_input)
        except RuntimeError as err:
            st.warning(str(err), icon=":material/key:")
            online_df = pd.DataFrame()
        except Exception as err:
            st.error(f"Gemini API error: {err}", icon=":material/error:")
            online_df = pd.DataFrame()

        if not online_df.empty:
            existing_lower = df["product_name"].str.lower().tolist()
            online_df["in_shop"] = online_df["product_name"].apply(
                lambda name: any(w in existing for existing in existing_lower for w in name.lower().split()[:2])
            )

            st.dataframe(
                online_df[["product_name", "est_price", "source", "why_stock", "in_shop"]],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "product_name": "Fetched Online Product",
                    "est_price": st.column_config.NumberColumn("Est. Price (₹)", format="₹%.2f"),
                    "source": "Marketplace",
                    "why_stock": "Why Stock This",
                    "in_shop": st.column_config.CheckboxColumn("Already in Shop?"),
                },
            )

            # 1-Click Add a Fetched Online Product into data.csv
            if uploaded is None:
                add_col1, add_col2 = st.columns([3, 1])
                with add_col1:
                    to_add_name = st.selectbox(
                        "Want to stock one of these? Select to add to your catalog:",
                        options=online_df["product_name"].tolist(),
                        key="online_add_select",
                    )
                with add_col2:
                    st.write("")
                    st.write("")
                    if st.button("Add to data.csv", icon=":material/add_shopping_cart:", use_container_width=True):
                        chosen_online = online_df[online_df["product_name"] == to_add_name].iloc[0]
                        next_num = len(df) + 1
                        new_row = pd.DataFrame([{
                            "product_id": f"P{next_num:03d}",
                            "product_name": chosen_online["product_name"],
                            "category": online_cat_input or "General",
                            "current_stock": 0,
                            "selling_price": chosen_online["est_price"] or 0.0,
                            "cost_price": 0.0,
                            "units_sold": 0,
                            "reorder_level": 10,
                        }])
                        combined = pd.concat([df[analysis.REQUIRED_COLUMNS], new_row], ignore_index=True)
                        try:
                            analysis.save_data(combined, DEFAULT_FILE)
                            st.toast(f"Added '{to_add_name}' to data.csv!", icon=":material/check_circle:")
                            st.rerun()
                        except PermissionError:
                            st.error("Close `data.csv` in Excel before adding new products.", icon=":material/lock:")

with tab_sell:
    n = st.slider("How many items to show", 5, 30, 10, key="n_sell")
    top = analysis.top_sellers(df, n)
    if top.empty:
        st.info("Fill the units_sold column to see top sellers.", icon=":material/info:")
    else:
        chart_col, table_col = st.columns([1.2, 1])
        with chart_col:
            with st.container(border=True):
                st.markdown("**Units Sold by Product**")
                st.bar_chart(top.set_index("product_name")["units_sold"], color="#2563EB")
        with table_col:
            st.dataframe(
                top[["product_name", "category", "units_sold", "revenue"]],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "product_name": "Product",
                    "category": "Category",
                    "units_sold": st.column_config.NumberColumn("Units Sold", format="%d"),
                    "revenue": st.column_config.NumberColumn("Revenue", format="₹%,.0f"),
                },
            )

with tab_profit:
    n = st.slider("How many items to show", 5, 30, 10, key="n_profit")
    top = analysis.top_profit(df, n)
    if top.empty:
        st.info("Fill selling_price, cost_price and units_sold to see profit.", icon=":material/info:")
    else:
        chart_col, table_col = st.columns([1.1, 1.3])
        with chart_col:
            with st.container(border=True):
                st.markdown("**Total Profit Earned (₹)**")
                st.bar_chart(top.set_index("product_name")["profit"], color="#16A34A")
        with table_col:
            st.dataframe(
                top[["product_name", "selling_price", "cost_price", "units_sold", "profit", "margin_pct"]].round(1),
                hide_index=True,
                use_container_width=True,
                column_config={
                    "product_name": "Product",
                    "selling_price": st.column_config.NumberColumn("Sell Price", format="₹%.2f"),
                    "cost_price": st.column_config.NumberColumn("Cost Price", format="₹%.2f"),
                    "units_sold": st.column_config.NumberColumn("Sold", format="%d"),
                    "profit": st.column_config.NumberColumn("Profit", format="₹%,.0f"),
                    "margin_pct": st.column_config.ProgressColumn(
                        "Margin %", format="%.1f%%", min_value=0, max_value=100
                    ),
                },
            )

with tab_reorder:
    low = analysis.reorder_list(df)
    if low.empty:
        st.success(
            "Nothing needs reordering right now — all items are above their reorder levels.",
            icon=":material/check_circle:",
        )
    else:
        st.dataframe(
            low[["product_name", "category", "current_stock", "reorder_level"]],
            hide_index=True,
            use_container_width=True,
            column_config={
                "product_name": "Product",
                "category": "Category",
                "current_stock": st.column_config.NumberColumn("Current Stock", format="%d"),
                "reorder_level": st.column_config.NumberColumn("Reorder Level", format="%d"),
            },
        )

with tab_data:
    st.caption(
        "Double-click any cell to edit stock, prices, or units sold. "
        "Use the bottom row to add new products, then click **Save Changes**."
    )

    editable_cols = [
        "product_id",
        "product_name",
        "category",
        "current_stock",
        "selling_price",
        "cost_price",
        "units_sold",
        "reorder_level",
    ]
    editor_input = df[editable_cols].copy()
    editor_input["selling_price"] = editor_input["selling_price"].astype(float)
    editor_input["cost_price"] = editor_input["cost_price"].astype(float)

    edited_df = st.data_editor(
        editor_input,
        num_rows="dynamic",
        hide_index=True,
        use_container_width=True,
        key="inventory_editor",
        column_config={
            "product_id": st.column_config.TextColumn("ID", required=True),
            "product_name": st.column_config.TextColumn("Product Name", required=True),
            "category": st.column_config.TextColumn("Category", required=True),
            "current_stock": st.column_config.NumberColumn("Stock", min_value=0, step=1, format="%d"),
            "selling_price": st.column_config.NumberColumn("Sell Price (₹)", min_value=0.0, step=0.01, format="₹%.2f"),
            "cost_price": st.column_config.NumberColumn("Cost Price (₹)", min_value=0.0, step=0.01, format="₹%.2f"),
            "units_sold": st.column_config.NumberColumn("Units Sold", min_value=0, step=1, format="%d"),
            "reorder_level": st.column_config.NumberColumn("Reorder Level", min_value=0, step=1, format="%d"),
        },
    )

    btn_col1, btn_col2, _ = st.columns([1.2, 1.2, 3])
    with btn_col1:
        if uploaded is None:
            if st.button("Save Changes to data.csv", type="primary", icon=":material/save:", use_container_width=True):
                try:
                    analysis.save_data(edited_df, DEFAULT_FILE)
                    st.toast("Saved updates to data.csv!", icon=":material/check_circle:")
                    st.rerun()
                except PermissionError:
                    st.error(
                        "Cannot save because `data.csv` is open in another program (like Excel). "
                        "Close `data.csv` and try again.",
                        icon=":material/lock:",
                    )
        else:
            st.caption("Uploaded file mode: download your updated CSV on the right.")

    with btn_col2:
        updated_with_metrics = analysis.add_metrics(edited_df)
        csv_bytes = updated_with_metrics[editable_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Updated CSV",
            data=csv_bytes,
            file_name="updated_inventory.csv",
            mime="text/csv",
            icon=":material/download:",
            use_container_width=True,
        )