# Visuel Python Power BI — Historique récent vs prévision horaire (24h / 7j / 30j)
# Table: forecast_hourly_shortterm | Champs: Datetime, Type, Load_MW, Lower_MW, Upper_MW  (+ segment Horizon sur la page)
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy(); df["Datetime"] = pd.to_datetime(df["Datetime"]); df = df.sort_values("Datetime")
act, fc = df[df["Type"] == "Actual"], df[df["Type"] == "Forecast"]
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(act["Datetime"], act["Load_MW"], color="#1f3b73", lw=1.2, label="Historique réel")
if len(fc):
    ax.fill_between(fc["Datetime"], fc["Lower_MW"], fc["Upper_MW"], color="#f29e4c", alpha=.3, label="Intervalle 90 %")
    ax.plot(fc["Datetime"], fc["Load_MW"], color="#e4572e", lw=1.4, label="Prévision")
    ax.axvline(fc["Datetime"].min(), color="black", ls="--", lw=1)
ax.set_ylabel("MW"); ax.set_title("Court terme : historique et futur"); ax.grid(alpha=.3); ax.legend(); plt.tight_layout(); plt.show()
