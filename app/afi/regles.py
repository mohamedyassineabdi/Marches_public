"""Referentiel des regles : delais, seuils, organes competents et penalites.

Les valeurs viennent du decret n 2014-1039 (JORT n 22 du 18/03/2014, texte lineaire du corpus),
du cahier des charges de l'AFI et du fichier Excel de suivi. Elles sont semees avec le statut
"non validee" : seul l'administrateur juridique peut les valider. Le calcul est deterministe ;
le modele d'IA ne calcule jamais une echeance.
"""
from . import db

DECRET = "Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014)"
VERSION = ("version initiale (JORT n 22 du 18/03/2014) ; art. 53 par. 1 a 3 remplaces et art. 77 par. 2 ajoute "
           "par le decret 2018-416 (JORT n 38 du 11/05/2018)")

CATEGORIES = {
    "reglementaire": "Delai reglementaire",
    "contractuelle": "Delai contractuel",
    "interne": "Delai interne AFI",
    "indicative": "Parametre d'alerte (indicatif)",
    "imparti": "Delai imparti par une decision",
}

# code, libelle FR, libelle AR, phase, categorie, source, article, declencheur, piece, duree, unite, sens,
# responsable, rappel, commentaire
REGLES = [
    ("PLAN_ANNONCE", "Lancement prevu au plan annuel", "الإعلان عن المنافسة حسب المخطط", "Programmation",
     "indicative", "Plan previsionnel annuel 2026 (fichier AFI)", "", "Mois prevu pour l'annonce", "Plan previsionnel",
     0, "calendaires", "apres", "Service des marches", 15,
     "Ecart entre le mois prevu au plan et l'insertion reelle sur TUNEPS."),
    ("CONV_OUVERTURE", "Convocation de la commission d'ouverture des offres", "دعوة لجنة فتح العروض", "Ouverture",
     "reglementaire", DECRET, "Art. 58", "Date d'ouverture des offres", "Convocation", 3, "ouvrables", "avant",
     "President de la commission d'ouverture", 3,
     "Au moins trois jours ouvrables avant la date d'ouverture ; quorum : majorite des membres dont le president ; "
     "seance tenue le jour de la date limite de reception des offres."),
    ("PUB_AVIS", "Publication de l'avis d'appel a la concurrence", "نشر إعلان طلب المنافسة", "Publicite",
     "reglementaire", DECRET, "Art. 53 (par. 1 a 3 remplaces par le decret 2018-416)",
     "Date limite de reception des offres", "Avis publie (TUNEPS, presse, site des marches publics)", 30,
     "calendaires", "avant", "Service des marches", 5,
     "Trente jours au moins avant la date limite ; quinze jours en cas d'urgence dument justifiee. "
     "Procedure simplifiee : delai raisonnable fixe par l'acheteur (art. 51), aucune valeur uniforme."),
    ("CONV_ACHATS", "Invitation de la commission d'achats specifique (procedure simplifiee)",
     "دعوة لجنة الشراءات الخاصة بالإجراءات المبسطة", "Ouverture", "reglementaire",
     "Cahier des charges AFI (tableau des delais), qui cite l'art. 51", "Art. 51 (a verifier)",
     "Date d'ouverture des offres", "Invitation", 3, "ouvrables", "avant", "President de la commission d'achats", 3,
     "Le cahier des charges cite l'art. 51, mais le texte initial de l'art. 51 (JORT n 22/2014) ne fixe pas ce delai : "
     "il impose seulement la presence de tous les membres (au moins quatre). Le delai de trois jours ouvrables figure a "
     "l'art. 58 pour la commission d'ouverture. Source exacte a confirmer par le referent juridique (manuel AFI ?)."),
    ("SIGN_DELAI", "Signature au plus tot apres l'avis d'attribution", "إمضاء الصفقة بعد نشر إعلان الإسناد",
     "Attribution", "reglementaire", DECRET, "Art. 74 (et 73, 75)", "Publication de l'avis d'attribution (art. 73)",
     "Avis d'attribution publie", 5, "ouvrables", "apres", "Service des marches", 0,
     "Le marche ne peut etre signe qu'apres cinq jours ouvrables a compter de la publication de l'avis d'attribution "
     "(delai de requete, art. 75). Controle : signature anterieure signalee comme anomalie."),
    ("EVAL_RAPPORT", "Etablissement du rapport d'evaluation", "إعداد تقرير تقييم العروض", "Evaluation",
     "interne", "Note de la Direction Generale (non fournie)", "", "Envoi ou transfert du dossier pour evaluation",
     "Bordereau de transmission", 15, "ouvrables", "apres", "Commission d'evaluation", 5,
     "Delai interne : 15 jours ouvrables selon le cahier des charges, calendaires dans le fichier Excel (Q+15). "
     "Ne pas presenter comme delai legal. Au-dela, le fichier Excel indique qu'une autorisation de la DG est requise."),
    ("AVIS_CONTROLE", "Avis de la commission de controle sur le rapport d'evaluation",
     "رأي لجنة مراقبة الصفقات في تقرير التقييم", "Controle", "reglementaire", DECRET, "Art. 72 (et art. 168)",
     "Reception du dossier complet par la commission", "Accuse de reception, constat de completude", 20,
     "calendaires", "apres", "Secretariat de la commission de controle", 5,
     "A compter de la reception d'un dossier complet. Art. 168 : sans avis a l'expiration des 20 jours, "
     "l'avis est repute favorable et l'acheteur public prend une decision ecrite."),
    ("VAL_J60", "Validite des offres : 60 jours", "صلوحية العروض : 60 يوما", "Validite des offres", "indicative",
     "Fichier Excel AFI et cahier des besoins", "", "Lendemain de l'ouverture (pratique du fichier Excel)", "PV d'ouverture",
     60, "calendaires", "apres", "Service des marches", 7, "Jalon intermediaire de suivi (J60)."),
    ("VAL_J90", "Validite des offres : 90 jours", "صلوحية العروض : 90 يوما", "Validite des offres", "indicative",
     "Fichier Excel AFI et cahier des besoins", "", "Lendemain de l'ouverture (pratique du fichier Excel)", "PV d'ouverture",
     90, "calendaires", "apres", "Service des marches", 7, "Jalon intermediaire de suivi (J90)."),
    ("VAL_FIN", "Fin de validite des offres", "انتهاء صلوحية العروض", "Validite des offres", "contractuelle",
     "Dossier d'appel d'offres (duree propre a chaque procedure, 120 jours par defaut)", "",
     "Lendemain de l'ouverture (pratique du fichier Excel)", "Cahier des charges, PV d'ouverture", 120, "calendaires",
     "apres", "Service des marches", 15, "La duree est celle de la procedure (champ 'validite des offres')."),
    ("VAL_RAPPEL45", "Rappel avant fin de validite (J-45)", "تنبيه قبل انتهاء الصلوحية بـ 45 يوما",
     "Validite des offres", "indicative", "Fichier Excel AFI (colonne J120 -45j)", "", "Fin de validite des offres", "",
     45, "calendaires", "avant", "Service des marches", 0, "Seuil d'alerte interne, sans valeur juridique."),
    ("EXEC_FIN", "Fin du delai contractuel d'execution", "انتهاء أجل التنفيذ التعاقدي", "Execution",
     "contractuelle", "Marche, CCAG applicable, ordres de service et avenants", "Art. 83 a 87 (cadre)",
     "Ordre de service de commencement", "Ordre de service", None, "calendaires", "apres",
     "Direction technique", 15, "Delai du marche + avenants + periodes d'arret entre OS d'arret et de reprise."),
    ("RECEPTION_DEF", "Reception definitive (fin du delai de garantie)", "الاستلام النهائي", "Execution",
     "contractuelle", "Marche et CCAG applicable", "", "Reception provisoire", "PV de reception provisoire", 365,
     "calendaires", "apres", "Direction technique", 30, "Delai de garantie a reprendre du marche (365 jours par defaut)."),
    ("CONSTAT_TRAVAUX", "Constatation et acceptation du decompte provisoire (travaux)", "معاينة الكشف الوقتي للأشغال",
     "Paiement", "reglementaire", DECRET, "Art. 101", "Depot du decompte", "Decompte", 8, "calendaires", "apres",
     "Direction technique", 2, "Delai maximum dans les conditions prevues par l'article."),
    ("CONSTAT_FOURN", "Constatation des prestations (fournitures et services)", "معاينة الخدمات والتزويد", "Paiement",
     "reglementaire", DECRET, "Art. 101", "Livraison ou depot de la facture", "Bon de livraison", 15, "calendaires",
     "apres", "Service utilisateur", 3, "Delai maximum a compter de la livraison."),
    ("MOTIFS", "Notification des motifs empechant l'acompte ou le solde", "إعلام صاحب الصفقة بأسباب رفض الخلاص",
     "Paiement", "reglementaire", DECRET, "Art. 102", "Constatation", "Courrier", 15, "calendaires", "apres",
     "Direction financiere", 3, "Uniquement si le paiement est bloque."),
    ("MANDATEMENT", "Mandatement (ordonnancement)", "الإذن بالدفع", "Paiement", "reglementaire", DECRET, "Art. 103",
     "Constatation des droits ou regularisation du dossier", "Ordre de paiement", 30, "calendaires", "apres",
     "Direction financiere", 5, "45 jours dans le cas particulier prevu par le texte."),
    ("PAIEMENT", "Paiement par le comptable", "الدفع من قبل المحاسب", "Paiement", "reglementaire", DECRET, "Art. 103",
     "Reception de l'ordre de paiement", "Ordre de paiement", 15, "calendaires", "apres", "Comptable", 3,
     "Sous reserve de la presentation de toutes les pieces justificatives."),
    ("RD_SOUMISSION", "Soumission du reglement definitif a la commission", "عرض الختم النهائي على لجنة المراقبة",
     "Cloture", "reglementaire", DECRET, "Art. 104", "Reception definitive", "PV de reception definitive", 90,
     "calendaires", "apres", "Service des marches", 15, ""),
    ("RD_EXAMEN", "Examen du reglement definitif par la commission", "دراسة الختم النهائي من قبل اللجنة", "Cloture",
     "reglementaire", DECRET, "Art. 104", "Reception de toutes les pieces et eclaircissements",
     "Constat de completude", 20, "calendaires", "apres", "Commission de controle", 5, ""),
    ("GARANTIE_ECH", "Echeance d'une garantie", "انتهاء صلوحية الضمان", "Garanties", "indicative",
     "Marche, CCAG, arrete du 2023 sur les modeles de cautions", "", "Date d'echeance de la garantie",
     "Acte de caution", 0, "calendaires", "apres", "Direction financiere", 30,
     "Aucune restitution automatique : la mainlevee est une decision humaine."),
    ("CAUTION_DEF_RESTIT", "Restitution du cautionnement definitif (ou opposition motivee avant cette date)",
     "إرجاع الضمان النهائي أو الاعتراض المعلل قبل الأجل", "Garanties", "reglementaire", DECRET, "Art. 108",
     "Reception de la commande, reception definitive ou expiration du delai de garantie (selon le marche)",
     "PV de reception", None, "calendaires", "apres", "Direction financiere", 15,
     "4 mois (sans delai de garantie, ou delai de garantie sans retenue) ; 1 mois si le marche prevoit une retenue de "
     "garantie. Avant l'echeance, l'acheteur peut s'y opposer par lettre motivee ; aucune restitution automatique."),
    ("PIECES_COMPL", "Remise des pieces manquantes demandees aux soumissionnaires", "تقديم الوثائق الناقصة",
     "Ouverture", "imparti", "Decision de la commission d'ouverture (ou d'achats)", "Art. 60",
     "Demande ecrite de la commission", "Lettre de demande de pieces", None, "calendaires", "apres",
     "Commission d'ouverture", 2, "Delai prescrit par la commission ; a defaut de remise, l'offre est eliminee (art. 60)."),
    ("REPONSE_QUESTION", "Reponse a une question d'un soumissionnaire", "الرد على استفسار مشارك", "Publicite",
     "imparti", "Dossier d'appel d'offres (date de reponse fixee)", "", "Reception de la question",
     "Question ecrite", None, "calendaires", "apres", "Service des marches", 2,
     "Date de reponse saisie d'apres les clauses du dossier ; l'application n'impose aucune duree uniforme."),
    ("LEVEE_RESERVES", "Levee des reserves de la commission de controle", "رفع تحفظات لجنة المراقبة", "Controle",
     "imparti", "Avis de la commission de controle (delai imparti)", "", "Notification des reserves",
     "Avis de la commission", None, "calendaires", "apres", "Service des marches", 3,
     "Delai expressement imparti par la commission ; sans delai saisi, aucune echeance n'est calculee."),
]


