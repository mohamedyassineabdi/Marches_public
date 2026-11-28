"""Evaluation assistee des offres (art. 56 a 67 du decret 2014-1039 ; BF09, T6.4).

L'application aide la commission d'evaluation : verifications administratives, techniques et financieres
distinctes, controles arithmetiques, comparatifs, reperage des offres anormalement basses, trace des saisies et
projet de rapport. Elle n'elimine, ne classe definitivement ni n'attribue rien : chaque decision (offre retenue
ou ecartee, motif) est saisie par la commission et journalisee. Les criteres sont figes a la date limite.
"""
import json

from . import calendrier as cal
from . import db, regles

# Pieces de l'art. 56 (les cahiers des charges peuvent en exiger d'autres : point 8)
PIECES_ART56 = [
    ("caution", "Cautionnement provisoire"),
    ("fiscal", "Attestation de situation fiscale"),
    ("cnss", "Certificat d'affiliation a un regime de securite sociale"),
    ("faillite", "Certificat de non faillite ou de redressement judiciaire"),
    ("rne", "Extrait du registre de commerce (ou equivalent)"),
    ("honneur_dons", "Declaration sur l'honneur : ni promesses, ni dons"),
    ("honneur_agent", "Declaration sur l'honneur : pas ancien agent de l'acheteur depuis moins de cinq ans"),
    ("autres", "Autres pieces exigees par le cahier des charges"),
]
ETATS_PIECE = ("presente", "manquante", "completee", "non exigee")


def semer():
    db.executer("INSERT OR IGNORE INTO parametres(cle, valeur, libelle) VALUES ('oab_seuil_pct', '20', "
                "'Offre a examiner comme anormalement basse si inferieure de plus de ce pourcentage a l''estimation ou a "
                "la moyenne des autres offres (indicateur interne, art. 65 ne fixe aucun seuil)')")


def _pieces(o):
    try:
        return json.loads(o.get("pieces_admin") or "{}")
    except ValueError:
        return {}


def verification_administrative(o, nature):
    """Constats sur les pieces de l'art. 56 pour une offre."""
    pcs = _pieces(o)
    res = []
    for code, lib in PIECES_ART56:
        etat = pcs.get(code, "")
        if code == "caution" and nature in ("etudes", "etudes_tic"):
            res.append({"piece": lib, "etat": etat or "non exigee", "constat": "Bureaux d'etudes dispenses (art. 57).",
                        "gravite": ""})
            continue
        if etat == "manquante":
            if code == "caution":
                constat, grav = ("Absence du cautionnement provisoire : motif de rejet d'office prevu par l'art. 56 "
                                 "(decision de la commission)."), "bloquant"
            else:
                constat, grav = ("Piece manquante : la commission d'ouverture peut accorder un delai pour la completer "
                                 "(art. 60), faute de quoi l'offre est eliminee (art. 56)."), "attention"
        elif etat == "":
            constat, grav = "Non verifiee.", "attention"
        else:
            constat, grav = "", ""
        res.append({"piece": lib, "etat": etat or "non verifiee", "constat": constat, "gravite": grav})
    return res


def verification_financiere(o, estimation, autres_montants, seuil_pct):
    res = []
    lu, corr = o.get("montant_lu"), o.get("montant_corrige")
    base = corr if corr is not None else lu
    if lu is not None and corr is not None and abs(lu - corr) > 0.0005:
        res.append({"point": "Correction arithmetique", "gravite": "attention",
                    "constat": "Montant lu %s, corrige %s : ecart %s (%.2f %%). Verifier le detail de la correction "
                               "(bordereau des prix) et la regle du cahier des charges." % (
                                   regles.montant(lu), regles.montant(corr), regles.montant(corr - lu), (corr - lu) / lu * 100 if lu else 0)})
    elif lu is not None and corr is None:
        res.append({"point": "Verification arithmetique", "gravite": "attention",
                    "constat": "Montant corrige non saisi : verification des calculs non tracee."})
    if base and estimation:
        ecart = (base - estimation) / estimation * 100
        res.append({"point": "Ecart a l'estimation", "gravite": "", "constat": "%+.1f %% par rapport a l'estimation (%s)." % (
            ecart, regles.montant(estimation))})
    autres = [m for m in autres_montants if m]
    reference = []
    if estimation:
        reference.append(("l'estimation", estimation))
    if autres:
        reference.append(("la moyenne des autres offres", sum(autres) / len(autres)))
    for nom, ref in reference:
        if base and base < ref * (1 - seuil_pct / 100):
            res.append({"point": "Offre potentiellement anormalement basse", "gravite": "attention",
                        "constat": "Inferieure de %.1f %% a %s (indicateur interne : %s %%). Art. 65 : demander par ecrit "
                                   "les precisions utiles et verifier les justifications avant toute proposition de rejet. "
                                   "Aucune elimination automatique." % ((ref - base) / ref * 100, nom, seuil_pct)})
            break
    return res


