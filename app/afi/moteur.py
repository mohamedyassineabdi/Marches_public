"""Moteur d'echeances et d'alertes (deterministe). Chaque echeance porte sa source et son calcul."""
import datetime

from . import calendrier as cal
from . import db

STATUTS_PROCEDURE = {
    "preparation": "En preparation (non lancee)",
    "publication": "Publiee, en attente d'ouverture",
    "evaluation": "En evaluation",
    "rapport": "Rapport etabli, a transmettre",
    "commission": "Devant la commission de controle",
    "ca": "En attente du conseil d'administration",
    "attribution": "Attribuee, en attente de signature",
    "signe": "Marche(s) signe(s)",
    "infructueux": "Infructueuse",
    "annule": "Annulee",
}


def regles_actives():
    return {r["code"]: r for r in db.lignes("SELECT * FROM regles")}


def lots_de(procedure_id):
    return db.lignes("SELECT * FROM lots WHERE procedure_id=? ORDER BY numero", procedure_id)


def statut_procedure(p, lots=None):
    lots = lots_de(p["id"]) if lots is None else lots
    if p.get("statut") == "annule":
        return "annule"
    if lots and all(l["infructueux"] for l in lots):
        return "infructueux"
    if lots and all(l["infructueux"] or l["date_signature"] for l in lots):
        return "signe"
    today = cal.aujourdhui()
    if not p.get("date_insertion_tuneps"):
        return "preparation"
    if not p.get("date_ouverture") or cal.en_date(p["date_ouverture"]) > today:
        return "publication"
    if not p.get("date_rapport_evaluation"):
        return "evaluation"
    if not (p.get("date_soumission_commission") or any(l["date_soumission_commission"] for l in lots)):
        return "rapport"
    if not (p.get("avis_commission") or any(l["avis_commission"] for l in lots)):
        return "commission"
    if not (p.get("avis_ca") or p.get("date_ca")):
        return "ca"
    return "attribution"


def _etat(echeance, fait, rappel, regle):
    today = cal.aujourdhui()
    if echeance is None:
        return "incalculable", None
    if fait:
        d = cal.en_date(fait)
        retard = (d - echeance).days if d else None
        return ("respectee" if retard is not None and retard <= 0 else "tenue en retard"), retard
    reste = (echeance - today).days
    if reste < 0:
        escalade = int(db.parametre("escalade_jours", 10))
        return ("escalade" if -reste > escalade else "depassee"), -reste
    if reste == 0:
        return "aujourd'hui", 0
    if reste <= (regle.get("rappel_jours") or 0):
        return "imminente", reste
    return "a venir", reste


JALONS = {"VAL_J60", "VAL_J90", "VAL_RAPPEL45"}


def _echeance(regle, depart, objet, objet_id, titre, fait=None, duree=None, note="", lien="", clos=False,
              explication_depart=""):
    duree = regle["duree"] if duree is None else duree
    date, etapes = cal.decaler(depart, duree, regle["unite"], regle["sens"], bool(regle["report_ferie"]))
    if explication_depart:
        etapes.insert(0, explication_depart)
    etat, jours = _etat(date, fait, regle["rappel_jours"], regle)
    if clos and not fait and etat in ("depassee", "escalade", "aujourd'hui", "imminente"):
        etat = "sans objet"
    if regle["code"] in JALONS and etat in ("depassee", "escalade"):
        etat = "jalon passe"  # simple repere : seule la fin de validite est une echeance
    return {
        "code": regle["code"], "libelle": regle["libelle"], "libelle_ar": regle.get("libelle_ar", ""),
        "categorie": regle["categorie"], "source": regle["source"], "article": regle["article"],
        "statut_regle": regle["statut"], "actif": bool(regle["actif"]), "declencheur": regle["declencheur"],
        "depart": cal.en_date(depart), "duree": duree, "unite": regle["unite"], "sens": regle["sens"],
        "echeance": date, "fait": cal.en_date(fait), "etat": etat, "jours": jours, "etapes": etapes,
        "responsable": regle["responsable"], "objet": objet, "objet_id": objet_id, "titre": titre,
        "note": note, "lien": lien,
    }


NOTE_VALIDITE_DEFAUT = ("Durée de validité par défaut de l'application (120 jours), non reprise du cahier des charges. "
                        "Art. 54 : 60 jours si le cahier ne prévoit rien, 120 au plus.")


