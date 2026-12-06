# E-commerce Business Analytics

An end-to-end, portfolio-ready business analytics project using Python, SQL, and Streamlit. It analyzes sales performance, product/category profitability, customer behavior, marketing channels, payment preferences, and order fulfilment.

> **Dataset note:** The included dataset is synthetic and generated for this portfolio project. It is designed to resemble an Indian e-commerce business; it is not real customer or company data.

## Business problem
An online retailer wants to understand what drives revenue and profit, which products and channels perform best, how customers behave, and where operational issues exist.

## Key questions
1. How are revenue, orders, average order value (AOV), and profit changing over time?
2. Which categories and products contribute the most revenue and gross profit?
3. Which acquisition channels bring in the most valuable orders?
4. Which regions and cities contribute most to sales?
5. What share of orders are delivered, cancelled, or returned?
6. Which customers are repeat buyers, and how concentrated is revenue?

## Project structure
```text
ecommerce-business-analytics/
├── data/
│   ├── orders.csv
│   └── order_items.csv
├── reports/
│   └── executive_summary.md
├── sql/
│   └── analysis_queries.sql
├── src/
│   ├── analysis.py
│   └── dashboard.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Tech stack
- Python: pandas, NumPy, Matplotlib
- SQL: SQLite-compatible analytical queries
- Dashboard: Streamlit
- Data: CSV

## Run locally
Python 3.10+ recommended.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run analysis and export KPI tables
python src/analysis.py

# 4. Launch interactive dashboard
streamlit run src/dashboard.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## KPI definitions
- **Net revenue:** Order value for Delivered orders only, excluding cancelled and returned orders.
- **Orders:** Count of Delivered orders.
- **AOV:** Net revenue / Delivered orders.
- **Gross profit:** Net revenue less estimated item cost for Delivered orders. Shipping income and other operating costs are not included.
- **Gross margin:** Gross profit / Net revenue.
- **Repeat customer rate:** Delivered-order customers with more than one delivered order / all delivered-order customers.
- **Cancellation rate:** Cancelled orders / all orders.
- **Return rate:** Returned orders / all orders.

## Important methodology
- The analysis treats `Delivered` as realized sales. Cancelled and Returned orders are excluded from realized revenue and profit.
- Product costs are estimated from `unit_cost` in `order_items.csv`.
- Order-level revenue is allocated to product categories in proportion to item gross sales after discounts. Shipping fees are not allocated to categories.
- This is a demonstration dataset. Findings should be described as insights from the synthetic dataset, not claims about a real company.

## Suggested resume entry
**E-commerce Business Analytics | Python, SQL, Streamlit**
- Built an end-to-end analytics solution on 2,500 synthetic e-commerce orders using Python, pandas, SQL, and Streamlit.
- Analyzed revenue, AOV, gross profit, product/category performance, customer retention, acquisition channels, and fulfilment outcomes.
- Developed an interactive dashboard with date, region, and category filters and generated actionable business recommendations.

Replace the project link with your public GitHub repository URL after publishing it.

## Publish to GitHub
1. Create a new public repository named `ecommerce-business-analytics` on GitHub.
2. Extract this ZIP file.
3. Open a terminal in the extracted project folder and run:

```bash
git init
git add .
git commit -m "Add e-commerce business analytics project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ecommerce-business-analytics.git
git push -u origin main
```

4. Replace `YOUR-USERNAME` with your GitHub username.
5. Add the resulting repository URL to your resume.

## Interview talking points
- Explain why cancelled and returned orders are excluded from realized sales.
- Explain the difference between revenue, gross profit, and gross margin.
- Describe how product-level costs are joined to order-level sales.
- Discuss limitations of synthetic data and what additional real-world data you would request (ad spend, returns reason, inventory, customer acquisition cost).
