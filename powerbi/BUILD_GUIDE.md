# Build the retention dashboard (Power BI Desktop)
1. Get data > Text/CSV > `customers_scored.csv`. Keep the table name `customers_scored`.
2. Add each line of `measures.dax` as a new measure. Format Churn Rate as a percentage.
3. Add cards: Customers, Churn Rate, High Risk Retained.
4. Bar charts: Churn Rate by contract, and by tenure_band.
5. Matrix: contract (rows), tenure_band (columns), Churn Rate (values).
6. Table of High risk customers with churned = 0, sorted by risk_score.
7. Slicers: city, plan, contract, payment_method, risk_band.
8. Save as `retention_dashboard.pbix` and add a screenshot to the repository.

Risk scores cover all customers, including those used to train the model, so do not use the dashboard to judge accuracy.
