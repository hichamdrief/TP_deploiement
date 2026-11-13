# Semaine 6 — Paquet installable

## Contrôles

- T35–T36. Le paquet a été réalisé à partir du guide puis vérifié avec les six tests du kit officiel. Les échecs intermédiaires du kit n’ont pas été rejoués.
- T37. Ruff et mypy passent. Pytest donne 101 succès, deux échecs attendus et un échec sur l’historique Git. Le dépôt contient un auteur alors que le test en attend deux. La couverture de l’API atteint 100 %.
- T38. La commande affiche sentiment-app 0.6.0. L’avis positif donne POSITIVE avec 0,777 et le texte neutre donne INDETERMINE avec 0,5162. Après sentiment serve, GET /health répond HTTP 200 et status OK.
- T39. La construction avec python -m build --wheel produit sentiment_app-0.6.0-py3-none-any.whl. Elle contient api, sentiment_app et ui, ainsi que les métadonnées du paquet.
- T40. Dans un environnement temporaire hors du dépôt, la commande échoue avec le code 1 lorsque le modèle est absent. Les deux prédictions réussissent après avoir renseigné SENTIMENT_MODELE.
- T41. La CI contient une étape qui construit et installe la roue hors du dépôt puis vérifie une prédiction positive. Le contrôle distant et l’étiquette restent à réaliser.
- T41a. La fiche modèle est renseignée à partir de models/metrics.json. Les tests du complément officiel vérifient les rubriques et les métriques.

## Retour d’expérience

Le fichier de compatibilité conserve la commande du TP2 et l’ancien import predict. Les deux imports partagent le même module et le même cache.

Le modèle est fourni séparément. SENTIMENT_MODELE permet à une installation de charger le modèle depuis l’emplacement choisi par l’exploitant.

Le modèle a été entraîné et relu avec scikit-learn 1.5.2. L’entraînement en CI et la roue utilisent la série 1.5 pour éviter les incompatibilités entre versions des objets sérialisés.
