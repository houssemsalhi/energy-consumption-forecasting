# ⚡ Energy Consumption — Analyse, prévision et classification des pics de demande

![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?logo=powerbi&logoColor=black)
![Kaggle](https://img.shields.io/badge/Kaggle-Notebook-20BEFF?logo=kaggle&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Projet de **Business Intelligence** : un notebook Python (Kaggle) nettoie, analyse et modélise la consommation électrique horaire, puis un rapport **Power BI** à 3 pages présente l'analyse, les résultats des scripts Python et les prévisions.

> **English summary** — Hourly electricity load (PJM, 2002–2018) is cleaned and analysed in Python, then modelled with chronological validation (time-series CV, Optuna, early stopping, SHAP). A tuned LightGBM reaches a test MAE of 223 MW (0.70 % MAPE) for one-step-ahead forecasts; a long-term ETS model produces monthly scenarios up to 2029. Several classifiers (logistic regression, KNN, SVM, decision tree, random forest, LightGBM) detect demand peaks. Everything is delivered in a 3-page Power BI report (analysis, Python visuals, forecasting).

![Actuals and Forecast](outputs/figures/19_actuals_forecast_exemple_prof.png)

## Sommaire
1. [Objectifs](#objectifs) · 2. [Données](#données) · 3. [Méthode](#méthode) · 4. [Résultats](#résultats) · 5. [Limites](#limites) · 6. [Rapport Power BI](#rapport-power-bi) · 7. [Structure du dépôt](#structure-du-dépôt) · 8. [Reproduire le projet](#reproduire-le-projet)

## Objectifs
- Comprendre la consommation (saisons, jours, heures) et **nettoyer** les données (imputation, pics aberrants, doublons).
- **Prévoir** la consommation à court terme (24 h, 7 j, 30 j) et à long terme (mensuel, annuel).
- **Classer** les heures de pic de demande et comparer plusieurs algorithmes (Accuracy, Précision, Rappel, F-mesure).
- Livrer un **tableau de bord Power BI** interactif (Power Query, table Calendrier, drill down, visuels Python).

## Données
- **Jeu de données** : [Hourly Energy Consumption (PJM)](https://www.kaggle.com/datasets/robikscube/hourly-energy-consumption) — consommation horaire en MW de 12 régions.
- **Série principale** : PJME, 145 392 heures valides (2002 → août 2018).
- Les données brutes **ne sont pas redistribuées** ici (voir [`data/README.md`](data/README.md)) ; les tables dérivées pour Power BI sont dans [`outputs/powerbi/`](outputs/powerbi).

## Méthode
| Étape | Choix |
|---|---|
| Séparation | **chronologique** : le test est la dernière année (8 760 h), jamais utilisé pour choisir ou régler un modèle |
| Validation | `TimeSeriesSplit` avec `gap` (et non un KFold aléatoire, qui mélangerait passé et futur) |
| Modèles | 3 références naïves, régression linéaire, arbre, Random Forest, ExtraTrees, Gradient Boosting, XGBoost, LightGBM, CatBoost |
| Réglage | Optuna (TPE) sur la validation croisée temporelle du jeu d'entraînement |
| Surapprentissage | *early stopping* pour les modèles de boosting (jeu de contrôle = 10 % les plus récents du train) |
| Fuite de données | tests automatiques (variables = passé seulement, test de perturbation) |
| Explicabilité | SHAP, courbes d'apprentissage, analyse des résidus |
| Prévision future | stratégies *recursive* et *direct* (court terme), ETS (long terme) avec intervalles empiriques |

## Résultats
> Tous les chiffres viennent des fichiers de [`outputs/`](outputs) produits par le notebook.

### Régression (prévision de la consommation, jeu de test)
| Modèle | RMSE CV (MW) | RMSE test (MW) | MAE test (MW) | R² | MAPE |
|---|---|---|---|---|---|
| **LightGBM réglé (retenu)** | 359,7 | **304,8** | **223,0** | 0,9975 | **0,70 %** |
| LightGBM par défaut | 369,4 | 350,1 | — | — | — |

Ces prévisions du test sont **« à un pas »** : les heures précédentes sont connues, d'où des erreurs faibles (voir [Limites](#limites)).

### Prévision à plus long horizon (backtest)
| Horizon | Méthode | MAPE |
|---|---|---|
| 24 h | Recursive | 2,68 % |
| 7 jours | Direct | 9,87 % (la référence *SeasonalMean4w* fait 9,80 %) |
| 30 jours | Direct | 9,14 % |
| 12 mois | ETS_notrend | 3,37 % |
| 24 mois | ETS_notrend | 3,65 % |

### Classification des heures de pic
Pic = charge de l'heure suivante > quantile 90 % du **train** (40 677 MW). Le meilleur classifieur est choisi sur une **validation chronologique**, puis évalué sur le test.

| Modèle retenu | Accuracy | Précision | Rappel | F-mesure |
|---|---|---|---|---|
| LightGBM | 0,992 | 0,920 | 0,978 | 0,948 |
| Référence « heure précédente » | — | — | — | 0,858 |

![Classifieurs](outputs/figures/21_classification_comparison.png)

### Early stopping
![Early stopping](outputs/figures/06b_early_stopping_curve.png)

En mode rapide (`FAST_MODE = True`), le plafond est de 300 arbres : la meilleure itération (268) est atteinte avant le déclenchement de l'arrêt automatique.

## Limites
- Les prévisions du **test** sont à **un pas** : elles prouvent la qualité d'une prévision de l'heure suivante, pas celle d'une prévision à plusieurs mois.
- Les prévisions **futures** viennent d'un modèle plus simple (ETS) et sont des **scénarios** : le jeu de données ne contient ni météo ni variable économique.
- La définition d'un « pic » dépend du seuil choisi (quantile du train) ; la part de pics du test peut différer (été chaud).
- Résultats obtenus en **mode rapide** ; le mode complet (`FAST_MODE = False`) est plus long et les chiffres varient légèrement.

## Rapport Power BI
Quatre pages (trois demandées et une complémentaire), un thème bleu/orange ([`powerbi/theme_energy.json`](powerbi/theme_energy.json)) et une navigation par boutons.

| Page | Contenu |
|---|---|
| **Analyse** | chiffres clés, filtre région, courbe avec **drill down** (Année → Trimestre → Mois → Jour), profil horaire par saison, carte de chaleur année × mois, comparaison des 12 régions |
| **Scripts Python** | comparaison des modèles, classifieurs, matrice de confusion, réel vs prédit, SHAP, early stopping (visuels Python) |
| **Forecast** | *Actuals and Forecast*, MAE / RMSE / MAPE, prévisions court terme (segment *Horizon*), prévisions mensuelles avec drill down |
| **Forecast Power BI** | prévision native de Power BI (Analytics) et modèles Holt-Winters / SARIMA exécutés dans Power BI avec des visuels Python |

<!-- Ajouter vos captures dans docs/screenshots/ puis décommenter :
![Page Analyse](docs/screenshots/01_analyse.png)
![Page Scripts Python](docs/screenshots/02_scripts_python.png)
![Page Forecast](docs/screenshots/03_forecast.png)
![Page Forecast Power BI](docs/screenshots/04_forecast_power_bi.png)
-->

**Ouvrir le rapport** : Power BI Desktop, Python 3.10 avec `pandas`, `matplotlib`, `statsmodels` (Options → Création de scripts Python), puis modifier le paramètre `DossierCSV` (Transformer les données → Gérer les paramètres) pour pointer vers votre dossier `outputs/powerbi/`. Détails : [`powerbi/README.md`](powerbi/README.md).

## Structure du dépôt
```
├── notebooks/        Notebook Kaggle (analyse, modèles, export)
├── outputs/          Résultats du notebook : powerbi/ (CSV), figures/, models/, results/, reports/
├── powerbi/          Thème, Power Query (M), mesures DAX, visuels Python
├── data/             Comment obtenir les données brutes
├── docs/screenshots/ Captures du rapport Power BI
└── assets/           Logo
```

## Reproduire le projet
1. Sur Kaggle, importer `notebooks/Energy_Consumption_FINAL.ipynb`, ajouter le dataset `robikscube/hourly-energy-consumption`, accélérateur **None** (CPU).
2. **Save Version → Save & Run All** (environ 10 à 20 minutes en mode rapide).
3. Télécharger `energy_forecasting_outputs/` depuis l'onglet **Output**.
4. Pour un environnement local : `pip install -r requirements.txt`, puis adapter les chemins du notebook.

## Auteur et licence
**[Houssem Salhi]** — . Projet sous licence [MIT](LICENSE). Les données PJM appartiennent à leurs propriétaires (voir la page Kaggle).
