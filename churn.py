"""Customer churn analysis: clean, engineer, segment, model, export. Run: python churn.py"""
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

NUMERIC = ["tenure_months", "monthly_charges", "support_tickets", "late_payments", "tickets_per_year"]
CATEGORICAL = ["plan", "contract", "payment_method"]


def make_data(n: int = 5000, seed: int = 42) -> pd.DataFrame:
    """Synthetic broadband subscribers. Plans set the price; churn depends on several behaviours."""
    rng = np.random.default_rng(seed)
    city = rng.choice(["Mumbai", "Pune", "Nagpur", "Delhi", "Bengaluru", "Hyderabad"], n,
                      p=[0.22, 0.14, 0.09, 0.22, 0.21, 0.12])
    contract = rng.choice(["Monthly", "One year", "Two year"], n, p=[0.57, 0.27, 0.16])
    plan = rng.choice(["Basic 50 Mbps", "Standard 100 Mbps", "Premium 300 Mbps"], n, p=[0.42, 0.40, 0.18])
    # many recent joiners, fewer long-standing ones; long contracts tend to have longer tenure
    tenure = np.ceil(rng.gamma(1.3, 17, n) * np.where(contract == "Monthly", 0.8, 1.35)).clip(1, 72).astype(int)
    price = pd.Series(plan).map({"Basic 50 Mbps": 499, "Standard 100 Mbps": 799, "Premium 300 Mbps": 1299}).to_numpy()
    charges = (price * rng.normal(1.06, 0.07, n)).round(2)  # add-ons and taxes
    trouble = rng.gamma(1.2, 1.0, n)  # hidden service quality: drives tickets and churn
    tickets = rng.poisson(0.9 * trouble)
    payment = rng.choice(["UPI", "Card", "Bank transfer"], n, p=[0.58, 0.27, 0.15])
    late = rng.poisson(np.where(payment == "Bank transfer", 0.8, 0.45))
    score = (-1.98 + 1.2 * (contract == "Monthly") - 0.9 * (contract == "Two year") - 0.028 * tenure
             + 0.28 * tickets + 0.2 * trouble + 0.38 * late + 0.0009 * (charges - 800))
    churned = rng.random(n) < 1 / (1 + np.exp(-score))
    df = pd.DataFrame({"customer_id": [f"CUS-{i:05d}" for i in range(1, n + 1)], "city": city, "plan": plan,
                       "contract": contract, "payment_method": payment, "tenure_months": tenure,
                       "monthly_charges": charges, "support_tickets": tickets, "late_payments": late,
                       "churned": churned.astype(int)})
    df.loc[rng.choice(n, 100, replace=False), "monthly_charges"] = np.nan
    return pd.concat([df, df.sample(50, random_state=seed)], ignore_index=True)


def prepare(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop_duplicates(subset="customer_id").copy()
    df["tickets_per_year"] = df.support_tickets / df.tenure_months.clip(lower=12) * 12
    df["tenure_band"] = pd.cut(df.tenure_months, [0, 12, 24, 48, np.inf],
                               labels=["0-12", "13-24", "25-48", "49+"]).astype(str)
    return df


def segments(df: pd.DataFrame) -> pd.DataFrame:
    """Churn by contract and tenure band, computed in SQL."""
    con = sqlite3.connect(":memory:")
    df.to_sql("customers", con, index=False)
    with open("segments.sql") as f:
        out = pd.read_sql(f.read(), con)
    con.close()
    return out


def train(df: pd.DataFrame):
    x, y = df[NUMERIC + CATEGORICAL], df.churned
    xtr, xte, ytr, yte = train_test_split(x, y, test_size=0.25, stratify=y, random_state=42)
    models = {"logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
              "decision_tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=30,
                                                      class_weight="balanced", random_state=42)}
    rows, fitted, preds = [], {}, {}
    for name, model in models.items():
        # imputation and scaling are fitted on training data only, to avoid leakage
        from sklearn.impute import SimpleImputer
        pre = ColumnTransformer([
            ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
        pipe = Pipeline([("pre", pre), ("model", model)]).fit(xtr, ytr)
        p = pipe.predict(xte)
        tn, fp, fn, tp = confusion_matrix(yte, p).ravel()
        rows.append({"model": name, "accuracy": accuracy_score(yte, p), "precision": precision_score(yte, p),
                     "recall": recall_score(yte, p), "f1": f1_score(yte, p),
                     "tn": tn, "fp": fp, "fn": fn, "tp": tp})
        fitted[name], preds[name] = pipe, p
    base = 1 - yte.mean()
    return pd.DataFrame(rows).round(3), fitted, yte, preds, round(float(base), 3)


def main():
    raw = make_data()
    raw.to_csv("customers_raw.csv", index=False)
    df = prepare(raw)
    seg = segments(df)
    results, fitted, yte, preds, base = train(df)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, (name, p) in zip(axes, preds.items()):
        ConfusionMatrixDisplay.from_predictions(yte, p, ax=ax, colorbar=False)
        ax.set_title(name)
    fig.tight_layout()
    fig.savefig("outputs/confusion_matrices.png", dpi=120)
    # scores are relative risk, not calibrated probabilities (class weights are balanced)
    df["risk_score"] = fitted["logistic_regression"].predict_proba(df[NUMERIC + CATEGORICAL])[:, 1].round(3)
    df["risk_band"] = pd.cut(df.risk_score, [-0.01, 0.4, 0.7, 1.0], labels=["Low", "Medium", "High"])
    df.to_csv("powerbi/customers_scored.csv", index=False)
    seg.to_csv("outputs/segments.csv", index=False)
    results.to_csv("outputs/model_results.csv", index=False)
    print(f"raw rows {len(raw)}, customers {len(df)}, churn rate {df.churned.mean():.1%}, majority baseline accuracy {base}")
    print(results.to_string(index=False))
    print(seg.head(6).to_string(index=False))
    print(df.groupby("contract").churned.mean().round(3).to_string())
    print(df.groupby("risk_band", observed=True).churned.agg(["size", "mean"]).round(3).to_string())


if __name__ == "__main__":
    main()
