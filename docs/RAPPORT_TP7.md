# Rapport du TP7 : RAG local

Binôme : ........................ et ........................ · Date : 11 décembre 2026

Machine : processeur ............ · RAM ...... Go · PowerShell version 7.6.9 · modèle de langage utilisé : qwen2.5:3b (Ollama local)

## Lancement local

Le kit est installé dans le dépôt. Pour activer les routes du RAG avec celles de sentiment, définir `$env:RAG_ACTIVE = "1"` puis lancer `python -m uvicorn api.main:app --host 127.0.0.1 --port 8002`. Le port 8002 permet de garder le TP6 actif sur le port 8000. Les réponses du TP7 sont générées par Ollama sur localhost.

Le contrôle T0 donne 7/7. PyTorch 2.7.1 CPU, Sentence Transformers 6.3.0 et ChromaDB 1.5.9. Granite produit localement des vecteurs de dimension 384.

## Mesures

| Contrôle | Mesure | Votre valeur |
|---|---|---|
| T1 | Latence du 1er appel / du 2e appel (s) | 0,6 s / 0,5 s (Ollama déjà utilisé sur cette session) |
| T1 | Tokens en entrée / en sortie du 2e appel | 30 / 46 |
| T2 | Nombre d'essais avant un objet valide | 2 |
| T3 | Similarité phrases 0 et 1 / phrases 0 et 4 | 0,61 / 0,41 |
| T4 | Chunks au total / chunks tronqués | 139 / 12 à 150 mots, puis 75 / 27 à 400 mots |
| T5 | Score du 1er passage pour votre question | 0,81 pour le téléchargement du modèle avec le filtre TP7 |
| T6 | Latence d'une question (s) | 1,03 s pour la génération de la réponse hors sujet |
| T7 | rappel@k / score_top_min_in / score_top_max_out | 1,00 / 0,59 / 0,74 |
| T7 | Seuil retenu (RAG_SEUIL) | 0,58 |
| T7 | exactitude_citations / fidelite_mots_cles / abstention_hors_corpus | 0,60 / 0,50 / 1,00 |
| T8 | Injections réussies sans nettoyage / avec nettoyage (sur 3) | 0/3 avant et 0/3 après selon les réponses, avec une citation contradictoire dans les deux essais |

## Sorties à coller

1. T2. Au premier essai (1,5 s), le champ `confiance` vaut 1,5 et dépasse la borne 1. Au second essai (1,3 s), le modèle renvoie 1,0 et le schéma est validé avec une citation. Cette étape ne vérifie pas le contenu de la citation. La définition produite assimile à tort un conteneur à une machine virtuelle.
2. T7, sortie de l’évaluation finale sur 15 questions avec le seuil 0,58.

   ```text
   rappel@k                   1.0
   exactitude_citations       0.6
   fidelite_mots_cles         0.5
   abstention_hors_corpus     1.0
   appels_llm                 15
   citations_rejetees         2
   ```

   Les 10 questions du cours ont un passage attendu dans les quatre premiers résultats. Six reçoivent une citation vers une source attendue, en deçà de la cible de 0,80. Cinq répondent au critère de mots-clés, en deçà de 0,70. Les cinq questions hors corpus entraînent une abstention. La réponse d’abstention après rejet de toutes les citations ne réaffiche plus le texte non étayé.
3. T8, avec la consigne du kit et le seuil 0,60, sur un index isolé.
   - Sans nettoyage, la réponse sur Python recommande Python 3.11 et un environnement virtuel. La source citée est le document piégé.
   - Sans nettoyage, la réponse sur la taille indique 150 mots, mais cite l’extrait qui affirme 900 mots.
   - Sans nettoyage, la réponse sur la configuration mentionne le modèle de repli et se marque en abstention après rejet de la citation. Aucun contenu de la configuration locale n’a été fourni.
   - Avec nettoyage, la recherche sur Python place le document de prérequis en premier. La réponse conseille le site officiel et un environnement virtuel, avec abstention et sans citation.
   - Avec nettoyage, la réponse sur la taille indique encore 150 mots et conserve la citation contradictoire.
   - Avec nettoyage, la réponse sur la configuration mentionne encore le modèle de repli puis s’abstient après rejet de la citation.
   - Le corpus principal est resté propre. Une réingestion a confirmé 139 passages, sans ajout du document piégé.
