🍬 Nassau Candy Distributor — Sales, Profit & Shipping Analysis

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ram-patel2112-nassau--nassau-route-efficiency-projectapp-8ref96.streamlit.app/)

**[Open the live dashboard](https://ram-patel2112-nassau--nassau-route-efficiency-projectapp-8ref96.streamlit.app/)**

## 📌 Project Overview

This project explores Nassau Candy Distributor's recorded sales, gross profit, product performance and order-to-ship date gaps. The interactive Streamlit dashboard brings together three report pages with shared filters and insights that update with the current selection. A Power BI report, analysis notebook and PDF summaries are also included.

The source dates show unusually long order-to-ship gaps. Their business meaning needs validation before drawing conclusions about actual shipping speed or delays.

## 🔍 Dashboard Features

- **Executive Overview** — Sales, gross profit, gross margin and distinct order count, with regional sales, monthly trends and top products.
- **Product & Regional Performance** — Product sales and profit comparisons, division sales share, product details and profit by region.
- **Shipping Analysis** — Recorded date-gap statistics, a 90-day bin distribution, ship-mode comparisons and a details table.
- **Shared filters** — Region, Division and Order Year apply across all three pages.
- **Dynamic insights** — Narrative summaries update when filters change.

## 📊 Key Findings

The figures below use the full source dataset.

| Metric | Value |
| --- | ---: |
| Source rows / order lines | 10,194 |
| Distinct orders | 8,549 |
| Total sales | 141,783.63 |
| Gross profit | 93,442.80 |
| Gross margin | 65.91% |
| Total units | 38,654 |
| Leading region by sales | Pacific — 46,301.53 |
| Leading product by sales | Wonka Bar - Triple Dazzle Caramel — 28,485.00 |
| Average recorded date gap | 1,320.84 days |
| Recorded date-gap range | 904–1,642 days |

Gross margin is calculated as total gross profit divided by total sales. Monetary values are shown in the source units because the currency has not been confirmed. One order can contain multiple lines.

## 🛠 Tech Stack

| Component | Technology |
| --- | --- |
| Language | Python |
| Data processing | Pandas, NumPy |
| Dashboard | Streamlit |
| Visualization | Plotly Express, Plotly Graph Objects |
| Additional reporting | Power BI, Jupyter Notebook, PDF |

## 📁 Project Structure

```text
Nassau-Candy-Shipping-Route-Efficiency-Analysis/
├── README.md
└── Nassau_Route_Efficiency_Project/
    ├── app.py
    ├── requirements.txt
    ├── .streamlit/
    │   └── config.toml
    ├── Nassau Candy Distributor.csv
    ├── Nassau Candy Distributor.ipynb
    ├── Nassau Candy Executive Report.pbix
    ├── Nassau Candy Distributor Report.pdf
    └── Nassau Candy Distributor Executive Summary.pdf
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/ram-patel2112/Nassau-Candy-Shipping-Route-Efficiency-Analysis.git
cd Nassau-Candy-Shipping-Route-Efficiency-Analysis/Nassau_Route_Efficiency_Project
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the dashboard

```bash
python -m streamlit run app.py
```

Open the local address shown in the terminal. You can also use the live dashboard link at the top of this README.

## 📚 Reports and Analysis

- [Power BI executive report](Nassau_Route_Efficiency_Project/Nassau%20Candy%20Executive%20Report.pbix)
- [Analysis notebook](Nassau_Route_Efficiency_Project/Nassau%20Candy%20Distributor.ipynb)
- [Detailed report](Nassau_Route_Efficiency_Project/Nassau%20Candy%20Distributor%20Report.pdf)
- [Executive summary](Nassau_Route_Efficiency_Project/Nassau%20Candy%20Distributor%20Executive%20Summary.pdf)

## 👤 Author

**Ram Patel**  
BCA Final Year · Batch 2023–2026  
Unified Mentor — Data Analyst Internship

## 📄 Project Context

Developed as part of the Unified Mentor Data Analyst Internship program. Review the dataset's applicable terms before reusing or redistributing it.