def notes(o, criteres, saisies):
    """Note ponderee et resultats des criteres eliminatoires et de conformite."""
    s = {x["critere_id"]: x for x in saisies if x["offre_id"] == o["id"]}
    total, poids, elim, manquants = 0.0, 0.0, [], []
    for c in criteres:
        x = s.get(c["id"])
        if not x:
            manquants.append(c["libelle"])
            continue
        if c["type"] in ("eliminatoire", "conformite") and x["appreciation"] == "non conforme":
            elim.append(c["libelle"])
        if c["type"] == "note" and x["valeur"] is not None and c["ponderation"]:
            total += x["valeur"] * c["ponderation"] / 100
            poids += c["ponderation"]
    return {"note_ponderee": round(total, 2) if poids else None, "poids": poids, "non_conformes": elim,
            "non_evalues": manquants}


def synthese(p, offres, criteres, saisies):
    """Verifications et comparatif par lot. Le classement indique l'ordre des montants des offres non ecartees :
    il ne vaut pas proposition d'attribution, qui reste celle de la commission."""
    seuil = float(db.parametre("oab_seuil_pct", "20") or 20)
    estimation = p.get("estimation_ttc")
    lots = {}
    for o in offres:
        lots.setdefault(o["lot_numero"] or 1, []).append(o)
    res = []
    for lot, os_ in sorted(lots.items()):
        lignes = []
        for o in os_:
            base = o["montant_corrige"] if o["montant_corrige"] is not None else o["montant_lu"]
            autres = [(x["montant_corrige"] if x["montant_corrige"] is not None else x["montant_lu"]) for x in os_ if x["id"] != o["id"]]
            n = notes(o, criteres, saisies)
            adm = verification_administrative(o, p.get("nature"))
            lignes.append({"offre": o, "montant": base, "administratif": adm, "financier": verification_financiere(
                o, estimation if len(lots) == 1 else None, autres, seuil), "notes": n,
                "bloquants": [x["piece"] for x in adm if x["gravite"] == "bloquant"]})
        lignes.sort(key=lambda l: (l["montant"] is None, l["montant"] or 0))
        candidats = [l for l in lignes if l["offre"].get("decision") != "ecartee" and l["montant"] is not None
                     and (l["offre"].get("conformite_technique") or "") != "non conforme"]
        for rang, l in enumerate(sorted(candidats, key=lambda l: l["montant"]), 1):
            l["rang_financier"] = rang
        res.append({"lot": lot, "offres": lignes, "nb": len(os_), "moins_disante": min(candidats, key=lambda l: l["montant"])
                    if candidats else None})
    return res


def projet_rapport(p, offres, criteres, saisies, commission=""):
    """Projet de rapport d'evaluation (art. 67) ; toujours marque projet a valider."""
    syn = synthese(p, offres, criteres, saisies)
    L = ["PROJET A VALIDER - Rapport d'evaluation des offres (art. 67 du decret 2014-1039)", "",
         "Procedure : %s - %s" % (p.get("reference") or "", p.get("objet") or ""),
         "Date limite de reception des offres : %s ; ouverture : %s" % (cal.fr(p.get("date_limite_offres")), cal.fr(p.get("date_ouverture"))),
         "Commission d'evaluation : %s" % (commission or "(composition a completer)"), "",
         "1. Methodologie", "Criteres repris du cahier des charges (figes a la date limite) :"]
    for c in criteres:
        L.append("  - %s (%s%s)" % (c["libelle"], c["type"], ", ponderation %s %%" % c["ponderation"] if c["ponderation"] else ""))
    if not criteres:
        L.append("  (aucun critere saisi : reprendre la methodologie du cahier des charges)")
    for s in syn:
        L += ["", "2. Lot %s : %d offre(s) recue(s)" % (s["lot"], s["nb"])]
        for l in s["offres"]:
            o = l["offre"]
            L.append("  - %s : montant lu %s ; montant corrige %s ; conformite technique : %s ; decision de la commission : %s%s" % (
                o["soumissionnaire"], regles.montant(o["montant_lu"]),
                regles.montant(o["montant_corrige"]) if o["montant_corrige"] is not None else "non saisi",
                o.get("conformite_technique") or "a apprecier", o.get("decision") or "a prendre",
                (" (motif : %s)" % o["motif_decision"]) if o.get("motif_decision") else ""))
            for x in l["administratif"]:
                if x["constat"]:
                    L.append("      verification administrative - %s : %s" % (x["piece"], x["constat"]))
            for x in l["financier"]:
                if x["gravite"]:
                    L.append("      verification financiere - %s : %s" % (x["point"], x["constat"]))
            if l["notes"]["note_ponderee"] is not None:
                L.append("      note technique ponderee : %s / %s" % (l["notes"]["note_ponderee"], l["notes"]["poids"]))
            if l["notes"]["non_conformes"]:
                L.append("      criteres non satisfaits : %s" % "; ".join(l["notes"]["non_conformes"]))
            if o.get("observations"):
                L.append("      observations : %s" % o["observations"])
        if s["moins_disante"]:
            m = s["moins_disante"]
            L.append("  Offre la moins disante parmi les offres non ecartees : %s (%s). Proposition a arreter par la "
                     "commission selon la methodologie du cahier des charges." % (m["offre"]["soumissionnaire"], regles.montant(m["montant"])))
    L += ["", "3. Reserves et observations des membres", "  (a completer ; chaque membre consigne ses reserves et signe le rapport, art. 67)",
          "", "4. Avis motive de l'acheteur public (art. 71)", "  (a completer)", "",
          "Document genere par l'application a partir des saisies de la commission. Les calculs sont a verifier ; "
          "aucune offre n'a ete eliminee ni classee automatiquement."]
    return "\n".join(L)
