"""Controle des dossiers : pieces attendues, mentions et clauses (art. 29, 30, 31, 54, 57), dates (art. 53, 58, 74),
seances des commissions (art. 51, 58) et parcours de chaque type de procedure (dont le manuel de l'art. 51).

Ce sont des aides a la verification : chaque constat cite sa source et reste a apprecier par une personne
habilitee. Aucun constat n'elimine une offre ni n'arrete une procedure.
Articles verifies sur le texte publie du decret 2014-1039 (JORT n 22 du 18/03/2014).
"""
import datetime
import re

from . import calendrier as cal
from . import db

DECRET = "Decret 2014-1039"
RANG = {"preparation": 0, "publication": 1, "evaluation": 2, "rapport": 3, "commission": 4, "ca": 5,
        "attribution": 6, "signe": 7, "infructueux": 8, "annule": 9}

# ------------------------------------------------------------------ pieces attendues
# (code, libelle, types de pieces acceptes, etape a partir de laquelle la piece est attendue, source, types de procedure)
PIECES_REQUISES = [
    ("cahier", "Cahier des charges : CCAP et clauses techniques (ou cahier complet)", ("cahier_charges", "ccap"),
     "publication", "Art. 27 a 29", None),
    ("avis", "Avis d'appel a la concurrence publie", ("avis",), "publication",
     "Art. 53 (appel d'offres) ; art. 51 al. 3 (procedure simplifiee)", None),
    ("pv_ouverture", "PV d'ouverture des offres", ("pv_ouverture", "pv_seance"), "evaluation",
     "Art. 61 (genere par TUNEPS en procedure en ligne)", None),
    ("rapport", "Rapport d'evaluation des offres", ("rapport_evaluation",), "commission", "Art. 67", None),
    ("avis_commission", "Avis de la commission de controle competente", ("avis_commission",), "ca",
     "Art. 72, 163, 164 et 168", ("appel_offres",)),
    ("decision", "Decision d'attribution (CA ou acheteur public)", ("decision_ca", "decision"), "attribution",
     "Art. 163 (avis consultatif ; passer outre par decision speciale du CA approuvee par le ministre de tutelle)",
     ("appel_offres",)),
    ("contrat", "Marche signe", ("contrat",), "signe", "Art. 30 et 74", None),
    ("notification", "Notification au titulaire (date certaine)", ("notification",), "signe", "Art. 74", None),
]


def controle_pieces(p, statut, pieces):
    """Liste des pieces attendues a l'etape atteinte, avec etat present/manquant."""
    types_presents = {x["type_piece"] for x in pieces}
    rang = RANG.get(statut, 0)
    res = []
    for code, lib, types, etape, source, procs in PIECES_REQUISES:
        if procs and (p.get("type_procedure") or "appel_offres") not in procs:
            continue
        attendue = rang >= RANG[etape] and statut not in ("annule",)
        if code == "rapport" and p.get("date_rapport_evaluation"):
            attendue = True
        present = bool(types_presents & set(types))
        if code == "cahier" and not present and {"ccap", "cptp"} <= types_presents:
            present = True
        res.append({"code": code, "libelle": lib, "source": source, "attendue": attendue, "present": present,
                    "etat": "presente" if present else ("manquante" if attendue else "pas encore attendue")})
    return res


# ------------------------------------------------------------------ mentions et clauses
# Mentions obligatoires du marche (art. 30) : motifs recherches en francais et en arabe.
MENTIONS_ART30 = [
    ("1", "Identification des parties contractantes", [r"agence fonci[eè]re industrielle", r"\bAFI\b", r"titulaire",
                                                       r"الوكالة العقارية الصناعية", r"صاحب الصفقة"]),
    ("2", "Objet du marche", [r"objet du march[eé]", r"موضوع الصفقة"]),
    ("3", "Clause d'incitation a la sous-traitance nationale", [r"sous-trait", r"مناولة"]),
    ("4", "Enumeration par ordre de priorite des pieces constitutives",
     [r"pi[eè]ces constitutives", r"ordre de priorit", r"الوثائق المكونة", r"حسب الأولوية", r"ترتيب الأولوية"]),
    ("5", "Prix ferme ou revisable", [r"\bferme\b", r"r[eé]visable", r"r[eé]vision des prix", r"قار", r"مراجعة الأسعار",
                                      r"مراجعة الأثمان", r"قابلة للمراجعة"]),
    ("6", "Delai d'execution et penalites de retard", [r"d[eé]lai d.ex[eé]cution", r"p[eé]nalit", r"أجل التنفيذ",
                                                      r"آجال التنفيذ", r"غرامات التأخير", r"خطايا التأخير"]),
    ("7", "Conditions de livraison et de reception", [r"r[eé]ception", r"livraison", r"الاستلام", r"التسليم"]),
    ("8", "Conditions de reglement et delais de paiement", [r"paiement", r"r[eè]glement", r"الخلاص", r"الدفع", r"خلاص"]),
    ("9", "Cas et conditions de resiliation", [r"r[eé]siliation", r"فسخ"]),
    ("10", "Procedures de reglement des litiges", [r"litige", r"diff[eé]rend", r"النزاعات", r"نزاع"]),
    ("11", "Comptable public assignataire ou agent habilite", [r"comptable", r"المحاسب"]),
    ("12", "Date de conclusion du marche", [r"date de (la )?conclusion", r"conclu le", r"تاريخ إبرام", r"أبرمت"]),
]


