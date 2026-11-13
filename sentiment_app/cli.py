"""Commandes du paquet sentiment-app."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from sentiment_app import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sentiment")
    parser.add_argument("--version", action="version", version=f"sentiment-app {__version__}")
    commandes = parser.add_subparsers(dest="commande", required=True)
    commandes.add_parser("predict", help="Analyser un avis").add_argument("texte")
    serveur = commandes.add_parser("serve", help="Démarrer l'API")
    serveur.add_argument("--host", default="127.0.0.1")
    serveur.add_argument("--port", type=int, default=8000)
    commandes.add_parser("ui", help="Démarrer l'interface Streamlit")
    args = parser.parse_args(argv)

    if args.commande == "predict":
        from api.model import load_model

        try:
            resultat = load_model().predict(args.texte)
        except (FileNotFoundError, ValueError) as erreur:
            print(erreur, file=sys.stderr)
            return 1
        print(json.dumps(resultat, ensure_ascii=False))
        return 0

    if args.commande == "serve":
        import uvicorn

        uvicorn.run("api.main:app", host=args.host, port=args.port)
        return 0

    from importlib.util import find_spec

    if find_spec("streamlit") is None:
        print("Installez l'interface avec pip install 'sentiment-app[ui]'.", file=sys.stderr)
        return 1

    interface = Path(__file__).resolve().parents[1] / "ui" / "app.py"
    return subprocess.call([sys.executable, "-m", "streamlit", "run", str(interface)])
