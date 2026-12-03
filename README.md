<div align="center">

# 📦 Smart Inventory & AI Product Discovery Tool

### **Sai Krupa Xerox & Stationery** — *Barkatpura, Hyderabad*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF_Search-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Gemini API](https://img.shields.io/badge/Gemini_3.5_Flash--Lite-AI_Finder-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)

*A local-first counter inventory manager, profit analyzer, and AI restocking assistant built for daily shop operations.*

[Features](#-core-features) •
[Architecture](#-system-architecture) •
[Project Structure](#-project-structure) •
[Getting Started](#-getting-started)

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

> **💡 Why This Was Built**
> Managing hundreds of fast-moving stationery and printing SKUs — from Classmate notebooks and Apsara pencils to Hauser ball pens, JK Copier A4 reams, and spiral binding coils — previously relied on manual register checks. This tool gives **Nagaraj** instant visibility into low-stock items, high-margin brands, and trending wholesale restock options right from the shop counter.

---

## ✨ Core Features

| Module | Capability | How It Helps at the Counter |
| :--- | :--- | :--- |
| 🔍 **Typo-Tolerant Search** | Character n-gram TF-IDF + Cosine Similarity (`3–4` char chunks) | Typing `"hawser"` still surfaces **Hauser** pens alongside same-brand and same-category recommendations. |
| 💰 **Margin & Brand Analytics** | Live unit profit, stock valuation and `brand_items_by_profit()` | Ranks brands and SKUs from highest profit to lowest, so restock budgets go to the top earners. |
| 🚨 **Automated Reorder Alerts** | Real-time threshold checks (`stock_qty <= reorder_level`) | Flags fast-depleting items like A4 reams or correction pens before shelves run empty. |
| 📝 **Safe CSV Live Editor** | Interactive `st.data_editor` + schema-enforced `save_data()` | Lets staff update stock counts directly in the browser without corrupting `data.csv` headers. |
| 🤖 **AI Product Discovery** | Gemini API (`gemini-3.5-flash-lite`) + Pydantic JSON schemas | Fetches fast-selling Indian stationery models with estimated `₹` retail and wholesale prices. |

---

## 🏗️ System Architecture

The app is split into three layers: a CSV data store, an analytics/search engine, and a Streamlit counter UI. The AI finder is a separate module that reads the Gemini API key from `.env` and feeds its results into the UI.

```mermaid
flowchart LR
    A[("📄 data.csv<br/>Store Inventory")] <--> B["📊 analysis.py<br/>Pandas + TF-IDF Search"]
    B <--> C["🖥️ app.py<br/>Streamlit Counter UI"]
    D["🔑 .env<br/>GEMINI_API_KEY"] --> E["🤖 ai_finder.py<br/>Gemini 3.5 Flash-Lite + Pydantic"]
    E --> C
```

---

## 📁 Project Structure

```text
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
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- A **Google AI Studio API key** for the AI Product Discovery module ([get one here](https://aistudio.google.com/))

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd Smart-Inventory-Tool
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure your API key

Create a file named `.env` in the project root and add:

```env
GEMINI_API_KEY=your_google_ai_studio_api_key_here
```

> ⚠️ **Never commit `.env`.** It is already listed in `.gitignore` to keep your key private.

### 5. Run the app

```bash
streamlit run app.py
```

Streamlit will open the counter dashboard in your browser (by default at `http://localhost:8501`).

---

## Demo Video

**[Watch the 3-Minute Working Demo of INTORY](https://drive.google.com/file/d/1cignLQFIpNQxz2Hqg6iRKj0xUqTJW_QX/view?usp=sharing)** 

<div align="center">

**Built with ❤️ for Sai Krupa Xerox & Stationery, Barkatpura**

</div>