def _cherche(texte, motifs):
    for m in motifs:
        r = re.search(m, texte, re.I)
        if r:
            return texte[max(0, r.start() - 80):r.end() + 120].replace("\n", " ")
    return None


def _pourcentages_proches(texte, mots, rayon=250):
    res = []
    for m in re.finditer("|".join(mots), texte, re.I):
        zone = texte[max(0, m.start() - rayon):m.end() + rayon]
        for v in re.findall(r"(\d+(?:[.,]\d+)?)\s*(?:%|٪|pour\s*cent|بالمائة)", zone):
            res.append((float(v.replace(",", ".")), zone.replace("\n", " ")))
    return res


def _jours_proches(texte, mots, rayon=200):
    res = []
    for m in re.finditer("|".join(mots), texte, re.I):
        zone = texte[max(0, m.start() - rayon):m.end() + rayon]
        for v in re.findall(r"(\d{2,3})\s*(?:\)\s*)?(?:jours|يوما|يوم)", zone):
            res.append((int(v), zone.replace("\n", " ")))
    return res


def controle_clauses(texte, document="marche"):
    """Constats sur le texte d'un CCAP ou d'un marche. document = 'marche' (art. 30) ou 'cahier'."""
    t = texte or ""
    res = []
    if len(t.strip()) < 200:
        return [{"point": "Texte exploitable", "etat": "a verifier", "source": "",
                 "detail": "Texte trop court ou illisible (scan non transcrit ?) : controle impossible.", "extrait": ""}]
    for num, lib, motifs in MENTIONS_ART30:
        ext = _cherche(t, motifs)
        res.append({"point": "Mention %s : %s" % (num, lib), "etat": "presente" if ext else "absente ou non reperee",
                    "source": "%s, art. 30-%s" % (DECRET, num), "extrait": ext or "",
                    "detail": "" if ext else ("Mention obligatoire du marche. Si le texte est un CCAP, elle peut figurer "
                                              "dans une autre piece ; a verifier.")})
    ccag = _cherche(t, [r"CCAG", r"clauses administratives g[eé]n[eé]rales", r"كراس الشروط الإدارية العامة"])
    derog = _cherche(t, [r"d[eé]rog", r"par d[eé]rogation", r"خلافا ل", r"استثناء"])
    res.append({"point": "Reference au CCAG applicable", "etat": "presente" if ccag else "absente ou non reperee",
                "source": "%s, art. 29-1 et 29-3" % DECRET, "extrait": ccag or "",
                "detail": "Le CCAP doit indiquer les articles du CCAG auxquels il deroge." if not ccag else ""})
    if derog:
        art_cite = re.search(r"(?:article|art\.?|الفصل)\s*\d+", derog, re.I)
        res.append({"point": "Derogation au CCAG", "etat": "presente" if art_cite else "a verifier",
                    "source": "%s, art. 29-3" % DECRET, "extrait": derog,
                    "detail": "" if art_cite else "Derogation reperee sans indication claire de l'article du CCAG concerne."})
    # Plafond des penalites
    pct = [(v, z) for v, z in _pourcentages_proches(t, [r"p[eé]nalit", r"غرام", r"خطايا"]) if 0 < v <= 100]
    hors = [(v, z) for v, z in pct if v > 5 and re.search(r"plafon|maximum|ne (peut|doit) d[eé]passer|سقف|لا يتجاوز|أقصى", z, re.I)]
    if hors:
        res.append({"point": "Plafond des penalites", "etat": "a verifier", "source": "%s, art. 171 ; note AFI" % DECRET,
                    "extrait": hors[0][1][:300],
                    "detail": "Plafond de %s %% repere : l'art. 171 fixe 5 %% du montant definitif sauf derogation par les "
                              "cahiers des charges. Verifier que la derogation est voulue et conforme a la note AFI." % hors[0][0]})
    elif not pct:
        res.append({"point": "Plafond des penalites", "etat": "a verifier", "source": "Art. 171 ; note AFI",
                    "extrait": "", "detail": "Aucun pourcentage repere pres des penalites."})
    # Validite des offres (art. 54 : 60 jours par defaut, 120 au plus)
    val = _jours_proches(t, [r"validit", r"engag[eé]e?s? par (leurs?|son|sa|ses) offres?", r"صلوحية", r"صلاحية", r"ملزمين"])
    trop = [(v, z) for v, z in val if v > 120]
    if trop:
        res.append({"point": "Duree de validite des offres", "etat": "anomalie", "source": "%s, art. 54" % DECRET,
                    "extrait": trop[0][1][:300], "detail": "%d jours : superieur au maximum de 120 jours." % trop[0][0]})
    # Cautionnement provisoire (art. 57 : 0,5 % a 1,5 % de l'estimation, sauf forfait exceptionnel)
    cp = [(v, z) for v, z in _pourcentages_proches(t, [r"cautionnement provisoire", r"caution provisoire", r"الضمان الوقتي"])
          if v and (v < 0.5 or v > 1.5)]
    if cp:
        res.append({"point": "Cautionnement provisoire", "etat": "a verifier", "source": "%s, art. 57" % DECRET,
                    "extrait": cp[0][1][:300], "detail": "%s %% repere : hors de la fourchette 0,5 %% - 1,5 %% (sauf forfait "
                                                         "exceptionnel motive)." % cp[0][0]})
    # Marques et provenances (art. 31 et 32)
    for m in re.finditer(r"\bmarque\b|\bde type\b|\bعلامة\b", t, re.I):
        zone = t[max(0, m.start() - 150):m.end() + 150]
        if not re.search(r"[eé]quivalent|مماثل|ما يعادل", zone, re.I):
            res.append({"point": "Reference a une marque ou a un type determine", "etat": "a verifier",
                        "source": "%s, art. 31 et 32" % DECRET, "extrait": zone.replace("\n", " "),
                        "detail": "Mention sans 'ou equivalent' : interdite si elle favorise ou elimine des candidats."})
            break
    return res


