# Customer Churn and Retention Analytics
Which telecom customers leave, and who should be contacted first? SQL segmentation, two churn models
and data for a Power BI dashboard.

## Skills shown
| Skill | Where |
|---|---|
| SQL segmentation | `segments.sql` |
| Excel PivotTable | `excel/churn_pivot.xlsx` (built with LibreOffice) |
| Classification with Scikit-learn, feature preparation | `churn.py` |
| Customer segmentation and KPI analysis | `churn.py`, `outputs/` |
| Power BI and DAX (dashboard not yet built) | `powerbi/` |

## Data
[Iranian Churn](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset), UCI Machine Learning
Repository (2020), https://doi.org/10.24432/C5JW3Z, licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Real records of 3,150 customers of an Iranian
telecom company, collected over 12 months. Activity figures cover the first 9 months; churn is the
status at month 12. `data/iranian_churn.csv` is the original file.

## Findings
- Overall churn: 15.7%
- Customers who complained churned at 83.0%, against 10.1% for the rest
- Not-active customers churned at 47.3%, against 5.3% for active ones
- Lowest-usage quarter: 32.2% churn; highest-usage quarter: 1.7%
- Pay as you go: 16.8%; contractual: 2.4%
- Highest segment: complained and not active, 89.2% (158 customers)

## Model results (5-fold cross-validation)
| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic regression | 0.843 | 0.501 | 0.879 | 0.638 |
| Decision tree (depth 5) | 0.868 | 0.549 | 0.887 | 0.679 |

The decision tree finds 89% of churners, and 55% of the customers it flags do churn. Predicting "no churn"
for everyone would score 0.843 accuracy but find nobody.

![Confusion matrices](outputs/confusion_matrices.png)

## Recommended actions (to be tested, not proven)
1. Follow up quickly on every complaint
2. Contact customers when they become inactive or their usage is low
3. Test a contract offer for pay-as-you-go customers against a control group

## Run
    pip install -r requirements.txt
    python churn.py
    python -m pytest

## Assumptions and limitations
- The findings describe this company and period; they may not apply elsewhere
- The links are associations: they do not show that complaints or inactivity cause churn
- The file has no customer ID. 300 rows are identical to an earlier row; they are kept, and copies are
  never split between training and test data
- Risk scores come from the decision tree, are not calibrated probabilities, and use arbitrary bands
  (Low up to 0.4, Medium up to 0.7, High above 0.7)
- Model settings were not tuned
- The Power BI dashboard is not built yet; see `powerbi/BUILD_GUIDE.md`
