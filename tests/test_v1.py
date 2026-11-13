from fastapi.testclient import TestClient

from api.main import app
from api.securite import charger_cles, exiger

KEY = "local-test-key-12345"


def test_contrat_v1(monkeypatch):
    monkeypatch.setenv("API_KEYS", f"{KEY}:client")
    with TestClient(app) as client:
        assert client.get("/v1/health").json()["status"] == "OK"
        route = "/v1/predict"
        headers = {"X-API-Key": KEY}
        assert client.post(route, json={"text": "Très satisfait"}).status_code == 401
        assert client.post(route, json={"text": "Très satisfait"},
                           headers={"X-API-Key": "wrong"}).json()["erreur"]["code"] == (
            "NON_AUTHENTIFIE"
        )
        invalide = client.post(route, json={"text": " "}, headers=headers)
        assert invalide.status_code == 422
        assert invalide.json()["erreur"]["code"] == "ENTREE_INVALIDE"
        assert client.post(route, json={"text": "Très satisfait"}, headers=headers).status_code == 200
        assert client.get("/v1/absent").json()["erreur"]["code"] == "INTROUVABLE"
        modele = app.state.classifier

        def erreur(texte):
            raise RuntimeError("Panne simulée")

        monkeypatch.setattr(modele, "predict", erreur)
        assert client.post(route, json={"text": "Avis"}, headers=headers).status_code == 500
        monkeypatch.setattr(app.state, "classifier", None)
        assert client.get("/v1/health").json()["erreur"]["code"] == "MODELE_INDISPONIBLE"


def test_configuration_et_roles():
    import pytest
    from fastapi import HTTPException

    assert charger_cles(f"{KEY}:admin") == {KEY: "admin"}
    with pytest.raises(ValueError, match="API_KEYS"):
        charger_cles("court:client")
    verifier = exiger("admin")
    verifier("admin")
    with pytest.raises(HTTPException) as erreur:
        verifier("client")
    assert erreur.value.status_code == 403