def semer():
    for (code, lib, lib_ar, phase, cat, source, art, decl, piece, duree, unite, sens, resp, rappel, com) in REGLES:
        db.executer(
            "INSERT OR IGNORE INTO regles(code, libelle, libelle_ar, phase, categorie, source, article, version, "
            "declencheur, piece, duree, unite, sens, responsable, rappel_jours, commentaire, statut, date_effet) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            code, lib, lib_ar, phase, cat, source, art, VERSION if source == DECRET else "", decl, piece, duree,
            unite, sens, resp, rappel, com, "non validee", "2014-03-13" if source == DECRET else "")
    # Le delai interne ne doit pas etre active sans note de la DG validee (annexe 3, test des delais internes).
    db.executer("UPDATE regles SET actif=0 WHERE code='EVAL_RAPPORT' AND valide_par IS NULL "
                "AND NOT EXISTS (SELECT 1 FROM parametres WHERE cle='eval_rapport_semee')")
    db.executer("INSERT OR IGNORE INTO parametres(cle, valeur, libelle) VALUES ('eval_rapport_semee','1','')")
    # Correction verifiee sur le JORT : l'art. 58 exige trois jours OUVRABLES (regle non encore validee seulement).
    db.executer("UPDATE regles SET unite='ouvrables', commentaire=? WHERE code='CONV_OUVERTURE' AND unite='calendaires' "
                "AND valide_par IS NULL", [r for r in REGLES if r[0] == "CONV_OUVERTURE"][0][14])
    db.executer("UPDATE regles SET version=? WHERE source=? AND valide_par IS NULL", VERSION, DECRET)
    r = [r for r in REGLES if r[0] == "CONV_ACHATS"][0]
    db.executer("UPDATE regles SET source=?, article=?, commentaire=? WHERE code='CONV_ACHATS' AND valide_par IS NULL",
                r[5], r[6], r[14])
    semer_seuils()
    for cle, val, lib in [
        ("jours_repos", "5,6", "Jours non ouvrables (0=lundi ... 6=dimanche)"),
        ("escalade_jours", "10", "Jours de depassement avant escalade a la Direction Generale"),
        ("penalite_plafond_pct", "5", "Plafond des penalites de retard (% du montant final HT)"),
        ("tva_defaut_pct", "19", "Taux de TVA par defaut pour convertir HT/TTC (a confirmer par marche)"),
        ("tmm_pct", "", "Taux moyen du marche monetaire publie par la BCT (%, interets moratoires, art. 103)"),
        ("tmm_date", "", "Mois de publication du TMM utilise (AAAA-MM)"),
        ("interets_base_jours", "365", "Base annuelle du calcul des interets moratoires (jours) : convention a confirmer"),
        ("afficher_regles_inactives", "1", "Afficher les echeances des regles inactives, marquees comme telles"),
    ]:
        db.executer("INSERT OR IGNORE INTO parametres(cle, valeur, libelle) VALUES (?,?,?)", cle, val, lib)


