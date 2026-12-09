from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

MODELS_DIR = Path(__file__).parent / "models"


@lru_cache(maxsize=None)
def _load(name: str):
    """Charge un artefact du dossier models/ une seule fois, à la première utilisation."""
    path = MODELS_DIR / name
    if not path.exists():
        raise RuntimeError(
            f"Modèle introuvable : {path}. Les fichiers .pkl ne sont pas inclus dans ce dépôt "
            "(voir models/README.md)."
        )
    return joblib.load(path)


def predict_soh(features: dict) -> float:
    """Prend un dict de features et renvoie le SOH prédit par XGBoost."""
    columns = _load("feature_columns.pkl")
    X = pd.DataFrame([[features[col] for col in columns]], columns=columns)
    return float(_load("soh_model_xgboost.pkl").predict(X)[0])


def detect_anomaly(features: dict) -> bool:
    """Renvoie True si le cycle est jugé anormal par Isolation Forest."""
    columns = _load("feature_columns.pkl")
    X = pd.DataFrame([[features[col] for col in columns]], columns=columns)
    return bool(_load("anomaly_detector.pkl").predict(X)[0] == -1)