# ------------------------------------------------------------------ dates
def controle_dates(p, lots):
    res = []

    def ajoute(point, etat, source, detail):
        res.append({"point": point, "etat": etat, "source": source, "detail": detail})

    limite, ouverture = cal.en_date(p.get("date_limite_offres")), cal.en_date(p.get("date_ouverture"))
    if limite and ouverture and limite != ouverture:
        ajoute("Seance d'ouverture le jour de la date limite", "anomalie", "%s, art. 58" % DECRET,
               "Date limite %s, ouverture %s : la seance doit se tenir le jour fixe comme date limite." % (
                   cal.fr(limite), cal.fr(ouverture)))
    v = p.get("validite_offres_jours")
    if v and int(v) > 120:
        ajoute("Validite des offres", "anomalie", "%s, art. 54" % DECRET, "%s jours : maximum 120 jours." % int(v))
    cp, est = p.get("cautionnement_provisoire"), p.get("estimation_ttc")
    if cp and est:
        taux = cp / est * 100
        if taux < 0.5 or taux > 1.5:
            ajoute("Cautionnement provisoire", "a verifier", "%s, art. 57" % DECRET,
                   "%.2f %% de l'estimation : hors de la fourchette 0,5 %% - 1,5 %% (sauf forfait exceptionnel ; "
                   "bureaux d'etudes dispenses)." % taux)
    pub_res = cal.en_date(p.get("date_publication_resultats"))
    for l in lots:
        sig = cal.en_date(l.get("date_signature"))
        if sig and pub_res:
            mini, _ = cal.decaler(pub_res, 5, "ouvrables", "apres")
            if sig < mini:
                ajoute("Signature du lot %s" % l["numero"], "anomalie", "%s, art. 74" % DECRET,
                       "Signee le %s, avant l'expiration de cinq jours ouvrables apres l'avis d'attribution du %s "
                       "(au plus tot le %s)." % (cal.fr(sig), cal.fr(pub_res), cal.fr(mini)))
        elif sig and not pub_res and not l.get("infructueux"):
            ajoute("Signature du lot %s" % l["numero"], "a verifier", "%s, art. 73 et 74" % DECRET,
                   "Date de publication de l'avis d'attribution non saisie : delai de cinq jours ouvrables non verifiable.")
        notif = cal.en_date(l.get("date_notification"))
        if sig and notif and notif < sig:
            ajoute("Notification du lot %s" % l["numero"], "anomalie", "%s, art. 74" % DECRET,
                   "Notification anterieure a la signature.")
    return res