NATURES = {
    "travaux": "Travaux",
    "etudes": "Etudes",
    "etudes_tic": "Etudes (informatique et TIC)",
    "fournitures_services": "Fournitures de biens ou services",
    "materiel_informatique": "Materiel et equipements informatiques",
    "logiciels_services_info": "Logiciels et services informatiques",
}

# (type, nature, libelle, minimum, maximum, organe, article)
SEUILS = [
    ("marche_ecrit", "travaux", "Marche obligatoire a partir de", 200000, None, "", "Art. 5"),
    ("marche_ecrit", "informatique", "Marche obligatoire a partir de", 100000, None, "", "Art. 5"),
    ("marche_ecrit", "fournitures_services", "Marche obligatoire a partir de", 100000, None, "", "Art. 5"),
    ("marche_ecrit", "etudes", "Marche obligatoire a partir de", 50000, None, "", "Art. 5"),
    ("simplifiee", "travaux", "Procedure simplifiee", 200000, 500000, "", "Art. 50"),
    ("simplifiee", "informatique", "Procedure simplifiee", 100000, 200000, "", "Art. 50"),
    ("simplifiee", "fournitures_services", "Procedure simplifiee", 100000, 300000, "", "Art. 50"),
    ("simplifiee", "etudes", "Procedure simplifiee", 50000, 100000, "", "Art. 50"),
    ("controle_ep", "travaux", "Commission interne de controle des marches de l'entreprise", None, 10000000,
     "Commission superieure de controle et d'audit des marches au-dela", "Art. 164"),
    ("controle_ep", "fournitures_services", "Commission interne de controle des marches de l'entreprise", None,
     7000000, "Commission superieure de controle et d'audit des marches au-dela", "Art. 164"),
    ("controle_ep", "materiel_informatique", "Commission interne de controle des marches de l'entreprise", None,
     4000000, "Commission superieure de controle et d'audit des marches au-dela", "Art. 164"),
    ("controle_ep", "logiciels_services_info", "Commission interne de controle des marches de l'entreprise", None,
     2000000, "Commission superieure de controle et d'audit des marches au-dela", "Art. 164"),
    ("controle_ep", "etudes", "Commission interne de controle des marches de l'entreprise", None, 300000,
     "Commission superieure de controle et d'audit des marches au-dela", "Art. 164"),
]


