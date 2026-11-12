"""Raccord entre l'API et le modèle entraîné au TP2.

L'API n'entraîne rien et ne connaît pas scikit-learn : elle appelle la fonction
predict() de src/predict.py, qui charge models/sentiment.joblib une seule fois.
"""
import sys
from pathlib import Path
from typing import TypedDict

from api.schemas import Label

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
from predict import charger_modele  # noqa: E402 (module du TP2 dans src/)
from predict import predict as _predict  # noqa: E402 (module du TP2 dans src/)

SEUIL_ABSTENTION = 0.60
ETIQUETTES: dict[str, Label] = {"positive": "POSITIVE", "negative": "NEGATIVE"}


class PredictionAPI(TypedDict):
    label: Label
    score: float
    text: str


class SentimentClassifier:
    """Enveloppe du modèle TP2 avec l'interface attendue par l'API."""

    model_name = "tfidf-logreg (TP2, models/sentiment.joblib)"

    def __init__(self) -> None:
        pipeline = charger_modele()
        classes_inattendues = set(pipeline.classes_) - ETIQUETTES.keys()
        if classes_inattendues:
            raise ValueError(f"Classes inattendues : {sorted(classes_inattendues)}")

    def predict(self, text: str) -> PredictionAPI:
        resultat = _predict(text)
        score = resultat["score"]
        label = ETIQUETTES[resultat["label"]] if score >= SEUIL_ABSTENTION else "INDETERMINE"
        return {"label": label, "score": score, "text": text[:100]}


def load_model() -> SentimentClassifier:
    """Construit le classifier (le cache de chargement est dans src/predict.py)."""
    return SentimentClassifier()
