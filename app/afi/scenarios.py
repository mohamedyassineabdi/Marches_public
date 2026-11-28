"""Scenarios documentes pour la Direction Generale (T7.10). Chaque scenario affiche ses hypotheses (valeur et
origine) ; les durees non reglementaires sont des hypotheses modifiables, jamais des delais legaux."""
import datetime
import json

from . import calendrier as cal
from . import db, moteur, regles

# Durees par defaut des etapes (jours calendaires) : (cle, libelle, valeur, origine)
HYPOTHESES = [
    ("preparation", "Preparation du dossier de relance", 30, "Hypothese AFI a confirmer"),
    ("publicite", "Publicite avant la date limite", 30, "Art. 53 (minimum reglementaire)"),
    ("evaluation", "Evaluation et rapport", 15, "Delai interne cite par le cahier des charges (note DG non fournie)"),
    ("commission", "Avis de la commission de controle", 20, "Art. 72 et 168 (maximum)"),
    ("ca", "Decision du conseil d'administration", 15, "Hypothese AFI a confirmer"),
    ("attribution", "Publication de l'avis d'attribution", 3, "Hypothese AFI a confirmer"),
]
ETAPES_APRES = {"preparation": ["publicite", "evaluation", "commission", "ca", "attribution"],
                "publication": ["evaluation", "commission", "ca", "attribution"],
                "evaluation": ["evaluation", "commission", "ca", "attribution"],
                "rapport": ["commission", "ca", "attribution"], "commission": ["commission", "ca", "attribution"],
                "ca": ["ca", "attribution"], "attribution": ["attribution"]}


def _hyp(valeurs):
    h = {k: (lib, v, src) for k, lib, v, src in HYPOTHESES}
    for k, v in (valeurs or {}).items():
        if k in h and v not in (None, ""):
            h[k] = (h[k][0], int(v), "Saisie de l'utilisateur")
    return h


def _projeter(depart, cles, h, retard):
    d, etapes = cal.en_date(depart), []
    if retard:
        d += datetime.timedelta(days=retard)
        etapes.append("Retard suppose : +%d jours -> %s" % (retard, cal.fr(d)))
    for k in cles:
        lib, v, src = h[k]
        d += datetime.timedelta(days=v)
        etapes.append("%s : +%d jours (%s) -> %s" % (lib, v, src, cal.fr(d)))
    signature, det = cal.decaler(d, 5, "ouvrables", "apres")
    etapes.append("Signature au plus tot cinq jours ouvrables apres l'avis d'attribution (art. 74) -> %s" % cal.fr(signature))
    return signature, etapes


def retard_procedure(p, retard=0, valeurs=None):
    lots = moteur.lots_de(p["id"])
    statut = moteur.statut_procedure(p, lots)
    h = _hyp(valeurs)
    if statut not in ETAPES_APRES:
        return {"conclusion": "Procedure au statut '%s' : scenario sans objet." % statut, "hypotheses": [], "etapes": []}
    signature, etapes = _projeter(cal.aujourdhui(), ETAPES_APRES[statut], h, retard)
    fin_validite = next((e["echeance"] for e in moteur.echeances_procedure(p, lots=lots) if e["code"] == "VAL_FIN"), None)
    if fin_validite:
        marge = (fin_validite - signature).days
        concl = ("Signature projetee le %s ; fin de validite des offres le %s : %s." % (
            cal.fr(signature), cal.fr(fin_validite),
            "marge de %d jours" % marge if marge >= 0 else
            "les offres expireraient %d jours avant : prorogation de validite a demander avant le %s" % (-marge, cal.fr(fin_validite))))
    else:
        concl = "Signature projetee le %s (date d'ouverture inconnue : validite des offres non calculable)." % cal.fr(signature)
    return {"conclusion": concl, "etapes": etapes, "statut": statut,
            "hypotheses": [{"libelle": "Point de depart", "valeur": cal.fr(cal.aujourdhui()), "origine": "Date du jour"},
                           {"libelle": "Retard suppose", "valeur": "%d jours" % retard, "origine": "Saisie"}] +
            [{"libelle": h[k][0], "valeur": "%d jours" % h[k][1], "origine": h[k][2]} for k in ETAPES_APRES[statut]]}


