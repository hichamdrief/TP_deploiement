"""Configuration locale du LLM et du RAG."""
import os

from dotenv import dotenv_values, find_dotenv


def charger_configuration() -> None:
    """Charge les réglages du TP7 en laissant les autres services lire les leurs."""
    fichier = find_dotenv()
    if not fichier:
        return
    for nom, valeur in dotenv_values(fichier).items():
        if valeur is not None and (
            nom.startswith(("LLM_", "RAG_")) or nom in {"EMB_MODEL", "CHROMA_DIR"}
        ):
            os.environ.setdefault(nom, valeur)
