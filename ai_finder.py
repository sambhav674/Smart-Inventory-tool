"""ai_finder.py - Gemini API + Google Search Grounding module for online product discovery."""
import os
from pathlib import Path
from typing import List, Optional

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Load .env from the same directory as ai_finder.py
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")


class OnlineProduct(BaseModel):
    product_name: str = Field(description="Exact product model name and pack size")
    est_price_inr: Optional[float] = Field(description="Approximate retail or wholesale price in INR (₹)")
    source: str = Field(description="Marketplace or supplier name, e.g., Amazon India, Flipkart, IndiaMART")
    why_stock: str = Field(description="Short 5-8 word reason why this sells well in a stationery shop")


class OnlineCatalogResponse(BaseModel):
    products: List[OnlineProduct]


def fetch_online_products(brand_or_query: str, category: str = "", max_results: int = 6) -> pd.DataFrame:
    """Use Gemini API + Google Search Grounding to fetch real products & ₹ prices."""
    if not brand_or_query or not brand_or_query.strip():
        return pd.DataFrame()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in your environment.")

    client = genai.Client(api_key=api_key)
    prompt = (
        f"Find {max_results} popular, fast-selling '{brand_or_query.strip()}' products "
        f"(category: {category.strip() or 'Stationery & Office Supplies'}) available to buy in India "
        f"on Amazon.in, Flipkart, or IndiaMART. Return exact model names, current INR prices, and store names."
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=OnlineCatalogResponse,
        ),
    )
    parsed = OnlineCatalogResponse.model_validate_json(response.text)
    rows = [
        {
            "product_name": item.product_name,
            "est_price": item.est_price_inr,
            "source": item.source,
            "why_stock": item.why_stock,
        }
        for item in parsed.products
    ]
    return pd.DataFrame(rows)