def glissement_marche(m, jours=0):
    r = moteur.retard_execution(m)
    if not r:
        return {"conclusion": "Ordre de service de commencement ou delai manquant : scenario impossible.", "hypotheses": [], "etapes": []}
    retard_total = (r["retard"] or 0) + int(jours)
    hyp = [{"libelle": "Fin contractuelle actuelle", "valeur": cal.fr(r["fin"]), "origine": "Moteur (OS, avenants, arrets)"},
           {"libelle": "Retard constate a ce jour", "valeur": "%d jours" % r["retard"], "origine": "Moteur"},
           {"libelle": "Glissement suppose", "valeur": "%d jours" % int(jours), "origine": "Saisie"},
           {"libelle": "Taux de penalite", "valeur": "1/%s par jour" % m.get("penalite_fraction") if m.get("penalite_fraction") else "non renseigne",
            "origine": "Fiche marche"},
           {"libelle": "Plafond", "valeur": "%s %%" % m.get("penalite_plafond_pct"), "origine": "Fiche marche (5 % par defaut)"}]
    etapes = r["etapes"] + ["Retard total suppose : %d jours." % retard_total]
    if m.get("penalite_fraction") and m.get("montant_ht"):
        pen = regles.penalite(m["montant_ht"], m["penalite_fraction"], retard_total, m.get("penalite_plafond_pct"))
        etapes += pen.get("etapes", [])
        concl = "Penalites exposees pour %d jours de retard : %s (calcul soumis a validation, jamais applique automatiquement)." % (
            retard_total, regles.montant(pen.get("montant")))
    else:
        concl = "Retard total suppose : %d jours. Taux de penalite ou montant HT manquant : montant non calculable." % retard_total
    return {"conclusion": concl, "hypotheses": hyp, "etapes": etapes}