# ------------------------------------------------------------------ seances des commissions
def quorum(type_commission, nb_membres, presents, president):
    """(atteint, explication) selon le type de commission."""
    if presents is None or nb_membres is None:
        return None, "Nombre de membres ou de presents non saisi."
    if type_commission == "ouverture":
        ok = presents > nb_membres / 2 and bool(president)
        return ok, "Art. 58 : majorite des membres (%d sur %d) dont obligatoirement le president (%s)." % (
            presents, nb_membres, "present" if president else "absent")
    if type_commission == "achats_simplifiee":
        ok = presents == nb_membres and nb_membres >= 4
        return ok, ("Art. 51 (texte initial) : presence de tous les membres (%d sur %d), au moins quatre y compris le president. "
                    "Le guide HAICOP indique la majorite : point a confirmer (P-19)." % (presents, nb_membres))
    return None, "Regle de quorum non parametree pour ce type de commission : a verifier dans la decision de creation."


def controle_seance(s, commission, procedure=None):
    res = []
    type_c = (commission or {}).get("type") or s.get("type") or ""
    ok, expl = quorum(type_c, s.get("nb_membres"), s.get("membres_presents"), s.get("president_present"))
    res.append({"point": "Quorum", "etat": {True: "conforme", False: "anomalie", None: "a verifier"}[ok], "detail": expl,
                "source": "Art. 58" if type_c == "ouverture" else ("Art. 51" if type_c == "achats_simplifiee" else "")})
    if type_c in ("ouverture", "achats_simplifiee"):
        if s.get("convocation_le") and s.get("date"):
            mini, etapes = cal.decaler(s["date"], 3, "ouvrables", "avant")
            conv = cal.en_date(s["convocation_le"])
            res.append({"point": "Convocation trois jours ouvrables avant", "source": "Art. 58" + (
                " (art. 51 selon le cahier des charges, a verifier)" if type_c == "achats_simplifiee" else ""),
                "etat": "conforme" if conv <= mini else "anomalie",
                "detail": "Convocation le %s ; au plus tard le %s. %s" % (cal.fr(conv), cal.fr(mini), " ; ".join(etapes))})
        else:
            res.append({"point": "Convocation trois jours ouvrables avant", "etat": "a verifier", "source": "Art. 58",
                        "detail": "Date de convocation non saisie."})
        if procedure and procedure.get("date_limite_offres") and s.get("date") and \
                cal.en_date(procedure["date_limite_offres"]) != cal.en_date(s["date"]):
            res.append({"point": "Seance le jour de la date limite", "etat": "anomalie", "source": "Art. 58",
                        "detail": "Seance du %s, date limite du %s." % (cal.fr(s["date"]), cal.fr(procedure["date_limite_offres"]))})
    if type_c in ("controle_interne", "controle_superieure") and s.get("convocation_le") and s.get("date"):
        mini, _ = cal.decaler(s["date"], 3, "ouvrables", "avant")
        res.append({"point": "Ordre du jour et dossiers transmis trois jours ouvrables avant", "source": "Art. 165",
                    "etat": "conforme" if cal.en_date(s["convocation_le"]) <= mini else "anomalie",
                    "detail": "Transmission le %s ; au plus tard le %s." % (cal.fr(s["convocation_le"]), cal.fr(mini))})
    if not s.get("pv"):
        res.append({"point": "Proces-verbal", "etat": "a verifier", "source": "Art. 61" if type_c == "ouverture" else "",
                    "detail": "Reference du PV non saisie."})
    return res


def controle_commission(c, membres):
    res = []
    actifs = [m for m in membres if m["actif"] and not m["suppleant"]]
    pres = [m for m in actifs if m["qualite"] == "president"]
    if c["type"] == "achats_simplifiee" and len(actifs) < 4:
        res.append("Art. 51 : la commission d'achats compte au moins quatre membres y compris son president (%d saisis)." % len(actifs))
    if c["type"] == "ouverture" and actifs and len(actifs) != 3:
        res.append("Art. 58 : la commission d'ouverture est composee de trois membres y compris son president (%d saisis)." % len(actifs))
    if actifs and not pres:
        res.append("Aucun president designe.")
    if not c.get("decision_creation"):
        res.append("Decision de creation ou de designation non renseignee (art. 51, 58, 63).")
    return res


