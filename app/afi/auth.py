"""Comptes, mots de passe (PBKDF2) et habilitations par role."""
import hashlib
import hmac
import secrets

from . import db

ROLES = {
    "admin": "Administrateur technique",
    "juridique": "Administrateur juridique",
    "marches": "Service des marches",
    "commission": "Membre ou secretariat de commission",
    "technique": "Direction technique",
    "financier": "Direction financiere",
    "dg": "Direction Generale",
    "lecteur": "Consultation seule",
}

# Droits : action -> roles autorises. L'administrateur technique n'a pas les droits juridiques.
DROITS = {
    "voir": set(ROLES),
    "voir_confidentiel": {"marches", "commission", "dg", "juridique"},
    "saisir_passation": {"marches", "commission"},
    "saisir_execution": {"marches", "technique", "financier"},
    "saisir_finance": {"financier", "marches"},
    "valider_regles": {"juridique"},
    "gerer_referentiel": {"juridique", "marches"},
    "importer": {"marches", "admin"},
    "gerer_utilisateurs": {"admin"},
    "assistant": set(ROLES),
    "voir_journal": {"admin", "juridique", "dg"},
}


def hacher(mdp, sel=None):
    sel = sel or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", mdp.encode(), bytes.fromhex(sel), 200_000).hex()
    return "pbkdf2$%s$%s" % (sel, h)


def verifier(mdp, stocke):
    try:
        _, sel, h = stocke.split("$")
    except ValueError:
        return False
    return hmac.compare_digest(hacher(mdp, sel).split("$")[2], h)


def creer_utilisateur(login, nom, role, mdp, direction="", langue="fr"):
    if role not in ROLES:
        raise ValueError("role inconnu")
    return db.executer("INSERT INTO utilisateurs(login, nom, role, direction, mot_de_passe, langue) VALUES (?,?,?,?,?,?)",
                       login, nom, role, direction, hacher(mdp), langue)


def authentifier(login, mdp):
    u = db.ligne("SELECT * FROM utilisateurs WHERE login=? AND actif=1", login)
    return u if u and verifier(mdp, u["mot_de_passe"]) else None


def peut(utilisateur, action):
    return bool(utilisateur) and utilisateur["role"] in DROITS.get(action, set())
