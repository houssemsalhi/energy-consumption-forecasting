# Guide Power BI Desktop — Energy Consumption Forecasting

> Tous les fichiers sont dans `powerbi/`. Les noms de tables Power BI = noms de fichiers sans `.csv`.
> **Distinguer réel et prévu** : toujours via la colonne `Type` (`Actual` / `Forecast`). Les prévisions long terme sont des scénarios conditionnels, jamais des certitudes.

## A. Fichiers à importer
| Fichier | Rôle | Clé |
|---|---|---|
| `dim_date.csv` | calendrier (jusqu'à la fin de l'horizon de prévision) | `Date` |
| `dim_region.csv` | régions et séries | `Region` |
| `fact_hourly_main_series.csv` | charge horaire nettoyée de la série principale | `Datetime` |
| `fact_daily_all_regions.csv` / `fact_monthly_all_regions.csv` / `fact_annual_all_regions.csv` | agrégats toutes régions | `Date`/`MonthStart`/`Year` + `Region` |
| `kpi_summary_main_series.csv` | KPI globaux (1 ligne) | — |
| `eda_hourly_profile.csv`, `eda_month_year_profile.csv` | profils pour l'analyse historique | — |
| `model_comparison.csv`, `cv_results_by_fold.csv`, `cv_fold_periods.csv`, `tuning_trials.csv`, `learning_curve.csv` | performance ML | `Model`, `Fold` |
| `predictions_test_hourly.csv`, `error_by_period.csv`, `feature_importance.csv` | diagnostic du modèle | — |
| `forecast_hourly_shortterm.csv` (+ `_all_strategies`), `forecast_daily_30d.csv` | prévisions 24 h / 7 j / 30 j | `Datetime`/`Date` |
| `shortterm_backtest_metrics.csv`, `shortterm_error_by_day_ahead.csv` | qualité des prévisions court terme | — |
| `longterm_forecast_monthly.csv` (+ `_all_models`), `longterm_forecast_annual.csv`, `longterm_backtest_metrics.csv`, `aggregation_study.csv` | long terme | `MonthStart`, `Year` |

## B. Importation et Power Query
1. *Accueil → Obtenir les données → Texte/CSV*, choisir le fichier, **Transformer les données**. Répéter pour chaque fichier (ou *Dossier* pour tout charger puis filtrer).
2. Pour chaque table : *Utiliser la première ligne comme en-têtes*, puis typer les colonnes (voir ci-dessous). **Paramètres régionaux : Anglais (États-Unis)** pour que le point soit lu comme séparateur décimal (*Transformer → Type de données → Utiliser les paramètres régionaux*).
3. Exemple M (adapter le chemin) :
```
let
    Source   = Csv.Document(File.Contents("C:\Energy\powerbi\longterm_forecast_monthly.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed    = Table.TransformColumnTypes(Promoted, {{"MonthStart", type date}, {"Year", Int64.Type}, {"Month", Int64.Type},
               {"Load_MW", type number}, {"Lower_MW", type number}, {"Upper_MW", type number}, {"Energy_MWh", type number},
               {"Type", type text}, {"Model", type text}, {"Region", type text}}, "en-US")
in
    Typed
```
4. `fact_hourly_main_series` : typer `Datetime` en *Date/Heure*, puis **Ajouter une colonne → Colonne personnalisée** `Date = DateTime.Date([Datetime])` (type Date) et `Hour = Time.Hour(DateTime.Time([Datetime]))` pour relier au calendrier.
5. `forecast_hourly_shortterm` : même chose (`Datetime` Date/Heure + colonne `Date`). `forecast_daily_30d[Date]`, `dim_date[Date]` : type Date.
6. Les colonnes `Lower_MW`/`Upper_MW` vides pour `Actual` sont normales (type numérique, valeurs nulles acceptées).
7. *Fermer et appliquer*.