def analyse_avancement(avancement_physique, delai_ecoule, avancement_financier=None, duree_jours=None,
                       montant_ht=None, fraction_penalite=None, plafond_pct=None):
    """Analyse d'execution a partir de pourcentages (marche reel ou hypothetique). Calculs simples et explicites :
    indice de tenue des delais = avancement physique / delai ecoule ; projection lineaire de la duree totale au rythme
    constate ; rythme necessaire pour finir a temps. Ce sont des indicateurs de pilotage, pas des constats juridiques."""
    phy, ec = float(avancement_physique), float(delai_ecoule)
    if not (0 <= phy <= 100) or not (0 < ec <= 1000):
        return {"erreur": "pourcentages invalides (avancement 0 a 100, delai ecoule > 0)"}
    etapes, hyp = [], [
        {"libelle": "Avancement physique", "valeur": "%g %%" % phy, "origine": "Saisie"},
        {"libelle": "Delai contractuel ecoule", "valeur": "%g %%" % ec, "origine": "Saisie"}]
    ecart = round(phy - ec, 1)
    indice = round(phy / ec, 3) if ec else None
    etapes.append("Ecart avancement - delai : %g - %g = %+g points." % (phy, ec, ecart))
    etapes.append("Indice de tenue des delais : %g / %g = %s (1 = dans les temps ; < 1 = en retard)." % (phy, ec, indice))
    res = {"ecart_points": ecart, "indice_tenue_delais": indice, "hypotheses": hyp, "etapes": etapes}
    if phy > 0:
        duree_proj = round(ec / phy * 100, 1)
        res["duree_projetee_pct"] = duree_proj
        res["depassement_projete_pct"] = round(duree_proj - 100, 1)
        etapes.append("Projection au rythme constate : duree totale = %g / %g x 100 = %g %% du delai contractuel, "
                      "soit %+g %% (hypothese de rythme constant)." % (ec, phy, duree_proj, duree_proj - 100))
    reste_travaux, reste_delai = 100 - phy, 100 - ec
    if reste_delai > 0 and phy > 0:
        rythme_actuel = phy / ec
        rythme_requis = reste_travaux / reste_delai
        res["rythme_requis_multiple"] = round(rythme_requis / rythme_actuel, 2)
        etapes.append("Pour finir a temps : %g %% des travaux en %g %% du delai, soit un rythme %g fois le rythme actuel." % (
            reste_travaux, reste_delai, res["rythme_requis_multiple"]))
    elif reste_delai <= 0 and phy < 100:
        etapes.append("Delai contractuel epuise avec %g %% restant a realiser : retard constate." % reste_travaux)
    if avancement_financier not in (None, ""):
        fin = float(avancement_financier)
        hyp.append({"libelle": "Avancement financier (decomptes)", "valeur": "%g %%" % fin, "origine": "Saisie"})
        res["ecart_financier_physique"] = round(fin - phy, 1)
        etapes.append("Ecart financier - physique : %+g points (%s)." % (
            fin - phy, "paiements en avance sur l'execution : verifier les decomptes et les avances" if fin - phy > 5 else
            "paiements en retard sur l'execution : verifier les delais de paiement (interets moratoires)" if fin - phy < -5
            else "coherent"))
    if duree_jours and phy > 0:
        d = float(duree_jours)
        hyp.append({"libelle": "Delai contractuel", "valeur": "%g jours" % d, "origine": "Saisie"})
        retard_j = round(d * (ec / phy * 100 - 100) / 100)
        res["retard_projete_jours"] = max(retard_j, 0)
        etapes.append("Retard projete : %g jours x %g %% = %d jours." % (d, ec / phy * 100 - 100, max(retard_j, 0)))
        if montant_ht and fraction_penalite and retard_j > 0:
            hyp.append({"libelle": "Penalite", "valeur": "1/%s par jour" % fraction_penalite, "origine": "Saisie (marche)"})
            pen = regles.penalite(float(montant_ht), int(fraction_penalite), retard_j, plafond_pct)
            res["penalites_exposees"] = pen.get("montant")
            etapes += pen.get("etapes", [])
    niveau = ("critique" if (indice or 0) < 0.7 else "a surveiller" if (indice or 0) < 0.9 else "normal")
    res["niveau"] = niveau
    res["conclusion"] = ("Situation %s : %g %% realises pour %g %% du delai ecoule (indice %s)%s." % (
        niveau, phy, ec, indice, "; au rythme actuel, la duree totale atteindrait %g %% du delai contractuel" %
        res["duree_projetee_pct"] if "duree_projetee_pct" in res else ""))
    res["avertissement"] = ("Projection lineaire indicative. Les mesures (mise en demeure, penalites, resiliation) relevent "
                            "du CCAG et du marche ; aucune n'est declenchee automatiquement.")
    return res


def relance(p=None, valeurs=None, depart=None):
    h = _hyp(valeurs)
    d0 = cal.en_date(depart) or cal.aujourdhui()
    signature, etapes = _projeter(d0, ["preparation"] + ETAPES_APRES["preparation"], h, 0)
    annee = d0.year
    concl = "Relance lancee le %s : signature au plus tot le %s%s." % (
        cal.fr(d0), cal.fr(signature), "" if signature.year == annee else " (hors de l'annee %d du plan)" % annee)
    return {"conclusion": concl, "etapes": etapes,
            "hypotheses": [{"libelle": "Depart de la relance", "valeur": cal.fr(d0), "origine": "Saisie ou date du jour"}] +
            [{"libelle": h[k][0], "valeur": "%d jours" % h[k][1], "origine": h[k][2]} for k in ["preparation"] + ETAPES_APRES["preparation"]]}


def enregistrer(titre, type_, resultat, utilisateur, procedure_id=None, marche_id=None, projet_id=None):
    return db.inserer("scenarios", {"titre": titre, "type": type_, "procedure_id": procedure_id, "marche_id": marche_id,
                                    "projet_id": projet_id, "hypotheses": json.dumps(resultat.get("hypotheses"), ensure_ascii=False),
                                    "resultat": json.dumps(resultat, ensure_ascii=False, default=str), "cree_par": utilisateur,
                                    "cree_le": db.maintenant()}, utilisateur)
