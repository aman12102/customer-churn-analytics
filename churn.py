"""Customer churn analysis on the UCI Iranian Churn data. Run: python churn.py"""
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# Age Group is used instead of Age, which carries the same information
FEATURES = ["call_failure", "complains", "subscription_length", "charge_amount", "seconds_of_use",
            "frequency_of_use", "frequency_of_sms", "distinct_called_numbers", "age_group",
            "tariff_plan", "status", "customer_value"]


def load(path: str = "data/iranian_churn.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = ["_".join(c.lower().split()) for c in df.columns]
    df = df.rename(columns={"churn": "churned"})
    missing = set(FEATURES + ["churned"]) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    return df


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # identical rows share a group, so copies never sit in both training and test data
    df["profile_group"] = df.groupby(list(df.columns), sort=False).ngroup()
    df.insert(0, "row_id", range(1, len(df) + 1))
    df["complaint"] = df.complains.map({0: "No complaint", 1: "Complained"})
    df["activity"] = df.status.map({1: "Active", 2: "Not active"})
    df["plan"] = df.tariff_plan.map({1: "Pay as you go", 2: "Contractual"})
    df["usage_band"] = pd.qcut(df.frequency_of_use, 4, labels=["Lowest", "Low", "High", "Highest"]).astype(str)
    return df


def segments(df: pd.DataFrame) -> pd.DataFrame:
    """Churn by complaint and activity status, computed in SQL."""
    con = sqlite3.connect(":memory:")
    df.to_sql("customers", con, index=False)
    with open("segments.sql") as f:
        out = pd.read_sql(f.read(), con)
    con.close()
    return out


def models():
    return {
        "logistic_regression": Pipeline([("scale", StandardScaler()),
                                         ("model", LogisticRegression(max_iter=2000, class_weight="balanced"))]),
        "decision_tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=20,
                                                class_weight="balanced", random_state=42),
    }


def train(df: pd.DataFrame):
    """Five-fold cross-validation: every customer is scored by a model that did not see their row."""
    x, y = df[FEATURES], df.churned
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=42).split(x, y, df.profile_group))
    rows, preds, scores = [], {}, {}
    for name, model in models().items():
        score = np.zeros(len(df))
        for tr, te in folds:
            score[te] = model.fit(x.iloc[tr], y.iloc[tr]).predict_proba(x.iloc[te])[:, 1]
        p = (score > 0.5).astype(int)
        tn, fp, fn, tp = confusion_matrix(y, p).ravel()
        rows.append({"model": name, "accuracy": accuracy_score(y, p), "precision": precision_score(y, p),
                     "recall": recall_score(y, p), "f1": f1_score(y, p), "tn": tn, "fp": fp, "fn": fn, "tp": tp})
        preds[name], scores[name] = p, score
    return pd.DataFrame(rows).round(3), preds, scores


def main():
    df = prepare(load())
    seg = segments(df)
    results, preds, scores = train(df)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, (name, p) in zip(axes, preds.items()):
        ConfusionMatrixDisplay.from_predictions(df.churned, p, ax=ax, colorbar=False)
        ax.set_title(name)
    fig.tight_layout()
    fig.savefig("outputs/confusion_matrices.png", dpi=120)
    best = results.sort_values("f1", ascending=False).model.iloc[0]
    df["risk_score"] = scores[best].round(3)
    df["risk_band"] = pd.cut(df.risk_score, [-0.01, 0.4, 0.7, 1.0], labels=["Low", "Medium", "High"])
    df.drop(columns="profile_group").to_csv("powerbi/customers_scored.csv", index=False)
    seg.to_csv("outputs/segments.csv", index=False)
    results.to_csv("outputs/model_results.csv", index=False)
    print(f"customers {len(df)}, churn rate {df.churned.mean():.1%}, identical extra rows "
          f"{len(df) - df.profile_group.nunique()}, majority baseline {1 - df.churned.mean():.3f}, best {best}")
    print(results.to_string(index=False))
    print(seg.to_string(index=False))
    for c in ["complaint", "activity", "plan", "usage_band"]:
        print(df.groupby(c).churned.agg(["size", "mean"]).round(3).to_string())
    print(df.groupby("risk_band", observed=True).churned.agg(["size", "mean"]).round(3).to_string())


if __name__ == "__main__":
    main()
