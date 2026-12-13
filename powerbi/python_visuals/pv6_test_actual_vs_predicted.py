# Visuel Python Power BI — Jeu de test : réel vs prédit (+ référence)
# Table : predictions_test_hourly | Champs (Ne pas résumer) : Datetime, Actual_MW, Predicted_MW, Baseline_SeasonalNaive168_MW
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy()
df["Datetime"] = pd.to_datetime(df["Datetime"]); df = df.sort_values("Datetime").set_index("Datetime")
cols = [c for c in ["Actual_MW", "Predicted_MW", "Baseline_SeasonalNaive168_MW"] if c in df.columns]
df[cols] = df[cols].apply(pd.to_numeric, errors="coerce")
if len(df) > 24 * 31:                      # beaucoup de données -> moyenne journalière
    df = df[cols].resample("D").mean(); freq = "moyenne journalière"
else:                                      # période filtrée par un segment -> vue horaire
    freq = "horaire"
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(df.index, df["Actual_MW"], color="#4472C4", lw=1.8, label="Réel")
ax.plot(df.index, df["Predicted_MW"], color="#ED7D31", lw=1.4, ls=(0, (4, 2)), label="Prédit (LightGBM_Tuned)")
if "Baseline_SeasonalNaive168_MW" in df.columns:
    ax.plot(df.index, df["Baseline_SeasonalNaive168_MW"], color="#A5A5A5", lw=.9, ls=":", label="Référence : même heure, semaine précédente")
ax.set_ylabel("MW"); ax.set_title(f"Jeu de test : réel vs prédit ({freq})", fontsize=13, fontweight="bold", loc="left")
ax.grid(alpha=.3); ax.legend(); plt.tight_layout(); plt.show()
