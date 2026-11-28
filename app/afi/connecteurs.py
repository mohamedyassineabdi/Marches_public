"""Connecteurs (T8.3, T8.4).

1. TUNEPS : aucune interface de programmation publique ni autorisation d'acces n'a ete fournie. Le connecteur
   accepte donc l'export (Excel ou CSV) des consultations telecharge depuis TUNEPS par un agent habilite. Les
   differences avec l'application deviennent des PROPOSITIONS, appliquees seulement apres validation humaine.
2. Outils internes de l'AFI : API JSON en lecture seule (/api/v1/...), protegee par un jeton cree par
   l'administrateur (seule son empreinte est conservee). Les offres confidentielles n'y figurent jamais.
"""
import hashlib
import hmac
import re
import secrets

from . import calendrier as cal
from . import db, finance

CHAMPS_TUNEPS = {
    "reference": ("reference", "ref", "numero", "n consultation", "المرجع", "عدد الاستشارة", "رقم"),
    "objet": ("objet", "intitule", "الموضوع"),
    "date_insertion_tuneps": ("date publication", "date de publication", "publication", "تاريخ النشر"),
    "date_limite_offres": ("date limite", "date limite de reception", "date cloture", "آخر أجل", "تاريخ ختم"),
    "date_ouverture": ("date ouverture", "ouverture des plis", "فتح العروض", "تاريخ الفتح"),
}


def _cols(entete):
    res = {}
    for i, h in enumerate(entete):
        n = finance._norm(h)
        for cle, syn in CHAMPS_TUNEPS.items():
            if cle not in res and any(n == finance._norm(s) or (len(finance._norm(s)) > 4 and finance._norm(s) in n) for s in syn):
                res[cle] = i
                break
    return res


def _cle(ref):
    m = re.search(r"(\d+)\s*[/-]\s*(20\d\d)", str(ref or ""))
    return "%d/%s" % (int(m.group(1)), m.group(2)) if m else re.sub(r"\W", "", str(ref or "").lower())


def importer_tuneps(nom, contenu, utilisateur):
    lignes = finance.lire_tableau(nom, contenu)
    debut = next((i for i, l in enumerate(lignes[:15]) if "reference" in _cols(l)), None)
    if debut is None:
        raise ValueError("Colonne de reference introuvable dans l'export TUNEPS.")
    cols = _cols(lignes[debut])
    procs = {_cle(p["reference"]): p for p in db.lignes("SELECT * FROM procedures") if p["reference"]}
    nb, inconnues = 0, []
    for l in lignes[debut + 1:]:
        ref = l[cols["reference"]] if cols["reference"] < len(l) else None
        if not ref:
            continue
        p = procs.get(_cle(ref))
        if not p:
            inconnues.append(str(ref))
            continue
        for champ, i in cols.items():
            if champ in ("reference", "objet") or i >= len(l) or l[i] in (None, ""):
                continue
            nouvelle = cal.en_date(l[i])
            actuelle = cal.en_date(p.get(champ))
            if nouvelle and nouvelle != actuelle:
                db.executer("INSERT INTO propositions_externes(source, date, procedure_id, champ, valeur_actuelle, "
                            "valeur_proposee, reference) VALUES (?,?,?,?,?,?,?)", "TUNEPS (export)", db.maintenant(), p["id"],
                            champ, actuelle.isoformat() if actuelle else "", nouvelle.isoformat(), str(ref))
                nb += 1
    db.journaliser(utilisateur, "import TUNEPS", "propositions_externes", "", propositions=nb, inconnues=len(inconnues))
    return {"propositions": nb, "references_inconnues": inconnues[:50]}


def traiter_proposition(pid, accepter, utilisateur):
    pr = db.ligne("SELECT * FROM propositions_externes WHERE id=?", pid)
    if not pr or pr["statut"] != "a examiner":
        return
    if accepter:
        db.modifier("procedures", pr["procedure_id"], {pr["champ"]: pr["valeur_proposee"], "modifie_le": db.maintenant()},
                    utilisateur)
    db.modifier("propositions_externes", pid, {"statut": "acceptee" if accepter else "rejetee", "traite_par": utilisateur,
                                               "traite_le": db.maintenant()}, utilisateur)


# ------------------------------------------------------------------ API en lecture seule
def creer_jeton(utilisateur):
    jeton = secrets.token_urlsafe(32)
    db.executer("INSERT OR REPLACE INTO parametres(cle, valeur, libelle) VALUES ('api_jeton_empreinte', ?, '')",
                hashlib.sha256(jeton.encode()).hexdigest())
    db.journaliser(utilisateur, "creation du jeton d'API", "parametres", "api_jeton_empreinte")
    return jeton


def jeton_valide(jeton):
    attendu = db.parametre("api_jeton_empreinte", "")
    return bool(attendu and jeton) and hmac.compare_digest(attendu, hashlib.sha256(jeton.encode()).hexdigest())
