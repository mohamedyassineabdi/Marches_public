"""Chemins et reglages de l'application (aucun secret n'est affiche)."""
import os
import pathlib

PROJET = pathlib.Path(__file__).resolve().parent.parent.parent
CORPUS = PROJET / "corpus"
PAQUET = pathlib.Path(__file__).resolve().parent
# La base reste hors du dossier OneDrive : la synchronisation peut corrompre un fichier SQLite ouvert.
DONNEES = pathlib.Path(os.environ.get("AFI_DONNEES") or
                       pathlib.Path(os.environ.get("LOCALAPPDATA", PROJET)) / "afi-agent" / "donnees")
BASE = DONNEES / "afi.db"
ENV = os.environ.get("AFI_ENV", "production")
PIECES = DONNEES / "pieces"

FICHIER_SUIVI = PROJET / "as .xlsx"
FICHIER_PLAN_MOTIF = "المخطط التقديري"


def reglages():
    """Lit .env sans jamais afficher son contenu ; les variables d'environnement priment."""
    valeurs = {}
    chemin = PROJET / ".env"
    if chemin.exists():
        for ligne in chemin.read_text(encoding="utf-8-sig").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                nom, valeur = ligne.split("=", 1)
                valeurs[nom.strip()] = valeur.strip().strip("\"'")
    for nom in ("GEMINI_API_KEY", "GEMINI_MODEL", "AFI_SECRET"):
        valeurs[nom] = os.environ.get(nom) or valeurs.get(nom, "")
    return valeurs
