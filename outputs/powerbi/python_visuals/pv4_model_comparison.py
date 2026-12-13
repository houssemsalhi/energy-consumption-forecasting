# Visuel Python Power BI — Comparaison des modèles (RMSE validation croisée et test)
# Table: model_comparison | Champs: Model, RMSE_mean, RMSE_std, Test_RMSE, IsSelected
import pandas as pd, numpy as np, matplotlib.pyplot as plt
df = dataset.copy().sort_values("RMSE_mean", ascending=False); y = np.arange(len(df))
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.barh(y + .2, df["RMSE_mean"], height=.4, xerr=df["RMSE_std"].fillna(0), color="#1f3b73", label="RMSE CV (moy ± σ)")
ax.barh(y - .2, df["Test_RMSE"], height=.4, color=["#e4572e" if s == 1 else "#8a8a8a" for s in df["IsSelected"]], label="RMSE test (rouge = modèle retenu)")
ax.set_yticks(y); ax.set_yticklabels(df["Model"]); ax.set_xscale("log"); ax.set_xlabel("RMSE (MW, échelle log)"); ax.set_title("Comparaison des modèles"); ax.legend(); ax.grid(alpha=.3, axis="x"); plt.tight_layout(); plt.show()
