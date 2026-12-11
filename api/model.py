"""Raccord entre l'API et le modèle entraîné au TP2.

L'API n'entraîne rien et ne connaît pas scikit-learn : elle appelle la fonction
predict() de sentiment_app/predict.py, qui charge models/sentiment.joblib une seule fois.
"""
import os
from typing import TypedDict

from api.schemas import Label
from sentiment_app.predict import charger_modele, chemin_modele
from sentiment_app.predict import predict as _predict

SEUIL_ABSTENTION = 0.60
MODEL_PATH = chemin_modele()
ETIQUETTES: dict[str, Label] = {"positive": "POSITIVE", "negative": "NEGATIVE"}


class PredictionAPI(TypedDict):
    label: Label
    score: float
    text: str


class SentimentClassifier:
    """Enveloppe du modèle TP2 avec l'interface attendue par l'API."""

    model_name = "tfidf-logreg (TP2, models/sentiment.joblib)"

    def __init__(self) -> None:
        self.chemin_modele = MODEL_PATH if os.environ.get("MODEL_PATH") else None
        pipeline = charger_modele() if self.chemin_modele is None else charger_modele(self.chemin_modele)
        classes_inattendues = set(pipeline.classes_) - ETIQUETTES.keys()
        if classes_inattendues:
            raise ValueError(f"Classes inattendues : {sorted(classes_inattendues)}")

    def predict(self, text: str) -> PredictionAPI:
        resultat = _predict(text, self.chemin_modele)
        score = resultat["score"]
        label = ETIQUETTES[resultat["label"]] if score >= SEUIL_ABSTENTION else "INDETERMINE"
        return {"label": label, "score": score, "text": text[:100]}


def load_model() -> SentimentClassifier:
    """Construit le classifier (le cache de chargement est dans sentiment_app/predict.py)."""
    return SentimentClassifier()
