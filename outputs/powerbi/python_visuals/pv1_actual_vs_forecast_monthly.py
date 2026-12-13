# Visuel Python Power BI — Réel + prévision mensuelle
# Table: longterm_forecast_monthly | Champs à glisser: MonthStart, Type, Load_MW, Lower_MW, Upper_MW
import pandas as pd, matplotlib.pyplot as plt
df = dataset.copy(); df["MonthStart"] = pd.to_datetime(df["MonthStart"]); df = df.sort_values("MonthStart")
act, fc = df[df["Type"] == "Actual"], df[df["Type"] == "Forecast"]
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(act["MonthStart"], act["Load_MW"], color="#1f3b73", lw=1.6, label="Réel")
if len(fc):
    ax.fill_between(fc["MonthStart"], fc["Lower_MW"], fc["Upper_MW"], color="#f29e4c", alpha=.3, label="Intervalle empirique 90 %")
    ax.plot(fc["MonthStart"], fc["Load_MW"], color="#e4572e", lw=1.8, label="Prévision")
    ax.axvline(fc["MonthStart"].min(), color="black", ls="--", lw=1)
ax.set_ylabel("Charge moyenne mensuelle (MW)"); ax.set_title("Consommation : réel vs prévision (scénario conditionnel)")
ax.grid(alpha=.3); ax.legend(); plt.tight_layout(); plt.show()
