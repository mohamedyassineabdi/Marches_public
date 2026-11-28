"""Indicateurs de pilotage (BF16) : chaque indicateur a une definition et renvoie a la liste qui le compose."""
import collections
import datetime

from . import calendrier as cal
from . import db, moteur, regles


def indicateurs():
    procs = db.lignes("SELECT * FROM procedures")
    lots = db.lignes("SELECT * FROM lots")
    lots_par = collections.defaultdict(list)
    for l in lots:
        lots_par[l["procedure_id"]].append(l)
    statuts = collections.Counter(moteur.statut_procedure(p, lots_par[p["id"]]) for p in procs)
    plan = db.lignes("SELECT * FROM plan_lignes")
    plan_ao = [l for l in plan if l["type"] == "AO"]
    lies = {p["plan_ligne_id"] for p in procs if p["plan_ligne_id"]}
    lancees = [p for p in procs if p["date_insertion_tuneps"]]
    attribues = [l for l in lots if l["titulaire"] and not l["infructueux"]]
    today = cal.aujourdhui()

    def moyenne(valeurs):
        v = [x for x in valeurs if x is not None]
        return round(sum(v) / len(v), 1) if v else None

    retards_plan = []
    for p in procs:
        if p["plan_ligne_id"] and p["date_insertion_tuneps"]:
            l = next((x for x in plan if x["id"] == p["plan_ligne_id"]), None)
            if l and l["d_annonce"]:
                a, m = map(int, l["d_annonce"].split("-"))
                fin = datetime.date(a + m // 12, m % 12 + 1, 1) - datetime.timedelta(days=1)
                retards_plan.append(max((cal.en_date(p["date_insertion_tuneps"]) - fin).days, 0))
    eval_durees = [cal.ecart_jours(p["date_envoi_evaluation"], p["date_rapport_evaluation"] or today)
                   for p in procs if p["date_envoi_evaluation"]]
    alertes = moteur.alertes()
    par_etat = collections.Counter(a["etat"] for a in alertes)
    marches = db.lignes("SELECT * FROM marches")
    en_retard = [m for m in marches if (moteur.retard_execution(m) or {}).get("retard")]
    par_nature = collections.Counter(p["nature"] or "non renseignee" for p in procs)
    I = [
        ("plan_ao", "Appels d'offres inscrits au plan annuel", len(plan_ao),
         "Lignes de la feuille 'طلبات العروض' du plan prévisionnel importé.", "/plan?type=AO"),
        ("plan_montant", "Montant estimé du plan (kDT)", round(sum(l["estimation_kdt"] or 0 for l in plan_ao), 3),
         "Somme des estimations des lignes d'appels d'offres du plan.", "/plan?type=AO"),
        ("plan_consult", "Consultations inscrites au plan", len(plan) - len(plan_ao),
         "Lignes de la feuille 'الإستشارات'.", "/plan?type=consultation"),
        ("plan_couverture", "Lignes du plan rattachées à une procédure", len(lies),
         "Rapprochement automatique par objet.", "/plan?lien=oui"),
        ("plan_non_lancees", "Lignes du plan sans procédure lancée",
         len([l for l in plan_ao if l["id"] not in lies or not any(p["date_insertion_tuneps"] for p in procs
                                                                     if p["plan_ligne_id"] == l["id"])]),
         "Ligne d'appel d'offres sans procédure rattachée insérée sur TUNEPS.", "/plan?lien=non_lance"),
        ("non_programmees", "Procédures non programmées au plan", sum(1 for p in procs if p["non_programme"]),
         "Procédures marquées 'غير مبرمج بالمخطط' ou sans ligne de plan.", "/procedures?filtre=non_programme"),
        ("lancees", "Procédures lancées (insérées sur TUNEPS)", len(lancees),
         "Procédures avec une date d'insertion TUNEPS.", "/procedures?filtre=lancees"),
        ("infructueux", "Lots infructueux", sum(1 for l in lots if l["infructueux"]),
         "Lots marqués 'غير مثمر'.", "/procedures?filtre=infructueux"),
        ("attribue_montant", "Montant attribué (DT TTC)", round(sum(l["montant_ttc"] or 0 for l in attribues), 3),
         "Somme des montants des lots attribués (colonne 'Montant du contrat').", "/procedures?filtre=attribues"),
        ("retard_plan", "Retard moyen de lancement par rapport au plan (jours)", moyenne(retards_plan),
         "Insertion TUNEPS moins fin du mois d'annonce prévu ; 0 si dans les temps.", "/procedures?filtre=lancees"),
        ("duree_eval", "Durée moyenne d'évaluation (jours calendaires)", moyenne(eval_durees),
         "Envoi pour évaluation → rapport (ou aujourd'hui si rapport non reçu).", "/procedures?filtre=evaluation"),
        ("eval_15", "Évaluations au-delà de 15 jours", sum(1 for d in eval_durees if d and d > 15),
         "Seuil interne du fichier Excel (autorisation DG requise).", "/procedures?filtre=evaluation_longue"),
        ("alertes", "Alertes en cours", len(alertes),
         "Échéances dépassées, du jour ou imminentes (règles actives).", "/alertes"),
        ("escalades", "Alertes en escalade", par_etat.get("escalade", 0),
         "Dépassement supérieur au paramètre 'escalade_jours'.", "/alertes?etat=escalade"),
        ("marches", "Marchés suivis en exécution", len(marches), "Fiches marché créées dans l'application.", "/marches"),
        ("marches_retard", "Marchés en retard d'exécution", len(en_retard),
         "Fin contractuelle (OS + délai + avenants + arrêts) dépassée sans réception provisoire.", "/marches?filtre=retard"),
    ]
    return {
        "indicateurs": [{"code": c, "libelle": l, "valeur": v, "definition": d, "lien": u} for c, l, v, d, u in I],
        "statuts": [{"statut": k, "libelle": moteur.STATUTS_PROCEDURE[k], "nombre": statuts.get(k, 0),
                     "lien": "/procedures?statut=%s" % k} for k in moteur.STATUTS_PROCEDURE],
        "natures": dict(par_nature),
        "alertes_par_etat": dict(par_etat),
        "date": today.isoformat(),
    }


POIDS_ETAT = {"escalade": 3, "depassee": 2, "aujourd'hui": 1.5, "imminente": 1}


def critiques(limite=10, alertes=None, retards=True):
    """Procedures et marches classes par criticite. Score explicite (pas de modele) : 3 par alerte en escalade,
    2 par echeance depassee, 1,5 si echeance du jour, 1 si imminente, + 1 par tranche de 30 jours de depassement
    (plafonne a 5), + 1 si le montant attribue ou estime depasse 1 million de DT, + 3 si marche en retard d'execution."""
    groupes = {}
    for a in (moteur.alertes() if alertes is None else alertes):
        k = (a["objet"], a["objet_id"])
        g = groupes.setdefault(k, {"objet": a["objet"], "id": a["objet_id"], "titre": a["titre"], "lien": a["lien"],
                                   "score": 0.0, "motifs": [], "max_depassement": 0,
                                   "premier": {"etat": a["etat"], "libelle": a["libelle"], "echeance": cal.fr(a["echeance"]),
                                               "jours": a["jours"]}})
        g["score"] += POIDS_ETAT.get(a["etat"], 0)
        g["motifs"].append("%s : %s le %s (%s %s)" % (a["etat"], a["libelle"], cal.fr(a["echeance"]), a["source"], a["article"]))
        if a["etat"] in ("escalade", "depassee"):
            g["max_depassement"] = max(g["max_depassement"], a["jours"] or 0)
    for m in (db.lignes("SELECT * FROM marches") if retards else []):
        r = moteur.retard_execution(m) or {}
        if r.get("retard"):
            g = groupes.setdefault(("marche", m["id"]), {"objet": "marche", "id": m["id"], "titre": m.get("reference") or m.get("objet"),
                                                         "lien": "/marches/%d" % m["id"], "score": 0.0, "motifs": [],
                                                         "max_depassement": 0})
            g.setdefault("premier", {"etat": "depassee", "libelle": "Retard d'execution", "echeance": cal.fr(r.get("fin")),
                                     "jours": r["retard"]})
            g["score"] += 3
            g["motifs"].append("retard d'execution de %d jours (fin contractuelle %s)" % (r["retard"], cal.fr(r.get("fin"))))
            g["max_depassement"] = max(g["max_depassement"], r["retard"])
    for g in groupes.values():
        g["score"] += min(g["max_depassement"] // 30, 5)
        montant = None
        if g["objet"] == "procedure":
            g["reference"] = db.valeur("SELECT reference FROM procedures WHERE id=?", g["id"]) or "(sans référence)"
            montant = db.valeur("SELECT SUM(montant_ttc) FROM lots WHERE procedure_id=? AND infructueux=0", g["id"]) or \
                db.valeur("SELECT estimation_ttc FROM procedures WHERE id=?", g["id"])
        elif g["objet"] == "marche":
            montant = db.valeur("SELECT montant_ttc FROM marches WHERE id=?", g["id"])
            g["reference"] = db.valeur("SELECT reference FROM marches WHERE id=?", g["id"]) or "(sans référence)"
        g["montant_ttc"] = montant
        if montant and montant >= 1_000_000:
            g["score"] += 1
            g["motifs"].append("enjeu financier : %s" % regles.montant(montant))
        g["score"] = round(g["score"], 1)
    res = sorted(groupes.values(), key=lambda g: (-g["score"], -g["max_depassement"]))
    return {"elements": res[:int(limite or 10)], "total_concernes": len(res),
            "methode": critiques.__doc__.split("\n", 1)[1].strip().replace("\n   ", "").replace("    ", " ")}


def par_projet():
    rs = db.lignes(
        "SELECT pr.id, pr.nom, COUNT(DISTINCT p.id) AS procedures, "
        "(SELECT COUNT(*) FROM plan_lignes pl WHERE pl.projet_id=pr.id) AS lignes_plan, "
        "(SELECT COALESCE(SUM(estimation_kdt),0) FROM plan_lignes pl WHERE pl.projet_id=pr.id) AS estimation_kdt, "
        "(SELECT COALESCE(SUM(l.montant_ttc),0) FROM lots l JOIN procedures p2 ON p2.id=l.procedure_id "
        " WHERE p2.projet_id=pr.id AND l.infructueux=0) AS attribue_ttc, "
        "(SELECT COUNT(*) FROM marches m WHERE m.projet_id=pr.id) AS marches "
        "FROM projets pr LEFT JOIN procedures p ON p.projet_id=pr.id GROUP BY pr.id ORDER BY estimation_kdt DESC")
    return rs


def chronologie():
    """Plan contre reel par mois (annonce prevue / insertion reelle)."""
    prevu = collections.Counter(l["d_annonce"] for l in db.lignes("SELECT d_annonce FROM plan_lignes WHERE type='AO'")
                                if l["d_annonce"])
    reel = collections.Counter((p["date_insertion_tuneps"] or "")[:7] for p in db.lignes(
        "SELECT date_insertion_tuneps FROM procedures WHERE date_insertion_tuneps IS NOT NULL"))
    mois = sorted(set(prevu) | set(reel))
    return [{"mois": m, "prevu": prevu.get(m, 0), "reel": reel.get(m, 0)} for m in mois if m]