def semer_seuils():
    if db.valeur("SELECT COUNT(*) FROM seuils"):
        return
    for t, n, lib, mn, mx, org, art in SEUILS:
        db.executer("INSERT INTO seuils(type, nature, libelle, minimum, maximum, organe, source, article) "
                    "VALUES (?,?,?,?,?,?,?,?)", t, n, lib, mn, mx, org, DECRET, art)


def categorie_art5(nature):
    if nature in ("etudes_tic", "materiel_informatique", "logiciels_services_info"):
        return "informatique"
    return {"travaux": "travaux", "etudes": "etudes"}.get(nature, "fournitures_services")


def categorie_art164(nature):
    if nature in ("etudes", "etudes_tic"):
        return "etudes"
    return nature if nature in ("travaux", "materiel_informatique", "logiciels_services_info") else "fournitures_services"


def deduire_nature(objet):
    """Nature deduite de l'intitule (arabe ou francais), a verifier par l'utilisateur."""
    t = (objet or "").lower()
    if any(m in t for m in ("ordinateur", "informatique", "serveur", "imprimante", "computer", "laptop", "حاسوب", "حواسيب",
                            "حاسوب", "طابعات")) and not any(m in t for m in ("logiciel", "منظوم", "تطوير", "etude", "دراس")):
        return "materiel_informatique"
    if any(m in t for m in ("منظومات", "إعلامي", "اعلامي", "معلوماتي", "logiciel")):
        return "logiciels_services_info" if any(m in t for m in ("منظوم", "logiciel", "تطوير")) else "materiel_informatique"
    # Missions de controle et etudes avant les travaux : "مهمة ... مراقبة أشغال" est une prestation intellectuelle.
    if any(m in t for m in ("دراس", "مراقبة", "مهمة", "etude", "étude", "contrôle", "controle")):
        return "etudes"
    if any(m in t for m in ("أشغال", "اشغال", "انجاز", "إنجاز", "travaux", "تهيئة المقر", "تهيئة")):
        return "travaux"
    return "fournitures_services"