# ------------------------------------------------------------------ parcours par type de procedure
# Etapes semees au statut "non validee" ; l'administrateur juridique peut les modifier, en ajouter (manuel AFI) et
# les valider sans developpement. (code, type, ordre, libelle, categorie, source, article, piece, controle)
PARCOURS = [
    ("AO01", "appel_offres", 1, "Besoin inscrit au plan previsionnel annuel", "reglementaire", DECRET, "Art. 8", "Plan previsionnel", "plan"),
    ("AO02", "appel_offres", 2, "Cahier des charges etabli (CCAP avec derogations au CCAG, clauses techniques, methodologie d'evaluation)", "reglementaire", DECRET, "Art. 27 a 29, 64", "Cahier des charges", "piece:cahier"),
    ("AO03", "appel_offres", 3, "Avis publie sur TUNEPS, par voie de presse et sur le site des marches publics, 30 jours au moins avant la date limite (15 en urgence)", "reglementaire", DECRET, "Art. 53 (decret 2018-416)", "Avis publie", "echeance:PUB_AVIS"),
    ("AO04", "appel_offres", 4, "Questions des soumissionnaires et eclaircissements ou additifs communiques a tous", "reglementaire", DECRET, "", "Reponses, additifs", ""),
    ("AO05", "appel_offres", 5, "Membres de la commission d'ouverture invites trois jours ouvrables au moins avant", "reglementaire", DECRET, "Art. 58", "Convocation", "seance:ouverture"),
    ("AO06", "appel_offres", 6, "Seance d'ouverture le jour de la date limite, quorum atteint, PV signe", "reglementaire", DECRET, "Art. 58 a 61", "PV d'ouverture", "piece:pv_ouverture"),
    ("AO07", "appel_offres", 7, "Pieces manquantes demandees par ecrit avec un delai (si necessaire)", "reglementaire", DECRET, "Art. 56 et 60", "Courriers", ""),
    ("AO08", "appel_offres", 8, "Evaluation selon la methodologie du cahier des charges et rapport d'evaluation", "reglementaire", DECRET, "Art. 63 a 67", "Rapport d'evaluation", "piece:rapport"),
    ("AO09", "appel_offres", 9, "Dossier transmis a la commission de controle competente et completude constatee", "reglementaire", DECRET, "Art. 72, 164, 165", "Bordereau, constat de completude", "date:date_dossier_complet"),
    ("AO10", "appel_offres", 10, "Avis de la commission dans les 20 jours (sinon repute favorable)", "reglementaire", DECRET, "Art. 72 et 168", "Avis", "echeance:AVIS_CONTROLE"),
    ("AO11", "appel_offres", 11, "Decision d'attribution ; passer outre a un avis : decision speciale du CA approuvee par le ministre de tutelle", "reglementaire", DECRET, "Art. 163", "Decision", "piece:decision"),
    ("AO12", "appel_offres", 12, "Avis d'attribution affiche et publie sur le site des marches publics", "reglementaire", DECRET, "Art. 73", "Avis d'attribution", "date:date_publication_resultats"),
    ("AO13", "appel_offres", 13, "Signature au plus tot cinq jours ouvrables apres l'avis d'attribution, puis notification avant tout commencement", "reglementaire", DECRET, "Art. 74", "Marche signe, notification", "piece:contrat"),
    ("AO14", "appel_offres", 14, "Cautionnement definitif constitue ; cautionnements provisoires restitues", "reglementaire", DECRET, "Art. 76", "Caution definitive", ""),
    ("PS01", "simplifiee", 1, "Montant dans la fourchette de la procedure simplifiee (montant TTC, nature)", "reglementaire", DECRET, "Art. 50", "Estimation", "seuil"),
    ("PS02", "simplifiee", 2, "Modalites et procedures fixees dans les documents de mise en concurrence (caracteristiques principales et criteres de choix)", "reglementaire", DECRET, "Art. 28 al. 2 et 51 al. 2", "Documents de mise en concurrence", "piece:cahier"),
    ("PS03", "simplifiee", 3, "Appel a la concurrence publie par voie de presse et sur le site des marches publics, avec un delai raisonnable fixe par l'acheteur", "reglementaire", DECRET, "Art. 51 al. 3", "Avis publie", "piece:avis"),
    ("PS04", "simplifiee", 4, "Procedure ecrite suivie selon le manuel de procedures specifique de l'AFI (manuel non fourni : etapes a completer)", "interne", "Manuel AFI de la procedure simplifiee (non fourni)", "Art. 51 al. 4", "Manuel", ""),
    ("PS05", "simplifiee", 5, "Commission d'achats designee par decision, au moins quatre membres y compris le president", "reglementaire", DECRET, "Art. 51 al. 5 et 7", "Decision de designation", "commission:achats_simplifiee"),
    ("PS06", "simplifiee", 6, "Membres invites trois jours ouvrables avant l'ouverture (cahier des charges AFI ; source a confirmer)", "interne", "Cahier des charges AFI", "Art. 51 (a verifier)", "Invitation", "seance:achats_simplifiee"),
    ("PS07", "simplifiee", 7, "Ouverture et evaluation par la commission d'achats en presence de tous ses membres ; proposition d'attribution", "reglementaire", DECRET, "Art. 51 al. 5 et 7", "PV de la commission", "piece:pv_ouverture"),
    ("PS08", "simplifiee", 8, "Principes de l'article 6 respectes (egalite, transparence, concurrence)", "reglementaire", DECRET, "Art. 6 et 51 al. 4", "", ""),
    ("PS09", "simplifiee", 9, "Avis d'attribution publie, puis signature et notification", "reglementaire", DECRET, "Art. 73 et 74", "Avis, marche signe", "piece:contrat"),
    ("PS10", "simplifiee", 10, "Avenants, litiges et reglement definitif examines par la commission d'achats", "reglementaire", DECRET, "Art. 51 al. 6", "Avis de la commission d'achats", ""),
    ("CS01", "consultation", 1, "Montant inferieur au seuil du marche ecrit obligatoire (montant TTC, nature)", "reglementaire", DECRET, "Art. 5", "Estimation", "seuil"),
    ("CS02", "consultation", 2, "Mise en concurrence et choix documentes selon les regles internes de l'AFI (non fournies)", "interne", "Regles internes AFI (non fournies)", "", "Consultation, PV", ""),
    ("CS03", "consultation", 3, "Bon de commande ou contrat et reception des prestations", "interne", "Regles internes AFI (non fournies)", "", "Bon de commande", ""),
]


