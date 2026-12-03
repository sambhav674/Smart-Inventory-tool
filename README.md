<div align="center">

# 📦 Smart Inventory & AI Product Discovery Tool
### **Sai Krupa Xerox & Stationery** — *Barkatpura, Hyderabad*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF_Search-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Gemini API](https://img.shields.io/badge/Gemini_3.5_Flash--Lite-AI_Finder-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

*A local-first counter inventory manager, profit analyzer, and AI restocking assistant built for daily shop operations.*

</div>

---

## 🏪 Project & Store Profile

| Attribute | Details |
| :--- | :--- |
| **Business Name** | **Sai Krupa Xerox & Stationery** |
| **Store Location** | Street No. 10, Opp. SBI Bank, Barkatpura, Hyderabad, Telangana |
| **Store Owner** | **Nagaraj** |
| **Developer** | **Sambhav Vanigota** *(B.Tech CSE, Keshav Memorial Institute of Technology, Hyderabad)* |
| **Build Date** | December 3, 2026 |

> **Why This Was Built:** Managing hundreds of fast-moving stationery and printing SKUs—from Classmate notebooks and Apsara pencils to Hauser ball pens, JK Copier A4 reams, and spiral binding coils—previously relied on manual register checks. This tool gives **Nagaraj** instant visibility into low-stock items, high-margin brands, and trending wholesale restock options right from the shop counter.

---

## ✨ Core Features

| Module | Capability | How It Helps at the Counter |
| :--- | :--- | :--- |
| 🔍 **Typo-Tolerant Search** | Character n-gram TF-IDF + Cosine Similarity (`3–4` char chunks) | Typing `"hawser"` still surfaces **Hauser** pens alongside same-brand & category recommendations. |
| 💰 **Margin & Brand Analytics** | Live unit profit, stock valuation & `brand_items_by_profit()` | Ranks brands and SKUs from highest profit to lowest so restock budgets go to top earners. |
| 🚨 **Automated Reorder Alerts** | Real-time threshold checks (`stock_qty <= reorder_level`) | Flags fast-depleting items like A4 reams or correction pens before shelves run empty. |
| 📝 **Safe CSV Live Editor** | Interactive `st.data_editor` + schema-enforced `save_data()` | Lets staff update stock counts directly in the browser without corrupting `data.csv` headers. |
| 🤖 **AI Product Discovery** | Gemini API (`gemini-3.5-flash-lite`) + Pydantic JSON schemas | Fetches fast-selling Indian stationery models and estimated `₹` retail/wholesale prices. |

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A[("📄 data.csv\n(Store Inventory)")] <--> B["📊 analysis.py\n(Pandas + TF-IDF Search)"]
    B <--> C["🖥️ app.py\n(Streamlit Counter UI)"]
    D["🔑 .env\n(GEMINI_API_KEY)"] --> E["🤖 ai_finder.py\n(Gemini 3.5 Flash-Lite + Pydantic)"]
    E --> C

    Smart-Inventory-Tool/
├── 🖥️ app.py               # Main Streamlit UI, KPI cards, search tabs & interactive CSV editor
├── 📊 analysis.py          # Pandas metrics, TF-IDF semantic search, brand profit & CSV writer
├── 🤖 ai_finder.py         # Gemini API + Pydantic structured product discovery module
├── 📄 data.csv             # Store inventory dataset (SKU IDs, stock counts, cost/selling prices)
├── 📦 requirements.txt     # Pinned Python dependencies
├── 🔒 .env                 # Local API credentials (ignored by Git)
├── 🙈 .gitignore           # Protects .env, .venv/, __pycache__/, and *.py[cod]
├── 💬 ai-chats/            # Exported AI development & debugging transcripts
│   └── development-log.md
└── 📘 README.md            # Project documentation & engineering reflection

git clone <your-repo-url>
cd Smart-Inventory-Tool

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

GEMINI_API_KEY=your_google_ai_studio_api_key_here

streamlit run app.py