## C. Modèle de données (vue Modèle)
Relations *un-à-plusieurs*, filtre croisé simple (de la dimension vers le fait) :
- `dim_date[Date]` → `fact_daily_all_regions[Date]`, `fact_hourly_main_series[Date]`, `forecast_daily_30d[Date]`, `forecast_hourly_shortterm[Date]`
- `dim_date[Date]` → `fact_monthly_all_regions[MonthStart]`, `longterm_forecast_monthly[MonthStart]`
- `dim_region[Region]` → `fact_daily_all_regions[Region]`, `fact_monthly_all_regions[Region]`, `fact_annual_all_regions[Region]`
- Tables de performance (`model_comparison`, `cv_results_by_fold`…) : indépendantes, liées entre elles par `Model` si besoin (créer une table `Models = DISTINCT(model_comparison[Model])`).
Marquer `dim_date` comme **table de dates** (*Outils de table → Marquer comme table de dates → Date*).
Trier `MonthName` par `Month` (*Outils de colonne → Trier par colonne*).

## D. Mesures DAX
```
-- === KPI (page 1) ===
Total Energy (GWh)   = DIVIDE ( SUM ( fact_daily_all_regions[TotalEnergy_MWh] ), 1000 )
Mean Load (MW)       = AVERAGE ( fact_daily_all_regions[MeanLoad_MW] )
Peak Load (MW)       = MAX ( fact_daily_all_regions[MaxLoad_MW] )
Min Load (MW)        = MIN ( fact_daily_all_regions[MinLoad_MW] )
Load Factor          = DIVIDE ( [Mean Load (MW)], [Peak Load (MW)] )
Peak Date            = CALCULATE ( MAX ( dim_date[Date] ), FILTER ( fact_daily_all_regions, fact_daily_all_regions[MaxLoad_MW] = [Peak Load (MW)] ) )
Imputed Hours %      = DIVIDE ( SUM ( fact_daily_all_regions[ImputedHours] ), SUM ( fact_daily_all_regions[HoursObserved] ) )

-- === Comparaisons temporelles (pages 2 et 5) ===
Mean Load LY (MW)    = CALCULATE ( [Mean Load (MW)], SAMEPERIODLASTYEAR ( dim_date[Date] ) )
YoY %                = DIVIDE ( [Mean Load (MW)] - [Mean Load LY (MW)], [Mean Load LY (MW)] )
Mean Load YTD (MW)   = CALCULATE ( [Mean Load (MW)], DATESYTD ( dim_date[Date] ) )
Mean Load 30d MA     = AVERAGEX ( DATESINPERIOD ( dim_date[Date], MAX ( dim_date[Date] ), -30, DAY ), [Mean Load (MW)] )
Weekend vs Weekday % = DIVIDE ( CALCULATE ( [Mean Load (MW)], dim_date[IsWeekend] = 1 ), CALCULATE ( [Mean Load (MW)], dim_date[IsWeekend] = 0 ) ) - 1

-- === Prévisions (pages 4 et 5) ===
Actual Monthly (MW)   = CALCULATE ( AVERAGE ( longterm_forecast_monthly[Load_MW] ), longterm_forecast_monthly[Type] = "Actual" )
Forecast Monthly (MW) = CALCULATE ( AVERAGE ( longterm_forecast_monthly[Load_MW] ), longterm_forecast_monthly[Type] = "Forecast" )
Forecast Lower (MW)   = CALCULATE ( AVERAGE ( longterm_forecast_monthly[Lower_MW] ), longterm_forecast_monthly[Type] = "Forecast" )
Forecast Upper (MW)   = CALCULATE ( AVERAGE ( longterm_forecast_monthly[Upper_MW] ), longterm_forecast_monthly[Type] = "Forecast" )
Forecast Energy (GWh) = DIVIDE ( CALCULATE ( SUM ( longterm_forecast_monthly[Energy_MWh] ), longterm_forecast_monthly[Type] = "Forecast" ), 1000 )
Annual Mean (MW)      = AVERAGE ( longterm_forecast_annual[Annual_Mean_MW] )
Annual Lower (MW)     = AVERAGE ( longterm_forecast_annual[Lower_MW] )
Annual Upper (MW)     = AVERAGE ( longterm_forecast_annual[Upper_MW] )
Forecast vs Last Actual Year % =
    VAR lastActual = CALCULATE ( MAX ( longterm_forecast_annual[Year] ), longterm_forecast_annual[Type] = "Actual", longterm_forecast_annual[N_Months] = 12 )
    VAR baseVal    = CALCULATE ( AVERAGE ( longterm_forecast_annual[Annual_Mean_MW] ), longterm_forecast_annual[Year] = lastActual )
    RETURN DIVIDE ( [Annual Mean (MW)] - baseVal, baseVal )
Selected Long-Term Model = CALCULATE ( MAX ( longterm_forecast_monthly[Model] ), longterm_forecast_monthly[Type] = "Forecast" )
Forecast Disclaimer = "Scénario conditionnel sans météo ni variables économiques — intervalle empirique 90 % ; incertitude sous-estimée au-delà de l'horizon testé."

-- === Performance des modèles (page 3) ===
Selected Model       = CALCULATE ( MAX ( model_comparison[Model] ), model_comparison[IsSelected] = 1 )
CV RMSE (MW)         = AVERAGE ( model_comparison[RMSE_mean] )
Test RMSE (MW)       = AVERAGE ( model_comparison[Test_RMSE] )
Test MAE (MW)        = AVERAGE ( model_comparison[Test_MAE] )
Test R2              = AVERAGE ( model_comparison[Test_R2] )
Test MAPE %          = AVERAGE ( model_comparison[Test_MAPE] )
Fit Time (s)         = AVERAGE ( model_comparison[FitTime_s] )
Overfit Ratio        = AVERAGE ( model_comparison[Overfit_ratio_test_over_train] )
Fold RMSE            = AVERAGE ( cv_results_by_fold[RMSE] )
```