def semer_parcours():
    for code, type_, ordre, lib, cat, source, art, piece, ctrl in PARCOURS:
        db.executer("INSERT OR IGNORE INTO etapes_parcours(code, type_procedure, ordre, libelle, categorie, source, "
                    "article, piece, controle) VALUES (?,?,?,?,?,?,?,?,?)", code, type_, ordre, lib, cat, source, art,
                    piece, ctrl)


def parcours(p, lots, statut, pieces, echeances, seances):
    """Etapes du parcours propre au type de la procedure, avec l'etat deduit des donnees et le suivi saisi."""
    from . import regles
    type_ = p.get("type_procedure") or "appel_offres"
    etapes = db.lignes("SELECT * FROM etapes_parcours WHERE type_procedure=? AND actif=1 ORDER BY ordre", type_)
    suivi = {s["etape_code"]: s for s in db.lignes("SELECT * FROM suivi_etapes WHERE procedure_id=?", p["id"])}
    ctrl_pieces = {c["code"]: c for c in controle_pieces(p, statut, pieces)}
    ech = {e["code"]: e for e in echeances}
    res = []
    for e in etapes:
        auto, detail = None, ""
        c = e["controle"] or ""
        if c.startswith("piece:"):
            cp = ctrl_pieces.get(c[6:])
            if cp:
                auto = True if cp["present"] else (False if cp["attendue"] else None)
                detail = "Piece %s" % cp["etat"]
        elif c.startswith("echeance:"):
            x = ech.get(c[9:])
            if x:
                auto = {"respectee": True, "tenue en retard": False, "depassee": False, "escalade": False}.get(x["etat"])
                detail = "Echeance %s : %s" % (cal.fr(x["echeance"]), x["etat"])
        elif c.startswith("date:"):
            v = p.get(c[5:])
            auto = True if v else None
            detail = ("Date saisie : %s" % cal.fr(v)) if v else "Date non saisie"
        elif c == "plan":
            auto = True if p.get("plan_ligne_id") else (False if p.get("non_programme") else None)
            detail = "Ligne du plan rattachee" if p.get("plan_ligne_id") else "Aucune ligne du plan rattachee"
        elif c == "seuil" and p.get("nature") and p.get("estimation_ttc"):
            s = regles.verifier_seuil(p["nature"], p["estimation_ttc"])
            detail = s.get("conclusion", "") if isinstance(s, dict) else ""
            ordre = {"consultation": 0, "simplifiee": 1, "appel_offres": 2}
            if s.get("procedure") in ordre and type_ in ordre:
                auto = ordre[type_] >= ordre[s["procedure"]]  # une procedure plus formelle reste possible
        elif c.startswith("seance:"):
            ss = [x for x in seances if x["type_commission"] == c[7:]]
            if ss:
                ko = [k for x in ss for k in x["controles"] if k["etat"] == "anomalie"]
                auto = not ko
                detail = "; ".join(k["point"] for k in ko) or "Seance conforme sur les points controles"
            else:
                detail = "Aucune seance saisie"
        elif c.startswith("commission:"):
            com = db.ligne("SELECT * FROM commissions WHERE type=? LIMIT 1", c[11:])
            if com:
                mb = db.lignes("SELECT * FROM membres_commission WHERE commission_id=?", com["id"])
                pb = controle_commission(com, mb)
                auto = not pb
                detail = "; ".join(pb) or "Composition conforme"
        s = suivi.get(e["code"], {})
        etat = "conforme" if (s.get("conforme") == 1 or (auto is True and s.get("conforme") is None)) else (
            "ecart" if (s.get("conforme") == 0 or auto is False) else ("fait" if s.get("fait_le") else "a faire"))
        res.append(dict(e, auto=auto, detail=detail, suivi=s, etat=etat))
    return res


