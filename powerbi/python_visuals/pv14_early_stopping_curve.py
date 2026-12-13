# Visuel Python Power BI — Courbe d'early stopping du modèle retenu
# Table : early_stopping_curve   (CSV produit par le notebook, section 6.3b)
# Champs (cocher « Ne pas résumer ») : Iteration, Validation_RMSE, Is_Best
import pandas as pd, matplotlib.pyplot as plt
d = dataset[["Iteration", "Validation_RMSE", "Is_Best"]].apply(pd.to_numeric, errors="coerce").dropna().sort_values("Iteration")
best = d[d["Is_Best"] == 1]
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.plot(d["Iteration"], d["Validation_RMSE"], color="#4472C4", lw=2.4, label="RMSE de validation")
if len(best):
    b = int(best["Iteration"].iloc[0]); ax.axvline(b, color="#ED7D31", lw=1.6, ls=(0, (4, 3)), label=f"Meilleure itération = {b}")
    ax.scatter(best["Iteration"], best["Validation_RMSE"], color="#ED7D31", s=60, zorder=5)
ax.set_title("Early stopping du modèle retenu", fontsize=14, color="#404040")
ax.set_xlabel("Nombre d'itérations (arbres)"); ax.set_ylabel("RMSE de validation (MW)")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.grid(True, axis="y", color="#d9d9d9", lw=.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(.5, -.17), ncol=2, frameon=False)
fig.text(.5, .005, "Figure by the Author", ha="center", fontsize=9, style="italic", color="#444444")
fig.tight_layout(rect=(0, 0.03, 1, 1)); plt.show()