## E. Construction des 5 pages

### Page 1 — Executive Overview
- **Cartes** : `Total Energy (GWh)`, `Mean Load (MW)`, `Peak Load (MW)`, `Min Load (MW)`, `Load Factor`, `Selected Model`.
- **Courbe** : axe `dim_date[YearMonth]`, valeurs `Mean Load (MW)` (+ `Mean Load 30d MA` sur la page 2).
- **Histogramme** : axe `dim_date[Year]`, valeur `Mean Load (MW)`.
- **Segments** : `dim_region[Region]`, `dim_date[Year]`. Zone de texte : `Forecast Disclaimer`.

### Page 2 — Historical Consumption Analysis
- **Courbe** horaire/journalière : axe `dim_date` (hiérarchie Année > Trimestre > Mois > Jour), valeur `Mean Load (MW)` ; activer *Explorer vers le bas*.
- **Matrice thermique** (matrice + mise en forme conditionnelle) : lignes `eda_hourly_profile[Hour]`, colonnes `dim_date[MonthShort]` (ou `eda_month_year_profile[Month]`), valeur moyenne de `MeanLoad_MW`.
- **Colonnes** : `eda_hourly_profile[DayOfWeek]` → `MeanLoad_MW` (jours de semaine vs week-end). **Courbes** par saison : légende `eda_hourly_profile[Season]`, axe `Hour`.
- **Segments** : plage de dates (`dim_date[Date]`, type *Entre*), `Region`, `Season`, `IsWeekend`. **Tooltip** : `YoY %`.