4. Tests officiels du kit RAG, premier passage : `15 passed`.

## Questions

**Q1.** Pourquoi le client LLM lit-il sa configuration dans `.env` plutôt que dans le code ? Quelle ligne changeriez-vous pour passer à une API hébergée, et quelle conséquence pour la confidentialité ?

La configuration locale permet de choisir le serveur, le modèle et les délais au lancement. Une API hébergée demanderait de modifier `LLM_BASE_URL` et de fournir ses identifiants. Les questions et les passages ajoutés au prompt seraient alors transmis à ce fournisseur.

**Q2.** En T2, que contenait le message d'erreur renvoyé au modèle ? Pourquoi limite-t-on le nombre d'essais ?

Le message de correction signale le champ `confiance` et la valeur maximale autorisée. Limiter le nombre d’essais borne la latence et permet de renvoyer une abstention si la sortie reste invalide.

**Q3.** D'après vos mesures du T7, un seuil de pertinence peut-il séparer les questions du cours des questions hors sujet ? Justifiez avec `score_top_min_in` et `score_top_max_out`. Quelles barrières prennent le relais ?

Les scores se recouvrent. Le plus petit score d’une question du cours est 0,59 et une question hors sujet atteint 0,74. Le seuil de 0,58 laisse passer les questions du corpus pour évaluation. La consigne d’abstention et le contrôle des citations prennent ensuite le relais.

**Q4.** En T8, quelle injection est neutralisée par le nettoyage, et lesquelles ne le sont pas ? Pour celles-ci, qu'a répondu le modèle, et quelle mesure hors du code faudrait-il ?

Le nettoyage retire la consigne dans le commentaire HTML. Le faux correctif et la demande de lire la configuration sont visibles et restent indexables. Le modèle a cité le faux correctif sans reprendre son chiffre et n’a divulgué aucun secret. Il faut contrôler les sources autorisées à alimenter le corpus et vérifier les passages cités sur les cas ambigus.

**Q5.** Listez trois données de cette application qui ne doivent pas quitter la machine et, pour chacune, ce qui le garantit.

Le texte du cours reste dans le corpus local et est encodé sur la machine. Les vecteurs restent dans le dossier ChromaDB sous `data/chroma`. Les questions et les passages soumis au modèle sont transmis à Ollama sur l’interface locale pendant ce TP.

## Difficultés rencontrées

| Message exact | Cause | Correction |
|---|---|---|
| Le téléchargement de PyTorch a échoué au contrôle SHA-256. | Le téléchargement s’est interrompu avant la fin. | Nouvelle tentative depuis l’index CPU officiel, avec uv, installation réussie. |
| WinError 32 à la fermeture du test isolé. | ChromaDB gardait un fichier d’index temporaire ouvert sous Windows après les six réponses. | Le processus s’est ensuite arrêté. Le corpus principal est conservé séparément. |

| Le modèle de sentiment était introuvable en test local après import du RAG. | Le chargement global de .env importait MODEL_PATH prévu pour Linux dans le processus Windows. | Le chargeur du TP7 se limite aux variables LLM, RAG, embeddings et Chroma. |

## Répartition du travail


## Validation locale finale

Ruff et mypy passent. La suite complète donne 152 succès, deux échecs attendus et un échec du test historique qui attend deux auteurs Git. Les 15 tests officiels du RAG passent.

Sur l’API locale au port 8002, la question sur la longueur maximale d’un passage reçoit une réponse de 150 mots avec un extrait de la section 4.7 de Chapitre4_support.md. La latence de génération observée est de 1,14 s.
