# Visuel Python Power BI — Charge moyenne annuelle : réel vs prévu
# Table: longterm_forecast_annual | Champs: Year, Type, Annual_Mean_MW, Lower_MW, Upper_MW, N_Months
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy(); df = df[df["N_Months"] == 12].sort_values("Year")
colors = ["#1f3b73" if t == "Actual" else "#f29e4c" for t in df["Type"]]
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.bar(df["Year"], df["Annual_Mean_MW"], color=colors, yerr=[df["Annual_Mean_MW"] - df["Lower_MW"], df["Upper_MW"] - df["Annual_Mean_MW"]], capsize=3, ecolor="grey")
ax.set_ylim(df["Annual_Mean_MW"].min() * .85, df["Upper_MW"].max() * 1.03); ax.set_xticks(df["Year"]); ax.tick_params(axis="x", rotation=60)
ax.set_ylabel("MW (moyenne annuelle)"); ax.set_title("Annuel : bleu = réel, orange = prévu (incertitude croissante)"); ax.grid(alpha=.3, axis="y"); plt.tight_layout(); plt.show()
