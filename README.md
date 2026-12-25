# Customer Churn and Retention Analytics
Cleans customer data, segments it with SQL, compares two churn models and prepares data for a Power BI dashboard.

## Run
    pip install -r requirements.txt
    python churn.py
    python -m pytest

## Data
**Synthetic**: 5,000 broadband subscribers (seed 42) across six Indian cities, with three plans and rupee
charges, plus 50 duplicate rows and 100 missing charges. Churn was generated from contract, tenure,
service problems, late payments and price, so the models are recovering patterns that were put there.
These results say nothing about a real business.

## Results (test set: 1,250 customers)
| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic regression | 0.677 | 0.437 | 0.725 | 0.545 |
| Decision tree (depth 5) | 0.703 | 0.456 | 0.575 | 0.509 |

Predicting "no churn" for everyone would score 0.733 accuracy but find no churners. Both models use
balanced class weights, trading accuracy for recall. Logistic regression is used for risk scores
because it had higher recall and F1.

![Confusion matrices](outputs/confusion_matrices.png)

## Findings (synthetic data)
- Overall churn: 26.7%
- By contract: Monthly 38.2%, One year 14.3%, Two year 6.7%
- Highest segment: Monthly customers with 0-12 months' tenure, 44.9%

## Recommended actions (to be tested, not proven)
- Improve onboarding and check in during the first year for monthly customers
- Offer a discounted annual plan to monthly customers, and compare against a control group
- Follow up on repeated support tickets and late payments

## Assumptions and limitations
- One row per customer; duplicates are removed by customer_id
- Missing charges are filled with the training-set median
- Risk scores are relative rankings, not calibrated probabilities
- Bands: Low up to 0.4, Medium up to 0.7, High above 0.7; these cut-offs are arbitrary
- A single train/test split; no cross-validation or tuning
- The Power BI dashboard is not built yet; see `powerbi/BUILD_GUIDE.md`
