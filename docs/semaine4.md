# Semaine 4 — Tests approfondis et qualité de l’API

## Couverture

La version du TP3 mesurée avec les six tests de l’API couvrait **91 %**. Dans `api/main.py`, la ligne 49 correspondait au 503 en l’absence de classificateur, les lignes 77 à 79 au traitement des pannes et les lignes 85 à 87 au lancement direct d’Uvicorn. Après le TP4, la couverture atteint **100 %**. Seul le bloc de lancement direct est exclu car pytest importe l’application et exécute son cycle de démarrage sans passer par ce bloc.

## Défauts trouvés

- Un texte composé d’espaces recevait un 422 avec un détail sous forme de chaîne. Le test paramétré vérifie maintenant que le validateur Pydantic utilise la même règle de blancs que le modèle et renvoie la liste d’erreurs habituelle.
- Un texte sans mot connu recevait un verdict forcé. Son vecteur TF-IDF est nul et la régression logistique ne s’appuie que sur son biais. Le test de vocabulaire inconnu vérifie désormais l’abstention.
- Une panne `ValueError` du modèle était assimilée à une erreur de saisie. Les deux tests de panne vérifient un 500 générique pour `ValueError` et `RuntimeError`.
- Le raccord supposait que toute classe du modèle était valide. La correspondance est explicite et le test injecte une classe inconnue pour vérifier le refus de démarrer.

## Seuil d’abstention

Sur les 58 avis de test, à 0,50 le modèle répond aux 58 avec 7 erreurs. À 0,55, il répond à 47 avec 4 erreurs. À **0,60**, il répond à 42 avec 2 erreurs. Ce seuil envoie **16 avis sur 58 (28 %)** à un humain et évite 5 erreurs automatiques sur ce jeu. Il conserve une réponse automatique pour la majorité des avis.

## Jeu d’or

Les 20 avis proposés, à relire par le binôme, donnent **9 verdicts corrects, 9 abstentions et 2 erreurs franches**. Les deux cas en erreur restent dans le CSV avec leur explication et un `xfail` strict. Le vocabulaire du remboursement et celui d’un autre domaine illustrent deux limites du modèle.

## Outils statiques

Sur la référence du TP3, Ruff signale 8 remarques avec les mêmes règles qu’en fin de TP4. Mypy ne signale aucune erreur. Les outils n’ont détecté aucun des défauts fonctionnels ci-dessus. Ruff a notamment repéré des imports inutilisés et des exceptions relancées sans cause explicite. Les tests HTTP et les essais sur les avis mesurent les comportements que ces outils ne vérifient pas. Ruff et mypy passent sur la version finale du TP4.
