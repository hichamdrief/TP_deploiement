# Semaine 3 — Exposer le modèle par une API

## Pourquoi l’API refuse-t-elle de démarrer sans le modèle ?

Avec le modèle de démonstration présent, `GET /health` a répondu `200` et a indiqué le nom du modèle TP2. Avec le chemin redirigé vers un fichier absent, le chargement au démarrage a levé `FileNotFoundError` avant la première requête. Ce refus rend immédiatement visible l’absence d’un prérequis indispensable. Le message indique comment le recréer avec `python src/train.py`. Le code 503 reste prévu pour un service déjà démarré dont le classificateur est indisponible.

## Pourquoi vérifier le texte dans Pydantic et dans `predict()` ?

Avec `{"text": ""}`, le contrat Pydantic a renvoyé un 422 avec le type `string_too_short`. Avec trois espaces, la longueur est valide pour Pydantic, mais `predict()` retire les blancs et l’API renvoie un 422 avec le détail `"texte vide"`. La validation Pydantic contrôle les requêtes HTTP. La vérification de `predict()` protège aussi les usages directs du modèle depuis un script Python ou la ligne de commande.
