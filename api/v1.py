"""Contrat HTTP versionné consommé par le service Spring."""
import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from api.model import PredictionAPI, SentimentClassifier
from api.schemas import HealthResponse, PredictRequest, PredictResponse
from api.securite import exiger

router = APIRouter(prefix="/v1", tags=["v1"])
logger = logging.getLogger("sentiment_api")


def classifier(request: Request) -> SentimentClassifier:
    modele: SentimentClassifier | None = getattr(request.app.state, "classifier", None)
    if modele is None:
        raise HTTPException(503, "Modèle non chargé")
    return modele


Classifier = Annotated[SentimentClassifier, Depends(classifier)]


@router.get("/health", response_model=HealthResponse)
def sante(clf: Classifier) -> dict[str, str]:
    return {"status": "OK", "model": clf.model_name}


@router.post(
    "/predict", response_model=PredictResponse,
    dependencies=[Depends(exiger("client", "admin"))],
)
def predire(corps: PredictRequest, clf: Classifier) -> PredictionAPI:
    try:
        return clf.predict(corps.text)
    except Exception:
        logger.exception("Erreur lors de la prédiction v1")
        raise HTTPException(500, "Erreur interne du serveur") from None
