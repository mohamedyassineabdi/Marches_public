"""Aide a la programmation et a l'expression du besoin (T6.1, CV-1, CV-2, CBP-04, IMG-01).

A partir d'un besoin (objet, estimation TTC, lots, date de demarrage souhaitee), l'application propose : la nature,
la procedure selon les seuils (art. 5 et 50), les organes competents, un controle du fractionnement (art. 9) et un
retroplanning des etapes. Toute proposition est modifiable et tracee ; rien n'est inscrit au plan sans action humaine.
"""
import datetime
import re

from . import calendrier as cal
from . import db, regles, scenarios

# Retroplanning (jours calendaires), en remontant depuis le demarrage. Chaque ligne donne la date de l'evenement
# nomme ; la duree est l'intervalle entre cet evenement et l'evenement suivant dans le temps (ligne precedente).
# Durees reglementaires quand le decret les fixe, hypotheses sinon.
ETAPES = [
    ("demarrage", "Ordre de service de commencement", 0, "Date souhaitee par le service demandeur"),
    ("notification", "Notification du marche (avant tout commencement)", 7, "Art. 74 ; 7 jours avant le commencement (hypothese)"),
    ("signature", "Signature du marche", 3, "Notification 3 jours apres la signature (hypothese AFI)"),
    ("attribution", "Publication de l'avis d'attribution", 7, "Art. 74 : signature au plus tot 5 jours ouvrables apres"),
    ("ca", "Decision d'attribution (CA ou acheteur public)", 15, "Publication 15 jours apres la decision (hypothese AFI)"),
    ("commission", "Avis de la commission de controle", 15, "Inscription au CA 15 jours apres l'avis (hypothese AFI)"),
    ("transmission", "Transmission du rapport d'evaluation a la commission de controle", 20,
     "Art. 72 : avis dans les 20 jours au plus"),
    ("ouverture", "Date limite de reception et ouverture des offres", 15,
     "Art. 58 : ouverture le jour de la date limite ; evaluation et rapport en 15 jours (delai interne, note DG non fournie)"),
    ("publication", "Publication de l'avis (TUNEPS, presse, site)", 30, "Art. 53 : 30 jours au moins avant la date limite"),
    ("cahier", "Cahier des charges pret et valide", 30, "Hypothese AFI (preparation)"),
]


def retroplanning(date_demarrage, type_procedure):
    """Dates au plus tard de chaque etape, en remontant depuis le demarrage souhaite."""
    d = cal.en_date(date_demarrage)
    res = []
    for code, lib, duree, src in ETAPES:
        if type_procedure != "appel_offres" and code in ("commission", "transmission"):
            continue  # procedure simplifiee ou consultation : pas d'avis de commission de controle sur le rapport (a verifier)
        if type_procedure != "appel_offres" and code == "publication":
            duree = 15
            src = "Art. 51 : delai raisonnable fixe par l'acheteur (15 jours retenus a titre d'hypothese, aucune valeur uniforme)"
        if code == "attribution":
            d, _ = cal.decaler(d, 5, "ouvrables", "avant")
            d -= datetime.timedelta(days=max(duree - 7, 0))
        else:
            d -= datetime.timedelta(days=duree)
        res.append({"code": code, "etape": lib, "au_plus_tard": d, "hypothese": src, "depasse": d < cal.aujourdhui()})
    return list(reversed(res))


def fractionnement(nature, estimation, objet, annee):
    """Besoins de meme nature sur l'annee : si leur cumul franchit un seuil que chacun ne franchit pas, alerte (art. 9)."""
    cat = regles.categorie_art5(nature)
    seuil = db.ligne("SELECT * FROM seuils WHERE type='marche_ecrit' AND nature=?", cat)
    meme = []
    for l in db.lignes("SELECT objet, estimation_kdt FROM plan_lignes WHERE annee=?", annee):
        if regles.deduire_nature(l["objet"]) == nature and l["estimation_kdt"]:
            meme.append((l["objet"], l["estimation_kdt"] * 1000))
    for b in db.lignes("SELECT objet, estimation_ttc, nature FROM besoins WHERE (substr(COALESCE(date_besoin, cree_le),1,4)=? "
                       "OR substr(cree_le,1,4)=?) AND statut<>'abandonne'", str(annee), str(cal.aujourdhui().year)):
        if b["nature"] == nature and b["estimation_ttc"]:
            meme.append((b["objet"], b["estimation_ttc"]))
    mots = set(re.findall(r"\w{5,}", (objet or "").lower()))
    proches = [(o, m) for o, m in meme if mots & set(re.findall(r"\w{5,}", (o or "").lower()))]
    cumul = (estimation or 0) + sum(m for _, m in proches)
    alerte = ""
    if seuil and estimation and estimation < seuil["minimum"] <= cumul:
        alerte = ("Le besoin est sous le seuil du marche ecrit (%s) mais le cumul avec %d besoin(s) proche(s) de meme nature "
                  "atteint %s : verifier l'interdiction de fractionner (art. 9)." % (regles.montant(seuil["minimum"]), len(proches),
                                                                                     regles.montant(cumul)))
    return {"proches": proches[:10], "cumul": cumul, "alerte": alerte}


def proposer(objet, estimation, lots=1, date_demarrage=None, nature=None):
    nature = nature or regles.deduire_nature(objet)
    seuil = regles.verifier_seuil(nature, estimation) if estimation else None
    type_ = (seuil or {}).get("procedure") or "appel_offres"
    res = {"nature": nature, "nature_libelle": regles.NATURES.get(nature, nature), "seuil": seuil, "type_procedure": type_,
           "organes": regles.organes(type_, nature, estimation) if estimation else [],
           "fractionnement": fractionnement(nature, estimation, objet, (cal.en_date(date_demarrage) or cal.aujourdhui()).year),
           "allotissement": ("Allotissement en %d lots : la procedure et les seuils s'apprecient sur le montant total de la "
                             "commande (art. 9), chaque lot pouvant etre attribue separement." % lots) if lots and lots > 1 else "",
           "hypotheses": scenarios.HYPOTHESES}
    if date_demarrage:
        res["retroplanning"] = retroplanning(date_demarrage, type_)
        debut = res["retroplanning"][0]
        res["faisable"] = not debut["depasse"]
        res["conclusion"] = ("Pour demarrer le %s, le cahier des charges doit etre pret au plus tard le %s." % (
            cal.fr(date_demarrage), cal.fr(debut["au_plus_tard"]))) + ("" if res["faisable"] else
                                                                     " Cette date est deja depassee : calendrier a revoir.")
    return res
