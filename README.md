# Chris James | Analytics Portfolio

These three case studies cover business operations, management reporting, and customer retention. Each uses **simulated data** with deliberately injected export defects. Findings illustrate how the analysis supports a decision.

| Project | Business question | Deliverables |
| --- | --- | --- |
| [Delivery Operations Scorecard](delivery-operations/README.md) | Where are deliveries missing the four-day service target? | Service KPIs, regional breakdown, monthly trends, and an investigation plan |
| [Revenue vs. Plan Dashboard](revenue-reporting/README.md) | Which categories and channels explain the revenue shortfall? | Target reconciliation, actuals vs. budget, and a variance breakdown |
| [Customer Churn & Retention](customer-retention/README.md) | Which subscribers should be prioritized for a retention pilot? | Risk tiers, 30-day churn, and a revenue sensitivity scenario |

## Run the portfolio

Open `index.html` to view the dashboards. The project includes the generated dashboard data and does not require a database server or package installation.

```sh
python build.py
python build.py --check
python -m http.server 8000
```

Open `http://localhost:8000` after starting the server. Python 3.10+ and SQLite (included with Python) are sufficient. The first command generates the simulated CSVs, cleans them against SQLite constraints, runs the SQL, and exports dashboard data. The check reruns the pipeline, reconciles the aggregates to the cleaned records, and compares the results to the saved files.

Each project folder includes its schema and query, raw and cleaned CSVs, rejected records with reasons, and a JSON data-quality report. The clean CSVs can also be opened in Excel or imported into Power BI or Tableau. Interactive dashboards are implemented in JavaScript.
