# Semaine 5 — Interface Streamlit

## Pourquoi l’interface utilise-t-elle l’API ?

La page appelle `GET /health` puis envoie le texte à `POST /predict` par son client HTTP. Le modèle et le seuil restent côté serveur. Avec Uvicorn démarré, la page a affiché « API prête » et les avis de l’énoncé ont donné « Avis positif » à 78 % et « Avis négatif » à 75 %.

## Que voit l’utilisateur quand le modèle hésite ?

Pour « xqzvb wlkptr grombu », la page a affiché « Je ne sais pas : à faire vérifier par un humain » et 52 % de confiance. L’agent sait que cet avis demande une lecture avant de décider de son traitement.

## Que se passe-t-il en cas d’erreur et lors de l’analyse d’un fichier ?

Un texte composé de trois espaces affiche un avertissement qui explique le refus. Après l’arrêt d’Uvicorn, la page indique « API injoignable » et donne la commande de démarrage. Sur les six lignes de `data/avis_exemple.csv`, le client a obtenu trois avis positifs, deux négatifs et **un avis à vérifier par un humain**. L’onglet CSV présente le tableau et permet de télécharger les résultats.
