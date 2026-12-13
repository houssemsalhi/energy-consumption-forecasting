# Visuel Python Power BI — Comparaison des classifieurs (Accuracy, Précision, Rappel, F-mesure)
# Table : classification_metrics   (CSV produit par le notebook)
# Champs (cocher « Ne pas résumer ») : Model, Accuracy, Precision, Recall, F1, Selected
import pandas as pd, numpy as np, matplotlib.pyplot as plt
d = dataset.copy()
for c in ["Accuracy", "Precision", "Recall", "F1", "Selected"]: d[c] = pd.to_numeric(d[c], errors="coerce")
d = d.sort_values("F1")
mets = [("Accuracy", "#9DB7E0", "Accuracy"), ("Precision", "#4472C4", "Précision"), ("Recall", "#ED7D31", "Rappel"), ("F1", "#2F5597", "F-mesure")]
y, h = np.arange(len(d)), 0.2
fig, ax = plt.subplots(figsize=(10, 5))
for k, (c, col, lab) in enumerate(mets): ax.barh(y + (k - 1.5) * h, d[c], height=h, color=col, label=lab)
ax.set_yticks(y); ax.set_yticklabels([f"{m}  ★" if s == 1 else m for m, s in zip(d["Model"], d["Selected"])])
ax.set_xlim(0, 1.05); ax.set_xlabel("Score (jeu de test)"); ax.grid(True, axis="x", color="#e6e6e6"); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.set_title("Comparaison des classifieurs (★ = modèle retenu)", fontsize=13, fontweight="bold", loc="left")
ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=4, frameon=False)
fig.text(.5, .005, "Figure by the Author", ha="center", fontsize=9, style="italic", color="#444444")
fig.tight_layout(rect=(0, 0.03, 1, 1)); plt.show()
