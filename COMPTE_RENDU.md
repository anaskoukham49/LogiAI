# Compte rendu — Atelier 6 : Faire de LogiAI un package

**Noms :** ............................  **Groupe :** ........

---

## Étape 1 · Constater le problème
- **Observation :** Depuis la racine du projet, `import logiai` fonctionne car Python ajoute le répertoire courant (`cwd`) à `sys.path`. En revanche, depuis le répertoire parent (`cd ..`), Python lève `ModuleNotFoundError: No module named 'logiai'`.
- **Phrase de synthèse :** « Pour utiliser LogiAI, mon collègue doit se placer dans le dossier du projet, installer manuellement toutes les dépendances du projet et lancer Python depuis ce répertoire, car `logiai` n'est pas encore installé comme un package dans l'environnement Python. »

---

## Étape 4 · Commande `logiai-predict` et test `pluie_mm = 500`
Test avec une copie de `livraison.json` contenant `"pluie_mm": 500` :

- **Que répond la commande `logiai-predict` ?**
  La commande accepte la valeur `500` sans lever d'erreur et affiche une prédiction au format :
  `Probabilité de retard : <pourcentage> % (ALERTE) (seuil : 0.4)` (probabilité élevée, la pluie ayant un coefficient positif dans le modèle).
- **Que répond l'API (`POST /v1/predict`) ?**
  L'API rejette la requête avec un code HTTP **`422 Unprocessable Entity`**.
- **Pourquoi cette différence ?**
  L'API valide automatiquement le corps JSON via le schéma Pydantic `Livraison` (`logiai/api/schemas.py`), qui impose la borne `pluie_mm: float = Field(ge=0, le=200)`.
  À l'inverse, la commande CLI (`logiai/cli.py`) lit directement le fichier JSON avec `json.loads(...)` et le transmet à `Predictor.predict(livraison)` (`logiai/predict.py`), sans passer par la validation Pydantic.

---

## Étape 5 · Construire le wheel et le livrer (`LOGIAI_HOME`)
Dans un environnement virtuel vide (`%TEMP%\essai\.venv`) où seul le wheel `logiai-0.1.0-py3-none-any.whl` a été installé :

1. **Premier lancement (sans `LOGIAI_HOME`) :**
   La commande échoue avec une erreur **`FileNotFoundError`** indiquant que `...\models\model.joblib` est introuvable.
   *Explication :* le wheel contient uniquement le code du dossier `logiai/` (ni `models/`, ni `data/`, ni `tests/`, ni `.env`). Dans `logiai/config.py`, `ROOT = Path(os.environ.get("LOGIAI_HOME", Path.cwd()))` se replie donc sur le répertoire courant (`%TEMP%\essai`), qui ne contient pas `models/model.joblib`.

2. **Deuxième lancement (avec `set LOGIAI_HOME=<chemin du projet>`) :**
   `MODEL_PATH` pointe vers `<chemin du projet>\models\model.joblib` et la commande s'exécute avec succès en affichant la prédiction :
   `Probabilité de retard : 73 % (ALERTE) (seuil : 0.4)`.

---

## Étape 6 · Installer le package dans l'image Docker
Modifications dans `Dockerfile` :
```dockerfile
COPY pyproject.toml /tmp/build/
COPY logiai/ /tmp/build/logiai/
RUN pip install --no-cache-dir --no-deps /tmp/build && rm -rf /tmp/build
```
Et `LOGIAI_HOME: /app` défini dans `docker-compose.yml`.

- **Chemin de `logiai.__file__` dans le conteneur (`docker compose exec api python -c "import logiai; print(logiai.__file__)"`) :**
  `/usr/local/lib/python3.11/site-packages/logiai/__init__.py` (le package est bien installé dans `site-packages` de l'image `python:3.11-slim`).
- **Contenu de `/app` (`docker compose exec api ls /app`) :**
  `data`, `models`, `requirements.txt` — le dossier source `logiai/` n'est plus présent dans `/app`.
- **Comportement fonctionnel :** l'API reste `healthy` (401 sans clé, 200 avec clé) et l'interface web sur le port `8080` fonctionne sans changement pour l'utilisateur.

---

## Étape 7 · Rendre (ADR, étude de conception, compte rendu, pull request)

### 1. ADR 005 ([`docs/adr/005-packaging.md`](docs/adr/005-packaging.md))
Justification de `>=` dans `pyproject.toml` vs versions figées dans `requirements.txt`, et séparation entre le wheel `logiai` et `models/`.

> **Capture d'écran 1 — Étape 7.1 (ADR 005 : `docs/adr/005-packaging.md`) :**
>
> ![Capture 1 - ADR 005](docs/screenshots/capture1.png)

### 2. Étude de conception ([`docs/etude-de-conception.md`](docs/etude-de-conception.md))
Document structuré avec les 9 titres demandés et la section **Architecture** complétée avec le schéma complet (données, modèle, package `logiai`, API, Nginx, page web, commande CLI et conteneurs).

> **Capture d'écran 2 — Étape 7.2 (Étude de conception & schéma d'architecture) :**
>
> ![Capture 2 - Étude de conception](docs/screenshots/capture2.png)

### 3. Vérifications & Compte rendu (`COMPTE_RENDU.md`)
Validation des réponses aux étapes 1, 4, 5 et 6, et passage complet des tests (`python -m pytest`).

> **Capture d'écran 3 — Étape 7.3 (`python -m pytest` & vérifications `logiai-predict` / Docker) :**
>
> ![Capture 3 - Tests et CLI](docs/screenshots/capture3.png)

### 4. Pull request & livraison Git (`tp6`)
Commandes exécutées : `python -m pytest`, `git status` (sans `.env`, `dist/`, `build/`, `.venv/`), `git commit`, `git push -u origin tp6`, ouverture et fusion de la pull request, puis `git tag tp6 && git push --tags`.

> **Capture d'écran 4 — Étape 7.4 (`git status`, `git push -u origin tp6` & Pull Request sur GitHub) :**
>
> ![Capture 4 - Pull Request](docs/screenshots/capture4.png)

---

### Réponses complémentaires (Ticket de sortie)
1. **Docker et le package : quelle différence ?**
   Le package Python (`wheel`) distribue le code Python (`logiai`) et ses métadonnées/dépendances Python pour qu'il soit importable dans n'importe quel environnement Python. Docker emballe tout l'environnement d'exécution complet (OS, interpréteur Python, dépendances système/Python, configuration, serveur `uvicorn`, et conteneur Nginx séparé) pour garantir une exécution reproductible en production.
2. **`pip install -e .` ou wheel : lequel pour développer, lequel pour livrer ?**
   - `pip install -e .` (mode éditable) pour **développer** : les modifications dans `logiai/` sont immédiatement prises en compte sans réinstaller.
   - Le **wheel** (`.whl`) pour **livrer** : archive figée, autonome et prête à être installée chez un collègue ou dans une image Docker.
3. **Qu'est-ce qui n'est pas dans le wheel, et que faut-il livrer avec ?**
   Le wheel ne contient ni `models/` (`model.joblib`, `model_info.json`), ni `data/` (`livraisons.csv`), ni `.env`, ni `tests/`. Pour exécuter l'outil, il faut fournir à côté le répertoire `models/` (ou réentraîner le modèle) et configurer `LOGIAI_HOME` (ainsi que `.env` pour l'API).
