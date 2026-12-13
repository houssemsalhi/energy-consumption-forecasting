# Visuel Python Power BI — Matrice de confusion du meilleur modèle (réagit aux segments de dates)
# Table : classification_predictions_test
# Champs (cocher « Ne pas résumer ») : Datetime, Actual_Class, Predicted_Class
import pandas as pd, numpy as np, matplotlib.pyplot as plt
d = dataset[["Actual_Class", "Predicted_Class"]].apply(pd.to_numeric, errors="coerce").dropna().astype(int)
cm = pd.crosstab(d["Actual_Class"], d["Predicted_Class"]).reindex(index=[0, 1], columns=[0, 1], fill_value=0).values
tn, fp, fn, tp = cm.ravel()
prec = tp / (tp + fp) if tp + fp else 0.0; rec = tp / (tp + fn) if tp + fn else 0.0
f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0; acc = (tp + tn) / max(cm.sum(), 1)
fig, ax = plt.subplots(figsize=(5.8, 5))
ax.imshow(cm, cmap="Blues")
for i in range(2):
    for j in range(2): ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", fontsize=15, color="white" if cm[i, j] > cm.max() / 2 else "#222222")
ax.set_xticks([0, 1]); ax.set_xticklabels(["Normal", "Pic"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["Normal", "Pic"])
ax.set_xlabel("Classe prédite"); ax.set_ylabel("Classe réelle")
ax.set_title(f"Matrice de confusion\nAccuracy {acc:.3f} · Précision {prec:.3f} · Rappel {rec:.3f} · F1 {f1:.3f}", fontsize=11, fontweight="bold")
fig.text(.5, .01, "Figure by the Author", ha="center", fontsize=9, style="italic", color="#444444")
fig.tight_layout(rect=(0, 0.04, 1, 1)); plt.show()
