"""analysis.py - the brain of Smart-Inventory-tool.
No screen code here: it only loads the CSV and does the calculations.
"""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

NUMBER_COLUMNS = ["current_stock", "selling_price", "cost_price",
                  "units_sold", "reorder_level"]
REQUIRED_COLUMNS = ["product_id", "product_name", "category"] + NUMBER_COLUMNS


def load_data(source):
    """Read the CSV. Blank cells and 'NA' both become 'no value' (NaN)."""
    df = pd.read_csv(source, dtype=str)
    df.columns = [c.strip() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("These columns are missing from the CSV: " + ", ".join(missing))

    for col in ["product_id", "product_name", "category"]:
        df[col] = df[col].str.strip()
    for col in NUMBER_COLUMNS:
        # errors="coerce" turns blanks and "NA" into NaN instead of crashing
        df[col] = pd.to_numeric(df[col].str.strip(), errors="coerce")
    return df


def count_entries(df):
    """How many real numbers are filled in."""
    return int(df[NUMBER_COLUMNS].notna().sum().sum())


def add_metrics(df):
    """Add revenue, profit, margin and a stock status to every row."""
    df = df.copy()
    df["revenue"] = df["selling_price"] * df["units_sold"]
    df["profit"] = (df["selling_price"] - df["cost_price"]) * df["units_sold"]

    safe_selling = df["selling_price"].replace(0, pd.NA)
    df["margin_pct"] = pd.to_numeric(
        (df["selling_price"] - df["cost_price"]) / safe_selling * 100,
        errors="coerce",
    ).clip(lower=0, upper=100)

    def stock_status(row):
        if pd.isna(row["current_stock"]) or pd.isna(row["reorder_level"]):
            return "-"
        return "REORDER" if row["current_stock"] <= row["reorder_level"]+5 else "OK"

    df["status"] = df.apply(stock_status, axis=1)
    return df


def top_sellers(df, n=10):
    """Items sold the most, highest first."""
    rows = df[df["units_sold"].notna()]
    return rows.sort_values("units_sold", ascending=False).head(n)


def top_profit(df, n=10):
    """Items that earned the most profit, highest first."""
    rows = df[df["profit"].notna()]
    return rows.sort_values("profit", ascending=False).head(n)


def reorder_list(df):
    """Items whose stock is at or below the owner's reorder level."""
    return df[df["status"] == "REORDER"]


def search_products(df, query):
    """Find products whose name or category contains the query string (case-insensitive)."""
    if not query or not query.strip():
        return pd.DataFrame()
    query = query.strip().lower()
    mask = (
        df["product_name"].str.lower().str.contains(query, na=False)
        | df["category"].str.lower().str.contains(query, na=False)
        | df["product_id"].str.lower().str.contains(query, na=False)
    )
    return df[mask]


def extract_brand(product_name):
    """Extract the leading brand token (e.g., 'Hauser' from 'Hauser Pens')."""
    if not isinstance(product_name, str) or not product_name.strip():
        return "Other"
    return product_name.strip().split()[0].title()


def brand_momentum(df):
    """Rank brands by total units sold and calculate their share of shop sales."""
    temp = df.copy()
    temp["brand"] = temp["product_name"].apply(extract_brand)
    grouped = (
        temp.groupby("brand", as_index=False)
        .agg(
            total_units=("units_sold", "sum"),
            total_revenue=("revenue", "sum"),
            product_count=("product_id", "count"),
        )
        .sort_values("total_units", ascending=False)
    )
    total_all = grouped["total_units"].sum()
    grouped["sales_share_pct"] = (grouped["total_units"] / total_all * 100) if total_all > 0 else 0
    return grouped


def semantic_search(df, query, top_k=6):
    """Rank products by TF-IDF cosine similarity (handles typos & related terms)."""
    if not query or not query.strip() or df.empty:
        return pd.DataFrame()

    corpus = (
        df["product_name"].fillna("")
        + " "
        + df["category"].fillna("")
        + " "
        + df["product_name"].apply(extract_brand)
    ).tolist()

    # Character n-grams catch typos ('hawser' -> 'hauser') and partial roots
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4))
    matrix = vectorizer.fit_transform(corpus)
    q_vec = vectorizer.transform([query.strip()])

    scores = cosine_similarity(q_vec, matrix).flatten()
    result = df.copy()
    result["match_score"] = (scores * 100).round(1)
    result = result[result["match_score"] > 12.0].sort_values("match_score", ascending=False)
    return result.head(top_k)


def related_products(df, product_name, top_k=5):
    """Find other products from the same brand or semantically similar category."""
    if df.empty:
        return pd.DataFrame()

    target_rows = df[df["product_name"] == product_name]
    if target_rows.empty:
        return pd.DataFrame()

    target = target_rows.iloc[0]
    target_brand = extract_brand(product_name)
    query_text = f"{target['product_name']} {target['category']} {target_brand}"

    similar = semantic_search(df, query_text, top_k=top_k + 1)
    similar = similar[similar["product_name"] != product_name].copy()
    similar["same_brand"] = similar["product_name"].apply(extract_brand) == target_brand
    return similar.head(top_k)


def save_data(df, destination):
    """Save the editable core columns back to a CSV file cleanly."""
    clean_df = df[REQUIRED_COLUMNS].copy()
    clean_df = clean_df.dropna(subset=["product_id", "product_name"], how="all")
    clean_df.to_csv(destination, index=False)


def brand_items_by_profit(df, brand_name):
    """Return all catalog items for a brand, sorted from highest profit to lowest."""
    if df.empty or not brand_name:
        return pd.DataFrame()
    temp = df.copy()
    temp["brand"] = temp["product_name"].apply(extract_brand)
    matched = temp[temp["brand"].str.lower() == brand_name.strip().lower()]
    return matched.sort_values("profit", ascending=False)