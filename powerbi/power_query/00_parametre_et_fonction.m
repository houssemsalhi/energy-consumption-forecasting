// ===== 1) Paramètre : Accueil > Gérer les paramètres > Nouveau paramètre =====
// Nom : DossierCSV | Type : Texte | Valeur actuelle (à adapter à votre machine) :
"D:\energy_forecasting_outputs\powerbi\"

// ===== 2) Fonction `fnCharger` : Obtenir les données > Requête vide > Éditeur avancé =====
(nomFichier as text) as table =>
let
  Source = Csv.Document(File.Contents(DossierCSV & nomFichier), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
  Entetes
