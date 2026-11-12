"""Tests d'intégration : l'API telle qu'elle tourne vraiment (TP4, étape D).

Les tests du TP3 vérifient des réponses ; ceux-ci vérifient le démarrage de l'API
et son comportement quand le modèle manque ou tombe en panne.
"""
from pathlib import Path

import pytest

MODELE = Path(__file__).resolve().parents[1] / "models" / "sentiment.joblib"
pytestmark = pytest.mark.skipif(not MODELE.exists(), reason="modèle non produit : python src/train.py")


def test_demarrage_reel_charge_le_modele():
    """D.1 (donné en exemple) : un client ouvert par « with » exécute le lifespan."""
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as client:
        reponse = client.get("/health")
    assert reponse.status_code == 200
    assert "TP2" in reponse.json()["model"]



def test_modele_absent(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    from api.main import app
    from api.model import charger_modele

    charger_modele.cache_clear()
    monkeypatch.setitem(charger_modele.__wrapped__.__globals__, "MODELE", tmp_path / "absent.joblib")
    with pytest.raises(FileNotFoundError), TestClient(app):
        pytest.fail("L’API a démarré sans modèle")


def test_modele_non_charge(monkeypatch):
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as client:
        monkeypatch.setattr(app.state, "classifier", None)
        assert client.get("/health").status_code == 503
        assert client.post("/predict", json={"text": "avis"}).status_code == 503


@pytest.mark.parametrize("exception", [RuntimeError, ValueError])
def test_panne_du_modele(monkeypatch, exception):
    from fastapi.testclient import TestClient

    from api.main import app

    def panne(_texte):
        raise exception("bug interne")

    with TestClient(app) as client:
        monkeypatch.setattr(app.state.classifier, "predict", panne)
        response = client.post("/predict", json={"text": "avis"})
        assert response.status_code == 500
        assert "bug interne" not in response.text


def test_classes_inattendues(monkeypatch):
    from types import SimpleNamespace

    from fastapi.testclient import TestClient

    from api import model
    from api.main import app

    monkeypatch.setattr(model, "charger_modele", lambda: SimpleNamespace(classes_=["inconnue"]))
    with pytest.raises(ValueError, match="Classes inattendues"), TestClient(app):
        pytest.fail("L’API a démarré avec une classe inconnue")


def test_vocabulaire_inconnu():
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as client:
        response = client.post("/predict", json={"text": "xqzvb wlkptr grombu"})
    assert response.status_code == 200
    assert response.json()["label"] == "INDETERMINE"
