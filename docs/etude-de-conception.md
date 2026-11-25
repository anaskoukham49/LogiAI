# Étude de conception — LogiAI

## 1. Besoin
*(À rédiger ultérieurement.)*

## 2. Données
*(À rédiger ultérieurement.)*

## 3. Modèle et métriques
*(À rédiger ultérieurement.)*

## 4. Critères d'acceptation
*(À rédiger ultérieurement.)*

## 5. Cycle de vie
*(À rédiger ultérieurement.)*

## 6. Architecture

LogiAI sépare le code métier réutilisable (distribué sous forme de package Python `logiai`), les artefacts de données et de modèle (`data/`, `models/`), et les points d'entrée d'exécution (CLI `logiai-predict`, API FastAPI et interface web servie par Nginx dans Docker).

```mermaid
flowchart LR
    subgraph Host["Hôte / Stockage externe (LOGIAI_HOME)"]
        Data[("data/livraisons.csv")]
        Model[("models/model.joblib\nmodels/model_info.json")]
        JSON["livraison.json"]
    end

    subgraph Pkg["Package Python : logiai (site-packages)"]
        Config["logiai.config\n(LOGIAI_HOME, seuils, clés)"]
        Predict["logiai.predict\n(Predictor)"]
        CLI["logiai.cli\n(logiai-predict)"]
        APIApp["logiai.api.main\n(FastAPI + Pydantic + Auth)"]
        Config --> Predict
        Predict --> CLI
        Predict --> APIApp
    end

    subgraph Docker["Docker Compose"]
        subgraph ApiCtn["Conteneur : logiai-api (:8000)"]
            Uvicorn["uvicorn logiai.api.main:app"]
        end
        subgraph WebCtn["Conteneur : logiai-web (:8080 -> :80)"]
            Nginx["Nginx\n(/ -> index.html, /api/ -> api:8000)"]
            WebPage["Page web (web/index.html)"]
            WebPage --> Nginx
        end
        Nginx -->|"HTTP proxy /api/"| Uvicorn
    end

    Data -->|"train.py"| Model
    Model -->|"chargé via LOGIAI_HOME"| Predict
    JSON -->|"entrée CLI"| CLI
    APIApp -->|"exposé par"| Uvicorn
    UserCLI["Utilisateur Terminal"] -->|"logiai-predict livraison.json"| CLI
    UserWeb["Utilisateur Navigateur"] -->|"http://localhost:8080"| WebPage
```

## 7. Choix technologiques
*(À rédiger ultérieurement.)*

## 8. Risques et éthique
*(À rédiger ultérieurement.)*

## 9. Limites
*(À rédiger ultérieurement.)*
