# Compte rendu : TP API LogiAI

**Noms :** ............................  **Groupe :** ........

## 1. Environnement et premiers tests
- Sortie de `python -m pytest` au départ (collez-la) :
- Pourquoi certains tests qui attendent un 422 passent-ils déjà, alors que rien n'est écrit ?

## 2. Mon schéma
- Mes bornes et leur justification physique (une ligne par variable) :

| Variable | Min | Max | Pourquoi |
|---|---|---|---|
| distance_km | 1 | 1000 | |
| poids_kg | | | |
| heure_depart | | | |
| pluie_mm | | | |
| trafic_index | | | |
| nb_arrets | | | |

## 3. Ma fonction predict()
(collez le code)

## 4. Quatre requêtes
| Requête | Code obtenu | Pourquoi |
|---|---|---|
| livraison normale | | |
| distance_km = -5 | | |
| type_vehicule = "avion" | | |
| modèle absent (supprimez models/ et relancez) | | |

## 5. Questions de compréhension
1. Pourquoi charge-t-on le modèle au démarrage et pas à chaque requête ?
2. Qui écrit le contrôle « pluie <= 100 », et où est-il écrit ?
3. Différence entre 422 et 503 ?
4. Pourquoi une route `/v1/predict` plutôt que `/predict` ?
5. Que se passerait-il si la distance était déclarée `int` ?

## 6. Décision : modèle absent
Répondre 503 ou refuser de démarrer ? Qu'est-ce que chaque option fait perdre ?

## 7. Lien de la pull request

---

# Compte rendu : Atelier 6 — Faire de LogiAI un package

## Étape 1 · Constater le problème
- Phrase de synthèse : « Pour utiliser LogiAI, mon collègue doit se placer dans le dossier du projet, installer les dépendances manuellement et lancer Python depuis ce répertoire, car `logiai` n'est pas installé dans l'environnement Python. »

## Étape 4 · Commande `logiai-predict` et test `pluie_mm = 500`
- **Que répond la commande ?** `logiai-predict` accepte `pluie_mm = 500` sans erreur et affiche une probabilité de retard (avec statut `ALERTE` ou `OK`).
- **Que répond l'API ?** `POST /v1/predict` renvoie une erreur HTTP `422 Unprocessable Entity`.
- **Pourquoi ?** L'API valide les entrées via le schéma Pydantic `Livraison` (`logiai/api/schemas.py`), qui impose `0 <= pluie_mm <= 200`. La commande CLI appelle directement `Predictor.predict(livraison)` sur le JSON lu, sans passer par la validation Pydantic.

## Étape 5 · Livraison par wheel (`LOGIAI_HOME`)
- **Premier lancement dans un environnement vide (sans `LOGIAI_HOME`) :** échoue avec `FileNotFoundError` sur `models/model.joblib` (par défaut `ROOT = Path.cwd()`, et le dossier temporaire ne contient pas `models/`). *(Coller le message exact obtenu lors de l'exécution locale.)*
- **Deuxième lancement (avec `LOGIAI_HOME` pointant vers le projet) :** affiche `Probabilité de retard : ... % (...) (seuil : 0.4)`. *(Coller la sortie exacte obtenue lors de l'exécution locale.)*

## Étape 6 · Package dans l'image Docker
- **Chemin de `logiai.__file__` dans le conteneur :** `/usr/local/lib/python3.11/site-packages/logiai/__init__.py` *(à confirmer par `docker compose exec api python -c "import logiai; print(logiai.__file__)"`)*.
- **Contenu de `/app` :** `data/`, `models/` et `requirements.txt`, sans le dossier source `logiai/`.