# ------------------------------------------------------------------ recevabilite d'une offre recue (rien n'est enregistre)
# (code, libelle, numero dans l'art. 56)
PIECES_OFFRE = [
    ("fiscale", "Attestation de situation fiscale", "2"),
    ("sociale", "Certificat d'affiliation à la sécurité sociale", "3"),
    ("faillite", "Certificat de non-faillite et de non-redressement judiciaire", "4"),
    ("registre", "Extrait du registre de commerce", "5"),
    ("probite", "Déclaration sur l'honneur : ni promesses ni dons", "6"),
    ("ancien_agent", "Déclaration sur l'honneur : pas agent de l'acheteur parti depuis moins de cinq ans", "7"),
    ("autres", "Autres pièces exigées par le cahier des charges", "8"),
]
RESULTATS_OFFRE = {"rejet": "Motif de rejet", "ecart": "Non conforme", "regulariser": "À compléter",
                   "incomplet": "Non renseigné", "ok": "Conforme", "sans_objet": "Sans objet"}
CONCLUSIONS_OFFRE = [
    ("rejet", "danger", "Motif de rejet constaté"),
    ("ecart", "attention", "Offre non conforme sur au moins un point : à apprécier par la commission"),
    ("regulariser", "attention", "Pièces ou signatures à compléter avant décision"),
    ("incomplet", "info", "Contrôle incomplet : des points ne sont pas renseignés"),
]


def _moment(texte):
    """(datetime, heure_saisie) ou (None, False)."""
    t = (texte or "").strip()
    try:
        return datetime.datetime.fromisoformat(t).replace(tzinfo=None), len(t) > 10
    except ValueError:
        return None, False


def _jours(texte):
    t = str(texte or "").strip()
    return int(t) if re.fullmatch(r"[0-9]{1,4}", t) and int(t) > 0 else None


