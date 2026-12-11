#!/usr/bin/env python
"""Prédiction unitaire : la fonction que l'API de la semaine 3 appellera.

Usage :
  python src/predict.py "Livraison rapide, très satisfait"
  >>> from predict import predict ; predict("texte")
"""
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict, cast

import joblib


class Prediction(TypedDict):
    label: Literal["positive", "negative"]
    score: float

RACINE = Path(__file__).resolve().parents[1]

def chemin_modele() -> Path:
    chemin = os.environ.get("MODEL_PATH") or os.environ.get("SENTIMENT_MODELE")
    return Path(chemin) if chemin else RACINE / "models" / "sentiment.joblib"


MODELE = chemin_modele()


@lru_cache(maxsize=1)
def charger_modele(chemin: Path | None = None):
    """Chargé une seule fois par processus, pas à chaque appel."""
    chemin = MODELE if chemin is None else chemin
    if not chemin.exists():
        raise FileNotFoundError(
            f"Modèle introuvable : {chemin}. Lancez python src/train.py "
            "ou indiquez son chemin dans MODEL_PATH ou SENTIMENT_MODELE."
        )
    return joblib.load(chemin)


def predict(texte: str, chemin: Path | None = None) -> Prediction:
    """Renvoie {'label': 'positive'|'negative', 'score': float}."""
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("texte vide")
    pipeline = charger_modele() if chemin is None else charger_modele(chemin)
    etiquette = pipeline.predict([texte])[0]
    score = float(pipeline.predict_proba([texte]).max())
    return {"label": cast(Literal["positive", "negative"], etiquette), "score": round(score, 4)}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    resultat = predict(" ".join(sys.argv[1:]))
    print(f"{resultat['label']} (confiance {resultat['score']:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
