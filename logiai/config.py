"""Réglages du projet LogiAI : tout ce qui peut changer est ici."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(os.environ.get("LOGIAI_HOME", Path.cwd()))
DATA_PATH = ROOT / "data" / "livraisons.csv"
MODEL_PATH = ROOT / "models" / "model.joblib"
INFO_PATH = ROOT / "models" / "model_info.json"

TARGET = "retard"  # 1 = livraison en retard, 0 = à l'heure
NUM_FEATURES = [
    "distance_km",
    "poids_kg",
    "heure_depart",
    "pluie_mm",
    "trafic_index",
    "nb_arrets",
]
CAT_FEATURES = ["type_vehicule"]
FEATURES = NUM_FEATURES + CAT_FEATURES

ALERT_THRESHOLD = 0.4  # au-dessus : on prévient le dispatcher
SEED = 42

# Sécurité & Clés API
API_KEY = os.getenv("API_KEY")
ADMIN_KEY = os.getenv("ADMIN_KEY")
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
).split(",")