def verifier_offre(p, s):
    """Controle de recevabilite a partir de faits saisis (aucun nom ni montant). s : champs du formulaire."""
    points = []

    def ajoute(point, resultat, detail, article):
        points.append({"point": point, "resultat": resultat, "libelle": RESULTATS_OFFRE[resultat], "detail": detail,
                       "source": "Décret 2014-1039, art. %s" % article})

    arrivee, h_arrivee = _moment(s.get("arrivee"))
    limite, h_limite = _moment(s.get("limite"))
    nom = "Réception dans le délai"
    if not arrivee or not limite:
        ajoute(nom, "incomplet", "Saisissez la date d'arrivée de l'offre et la date limite de réception.", "60")
    elif arrivee.date() == limite.date() and not (h_arrivee and h_limite):
        ajoute(nom, "incomplet", "Arrivée le jour limite : saisissez les deux heures.", "60")
    elif arrivee > limite:
        ajoute(nom, "rejet", "Arrivée le %s, après la limite du %s : l'offre est éliminée. En procédure sur papier, "
               "elle est restituée avec une copie de l'enveloppe." % (
                   arrivee.strftime("%d/%m/%Y à %H:%M"), limite.strftime("%d/%m/%Y à %H:%M")), "60 et 62")
    else:
        ajoute(nom, "ok", "Arrivée dans le délai.", "60")

    etudes = (p.get("nature") or "").startswith("etudes")
    caution = s.get("caution")
    nom = "Cautionnement provisoire"
    if caution == "oui":
        ajoute(nom, "ok", "Joint. Son montant est à comparer avec celui du cahier des charges.", "56 et 57")
    elif caution == "non":
        ajoute(nom, "rejet", "Absent : rejet d'office, sans délai de régularisation." + (
            " Un bureau d'études en est dispensé (art. 57) : choisir alors « Candidat dispensé »." if etudes else ""),
            "56")
    elif caution == "dispense":
        if etudes:
            ajoute(nom, "ok", "Les bureaux d'études sont dispensés.", "57")
        else:
            ajoute(nom, "incomplet", "La dispense de l'art. 57 vise les bureaux d'études et ce marché n'est pas un "
                   "marché d'études : indiquez le texte qui dispense ce candidat.", "57")
    else:
        ajoute(nom, "incomplet", "Indiquez si le cautionnement provisoire est joint.", "56")

    offre, exigee = _jours(s.get("validite_offre")), _jours(s.get("validite_exigee"))
    nom = "Durée de validité de l'offre"
    if exigee and exigee > 120:
        ajoute("Durée prévue par le cahier des charges", "ecart",
               "%d jours : le maximum est de 120 jours." % exigee, "54")
    if not exigee:
        ajoute(nom, "incomplet", "Saisissez la durée prévue par le cahier des charges. S'il ne prévoit rien, "
               "elle est de 60 jours.", "54")
    elif not offre:
        ajoute(nom, "incomplet", "Saisissez la durée indiquée dans l'offre.", "54")
    elif offre < exigee:
        ajoute(nom, "ecart", "%d jours proposés pour %d exigés. Le candidat est lié par son offre du seul fait de sa "
               "soumission ; la réserve sur la durée est à apprécier par la commission." % (offre, exigee), "54")
    else:
        ajoute(nom, "ok", "%d jours proposés pour %d exigés, à compter du lendemain de la date limite." % (
            offre, exigee), "54")

    couverture = s.get("couverture")
    nom = "Couverture de l'objet"
    if couverture == "totale":
        ajoute(nom, "ok", "L'offre couvre tout l'objet, ou des lots entiers.", "63")
    elif couverture == "partielle":
        ajoute(nom, "ecart", "Offre partielle : recevable seulement si le cahier des charges l'autorise. Une offre non "
               "conforme à l'objet du marché est éliminée.", "63")
    else:
        ajoute(nom, "incomplet", "Indiquez si l'offre couvre tout l'objet.", "63")

    signe = s.get("cahier_signe")
    nom = "Cahier des charges signé et paraphé"
    if signe == "oui":
        ajoute(nom, "ok", "Signé et paraphé.", "62")
    elif signe == "non":
        ajoute(nom, "regulariser", "À signer dans le délai accordé, sinon l'offre est restituée.", "62")
    else:
        ajoute(nom, "incomplet", "Indiquez si le cahier des charges est signé et paraphé.", "62")

    for code, nom, numero in PIECES_OFFRE:
        v = s.get("piece_" + code)
        article = "56 (%s)" % numero
        if v == "oui":
            ajoute(nom, "ok", "Jointe.", article)
        elif v == "non":
            ajoute(nom, "regulariser", "Absente ou expirée : la commission d'ouverture peut la demander dans un délai "
                   "fixé ; à défaut, l'offre est éliminée.", article + " et 60")
        elif v == "so":
            ajoute(nom, "sans_objet", "Déclarée sans objet pour cette offre.", article)
        else:
            ajoute(nom, "incomplet", "Non renseignée.", article)

    presents = {x["resultat"] for x in points}
    ton, conclusion = next(((t, c) for r, t, c in CONCLUSIONS_OFFRE if r in presents),
                           ("ok", "Aucun motif de rejet sur les points contrôlés"))
    ordre = ["rejet", "ecart", "regulariser", "incomplet", "ok", "sans_objet"]
    return {"points": sorted(points, key=lambda x: ordre.index(x["resultat"])), "ton": ton, "conclusion": conclusion,
            "non_renseignes": sum(1 for x in points if x["resultat"] == "incomplet")}