### Page 3 — Machine Learning Model Performance
- **Tableau** : `model_comparison` (Model, RMSE_mean, RMSE_std, MAE_mean, R2_mean, MAPE_mean, Test_RMSE, Test_MAE, Test_R2, Test_MAPE, Test_sMAPE, FitTime_s) trié par `RMSE_mean`; mise en forme conditionnelle (barres de données) ; ligne surlignée si `IsSelected = 1`.
- **Barres** : `Model` × `CV RMSE (MW)` et `Test RMSE (MW)` (échelle logarithmique recommandée).
- **Courbes** : `cv_results_by_fold[Fold]` × `Fold RMSE` avec légende `Model` ; **Tableau** `cv_fold_periods` (périodes train/validation).
- **Visuels Python** : `pv4_model_comparison.py`, `pv5_cv_folds.py`. **Cartes** : `Selected Model`, `Test MAPE %`, `Overfit Ratio`. Graphiques supplémentaires : `learning_curve`, `tuning_trials`, `feature_importance` (barres), `error_by_period` (segment `Dimension`).

### Page 4 — Short-Term and Long-Term Forecasting
- **Segment** `forecast_hourly_shortterm[Horizon]` (sélection unique : 24h / 7d / 30d). **Visuel Python** `pv2_history_vs_future_hourly.py` (champs `Datetime, Type, Load_MW, Lower_MW, Upper_MW`) ou courbe native : axe `Datetime`, valeurs `Load_MW`, légende `Type`, bornes `Lower_MW`/`Upper_MW`.
- **Long terme** : **courbe** axe `longterm_forecast_monthly[MonthStart]`, valeurs `Actual Monthly (MW)`, `Forecast Monthly (MW)`, `Forecast Lower (MW)`, `Forecast Upper (MW)` ; ou **visuel Python** `pv1_actual_vs_forecast_monthly.py`.
- **Annuel** : **histogramme** `Year` × `Annual Mean (MW)`, couleur par `Type` ; **visuel Python** `pv3_annual_forecast.py` ; **Tableau** `longterm_forecast_annual` (Year, Type, Annual_Mean_MW, Lower_MW, Upper_MW, YoY_pct).
- **Cartes** : `Forecast Energy (GWh)`, `Forecast vs Last Actual Year %`, `Selected Long-Term Model`, `Forecast Disclaimer`.
- Ajouter `longterm_backtest_metrics` (barres MAPE par `Horizon_months`) pour montrer la fiabilité décroissante avec l'horizon.

### Page 5 — Detailed Analysis
- **Segments synchronisés** (*Affichage → Synchroniser les segments*) : `Region`, `Year`, `MonthName`, `Type`.
- **Matrice** : lignes `dim_date[Year]` > `MonthName`, colonnes `Type`, valeurs `Actual Monthly (MW)`, `Forecast Monthly (MW)`, `YoY %`.
- **Courbe de comparaison** historique/prévision par mois de l'année (axe `Month`, légende `Year`).
- **Barres** `fact_annual_all_regions` : `Region` × `MeanLoad_MW` ; **Nuage** : `MaxLoad_MW` vs `MeanLoad_MW` par région. **Exploration** : clic droit → *Explorer / Passer au niveau inférieur*.

## F. Visuels Python
1. *Fichier → Options → Script Python* : définir le dossier d'installation de Python avec `pandas` et `matplotlib` (`pip install pandas matplotlib`).
2. Ajouter le visuel **Python** à la page → *Activer les visuels de script*.
3. Glisser **exactement** les champs indiqués dans l'en-tête de chaque script, puis coller le contenu du fichier de `python_visuals/` dans l'éditeur et cliquer sur ▶.
4. Contraintes Power BI : 150 000 lignes maximum par visuel, **les lignes dupliquées sont supprimées** (c'est pourquoi les clés `MonthStart`/`Datetime`/`Year` doivent être incluses), visuel statique (non interactif en lui-même mais filtré par les segments et filtres de la page).

## G. Interactions à configurer (*Format → Modifier les interactions*)
- Segment `Horizon` → n'affecte que les visuels de prévision horaire.
- Segment `Region` → pages 1, 2, 5 (les prévisions concernent uniquement la série principale `IsMainSeries = 1`).
- Les visuels `model_comparison` ne doivent pas être filtrés par les segments temporels (désactiver l'interaction).
- Utiliser des **signets** pour basculer entre vue « réel » et vue « réel + prévision ».