def validite_offres(p):
    """(jours, lue_dans_le_cahier). 120 est la valeur par defaut de l'application : elle n'est tenue pour la duree du
    dossier que si un agent l'a confirmee ; toute autre valeur vient forcement d'une saisie."""
    v = p.get("validite_offres_jours")
    lue = bool(v) and (bool(p.get("validite_confirmee")) or int(v) != 120)
    return int(v or 120), lue


def echeances_procedure(p, regles=None, lots=None):
    R = regles or regles_actives()
    lots = lots_de(p["id"]) if lots is None else lots
    titre = "%s %s" % (p.get("reference") or "AO sans référence", (p.get("objet") or "")[:70])
    lien = "/procedures/%d" % p["id"]
    statut = statut_procedure(p, lots)
    termine = statut in ("signe", "infructueux", "annule")
    res = []
    today = cal.aujourdhui()

    # Programmation : mois d'annonce prevu au plan
    if p.get("plan_ligne_id"):
        ligne = db.ligne("SELECT * FROM plan_lignes WHERE id=?", p["plan_ligne_id"])
        if ligne and ligne.get("d_annonce") and len(ligne["d_annonce"]) == 7:
            a, m = map(int, ligne["d_annonce"].split("-"))
            fin_mois = (datetime.date(a + m // 12, m % 12 + 1, 1) - datetime.timedelta(days=1))
            res.append(_echeance(R["PLAN_ANNONCE"], fin_mois, "procedure", p["id"], titre,
                                 fait=p.get("date_insertion_tuneps"), duree=0, lien=lien,
                                 explication_depart="Mois d'annonce prevu au plan : %s (fin de mois retenue)." %
                                 ligne["d_annonce"]))

    limite = p.get("date_limite_offres") or p.get("date_ouverture")
    if limite and "PUB_AVIS" in R and p.get("type_procedure") in (None, "", "appel_offres"):
        pubs = [d for d in (p.get("date_insertion_tuneps"), p.get("date_publication_presse")) if d]
        fait = max(pubs, key=lambda d: cal.en_date(d)) if pubs else None
        note = ""
        if p.get("date_insertion_tuneps") and not p.get("date_publication_presse"):
            note = "Date de publication par voie de presse non saisie : seule l'insertion TUNEPS est prise en compte."
        if p.get("urgence"):
            note = (note + " Urgence declaree : delai ramene a 15 jours (justification a conserver).").strip()
        res.append(_echeance(R["PUB_AVIS"], limite, "procedure", p["id"], titre, fait=fait,
                             duree=15 if p.get("urgence") else None, lien=lien, note=note,
                             clos=cal.en_date(limite) < today and not fait))

    ouverture = p.get("date_ouverture")
    if ouverture:
        code = "CONV_ACHATS" if p.get("type_procedure") == "simplifiee" else "CONV_OUVERTURE"
        passe = cal.en_date(ouverture) < today
        res.append(_echeance(R[code], ouverture, "procedure", p["id"], titre, lien=lien, clos=passe,
                             note="Date de convocation non saisie : verifier le PV." if passe else ""))
        lendemain = cal.en_date(ouverture) + datetime.timedelta(days=1)
        expl = "Point de depart : lendemain de l'ouverture (%s), comme le fichier Excel." % cal.fr(lendemain)
        validite, lue = validite_offres(p)
        for code in ("VAL_J60", "VAL_J90"):
            if R[code]["duree"] < validite:
                res.append(_echeance(R[code], lendemain, "procedure", p["id"], titre, lien=lien, clos=termine,
                                     explication_depart=expl))
        fin = _echeance(R["VAL_FIN"], lendemain, "procedure", p["id"], titre, duree=validite, lien=lien,
                        clos=termine, explication_depart=expl,
                        note="Prorogation de validite a demander aux soumissionnaires avant l'echeance."
                        if not termine else "")
        if not lue:
            fin["note"] = (fin["note"] + " " + NOTE_VALIDITE_DEFAUT).strip()
        res.append(fin)
        if fin["echeance"]:
            res.append(_echeance(R["VAL_RAPPEL45"], fin["echeance"], "procedure", p["id"], titre, lien=lien,
                                 clos=termine, explication_depart="Calcule depuis la fin de validite."))

    if p.get("date_envoi_evaluation"):
        r = R["EVAL_RAPPORT"]
        e = _echeance(r, p["date_envoi_evaluation"], "procedure", p["id"], titre, fait=p.get("date_rapport_evaluation"),
                      lien=lien, clos=termine)
        cal_jours = cal.ecart_jours(p["date_envoi_evaluation"], p.get("date_rapport_evaluation") or today)
        e["note"] = ("Duree d'evaluation : %s jours calendaires%s. Selon le fichier Excel, au-dela de 15 jours une "
                     "autorisation de la DG est requise (regle interne non validee)." % (
                         cal_jours, "" if p.get("date_rapport_evaluation") else " a ce jour"))
        res.append(e)

    depart_avis = p.get("date_dossier_complet") or p.get("date_soumission_commission") or next(
        (l["date_soumission_commission"] for l in lots if l["date_soumission_commission"]), None)
    if depart_avis:
        fait = p.get("date_avis_commission") or (depart_avis if (p.get("avis_commission") or any(
            l["avis_commission"] for l in lots)) else None)
        note = "" if p.get("date_dossier_complet") else (
            "Completude du dossier non constatee : date de soumission utilisee a titre indicatif (art. 72).")
        if fait and not p.get("date_avis_commission"):
            note += " Avis enregistre sans date : date de l'avis a saisir."
        res.append(_echeance(R["AVIS_CONTROLE"], depart_avis, "procedure", p["id"], titre, fait=fait,
                             lien=lien, note=note.strip()))
    res += echeances_imparties(p, R, titre, lien)
    return res


# Evenement ouvrant un delai fixe par une decision ou par le dossier -> (regle, evenement qui le solde)
DELAIS_IMPARTIS = {
    "demande de pieces manquantes": ("PIECES_COMPL", "reception de pieces"),
    "question d'un soumissionnaire": ("REPONSE_QUESTION", "reponse / eclaircissement"),
    "reserves de la commission": ("LEVEE_RESERVES", "levee des reserves"),
}


def echeances_imparties(p, R, titre, lien):
    """Echeances des delais saisis evenement par evenement (aucune duree par defaut n'est inventee)."""
    res = []
    evts = db.lignes("SELECT * FROM evenements WHERE procedure_id=? ORDER BY date, id", p["id"])
    for type_, (code, solde) in DELAIS_IMPARTIS.items():
        if code not in R:
            continue
        reponses = [e for e in evts if e["type"] == solde]
        for e in (x for x in evts if x["type"] == type_):
            # chaque demande est soldee par la premiere reponse posterieure non encore utilisee
            r = next((r for r in reponses if r["date"] >= e["date"]), None)
            fait = None
            if r:
                fait = r["date"]
                reponses.remove(r)
            if not e.get("date_limite"):
                continue
            debut, limite = cal.en_date(e["date"]), cal.en_date(e["date_limite"])
            if not debut or not limite or limite < debut:
                continue
            x = _echeance(R[code], debut, "procedure", p["id"], titre, fait=fait, duree=(limite - debut).days, lien=lien,
                          note=("Pièce : %s. " % e["piece"] if e.get("piece") else "") + (e.get("commentaire") or ""))
            x["etapes"].insert(0, "Délai saisi le %s par %s : %s." % (cal.fr(debut), e.get("saisi_par") or "?",
                                                                        cal.fr(limite)))
            res.append(x)
    return res


def arrets(marche_id):
    """Periodes d'arret (OS d'arret -> OS de reprise) en jours, avec detail."""
    os_ = db.lignes("SELECT * FROM ordres_service WHERE marche_id=? ORDER BY date", marche_id)
    total, detail, debut = 0, [], None
    for o in os_:
        if o["type"] == "arret" and debut is None:
            debut = cal.en_date(o["date"])
        elif o["type"] == "reprise" and debut is not None:
            n = (cal.en_date(o["date"]) - debut).days
            total += n
            detail.append("arret du %s au %s : %d jours" % (cal.fr(debut), cal.fr(o["date"]), n))
            debut = None
    if debut is not None:
        n = (cal.aujourdhui() - debut).days
        total += n
        detail.append("arret en cours depuis le %s : %d jours a ce jour" % (cal.fr(debut), n))
    return total, detail, debut is not None


def fin_contractuelle(m):
    os_debut = db.ligne("SELECT * FROM ordres_service WHERE marche_id=? AND type='commencement' ORDER BY date LIMIT 1",
                        m["id"])
    if not os_debut or not m.get("delai_jours"):
        return None, ["Ordre de service de commencement ou delai du marche manquant."], None
    supp = db.valeur("SELECT COALESCE(SUM(delai_supplementaire_jours),0) FROM avenants WHERE marche_id=? "
                     "AND (avis_requis=0 OR avis<>'' ) AND date_signature IS NOT NULL AND date_signature<>''",
                     m["id"]) or 0
    nb_arret, detail, en_arret = arrets(m["id"])
    duree = m["delai_jours"] + supp + nb_arret
    etapes = ["OS de commencement : %s." % cal.fr(os_debut["date"]),
              "Delai du marche : %d jours ; avenants signes : +%d jours ; arrets : +%d jours%s." % (
                  m["delai_jours"], supp, nb_arret, " (%s)" % "; ".join(detail) if detail else "")]
    return duree, etapes, os_debut["date"]


def echeances_marche(m, regles=None):
    R = regles or regles_actives()
    titre = "Marche %s %s" % (m["reference"], (m.get("objet") or "")[:60])
    lien = "/marches/%d" % m["id"]
    res = []
    duree, etapes, depart = fin_contractuelle(m)
    if duree:
        e = _echeance(R["EXEC_FIN"], depart, "marche", m["id"], titre, fait=m.get("date_reception_provisoire"),
                      duree=duree, lien=lien)
        e["etapes"] = etapes + e["etapes"][1:]
        res.append(e)
    if m.get("date_reception_provisoire"):
        res.append(_echeance(R["RECEPTION_DEF"], m["date_reception_provisoire"], "marche", m["id"], titre,
                             fait=m.get("date_reception_definitive"), lien=lien))
    if m.get("date_reception_definitive"):
        res.append(_echeance(R["RD_SOUMISSION"], m["date_reception_definitive"], "marche", m["id"], titre,
                             fait=m.get("date_depot_reglement"), lien=lien))
    if m.get("date_dossier_reglement_complet"):
        res.append(_echeance(R["RD_EXAMEN"], m["date_dossier_reglement_complet"], "marche", m["id"], titre,
                             fait=m.get("date_reglement_definitif"), lien=lien))
    travaux = (m.get("nature") or "travaux") == "travaux"
    for d in db.lignes("SELECT * FROM decomptes WHERE marche_id=? ORDER BY date_depot", m["id"]):
        t = "%s - decompte %s" % (titre, d["numero"])
        if d["date_depot"]:
            res.append(_echeance(R["CONSTAT_TRAVAUX" if travaux else "CONSTAT_FOURN"], d["date_depot"], "decompte",
                                 d["id"], t, fait=d["date_constatation"], lien=lien))
        if d["date_constatation"]:
            if d["statut"] == "bloque" or d["date_motifs"]:
                res.append(_echeance(R["MOTIFS"], d["date_constatation"], "decompte", d["id"], t,
                                     fait=d["date_motifs"], lien=lien))
            if not (d["date_motifs"] and not d.get("date_regularisation")):  # suspendu jusqu'a la regularisation
                depart_m = d.get("date_regularisation") if d["date_motifs"] else d["date_constatation"]
                e = _echeance(R["MANDATEMENT"], depart_m, "decompte", d["id"], t, fait=d["date_mandatement"], lien=lien,
                              duree=45 if m.get("mod_batiment_civil") else None,
                              explication_depart="Point de départ : %s du %s (art. 103)." % (
                                  "régularisation du dossier" if d["date_motifs"] else "constatation des droits",
                                  cal.fr(depart_m)))
                if m.get("mod_batiment_civil"):
                    e["note"] = "45 jours : bâtiment civil réalisé par maître d'ouvrage délégué (art. 103)."
                res.append(e)
        if d["date_ordre_paiement"]:
            res.append(_echeance(R["PAIEMENT"], d["date_ordre_paiement"], "decompte", d["id"], t,
                                 fait=d["date_paiement"], lien=lien))
    for g in db.lignes("SELECT * FROM garanties WHERE marche_id=? AND date_echeance IS NOT NULL", m["id"]):
        res.append(_echeance(R["GARANTIE_ECH"], g["date_echeance"], "garantie", g["id"],
                             "%s - garantie %s" % (titre, g["type"]),
                             fait=g["date_mainlevee"] or (g["date_echeance"] if g["statut"] in ("restituee", "liberee")
                                                          else None), lien=lien, duree=0))
    from . import execution
    rc = execution.restitution_caution(m)
    if rc and "CAUTION_DEF_RESTIT" in R:
        g = db.ligne("SELECT * FROM garanties WHERE marche_id=? AND type LIKE 'definitive%' ORDER BY id", m["id"])
        fait = g and (g["date_mainlevee"] or (g["date_echeance"] if g["statut"] in ("restituee", "liberee") else None))
        e = _echeance(R["CAUTION_DEF_RESTIT"], rc["depart"], "marche", m["id"], titre, fait=fait, lien=lien,
                      duree=(rc["echeance"] - rc["depart"]).days)
        e["etapes"] = rc["etapes"]
        res.append(e)
    return res


def retard_execution(m):
    duree, etapes, depart = fin_contractuelle(m)
    if not duree:
        return None
    fin, _ = cal.decaler(depart, duree)
    reference = cal.en_date(m.get("date_reception_provisoire")) or cal.aujourdhui()
    return {"fin": fin, "retard": max((reference - fin).days, 0), "reference": reference,
            "provisoire": not m.get("date_reception_provisoire"), "etapes": etapes}


def controles_marche(m):
    """Controles a signaler (pas des echeances) : avis prealables, pieces, coherences."""
    res = []
    for a in db.lignes("SELECT * FROM avenants WHERE marche_id=?", m["id"]):
        if a["avis_requis"] and not a["avis"]:
            res.append("Avenant %s : avis prealable de la commission requis avant mise en oeuvre (art. 87 et "
                       "art. 51 pour la procedure simplifiee)." % (a["numero"] or a["id"]))
    if not m.get("penalite_fraction"):
        res.append("Taux de penalite (fraction journaliere) non renseigne : calcul des penalites impossible.")
    if not m.get("ccag"):
        res.append("CCAG applicable non renseigne.")
    if not db.valeur("SELECT COUNT(*) FROM garanties WHERE marche_id=? AND type LIKE 'definitive%'", m["id"]):
        res.append("Aucune garantie definitive enregistree.")
    elif not m.get("regime_garantie"):
        res.append("Régime de garantie non renseigné : date de restitution du cautionnement définitif non calculable "
                   "(art. 108).")
    from . import execution
    res += execution.variations_masse(m)["constats"]
    im = execution.interets_moratoires(m)
    if im["manque_taux"]:
        res.append("Retards de l'acheteur ouvrant droit à intérêts moratoires (art. 101 à 103) : renseigner le taux moyen "
                   "du marché monétaire (TMM) dans Règles et délais pour les chiffrer.")
    return res


def toutes_echeances():
    R = regles_actives()
    res = []
    for p in db.lignes("SELECT * FROM procedures"):
        res += echeances_procedure(p, R)
    for m in db.lignes("SELECT * FROM marches"):
        res += echeances_marche(m, R)
    return res


ORDRE = {"escalade": 0, "depassee": 1, "aujourd'hui": 2, "imminente": 3}


def alertes(inclure_inactives=False):
    res = [e for e in toutes_echeances() if e["etat"] in ORDRE and (e["actif"] or inclure_inactives)]
    res.sort(key=lambda e: (ORDRE[e["etat"]], e["echeance"] or datetime.date.max))
    return res


# ------------------------------------------------------------------ situation a une date (T3.3, historique)
def _masquer_apres(ligne, d):
    """Copie ou les dates posterieures a d sont effacees (faits non encore survenus a cette date)."""
    res = dict(ligne)
    for k, v in ligne.items():
        if (k.startswith("date_") or k == "date") and v and cal.en_date(v) and cal.en_date(v) > d:
            res[k] = None
            if k == "date_avis_commission":
                res["avis_commission"] = None
            if k == "date_ca":
                res["avis_ca"] = None
    return res


def situation_au(date):
    """Echeances et alertes recalculees comme elles apparaissaient a la date donnee, avec les regles actuelles.
    Les faits dates apres cette date sont ignores ; les donnees saisies sans date ne peuvent pas etre situees."""
    d = cal.en_date(date)
    jeton = cal.DATE_REFERENCE.set(d)
    try:
        R = regles_actives()
        res = []
        for p in db.lignes("SELECT * FROM procedures"):
            if p.get("cree_le") and cal.en_date(p["cree_le"]) and cal.en_date(p["cree_le"]) > d and not p.get("date_insertion_tuneps"):
                continue
            lots = [_masquer_apres(l, d) for l in lots_de(p["id"])]
            res += echeances_procedure(_masquer_apres(p, d), R, lots)
        for m in db.lignes("SELECT * FROM marches"):
            res += [e for e in echeances_marche(_masquer_apres(m, d), R) if e["depart"] and e["depart"] <= d]
        alertes_ = [e for e in res if e["etat"] in ORDRE and e["actif"]]
        alertes_.sort(key=lambda e: (ORDRE[e["etat"]], e["echeance"] or datetime.date.max))
        return {"date": d, "echeances": res, "alertes": alertes_}
    finally:
        cal.DATE_REFERENCE.reset(jeton)
