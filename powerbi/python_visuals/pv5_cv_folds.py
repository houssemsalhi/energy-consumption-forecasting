# Visuel Python Power BI — RMSE par fold (TimeSeriesSplit)
# Table: cv_results_by_fold | Champs: Model, Fold, RMSE
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy(); fig, ax = plt.subplots(figsize=(10, 4.5))
for m, g in df.groupby("Model"): g = g.sort_values("Fold"); ax.plot(g["Fold"], g["RMSE"], marker="o", label=m)
ax.set_yscale("log"); ax.set_xlabel("Fold"); ax.set_ylabel("RMSE (MW, log)"); ax.set_xticks(sorted(df["Fold"].unique())); ax.set_title("Stabilité par fold"); ax.legend(fontsize=7, ncol=2); ax.grid(alpha=.3); plt.tight_layout(); plt.show()