def montant(x):
    return "{:,.3f}".format(x).replace(",", " ").replace(".", ",") + " DT" if x is not None else "non renseigne"


def verifier_seuil(nature, montant_ttc):
    """BF04 : procedure envisageable selon la nature et l'estimation TTC. Renvoie un dict explique."""
    if nature not in NATURES:
        return {"ok": False, "conclusion": "Nature inconnue : choisir parmi %s." % ", ".join(NATURES), "etapes": []}
    if montant_ttc is None:
        return {"ok": False, "conclusion": "Estimation TTC manquante : aucune conclusion possible.", "etapes": []}
    cat = categorie_art5(nature)
    s5 = db.ligne("SELECT * FROM seuils WHERE type='marche_ecrit' AND nature=?", cat)
    s50 = db.ligne("SELECT * FROM seuils WHERE type='simplifiee' AND nature=?", cat)
    etapes = ["Nature : %s (categorie retenue pour les seuils : %s)." % (NATURES[nature], cat),
              "Estimation : %s TTC." % montant(montant_ttc),
              "Seuil du marche ecrit (%s) : %s." % (s5["article"], montant(s5["minimum"])),
              "Fourchette de la procedure simplifiee (%s) : de %s a %s." % (
                  s50["article"], montant(s50["minimum"]), montant(s50["maximum"]))]
    if montant_ttc < s5["minimum"]:
        concl, proc = ("En dessous du seuil du marche ecrit : mise en concurrence par voie de consultation, "
                       "selon des procedures ecrites (art. 5, 2e alinea)."), "consultation"
    elif montant_ttc <= s50["maximum"]:
        concl, proc = ("Dans la fourchette de l'article 50 : la procedure simplifiee est envisageable, avec la "
                       "commission d'achats specifique (art. 51). L'appel d'offres reste possible."), "simplifiee"
    else:
        concl, proc = ("Au-dessus du plafond de l'article 50 : appel d'offres (procedure normale), sauf procedure "
                       "exceptionnelle prevue par le decret."), "appel_offres"
    statut = "non validee" if "non" in (s50["statut"] or "") else s50["statut"]
    return {"ok": True, "procedure": proc, "conclusion": concl, "etapes": etapes,
            "source": "%s, %s et %s" % (DECRET, s5["article"], s50["article"]), "statut": statut,
            "avertissement": "A verifier sur la version consolidee applicable ; ne jamais conclure sur le seul "
                             "intitule du besoin. Interdiction du fractionnement artificiel (art. 6 et suivants)."}


