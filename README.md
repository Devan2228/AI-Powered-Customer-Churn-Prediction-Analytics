# ChurnSense — Customer Churn Intelligence System

An end-to-end analytics project that predicts customer churn, identifies the key drivers behind it, and visualizes actionable insights for a business team — built using SQL, Python, Machine Learning, and Power BI.

## Business Problem

Companies usually know *which* customers are leaving, but not *why*. This project goes beyond a simple churn count — it predicts each customer's churn risk, explains what's driving that risk, and flags high-priority customers for retention outreach.

## Key Findings

- **Overall churn rate: 29.5%** across 2,000 customers
- **Contract type is the strongest churn signal** — month-to-month customers churn at **40.6%**, compared to just **8.5%** for two-year contracts (nearly 5x higher)
- **Fiber optic internet customers churn more (38.3%)** than DSL (24.2%) or no-internet customers (21.2%)
- **Electronic check payers churn the most (32.5%)** among payment methods
- **440 customers (22%)** are flagged High Risk, **832 (41.6%)** Medium Risk, **728 (36.4%)** Low Risk
- **$37,595/month in revenue** is currently at risk from churned customers
- Top predictive drivers (from the ML model): **tenure, total charges, contract length, monthly charges, and recent usage decline**

## Recommendation

Prioritize retention outreach for the 440 High Risk customers — especially those on month-to-month contracts with declining usage and recent complaints. Consider incentivizing contract upgrades (month-to-month → one/two-year) given the sharp churn drop-off at longer contract terms.

## Project Pipeline

```
Raw Data (telco_churn.csv)
        │
        ├── SQL (MySQL) ─────────────► Exploratory analysis:
        │                              churn rate by segment,
        │                              tenure, payment method
        │
        └── Python ──────────────────► EDA (cleaning, visualization)
                     │                 → telco_churn_cleaned.csv
                     │
                     └── ML Model ───► Logistic Regression + Random Forest
                                       → churn_predictions_for_powerbi.csv
                                       (adds ChurnProbability, RiskSegment)
                                              │
                                              └── Power BI ──► Interactive dashboard
```

SQL and Python both explore the same raw dataset independently (to demonstrate SQL proficiency). Python's output feeds forward into Power BI, which is the final, business-facing layer.

## Tech Stack

- **SQL (MySQL)** — data exploration, aggregation queries
- **Python** — pandas, matplotlib, seaborn (EDA), scikit-learn (ML)
- **Machine Learning** — Logistic Regression, Random Forest
- **Power BI** — interactive dashboard, DAX measures

## Model Performance

| Metric | Logistic Regression | Random Forest |
|---|---|---|
| Accuracy | 74.3% | 70.5% |
| Precision | 0.59 | 0.50 |
| Recall | 0.41 | 0.57 |
| F1 Score | 0.48 | 0.53 |
| ROC-AUC | 0.794 | 0.771 |

Random Forest was selected for the final risk scoring despite a slightly lower ROC-AUC, because it catches more true churners (higher recall) — which matters more in a churn use case, where missing an at-risk customer is costlier than a false alarm.

## Repository Structure

```
├── data/
│   └── telco_churn.csv                    # Raw dataset
├── sql/
│   └── telco_churn_analysis.sql           # MySQL schema + exploratory queries
├── python/
│   ├── eda_churn.py                       # Data cleaning + visualization
│   └── ml_churn_model.py                  # Model training + prediction export
├── output/
│   ├── telco_churn_cleaned.csv
│   └── churn_predictions_for_powerbi.csv
├── powerbi/
│   ├── Churn_Dashboard.pbix
│   └── dashboard_screenshot.png
└── README.md
```

## Dashboard Preview

![Churn Dashboard](Customer Churn.png)


## How to Run This Project

1. **SQL:** Import `data/telco_churn.csv` into MySQL and run `sql/telco_churn_analysis.sql`
2. **Python:** Run `python/eda_churn.py`, then `python/ml_churn_model.py` (requires pandas, matplotlib, seaborn, scikit-learn)
3. **Power BI:** Open `powerbi/Churn_Dashboard.pbix` or import `output/churn_predictions_for_powerbi.csv` fresh

## Skills Demonstrated

SQL (MySQL) · Python (Pandas, NumPy) · Data Cleaning & EDA · Data Visualization (Matplotlib, Seaborn) · Machine Learning (Scikit-learn, Logistic Regression, Random Forest) · Power BI · DAX · Business Analytics · Data Storytelling

## Author

[Mahadevan S] — [https://www.linkedin.com/in/mahadevans1] — [mahadevan2134@gmail.com]
