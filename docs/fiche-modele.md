# Fiche modèle — sentiment-app 0.6.0

## Identité du modèle

Version 0.6.0. Entraînement de démonstration du 13 novembre 2026. Pipeline TF-IDF et régression logistique, entraîné avec scikit-learn 1.5.

## Usage prévu

Trier des avis clients en français. Le seuil de confiance de 0,60 déclenche une abstention pour les avis à vérifier.

## Usages exclus

Décisions automatiques sur des personnes et analyses de textes hors du domaine des avis clients.

## Données d'entraînement

Le jeu de démonstration synthétique compte 290 avis, équilibrés entre les deux classes. Le modèle a été évalué sur 58 avis et entraîné sur 232.

## Performances mesurées

Sur le jeu de test de démonstration, F1 macro de 0,879, rappel des négatifs de 0,931 et exactitude de 0,8793. Source : models/metrics.json.

## Limites connues

Les avis mitigés et les formulations inhabituelles peuvent être mal classés. Les scores du jeu de démonstration ne mesurent pas la performance sur les avis réels.

## Biais mesurés

Le jeu de démonstration est équilibré par classe. Aucun écart de performance par groupe démographique ou variété de français n’a été mesuré.

## Explicabilité

Les coefficients de la régression permettent d’inspecter le poids des termes et groupes de mots vectorisés par TF-IDF.

## Conditions d'usage

Un humain vérifie les avis classés INDETERMINE et tranche les décisions qui ont un effet sur les clients.

## Maintenance

Réentraîner et évaluer avec des avis représentatifs du domaine. Mettre à jour les métriques et la fiche à chaque changement de modèle. Charger uniquement des artefacts approuvés avec une version compatible de scikit-learn.
