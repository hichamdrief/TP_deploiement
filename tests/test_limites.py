"""Tests aux limites du contrat d'entrée (TP4, étape B).

PredictRequest promet un champ « text », chaîne de 1 à 2000 caractères.
Ce fichier vérifie cette promesse à ses frontières, puis au hasard (hypothesis).
"""
import json
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

MODELE = Path(__file__).resolve().parents[1] / "models" / "sentiment.joblib"
pytestmark = pytest.mark.skipif(not MODELE.exists(), reason="modèle non produit : python src/train.py")


@pytest.fixture(scope="module")
def client():
    """Portée « module » : l'API démarre une fois pour tout le fichier (hypothesis l'exige)."""
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as c:  # le « with » exécute le lifespan : le modèle est chargé
        yield c


def en_json(valeur: object) -> bytes:
    """Corps de requête JSON, sous forme d'octets : permet aussi d'envoyer un corps invalide."""
    return json.dumps(valeur).encode("utf-8")



@pytest.mark.parametrize(("corps", "code"), [
    (en_json({"text": ""}), 422),
    (en_json({"text": "   "}), 422),
    (en_json({"text": "a"}), 200),
    (en_json({"text": "a" * 2000}), 200),
    (en_json({"text": "a" * 2001}), 422),
    (en_json({}), 422),
    (en_json({"text": 42}), 422),
    (b"pas du json", 422),
])
def test_frontieres_du_contrat(client, corps, code):
    response = client.post("/predict", content=corps, headers={"Content-Type": "application/json"})
    assert response.status_code == code
    if code == 422:
        verifier_erreurs(response)


def verifier_erreurs(response):
    erreurs = response.json()["detail"]
    assert isinstance(erreurs, list) and erreurs
    assert all({"loc", "msg", "type"} <= erreur.keys() for erreur in erreurs)


@settings(deadline=None)
@given(st.text(min_size=1, max_size=2000).filter(lambda texte: bool(texte.strip())))
def test_texte_non_blanc(client, texte):
    response = client.post("/predict", json={"text": texte})
    assert response.status_code == 200
    prediction = response.json()
    assert prediction["label"] in {"POSITIVE", "NEGATIVE", "INDETERMINE"}
    assert 0 <= prediction["score"] <= 1


@settings(deadline=None)
@given(st.text(alphabet=" \t\n\r\u00a0\u2003", min_size=1, max_size=2000))
def test_texte_blanc(client, texte):
    response = client.post("/predict", json={"text": texte})
    assert response.status_code == 422
    verifier_erreurs(response)
