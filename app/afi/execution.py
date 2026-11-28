"""Calculs d'execution indicatifs : interets moratoires (art. 101 a 103), variations dans la masse (art. 84 et 85) et
restitution du cautionnement definitif (art. 108) du decret 2014-1039.

Chaque resultat affiche sa formule, ses dates et sa source. Rien n'est paye, restitue ou decide automatiquement :
ce sont des aides a la verification, a valider par la direction financiere ou le service des marches.
"""
import calendar
import datetime

from . import calendrier as cal
from . import db

DECRET = "Décret 2014-1039"

REGIMES_GARANTIE = [
    ("", "(non renseigné)"),
    ("sans_delai_garantie", "Sans délai de garantie : 4 mois après la réception de la commande"),
    ("garantie_sans_retenue", "Délai de garantie sans retenue : 4 mois après la réception définitive"),
    ("retenue_apres_provisoire", "Retenue de garantie : 1 mois après la réception provisoire"),
    ("retenue_apres_definitive", "Retenue de garantie : 1 mois après la réception définitive"),
]
_REGIMES = {
    "sans_delai_garantie": ("date_reception_provisoire", 4, "réception de la commande (réception provisoire)"),
    "garantie_sans_retenue": ("date_reception_definitive", 4, "réception définitive ou fin du délai de garantie"),
    "retenue_apres_provisoire": ("date_reception_provisoire", 1, "réception provisoire"),
    "retenue_apres_definitive": ("date_reception_definitive", 1, "réception définitive"),
}


def ajouter_mois(d, mois):
    m = d.month - 1 + mois
    annee, m = d.year + m // 12, m % 12 + 1
    return d.replace(year=annee, month=m, day=min(d.day, calendar.monthrange(annee, m)[1]))


def _nombre(v):
    try:
        return float(str(v).replace(",", ".").replace(" ", "")) if v not in (None, "") else None
    except ValueError:
        return None


# ------------------------------------------------------------------ interets moratoires
def taux_moratoire():
    return _nombre(db.parametre("tmm_pct", "")), int(_nombre(db.parametre("interets_base_jours", "365")) or 365)


def interets_moratoires(m, aujourdhui=None):
    """Periodes de retard de l'acheteur public ouvrant droit a interets moratoires, par decompte."""
    aujourdhui = aujourdhui or cal.aujourdhui()
    tmm, base_jours = taux_moratoire()
    travaux = (m.get("nature") or "travaux") == "travaux"
    delai_mandat = 45 if m.get("mod_batiment_civil") else 30
    periodes = []

    def periode(d, article, objet, depart, delai, fin, note=""):
        depart = cal.en_date(depart)
        if not depart:
            return
        limite = depart + datetime.timedelta(days=delai)
        fin_reelle = cal.en_date(fin)
        borne = fin_reelle or aujourdhui
        jours = (borne - limite).days
        if jours <= 0:
            return
        montant = _nombre(d["montant"])
        interets = round(montant * tmm / 100 * jours / base_jours, 3) if (montant and tmm) else None
        periodes.append({
            "decompte": d["numero"] or d["id"], "article": article, "objet": objet, "limite": limite,
            "debut": limite + datetime.timedelta(days=1), "fin": borne, "en_cours": not fin_reelle, "jours": jours,
            "montant": montant, "interets": interets, "note": note,
            "formule": ("%s × %s %% × %d / %d" % (cal_montant(montant), tmm, jours, base_jours)) if interets is not None else ""})

    for d in db.lignes("SELECT * FROM decomptes WHERE marche_id=? ORDER BY date_depot, id", m["id"]):
        periode(d, "art. 101", "constatation du décompte" if travaux else "constatation des prestations",
                d["date_depot"], 8 if travaux else 15, d["date_constatation"])
        if d["date_constatation"]:
            if d["date_motifs"] or d["statut"] == "bloque":
                periode(d, "art. 102", "notification des motifs de non-paiement", d["date_constatation"], 15,
                        d["date_motifs"])
            if d["date_motifs"] and not d["date_regularisation"]:
                continue  # paiement suspendu jusqu'a la regularisation du dossier par le titulaire
            depart = d["date_regularisation"] if d["date_motifs"] else d["date_constatation"]
            periode(d, "art. 103", "mandatement", depart, delai_mandat, d["date_mandatement"],
                    "45 jours : bâtiment civil réalisé par maître d'ouvrage délégué." if delai_mandat == 45 else "")
    total = round(sum(p["interets"] or 0 for p in periodes), 3)
    manque_taux = bool(periodes) and not tmm
    return {"periodes": periodes, "total": total, "taux": tmm, "base_jours": base_jours, "manque_taux": manque_taux,
            "tmm_date": db.parametre("tmm_date", ""),
            "source": "%s, art. 101 à 103 : intérêts dus de plein droit, au taux moyen du marché monétaire publié par la "
                      "Banque centrale de Tunisie, à partir du lendemain de l'expiration du délai." % DECRET,
            "avertissement": "Calcul indicatif : base annuelle de %d jours (convention à confirmer), montant du décompte "
                             "pris comme somme due. La direction financière arrête le montant." % base_jours}


