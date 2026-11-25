# ADR 005 — Packaging de LogiAI

## 1. Pourquoi `>=` dans `pyproject.toml` et `==` dans `requirements.txt` ?
`pyproject.toml` exprime des bornes minimales (`>=`) pour que le package `logiai` reste compatible avec d'autres projets ; utiliser `==` y bloquerait les mises à jour et créerait des conflits de dépendances.
À l'inverse, `requirements.txt` (utilisé pour l'image Docker) permet de figer des versions exactes (`==`) afin de garantir la reproductibilité en production et d'éviter les écarts de sérialisation (`joblib`/`scikit-learn`) ; y laisser `>=` exposerait l'environnement conteneurisé à des régressions silencieuses.

## 2. Le modèle fait-il partie du package ou reste-t-il à côté (`models/`) ?
Le modèle (`models/model.joblib`) reste externe au package (localisé via `LOGIAI_HOME`, avec le répertoire courant en repli).
L'embarquer dans le wheel obligerait à rebuilder et rediffuser le package Python à chaque réentraînement ; le laisser à côté découple le cycle de vie du modèle de celui du code, au prix de devoir fournir `models/` et `LOGIAI_HOME` à l'exécution.