def organes(type_procedure, nature, montant_ttc, entreprise_publique=True):
    """BF05 : organes competents, avec leur fondement. Distinction stricte des commissions."""
    res = []
    if type_procedure == "simplifiee":
        res.append(("Commission d'achats spécifique aux marchés à procédure simplifiée",
                    "Ouverture et évaluation des offres, proposition d'attribution ; avenants et litiges", "Art. 51"))
    elif type_procedure == "consultation":
        res.append(("Structure désignée par l'acheteur public (consultation)",
                    "Procédure écrite hors marchés publics", "Art. 5, 2e alinéa"))
    else:
        res.append(("Commission d'ouverture des offres", "Ouverture des plis et procès-verbal ; pas d'évaluation", "Art. 58 à 60"))
        res.append(("Commission d'évaluation des offres", "Analyse selon la méthodologie annoncée et rapport",
                    "Art. 63 à 71"))
    if type_procedure != "consultation":
        if entreprise_publique:
            cat = categorie_art164(nature)
            s = db.ligne("SELECT * FROM seuils WHERE type='controle_ep' AND nature=?", cat)
            if montant_ttc is None:
                res.append(("Commission de contrôle compétente : selon le montant",
                            "Désignée d'après l'estimation TTC du dossier, puis la moyenne des offres ouvertes pour le rapport "
                            "d'évaluation ; saisissez l'estimation dans la fiche", "Art. 164"))
            elif montant_ttc <= s["maximum"]:
                res.append(("Commission interne de contrôle des marchés de l'AFI",
                            "Avis préalable consultatif (art. 163) ; seuil %s jusqu'à %s" % (
                                cat, montant(s["maximum"])), "Art. 161, 163, 164"))
            else:
                res.append(("Commission supérieure de contrôle et d'audit des marchés",
                            "Avis consultatif pour l'entreprise publique (art. 163) ; montant au-delà de %s" %
                            montant(s["maximum"]), "Art. 163, 164"))
        res.append(("Conseil d'administration",
                    "Approbation ; peut passer outre l'avis par décision spéciale consignée au procès-verbal et approuvée "
                    "expressément par le ministre de tutelle", "Art. 163"))
    return [{"organe": o, "role": r, "fondement": f} for o, r, f in res]


