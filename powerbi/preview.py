"""Draw a layout preview of the dashboard (not a Power BI screenshot). Run from the project folder."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("powerbi/customers_scored.csv")
fig = plt.figure(figsize=(13, 7.5), facecolor="#f3f4f6")
grid = fig.add_gridspec(3, 4, height_ratios=[0.55, 1.6, 1.6], hspace=0.55, wspace=0.45)
fig.suptitle("Customer Retention Dashboard (layout preview)", fontsize=17, fontweight="bold")
high_retained = ((df.risk_band == "High") & (df.churned == 0)).sum()
cards = [("Customers", f"{len(df):,}"), ("Churned Customers", f"{df.churned.sum():,}"),
         ("Churn Rate", f"{df.churned.mean():.1%}"), ("High Risk Retained", f"{high_retained:,}")]
for i, (title, value) in enumerate(cards):
    ax = fig.add_subplot(grid[0, i])
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(0.5, 0.62, value, ha="center", va="center", fontsize=22, fontweight="bold", color="#1f4e79")
    ax.text(0.5, 0.18, title, ha="center", va="center", fontsize=10)
for i, (col, title) in enumerate([("complaint", "complaint"), ("activity", "activity"),
                                  ("plan", "plan"), ("usage_band", "usage band")]):
    ax = fig.add_subplot(grid[1, i])
    g = df.groupby(col).churned.mean() * 100
    if col == "usage_band":
        g = g.reindex(["Lowest", "Low", "High", "Highest"])
    bars = ax.bar(g.index, g.values, color="#1f4e79")
    ax.bar_label(bars, fmt="%.1f%%", fontsize=9)
    ax.set_title(f"Churn rate by {title}", fontsize=11)
    ax.set_ylim(0, g.max() * 1.2); ax.set_yticks([]); ax.tick_params(axis="x", labelsize=8)


def table(ax, title, rows, columns):
    ax.axis("off"); ax.set_title(title, fontsize=11)
    t = ax.table(cellText=rows, colLabels=columns, loc="upper center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.3)


m = df.pivot_table(index="complaint", columns="activity", values="churned", aggfunc="mean")
table(fig.add_subplot(grid[2, :2]), "Churn rate: complaint by activity",
      [[i] + [f"{v:.1%}" for v in r] for i, r in zip(m.index, m.values)], ["complaint"] + list(m.columns))
top = df[(df.risk_band == "High") & (df.churned == 0)].nlargest(6, "risk_score")
table(fig.add_subplot(grid[2, 2:]), "High-risk customers who stayed (top 6)",
      [[r.row_id, f"{r.risk_score:.3f}", r.complaint, r.activity] for r in top.itertuples()],
      ["row_id", "risk_score", "complaint", "activity"])
fig.savefig("powerbi/dashboard_preview.png", dpi=120, bbox_inches="tight", facecolor=fig.get_facecolor())
