"""analysis.py - the brain of Smart-Inventory-tool.
No screen code here: it only loads the CSV and does the calculations.
"""
import pandas as pd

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
    """How many real numbers are filled in (the assessment needs at least 20)."""
    return int(df[NUMBER_COLUMNS].notna().sum().sum())


def add_metrics(df):
    """Add revenue, profit, margin and a stock status to every row."""
    df = df.copy()
    df["revenue"] = df["selling_price"] * df["units_sold"]
    df["profit"] = (df["selling_price"] - df["cost_price"]) * df["units_sold"]
    df["margin_pct"] = (df["selling_price"] - df["cost_price"]) / df["selling_price"] * 100

    def stock_status(row):
        if pd.isna(row["current_stock"]) or pd.isna(row["reorder_level"]):
            return "-"
        return "REORDER" if row["current_stock"] <= row["reorder_level"] else "OK"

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

def search_products(df,query):
    """Find products whose name or category contains the query string (case-insensitive)."""
    if not query or not query.strip():
        return pd.DataFrame()
    query = query.strip().lower()
    mask=(df["product_name"].str.lower().str.contains(query,na=False) 
          | df["category"].str.lower().str.contains(query,na=False)
          | df["product_id"].str.lower().str.contains(query,na=False))
    return df[mask]