# Rapport Power BI

## Prérequis
- Power BI Desktop
- Python 3.10 avec `pandas`, `matplotlib`, `statsmodels` (*Fichier → Options → Création de scripts Python*)
- Importation des fichiers CSV avec les paramètres régionaux **Anglais (États-Unis)** (*Options → Fichier actif → Paramètres régionaux*)

## Mise en place
1. Placer le dossier `outputs/powerbi/` quelque part sur la machine.
2. *Transformer les données → Gérer les paramètres* : modifier `DossierCSV` (voir `power_query/00_parametre_et_fonction.m`).
3. Les requêtes (une par CSV) sont dans `power_query/requetes_power_query.txt` : un bloc `let … in` par requête.
4. Créer la table Calendrier (`dax/calendrier.dax`), la marquer comme table de dates, créer la hiérarchie, puis les relations `Calendrier[Date]` → colonnes de date des tables.
5. Mesures : `dax/mesures.dax`. Thème : `theme_energy.json`.

## Visuels Python (`python_visuals/`)
Chaque script indique la table et les champs à glisser (cocher **Ne pas résumer**).

| Script | Contenu |
|---|---|
| `pv4_model_comparison.py` | comparaison des modèles de régression |
| `pv6_test_actual_vs_predicted.py` | réel vs prédit sur le test |
| `pv8_feature_importance.py` | variables influentes (SHAP) |
| `pv12_classification_comparison.py` | comparaison des classifieurs |
| `pv13_confusion_matrix.py` | matrice de confusion |
| `pv14_early_stopping_curve.py` | courbe d'early stopping |
| `pv15_holt_winters_sarima.py` | Holt-Winters et SARIMA exécutés dans Power BI |
| `pv1`, `pv2`, `pv3`, `pv5` | scripts générés par le notebook (prévisions, validation croisée) |
