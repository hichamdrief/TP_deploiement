# Rapport du TP6 Docker

## Résultats sur Windows

- La construction avec Docker Compose a produit les deux images. La pile a démarré dans l’ordre API, puis Streamlit. Les deux services sont passés à l’état `healthy`.
- `GET /health` a répondu `OK`. `POST /predict` a classé « Livraison rapide, produit conforme » comme `POSITIVE` avec un score de 0,6596. La sonde Streamlit a répondu `ok`.
- Taille disque affichée par Docker pour l’API. V1 717 Mo, V2 571 Mo et V3 575 Mo.
- La première construction chronométrée de la V2 a duré 41,34 s, avec l’image Python de base déjà présente.
- Build de la V1 avec `.dockerignore`. Le contexte transféré mesurait 1,41 Mo. Dans une expérience isolée avec un fichier .env et un environnement virtuel factices, le contexte passe de 1,05 Mo à 262 octets avec les exclusions.
- Le chemin du modèle dans le conteneur est `/models/sentiment.joblib`. Compose monte le répertoire de modèles en lecture seule.

Après ajout temporaire d'un commentaire à `api/main.py`, la V2 a été reconstruite en 1,51 s et la V3 en 0,93 s. Les étapes d'installation étaient marquées `CACHED`. En V1, Docker a réexécuté `pip install`. Deux reconstructions ont échoué pendant le téléchargement ou la résolution des dépendances. Le dernier essai s'est arrêté après 86,83 s sur `ReadTimeoutError`. Cette durée mesure un échec.

Huit vérifications locales ont réussi. Santé de l'API, prédiction, statut 422 pour un avis vide, santé de Streamlit, UID 10001, absence de `.env` et `.venv` dans le conteneur, accès de Streamlit à `http://api:8000/health`, montage du modèle en lecture seule.

## Questions

### Q1 — Cache

En V1, le code entre dans l’image avant l’installation. Modifier un commentaire invalide la couche `COPY . .` et les couches suivantes. En V2, l’installation précède la copie du code et dépend de `pyproject.toml`, utilisé dans ce dépôt à la place de `requirements.txt`. Modifier cette déclaration des dépendances invalide à nouveau la couche d’installation. Après intégration du kit, la même séparation s’applique à `requirements-api.txt`.

### Q2 — Réseau

Dans le conteneur, Uvicorn écoute sur `0.0.0.0` pour recevoir les connexions qui arrivent sur l’interface réseau du conteneur, dont celles du port publié. Dans Streamlit, `localhost` désigne le conteneur Streamlit. Sur le réseau Compose, le nom `api` résout vers le conteneur FastAPI.

### Q3 — Construction en deux étapes

La V3 occupe 575 Mo, soit 4 Mo de plus que la V2. Les deux images conservent Python et les bibliothèques scientifiques exécutées par l’API. La V3 ajoute un environnement virtuel. Le gain serait important si le constructeur installait des compilateurs et des en-têtes lourds et que l’image finale ne gardait que les bibliothèques compilées nécessaires à l’exécution.

### Q4 — Modèle monté

On peut remplacer le modèle sans reconstruire l’image, et réutiliser une même image pour plusieurs modèles compatibles. En contrepartie, le déploiement doit fournir un fichier accessible, et il doit suivre séparément la version et la compatibilité du modèle. Pour un déploiement figé sur plusieurs serveurs, une image embarquant le modèle simplifie la vérification de la version et le retour à une version précédente.

### Q5 — Secrets

Un build V1 sans exclusions peut copier une clé de `.env` dans une couche et transférer l’intégralité de l’environnement Python et de l’historique Git au moteur. En production, je fournirais la clé au démarrage par un secret monté ou un gestionnaire de secrets.

## Difficultés et contrôles restant à documenter

- En sandbox, Docker a répondu `permission denied while trying to connect to the docker API`. La construction a réussi avec l’accès au moteur local.
- Le kit officiel a été fourni après les premières mesures. Il a apporté les tests de conformité, le script de réception et les fichiers de dépendances des images. Les tests officiels de conformité passent. Les mesures de construction ci-dessus décrivent la configuration précédant l’intégration du kit.
- La suite Python existante, lancée sans les tests RAG pendant l’installation, donne 117 succès, deux échecs attendus et un échec du contrôle d’historique. Ce test exige deux auteurs Git et en voit un seul.
- La relance de la V1 dans un dossier de mesure isolé, avec un délai réseau augmenté, a réussi. Le premier build a pris 188,44 s et le rebuild après commentaire 99,42 s. Dans les deux cas, les journaux montrent une exécution de pip.

## Réception officielle après intégration du kit

Le profil tracking a démarré MLflow. La requête sur `/health` a répondu HTTP 200.

```text
docker compose up -d --wait --wait-timeout 240 --build
[OK] Docker Compose indique que les services sont healthy
[OK] GET /health répond 200
[OK] L’API annonce son modèle
[OK] Avis positif classé POSITIVE, score 0.777
[OK] Avis négatif classé NEGATIVE, score 0.7465
[OK] Avis vide refusé avec HTTP 422
[OK] Streamlit répond HTTP 200
[OK] L’API tourne avec UID 10001
[OK] Aucun fichier .env dans l’image
Résultat : 9/9 vérifications réussies
```

La réception a laissé la pile démarrée. Les tests de conformité, d’intégration et de packaging relancés ensemble donnent 33 succès.
