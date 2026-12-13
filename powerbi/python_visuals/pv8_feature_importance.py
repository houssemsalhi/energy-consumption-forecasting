# Visuel Python Power BI — Variables les plus influentes (SHAP)
# Table : feature_importance | Champs (Ne pas résumer) : Feature, Importance_Native, Mean_Abs_SHAP
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy()
for c in ["Importance_Native", "Mean_Abs_SHAP"]:
    if c in df.columns: df[c] = pd.to_numeric(df[c], errors="coerce")
col = "Mean_Abs_SHAP" if "Mean_Abs_SHAP" in df.columns and df["Mean_Abs_SHAP"].notna().any() else "Importance_Native"
top = df.dropna(subset=[col]).nlargest(15, col).sort_values(col)
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(top["Feature"], top[col], color="#4472C4")
ax.set_xlabel("Importance moyenne |SHAP| (MW)" if col == "Mean_Abs_SHAP" else "Importance native (normalisée)")
ax.set_title("Variables les plus influentes sur la prédiction", fontsize=13, fontweight="bold", loc="left")
ax.grid(alpha=.3, axis="x")
for s in ("top", "right"): ax.spines[s].set_visible(False)
plt.tight_layout(); plt.show()