def cal_montant(v):
    return "{:,.3f}".format(v).replace(",", " ").replace(".", ",") if v is not None else "?"


# ------------------------------------------------------------------ variations dans la masse
def variations_masse(m):
    base = _nombre(m.get("montant_ttc")) or _nombre(m.get("montant_ht"))
    limite_cahier = _nombre(m.get("limite_variation_pct"))
    limite = limite_cahier if limite_cahier is not None else 20.0
    avenants = db.lignes("SELECT * FROM avenants WHERE marche_id=? ORDER BY id", m["id"])
    total_avenants = sum(_nombre(a["montant"]) or 0 for a in avenants)
    final = db.ligne("SELECT montant FROM decomptes WHERE marche_id=? AND type='final' AND montant IS NOT NULL "
                     "ORDER BY id DESC", m["id"])
    res = {"base": base, "limite": limite, "limite_source": "cahier des charges" if limite_cahier is not None
           else "art. 84 (20 % faute de stipulation du cahier des charges)", "total_avenants": total_avenants,
           "taux_avenants": None, "taux_final": None, "constats": []}
    if not base:
        if avenants:
            res["constats"].append("Montant du marché non renseigné : variation dans la masse non calculable (art. 84).")
        return res
    res["taux_avenants"] = round(total_avenants / base * 100, 2)
    if final:
        res["taux_final"] = round((_nombre(final["montant"]) - base) / base * 100, 2)
    for libelle, taux in (("avenants cumulés", res["taux_avenants"]), ("décompte final", res["taux_final"])):
        if taux is None or (libelle == "avenants cumulés" and not avenants):
            continue
        if abs(taux) > limite:
            sens = "augmentation" if taux > 0 else "diminution"
            res["constats"].append(
                "Variation dans la masse de %s %% (%s) : %s au-delà de la limite de %s %% (%s). Projet d'avenant à soumettre "
                "à l'avis préalable de la commission de contrôle compétente (art. 85) ; le titulaire peut demander la "
                "résiliation par écrit dans les 45 jours suivant la réception de l'acte%s (art. 84)." % (
                    _pct(taux), libelle, sens, _pct(limite), res["limite_source"],
                    "" if taux > 0 else ", ou une indemnité"))
        elif abs(taux) > 0.8 * limite:
            res["constats"].append("Variation dans la masse de %s %% (%s) : proche de la limite de %s %% (art. 84)." % (
                _pct(taux), libelle, _pct(limite)))
    for a in avenants:
        if a["changement_nature"] and not a["avis"]:
            res["constats"].append("Avenant %s : changement dans la nature des prestations, avis préalable de la "
                                   "commission de contrôle requis (art. 85)." % (a["numero"] or a["id"]))
    return res


def _pct(v):
    return ("%.2f" % v).rstrip("0").rstrip(".").replace(".", ",")


# ------------------------------------------------------------------ restitution du cautionnement definitif
def restitution_caution(m):
    """(depart, echeance, explication) ou None si le regime ou la date de reception manque."""
    regime = _REGIMES.get(m.get("regime_garantie") or "")
    if not regime:
        return None
    champ, mois, libelle = regime
    depart = cal.en_date(m.get(champ))
    if not depart:
        return None
    echeance = ajouter_mois(depart, mois)
    return {"depart": depart, "echeance": echeance, "mois": mois,
            "etapes": ["Régime de garantie du marché : %s." % dict(REGIMES_GARANTIE)[m["regime_garantie"]],
                       "Point de départ : %s du %s." % (libelle, cal.fr(depart)),
                       "%d mois plus tard : %s (art. 108)." % (mois, cal.fr(echeance)),
                       "Avant cette date, l'acheteur peut s'opposer à la restitution par lettre motivée et recommandée "
                       "si le titulaire n'a pas honoré tous ses engagements."]}
