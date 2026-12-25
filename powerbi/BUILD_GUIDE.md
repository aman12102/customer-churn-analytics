# Build the retention dashboard (Power BI Desktop, Windows)

Target layout (drawn in Python, **not** a Power BI screenshot):

![Layout preview](dashboard_preview.png)

## 1. Load the data
1. Download `customers_scored.csv`.
2. Home > Get data > Text/CSV > choose the file > Load.
3. In the Data pane, check the table is named `customers_scored`.

## 2. Create the measures
For each line in `measures.dax`: right-click the table > New measure > paste the line > Enter.
Select `Churn Rate` and set its format to Percentage with 1 decimal.

## 3. Cards (top row)
Add four Card visuals: `Customers`, `Churned Customers`, `Churn Rate`, `High Risk Retained`.

## 4. Bar charts (middle row)
Add four Clustered column charts with `Churn Rate` on the Y-axis. X-axis: `complaint`, `activity`,
`plan`, `usage_band`. Turn Data labels on. `usage_band` sorts alphabetically by default. To fix it,
in Transform data use Add column > Conditional column (Lowest=1, Low=2, High=3, Highest=4), name it
`usage_order`, set it to Whole number, apply, then select `usage_band` > Sort by column > `usage_order`.

## 5. Matrix (bottom left)
Rows: `complaint`. Columns: `activity`. Values: `Churn Rate`. Add conditional formatting > Background color.

## 6. Table (bottom right)
Fields: `row_id`, `risk_score`, `complaint`, `activity` (set `row_id` and `risk_score` to Don't summarize).
In Filters add `risk_band` is High and `churned` is 0. Sort by `risk_score`, largest first.

## 7. Finish
1. Add slicers for `age_group`, `plan` and `risk_band`.
2. Add a text box title and the data credit: "UCI Iranian Churn, CC BY 4.0".
3. Save as `retention_dashboard.pbix`.
4. Take a screenshot and upload it with the .pbix to the repository (Add file > Upload files).
