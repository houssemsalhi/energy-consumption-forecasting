import warnings; warnings.filterwarnings("ignore")
import pandas as pd, numpy as np, matplotlib.pyplot as plt
H = 12                                                       # nombre de mois mis de côté pour comparer au réel
d = dataset[["MonthStart", "Region", "IsComplete", "MeanLoad_MW"]].copy()
d = d[(d["Region"] == "PJME") & (pd.to_numeric(d["IsComplete"], errors="coerce") == 1)][["MonthStart", "MeanLoad_MW"]]   # filtre fait ici, pas dans le volet Filtres
d["MonthStart"] = pd.to_datetime(d["MonthStart"]); d["MeanLoad_MW"] = pd.to_numeric(d["MeanLoad_MW"], errors="coerce")
s = d.dropna().sort_values("MonthStart").drop_duplicates("MonthStart").set_index("MonthStart")["MeanLoad_MW"].asfreq("MS")
fig, ax = plt.subplots(figsize=(11, 5))
if len(s) < 36 or s.isna().any():
    ax.text(.5, .5, "Sélectionner une seule région avec au moins 36 mois complets", ha="center", va="center"); ax.axis("off")
else:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    train, test = s.iloc[:-H], s.iloc[-H:]
    hw = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12).fit()
    f_hw = hw.forecast(H)
    sar = SARIMAX(train, order=(1, 1, 1), seasonal_order=(1, 1, 1, 12), enforce_stationarity=False, enforce_invertibility=False).fit(disp=False)
    f_sar = sar.forecast(H)
    mape = lambda a, f: 100 * np.mean(np.abs((a.values - f.values) / a.values))
    mae = lambda a, f: np.mean(np.abs(a.values - f.values))
    ax.plot(s.index[-60:], s.iloc[-60:], color="#4472C4", lw=2.6, label="Actual")
    ax.plot(f_hw.index, f_hw, color="#ED7D31", lw=2.4, ls=(0, (4, 3)), label=f"Holt-Winters  (MAE {mae(test, f_hw):,.0f} MW · MAPE {mape(test, f_hw):.2f} %)")
    ax.plot(f_sar.index, f_sar, color="#70AD47", lw=2.4, ls=(0, (1, 2)), label=f"SARIMA  (MAE {mae(test, f_sar):,.0f} MW · MAPE {mape(test, f_sar):.2f} %)")
    ax.axvline(test.index[0], color="#999999", lw=1, ls=":")
    ax.set_title(f"Forecast dans Power BI (Python) : {H} derniers mois prévus et comparés au réel", fontsize=13, fontweight="bold", loc="left")
    ax.set_ylabel("Energy Consumption (MW)"); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(True, axis="y", color="#e0e0e0"); ax.set_axisbelow(True); ax.legend(loc="upper left", fontsize=9)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.text(.5, .005, "Figure by the Author", ha="center", fontsize=9, style="italic", color="#444444")
fig.tight_layout(rect=(0, 0.03, 1, 1)); plt.show()