def penalite(montant_base_ht, fraction, jours_retard, plafond_pct=None, montant_final_ht=None):
    """BF14 : penalite = base x jours / fraction, plafonnee. Indicatif, a valider par une personne habilitee."""
    plafond_pct = float(plafond_pct if plafond_pct not in (None, "") else db.parametre("penalite_plafond_pct", 5))
    etapes = []
    if not montant_base_ht or not fraction or jours_retard is None:
        return {"ok": False, "montant": None, "etapes": ["Donnees manquantes : base HT, fraction ou jours de retard."]}
    jours = max(int(jours_retard), 0)
    brut = montant_base_ht * jours / fraction
    assiette_plafond = montant_final_ht or montant_base_ht
    plafond = assiette_plafond * plafond_pct / 100
    retenu = min(brut, plafond)
    etapes.append("Penalite journaliere : %s / %d = %s par jour." % (montant(montant_base_ht), fraction,
                                                                    montant(montant_base_ht / fraction)))
    etapes.append("Retard : %d jour(s) ; montant brut = %s." % (jours, montant(brut)))
    etapes.append("Plafond : %.2f %% de %s = %s%s." % (plafond_pct, montant(assiette_plafond), montant(plafond),
                  "" if montant_final_ht else " (montant final non connu : base utilisee provisoirement)"))
    etapes.append("Penalite retenue : %s%s." % (montant(retenu), " (plafond atteint)" if brut > plafond else ""))
    return {"ok": True, "montant": round(retenu, 3), "brut": round(brut, 3), "plafond": round(plafond, 3),
            "etapes": etapes,
            "source": "Clause du marche et CCAG applicable ; note AFI sur les penalites (taux 1/400 a 1/1000 par "
                      "jour, plafond 5 % du montant final HT) ; circulaire n 16 du 03/06/2015",
            "avertissement": "Calcul indicatif. Les penalites s'appliquent sans mise en demeure ; elles sont "
                             "calculees au fil de l'avancement, portees aux decomptes provisoires sans etre "
                             "deduites, puis deduites au decompte final (circulaire 16/2015). Validation humaine."}
