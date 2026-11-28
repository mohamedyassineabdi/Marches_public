"""Pieces jointes aux dossiers : stockage chiffre (Fernet, AES-128-CBC + HMAC-SHA256), empreinte, droits.

Toutes les pieces sont chiffrees au repos. Une piece confidentielle (offres, PV d'evaluation...) n'est
lisible que par les roles habilites a voir les donnees confidentielles. Chaque consultation est journalisee.
La cle est creee au premier usage dans le dossier des donnees (hors OneDrive) ; son emplacement peut etre
change par la variable AFI_CLE_PIECES (par exemple vers un support separe de la base).
"""
import hashlib
import mimetypes
import os
import pathlib
import secrets

from cryptography.fernet import Fernet

from . import config, db, textes

TYPES = [
    ("cahier_charges", "Cahier des charges (complet)"), ("ccap", "CCAP (clauses administratives particulieres)"),
    ("cptp", "CPTP / CCTP (clauses techniques particulieres)"), ("avis", "Avis d'appel a la concurrence"),
    ("pv_ouverture", "PV d'ouverture des offres"), ("rapport_evaluation", "Rapport d'evaluation"),
    ("avis_commission", "Avis de la commission de controle"), ("decision_ca", "Decision du conseil d'administration"),
    ("offre", "Offre d'un soumissionnaire (confidentielle)"), ("contrat", "Marche signe / contrat"),
    ("notification", "Notification"), ("caution", "Caution / garantie"), ("os", "Ordre de service"),
    ("pv_reception", "PV de reception"), ("decompte", "Decompte"), ("avenant", "Avenant"),
    ("courrier", "Courrier"), ("convocation", "Convocation"), ("pv_seance", "PV de seance"),
    ("decision", "Decision (creation de commission, etc.)"), ("autre", "Autre"),
]
CONFIDENTIELS_PAR_DEFAUT = {"offre", "rapport_evaluation"}
OBJETS = {"procedure", "marche", "commission", "seance", "onmp", "note"}


def _cle():
    chemin = pathlib.Path(os.environ.get("AFI_CLE_PIECES") or (config.DONNEES / "cle_pieces.key"))
    if not chemin.exists():
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(Fernet.generate_key())
    return Fernet(chemin.read_bytes().strip())


def deposer(objet, objet_id, nom, contenu, type_piece, confidentiel, utilisateur, notes=""):
    if objet not in OBJETS:
        raise ValueError("objet inconnu")
    nom = pathlib.Path(nom or "piece").name
    ext = pathlib.Path(nom).suffix.lower()
    if ext in (".exe", ".bat", ".cmd", ".js", ".vbs", ".ps1", ".msi", ".dll", ".scr", ".html", ".htm", ".svg"):
        raise ValueError("Type de fichier refuse pour une piece jointe (%s)." % ext)
    if len(contenu) > textes.TAILLE_MAX:
        raise ValueError("Piece trop volumineuse (25 Mo au maximum).")
    if not contenu:
        raise ValueError("Fichier vide.")
    config.PIECES.mkdir(parents=True, exist_ok=True)
    fichier = "%s.bin" % secrets.token_hex(16)
    (config.PIECES / fichier).write_bytes(_cle().encrypt(contenu))
    confidentiel = 1 if (confidentiel or type_piece in CONFIDENTIELS_PAR_DEFAUT) else 0
    return db.inserer("pieces", {
        "objet": objet, "objet_id": objet_id, "type_piece": type_piece or "autre", "nom": nom,
        "mime": mimetypes.guess_type(nom)[0] or "application/octet-stream", "taille": len(contenu),
        "sha256": hashlib.sha256(contenu).hexdigest(), "confidentiel": confidentiel, "fichier": fichier,
        "depose_par": utilisateur, "depose_le": db.maintenant(), "notes": notes}, utilisateur)


def lire(piece_id, utilisateur, peut_confidentiel):
    """Contenu dechiffre, apres controle d'habilitation et verification d'integrite."""
    p = db.ligne("SELECT * FROM pieces WHERE id=?", piece_id)
    if not p:
        raise LookupError("piece introuvable")
    if p["confidentiel"] and not peut_confidentiel:
        db.journaliser(utilisateur, "acces refuse a une piece confidentielle", "pieces", piece_id)
        raise PermissionError("Piece confidentielle : habilitation requise.")
    contenu = _cle().decrypt((config.PIECES / p["fichier"]).read_bytes())
    if hashlib.sha256(contenu).hexdigest() != p["sha256"]:
        raise ValueError("Empreinte differente : piece alteree.")
    db.journaliser(utilisateur, "consultation de piece", "pieces", piece_id, nom=p["nom"])
    return p, contenu


def liste(objet, objet_id, peut_confidentiel):
    res = db.lignes("SELECT * FROM pieces WHERE objet=? AND objet_id=? ORDER BY id DESC", objet, objet_id)
    for r in res:
        r["masquee"] = bool(r["confidentiel"] and not peut_confidentiel)
        if r["masquee"]:
            r["nom"] = "(piece confidentielle)"
    return res


def supprimer(piece_id, utilisateur):
    p = db.ligne("SELECT * FROM pieces WHERE id=?", piece_id)
    if not p:
        return
    db.supprimer("pieces", piece_id, utilisateur)
    try:
        (config.PIECES / p["fichier"]).unlink()
    except FileNotFoundError:
        pass


def texte_piece(piece_id):
    """Texte d'une piece pour les controles automatiques locaux (jamais transmis au modele externe)."""
    p = db.ligne("SELECT * FROM pieces WHERE id=?", piece_id)
    contenu = _cle().decrypt((config.PIECES / p["fichier"]).read_bytes())
    try:
        return textes.texte_complet(textes.extraire(p["nom"], contenu))
    except ValueError:
        return ""
