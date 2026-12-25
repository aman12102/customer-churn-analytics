# Build the retention dashboard (Power BI Desktop)
1. Get data > Text/CSV > `customers_scored.csv`. Keep the table name `customers_scored`.
2. Add each line of `measures.dax` as a new measure. Format Churn Rate as a percentage.
3. Add cards: Customers, Churn Rate, High Risk Retained.
4. Bar charts: Churn Rate by complaint, activity, plan and usage_band.
5. Matrix: complaint (rows), activity (columns), Churn Rate (values).
6. Table of High risk customers with churned = 0 (row_id, risk_score), sorted by risk_score.
7. Slicers: age_group, plan, risk_band.
8. Credit the data source on the report page (see the README).
9. Save as `retention_dashboard.pbix` and add a screenshot to the repository.

These are historical records, so "High Risk Retained" shows who looked like a churner but stayed.
