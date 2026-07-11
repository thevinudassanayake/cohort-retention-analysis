# Customer Cohort Retention & Lifetime Value (LTV) Analysis

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-green)](https://pandas.pydata.org)
[![SQLite](https://img.shields.io/badge/SQLite-Database-lightblue)](https://sqlite.org)
[![Plotly](https://img.shields.io/badge/Plotly-Visualization-purple)](https://plotly.com)

An end-to-end Python analytics pipeline that simulates, processes, and visualizes **customer cohort retention** and **Customer Lifetime Value (LTV)** for an e-commerce business. Built to demonstrate industry-standard analytical skills used by Reporting Analysts, Business Analysts, BI Developers, and Product Analysts.

---

## 🚀 Features

- **Synthetic Data Generator** – Simulates realistic customer purchase behavior with exponential retention decay curves across 18 months of cohort data
- **Pandas Cohort Engine** – Groups customers by acquisition month, pivots data into cohort retention matrices, and computes cumulative LTV per cohort
- **SQL Analytics Layer** – Executes aggregations using an in-memory **SQLite** database (CTEs, GROUP BY, aggregates)
- **Interactive Dashboard** – Responsive dark-mode HTML dashboard powered by **Plotly.js** with:
  - Monthly cohort retention heatmap (color-coded by retention %)
  - Cumulative Customer LTV curves per cohort
  - Revenue breakdown by product category
  - Key business metric scorecards

---

## 📁 Project Structure

```
cohort-retention-analysis/
│
├── generate_data.py     # Synthetic transaction data generator
├── pipeline.py          # Cohort analysis + SQL engine → outputs data.js
├── dashboard.html       # Interactive Plotly.js analytics dashboard
├── README.md            # Project documentation & interview prep guide
│
├── transactions.csv     # (Generated) Raw transaction records
└── data.js              # (Generated) Pre-processed data for dashboard
```

---

## ⚡ Quick Start

### Requirements
```bash
pip install pandas
```

### Step 1 – Generate Data
```bash
python generate_data.py
```
Creates `transactions.csv` with ~4,300 realistic transactions across 1,400+ customers.

### Step 2 – Run the Analytics Pipeline
```bash
python pipeline.py
```
Processes cohorts, runs SQL queries, outputs metrics to `data.js`.

### Step 3 – Open the Dashboard
Double-click `dashboard.html` in your file explorer. Opens in any browser — no server needed.

---

## 📊 Sample Output Metrics

| Metric | Value |
|--------|-------|
| Total Revenue Analyzed | ~$306,000 |
| Total Customers | 1,486 |
| Average Order Value | ~$70.87 |
| Month 1 Avg Retention | ~46.7% |
| Month 6 Avg Retention | ~12.4% |

---

## 🧠 Core Concepts

### Retention Rate
$$R_t = \frac{\text{Active Customers at Month } t}{\text{Cohort Size at Month 0}} \times 100$$

### Cumulative LTV
$$LTV_t = \frac{\text{Cumulative Revenue Up To Month } t}{\text{Cohort Size at Month 0}}$$

---

## 💡 SQL Cohort Query

```sql
WITH cohort_signups AS (
    SELECT CustomerID,
           DATE_TRUNC('month', MIN(CAST(TransactionDate AS DATE))) AS signup_month
    FROM transactions GROUP BY CustomerID
),
customer_activity AS (
    SELECT t.CustomerID, s.signup_month,
           DATE_TRUNC('month', CAST(t.TransactionDate AS DATE)) AS active_month,
           (EXTRACT(year FROM active_month) - EXTRACT(year FROM signup_month)) * 12 +
           (EXTRACT(month FROM active_month) - EXTRACT(month FROM signup_month)) AS cohort_index
    FROM transactions t JOIN cohort_signups s ON t.CustomerID = s.CustomerID
),
cohort_sizes AS (
    SELECT signup_month, COUNT(DISTINCT CustomerID) AS cohort_size
    FROM cohort_signups GROUP BY signup_month
)
SELECT a.signup_month, s.cohort_size, a.cohort_index,
       COUNT(DISTINCT a.CustomerID) AS active_users,
       ROUND(COUNT(DISTINCT a.CustomerID) * 100.0 / s.cohort_size, 2) AS retention_pct
FROM customer_activity a
JOIN cohort_sizes s ON a.signup_month = s.signup_month
GROUP BY 1, 2, 3 ORDER BY signup_month, cohort_index;
```

---

## 👤 Author

**Thevinu Dassanayake**  
AI & Data Science Undergraduate, IIT Sri Lanka  
📧 thevinudassanayaka@gmail.com  
🔗 [LinkedIn](https://linkedin.com/in/thevinu-dassanayake-8178a841a/)
