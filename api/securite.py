"""Authentification des clients de l'API v1."""
import os
from secrets import compare_digest
from typing import Annotated, Literal, cast

from fastapi import HTTPException, Request, Security
from fastapi.security import APIKeyHeader

Role = Literal["client", "admin"]
ENTETE = APIKeyHeader(name="X-API-Key", auto_error=False)


def charger_cles(brut: str | None = None) -> dict[str, Role]:
    if brut is None:
        brut = os.environ.get("API_KEYS", "")
    cles = {}
    for entree in filter(None, (partie.strip() for partie in brut.split(","))):
        cle, _, role = entree.rpartition(":")
        if len(cle) < 16 or role not in ("client", "admin") or cle in cles:
            raise ValueError("Configuration API_KEYS invalide")
        cles[cle] = cast(Role, role)
    return cles


def identifier(request: Request, cle: Annotated[str | None, Security(ENTETE)]) -> Role:
    if cle:
        for connue, role in request.app.state.api_keys.items():
            if compare_digest(cle.encode(), connue.encode()):
                return cast(Role, role)
    raise HTTPException(401, "Clé d’API absente ou invalide", headers={"WWW-Authenticate": "ApiKey"})


def exiger(*roles: Role):
    def verifier(role: Annotated[Role, Security(identifier)]) -> None:
        if role not in roles:
            raise HTTPException(403, "Accès refusé")

    return verifier
