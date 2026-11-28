"""Projets de documents (BF07) generes a partir des donnees : jamais valides ni signes par l'application."""
import html

from . import calendrier as cal
from . import db, moteur, regles

MENTION = {"fr": "PROJET A VALIDER - document prepare par l'application, sans valeur avant validation et signature "
                 "par les personnes habilitees.",
           "ar": "مشروع للمصادقة - وثيقة أعدّها التطبيق، لا قيمة لها قبل المصادقة والإمضاء من قبل الأشخاص المؤهلين."}

MODELES = {
    "fiche_suivi": ("Fiche de suivi de la procedure", "بطاقة متابعة الإجراء"),
    "pv_ouverture": ("Projet de PV d'ouverture des offres", "مشروع محضر فتح العروض"),
    "pieces_manquantes": ("Lettre de demande de pieces manquantes (art. 60)", "مراسلة لطلب استكمال الوثائق (الفصل 60)"),
    "prorogation_validite": ("Demande de prorogation de la validite des offres", "طلب التمديد في صلوحية العروض"),
    "transmission_commission": ("Bordereau de transmission a la commission de controle", "جدول إرسال إلى لجنة مراقبة الصفقات"),
    "trame_rapport": ("Trame du rapport d'evaluation", "إطار تقرير تقييم العروض"),
    "os_commencement": ("Projet d'ordre de service de commencement", "مشروع إذن إداري بالانطلاق"),
    "avis_appel_offres": ("Projet d'avis d'appel d'offres (art. 53)", "مشروع إعلان طلب عروض (الفصل 53)"),
    "convocation_commission": ("Convocation des membres de la commission (art. 58 ou art. 51)",
                               "استدعاء أعضاء اللجنة (الفصل 58 أو الفصل 51)"),
    "lettre_rejet": ("Information d'un soumissionnaire ecarte sur les motifs du rejet (art. 62)",
                     "إعلام عارض بأسباب رفض عرضه (الفصل 62)"),
    "notification_marche": ("Lettre de notification du marche au titulaire", "مراسلة تبليغ الصفقة إلى صاحبها"),
    "projet_avenant": ("Projet d'avenant (art. 87)", "مشروع ملحق (الفصل 87)"),
    "demande_avis_avenant": ("Demande d'avis prealable sur un projet d'avenant (art. 85 et 87)",
                             "طلب الرأي المسبق حول مشروع ملحق (الفصلان 85 و87)"),
    "pv_reception_provisoire": ("Projet de PV de reception provisoire", "مشروع محضر استلام وقتي"),
    "pv_reception_definitive": ("Projet de PV de reception definitive", "مشروع محضر استلام نهائي"),
    "mise_en_demeure": ("Mise en demeure du titulaire (art. 119)", "التنبيه على صاحب الصفقة (الفصل 119)"),
    "mainlevee_caution": ("Lettre de restitution du cautionnement definitif (art. 108)", "مراسلة إرجاع الضمان النهائي (الفصل 108)"),
}

# Modeles proposes sur la fiche d'un marche (les autres le sont sur la fiche d'une procedure).
MODELES_MARCHE = ("os_commencement", "projet_avenant", "demande_avis_avenant", "pv_reception_provisoire",
                  "pv_reception_definitive", "mise_en_demeure", "mainlevee_caution")


def e(x):
    return html.escape(str(x if x not in (None, "") else "...."))


def generer(type_, procedure_id=None, marche_id=None, langue="ar", soumissionnaire="", pieces=""):
    p = db.ligne("SELECT * FROM procedures WHERE id=?", procedure_id) if procedure_id else None
    m = db.ligne("SELECT * FROM marches WHERE id=?", marche_id) if marche_id else None
    lots = moteur.lots_de(p["id"]) if p else []
    offres = db.lignes("SELECT * FROM offres WHERE procedure_id=? ORDER BY lot_numero, id", p["id"]) if p else []
    ar = langue == "ar"
    titre = MODELES[type_][1 if ar else 0]
    ref = e(p["reference"] if p else (m["reference"] if m else ""))
    objet = e(p["objet"] if p else (m["objet"] if m else ""))
    corps = []
    if type_ == "fiche_suivi" and p:
        st = moteur.STATUTS_PROCEDURE[moteur.statut_procedure(p, lots)]
        corps.append("<table class='doc'>" + "".join("<tr><th>%s</th><td>%s</td></tr>" % (k, e(v)) for k, v in [
            ("Reference", p["reference"]), ("Objet", p["objet"]), ("Nature", regles.NATURES.get(p["nature"], p["nature"])),
            ("Procedure", p["type_procedure"]), ("Statut calcule", st), ("Insertion TUNEPS", cal.fr(p["date_insertion_tuneps"])),
            ("Ouverture", p["date_ouverture"]), ("Envoi evaluation", cal.fr(p["date_envoi_evaluation"])),
            ("Rapport", cal.fr(p["date_rapport_evaluation"])), ("Commission", "%s %s" % (p["num_commission"] or "", cal.fr(p["date_soumission_commission"]))),
            ("Avis", p["avis_commission"]), ("CA", "%s %s %s" % (p["num_ca"] or "", cal.fr(p["date_ca"]), p["avis_ca"] or ""))]) + "</table>")
        corps.append("<h3>Lots</h3><table class='doc'><tr><th>Lot</th><th>Titulaire</th><th>Montant TTC</th><th>Etat</th></tr>" +
                     "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                         l["numero"], e(l["titulaire"]), regles.montant(l["montant_ttc"]),
                         "infructueux" if l["infructueux"] else ("signe" if l["date_signature"] else "")) for l in lots) + "</table>")
        corps.append("<h3>Echeances</h3><table class='doc'><tr><th>Regle</th><th>Source</th><th>Echeance</th><th>Etat</th></tr>" +
                     "".join("<tr><td>%s</td><td>%s %s</td><td>%s</td><td>%s</td></tr>" % (
                         e(x["libelle"]), e(x["source"]), e(x["article"]), cal.fr(x["echeance"]), e(x["etat"]))
                         for x in moteur.echeances_procedure(p, lots=lots)) + "</table>")
    elif type_ == "pv_ouverture" and p:
        lignes = "".join("<tr><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            i, e(o["soumissionnaire"]), e(o["lot_numero"]), e(o["mode_depot"]), regles.montant(o["montant_lu"]),
            e(o["pieces_manquantes"])) for i, o in enumerate(offres, 1)) or "<tr><td colspan=6>....</td></tr>"
        if ar:
            corps.append("<p>إنه في يوم %s على الساعة ....، اجتمعت لجنة %s بمقر الوكالة العقارية الصناعية لفتح العروض "
                         "المتعلقة بطلب العروض عدد %s الخاص بـ: %s.</p>" % (
                             e(cal.fr(p["date_ouverture"])), "الشراءات الخاصة بالإجراءات المبسطة" if p["type_procedure"] == "simplifiee"
                             else "فتح العروض", ref, objet))
            corps.append("<p>الحاضرون: .... (النصاب: ....، حضور الرئيس: ....)</p>")
            corps.append("<table class='doc'><tr><th>ع/ر</th><th>العارض</th><th>القسط</th><th>طريقة الإيداع</th>"
                         "<th>المبلغ المصرح به</th><th>الوثائق الناقصة</th></tr>%s</table>" % lignes)
            corps.append("<p>قررت اللجنة: .... (طلب استكمال الوثائق في أجل تحدده اللجنة طبقا للفصل 60 عند الاقتضاء).</p>")
            corps.append("<p>إمضاءات أعضاء اللجنة: ....</p>")
        else:
            corps.append("<p>Le %s a .... h, la %s s'est reunie au siege de l'AFI pour l'ouverture des offres de l'appel "
                         "d'offres n %s relatif a : %s.</p>" % (e(cal.fr(p["date_ouverture"])),
                                                               "commission d'achats specifique (procedure simplifiee)" if p["type_procedure"] == "simplifiee"
                                                               else "commission d'ouverture des offres", ref, objet))
            corps.append("<p>Presents : .... (quorum : .... ; presence du president : ....)</p>")
            corps.append("<table class='doc'><tr><th>N</th><th>Soumissionnaire</th><th>Lot</th><th>Depot</th>"
                         "<th>Montant lu</th><th>Pieces manquantes</th></tr>%s</table>" % lignes)
            corps.append("<p>Decisions : .... (demande de pieces manquantes dans le delai fixe par la commission, art. 60, le cas echeant).</p>")
            corps.append("<p>Signatures des membres : ....</p>")
    elif type_ == "pieces_manquantes" and p:
        if ar:
            corps.append("<p>إلى السيد(ة) الممثل القانوني لـ: %s</p><p>الموضوع: طلب استكمال وثائق في إطار طلب العروض عدد %s "
                         "(%s).</p><p>وبعد، تبعا لجلسة فتح العروض بتاريخ %s، وطبقا لأحكام الفصل 60 من الأمر عدد 1039 لسنة 2014، "
                         "يرجى موافاتنا بالوثائق التالية: %s، وذلك في أجل أقصاه .... (الأجل تحدده اللجنة).</p>"
                         "<p>والسلام.</p>" % (e(soumissionnaire), ref, objet, e(cal.fr(p["date_ouverture"])), e(pieces)))
        else:
            corps.append("<p>A l'attention du representant legal de : %s</p><p>Objet : demande de pieces manquantes, appel "
                         "d'offres n %s (%s).</p><p>Suite a la seance d'ouverture du %s et conformement a l'article 60 du "
                         "decret n 2014-1039, vous etes invite(e) a fournir les pieces suivantes : %s, dans un delai de .... "
                         "(fixe par la commission).</p>" % (e(soumissionnaire), ref, objet, e(cal.fr(p["date_ouverture"])), e(pieces)))
    elif type_ == "prorogation_validite" and p:
        fin = next((x for x in moteur.echeances_procedure(p, lots=lots) if x["code"] == "VAL_FIN"), None)
        date_fin = cal.fr(fin["echeance"]) if fin else "...."
        if ar:
            corps.append("<p>إلى السادة العارضين في طلب العروض عدد %s (%s)</p><p>الموضوع: طلب التمديد في صلوحية العروض.</p>"
                         "<p>وبعد، تنتهي صلوحية عروضكم بتاريخ %s. نرجو منكم الموافقة كتابيا على التمديد فيها لمدة .... يوما "
                         "مع التمديد في الضمان الوقتي بنفس المدة.</p>" % (ref, objet, date_fin))
        else:
            corps.append("<p>Aux soumissionnaires de l'appel d'offres n %s (%s)</p><p>Objet : prorogation de la validite des "
                         "offres.</p><p>La validite de vos offres expire le %s. Nous vous prions de confirmer par ecrit sa "
                         "prorogation de .... jours, avec prorogation correspondante de la caution provisoire.</p>" % (ref, objet, date_fin))
    elif type_ == "transmission_commission" and p:
        org = regles.organes(p["type_procedure"] or "appel_offres", p["nature"] or "travaux", p["estimation_ttc"])
        controle = next((o for o in org if "controle" in o["organe"].lower()), {"organe": "....", "fondement": ""})
        corps.append("<p>%s : %s (%s)</p>" % ("إلى" if ar else "Destinataire", e(controle["organe"]), e(controle["fondement"])))
        corps.append("<p>%s %s - %s</p>" % ("الموضوع: إحالة تقرير تقييم العروض لطلب العروض عدد" if ar else
                                           "Objet : transmission du rapport d'evaluation de l'appel d'offres n", ref, objet))
        pieces_l = ["Rapport d'evaluation signe", "PV d'ouverture", "Cahier des charges", "Tableaux comparatifs",
                    "Rapport special (art. 169)", "Avis de publication", "Liste des soumissionnaires"]
        corps.append("<table class='doc'><tr><th>%s</th><th>%s</th></tr>%s</table>" % (
            "الوثيقة" if ar else "Piece", "العدد" if ar else "Nombre", "".join("<tr><td>%s</td><td>....</td></tr>" % x for x in pieces_l)))
        corps.append("<p>%s</p>" % ("ملاحظة: يبدأ أجل الـ 20 يوما (الفصل 72) من تاريخ تسلم ملف مكتمل." if ar else
                                    "Note : le delai de 20 jours (art. 72) court a compter de la reception d'un dossier complet."))
    elif type_ == "trame_rapport" and p:
        crit = db.lignes("SELECT * FROM criteres WHERE procedure_id=?", p["id"])
        corps.append("<h3>1. %s</h3><p>%s - %s</p>" % ("موضوع طلب العروض" if ar else "Objet", ref, objet))
        corps.append("<h3>2. %s</h3><ul>%s</ul>" % ("منهجية التقييم المعلنة" if ar else "Methodologie annoncee (cahier des charges)",
                                                  "".join("<li>%s (%s%s)</li>" % (e(c["libelle"]), e(c["type"]),
                                                          ", %s %%" % c["ponderation"] if c["ponderation"] else "") for c in crit)
                                                  or "<li>.... (criteres a reprendre du cahier des charges ; aucun critere ajoute apres la date limite)</li>"))
        corps.append("<h3>3. %s</h3><table class='doc'><tr><th>Soumissionnaire</th><th>Lot</th><th>Montant lu</th>"
                     "<th>Montant corrige</th><th>Ecart</th><th>Observations</th></tr>%s</table>" % (
                         "العروض" if ar else "Offres", "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                             e(o["soumissionnaire"]), o["lot_numero"], regles.montant(o["montant_lu"]), regles.montant(o["montant_corrige"]),
                             regles.montant((o["montant_corrige"] or 0) - (o["montant_lu"] or 0)) if o["montant_corrige"] else "",
                             e(o["observations"])) for o in offres)))
        corps.append("<h3>4. %s</h3><p>....</p><h3>5. %s</h3><p>....</p>" % (
            "الملاحظات والتحفظات" if ar else "Observations et reserves",
            "مقترح اللجنة (يبقى من صلاحيات اللجنة)" if ar else "Proposition de la commission (relevant de la seule commission)"))
    elif type_ == "os_commencement" and m:
        if ar:
            corps.append("<p>إذن إداري عدد .... بالانطلاق في تنفيذ الصفقة عدد %s المتعلقة بـ %s، المبرمة مع %s.</p>"
                         "<p>يؤذن لصاحب الصفقة بالشروع في التنفيذ بداية من تاريخ ....، ومدة التنفيذ %s يوما.</p>" % (
                             ref, objet, e(m["titulaire"]), e(m["delai_jours"])))
        else:
            corps.append("<p>Ordre de service n .... de commencement du marche n %s relatif a %s, conclu avec %s.</p>"
                         "<p>Le titulaire est invite a commencer l'execution a compter du ...., pour un delai de %s jours.</p>" % (
                             ref, objet, e(m["titulaire"]), e(m["delai_jours"])))
    elif type_ in NOUVEAUX and (p or m):
        corps += NOUVEAUX[type_](p, m, lots, ar, ref, objet, soumissionnaire, pieces)
    else:
        corps.append("<p>Donnees insuffisantes pour ce modele.</p>")
    entete = ("<div class='entete'><div>الجمهورية التونسية<br>الوكالة العقارية الصناعية</div>"
              "<div>République Tunisienne<br>Agence Foncière Industrielle</div></div>")
    contenu = "%s<p class='mention'>%s</p><h2>%s</h2>%s<p class='mention'>%s</p>" % (
        entete, MENTION[langue], titre, "\n".join(corps), MENTION[langue])
    return titre, contenu


# ------------------------------------------------------------------ modeles ajoutes (audit des cahiers)
def _ech(p, lots, code):
    x = next((x for x in moteur.echeances_procedure(p, lots=lots) if x["code"] == code), None) if p else None
    return cal.fr(x["echeance"]) if x and x["echeance"] else "...."


def _p(texte):
    return "<p>%s</p>" % texte


def _avis_appel_offres(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not p:
        return [_p("....")]
    jours, lue = moteur.validite_offres(p)
    duree = str(jours) if lue else "...."
    limite = e(p["date_limite_offres"] or p["date_ouverture"])
    caution = regles.montant(p["cautionnement_provisoire"]) if p.get("cautionnement_provisoire") else "...."
    if ar:
        return [_p("تعتزم الوكالة العقارية الصناعية إجراء طلب عروض عدد %s يتعلق بـ: %s." % (ref, objet)),
                _p("يمكن للمشاركين الاطلاع على كراس الشروط وتحميله عبر منظومة الشراء العمومي على الخط TUNEPS."),
                _p("ترسل العروض وجوبا عبر منظومة TUNEPS (الفصل 77 من الأمر عدد 1039 لسنة 2014 كما تم تنقيحه) في أجل "
                   "أقصاه %s، ويعقد فتح العروض في جلسة علنية في نفس اليوم." % limite),
                _p("الضمان الوقتي: %s. يبقى المشاركون ملزمين بعروضهم لمدة %s يوما بداية من اليوم الموالي للتاريخ "
                   "الأقصى لقبول العروض (الفصل 54)." % (caution, duree)),
                _p("ينشر هذا الإعلان قبل ثلاثين (30) يوما على الأقل من التاريخ الأقصى لقبول العروض (الفصل 53)، "
                   "ما لم يقع التقليص في حالة التأكد المبرر.")]
    return [_p("L'Agence Foncière Industrielle lance l'appel d'offres n° %s relatif à : %s." % (ref, objet)),
            _p("Le cahier des charges peut être consulté et téléchargé sur le système des achats publics en ligne TUNEPS."),
            _p("Les offres sont obligatoirement transmises par TUNEPS (art. 77 du décret 2014-1039 modifié) au plus tard le "
               "%s ; l'ouverture des offres a lieu en séance publique le même jour." % limite),
            _p("Cautionnement provisoire : %s. Les soumissionnaires restent engagés par leurs offres pendant %s jours à "
               "compter du lendemain de la date limite de réception des offres (art. 54)." % (caution, duree)),
            _p("L'avis est publié trente (30) jours au moins avant la date limite de réception des offres (art. 53), sauf "
               "réduction en cas d'urgence dûment justifiée.")]


def _convocation(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not p:
        return [_p("....")]
    simplifiee = p["type_procedure"] == "simplifiee"
    limite = _ech(p, lots, "CONV_ACHATS" if simplifiee else "CONV_OUVERTURE")
    seance = e(p["date_ouverture"] or p["date_limite_offres"])
    if ar:
        lajna = "لجنة الشراءات الخاصة بالصفقات وفق الإجراءات المبسطة" if simplifiee else "لجنة فتح العروض"
        return [_p("إلى السادة أعضاء %s" % lajna),
                _p("الموضوع: استدعاء لجلسة فتح العروض المتعلقة بطلب العروض عدد %s (%s)." % (ref, objet)),
                _p("يشرفني دعوتكم لحضور جلسة فتح العروض يوم %s بمقر الوكالة. تنعقد الجلسة في اليوم المحدد كآخر أجل "
                   "لقبول العروض، ولا يصح انعقادها إلا بحضور أغلبية الأعضاء ومن بينهم الرئيس وجوبا." % seance),
                _p("يوجه هذا الاستدعاء قبل ثلاثة أيام عمل على الأقل من تاريخ الجلسة، أي في أجل أقصاه %s (%s)." % (
                    limite, "الفصل 51" if simplifiee else "الفصل 58")),
                _p("رئيس اللجنة: ....")]
    commission = ("commission d'achats spécifique aux marchés à procédure simplifiée" if simplifiee
                  else "commission d'ouverture des offres")
    return [_p("Aux membres de la %s" % commission),
            _p("Objet : convocation à la séance d'ouverture des offres de l'appel d'offres n° %s (%s)." % (ref, objet)),
            _p("Vous êtes invité(e) à la séance d'ouverture des offres du %s au siège de l'AFI. La séance se tient le jour "
               "fixé comme date limite de réception des offres ; la commission ne peut se réunir qu'en présence de la "
               "majorité de ses membres, dont obligatoirement son président." % seance),
            _p("La convocation est adressée au moins trois jours ouvrables avant la séance, soit au plus tard le %s (%s)." % (
                limite, "art. 51, à confirmer par le manuel de procédures" if simplifiee else "art. 58")),
            _p("Le président de la commission : ....")]


def _lettre_rejet(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if ar:
        return [_p("إلى السيد(ة) الممثل القانوني لـ: %s" % e(soumissionnaire)),
                _p("الموضوع: نتيجة طلب العروض عدد %s (%s)." % (ref, objet)),
                _p("وبعد، نعلمكم بأن عرضكم لم يقع قبوله للأسباب التالية: %s (الفصل 62)." % e(pieces)),
                _p("يتم إرجاع الضمان الوقتي أو رفع اليد عنه طبقا لأحكام الفصل 76."),
                _p("والسلام.")]
    return [_p("À l'attention du représentant légal de : %s" % e(soumissionnaire)),
            _p("Objet : résultat de l'appel d'offres n° %s (%s)." % (ref, objet)),
            _p("Nous vous informons que votre offre n'a pas été retenue pour les motifs suivants : %s "
               "(information écrite des motifs du rejet, art. 62)." % e(pieces)),
            _p("Votre cautionnement provisoire vous sera restitué, ou la caution qui le remplace libérée, conformément à "
               "l'article 76."),
            _p("Veuillez agréer nos salutations distinguées.")]


def _notification(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    titulaire = e(m["titulaire"] if m else next((l["titulaire"] for l in lots if l["titulaire"]), ""))
    montant = regles.montant(m["montant_ttc"]) if m and m["montant_ttc"] else "...."
    if ar:
        return [_p("إلى السيد(ة) الممثل القانوني لـ: %s" % titulaire),
                _p("الموضوع: تبليغ الصفقة عدد %s المتعلقة بـ %s." % (ref, objet)),
                _p("وبعد، يشرفني أن أبلغكم نسخة من الصفقة المشار إليها بعد إمضائها، بمبلغ جملي قدره %s باعتبار الأداءات." % montant),
                _p("يتعين عليكم تقديم الضمان النهائي في الأجل المنصوص عليه بكراس الشروط. ويحدد تاريخ الانطلاق في التنفيذ "
                   "بإذن إداري مستقل."),
                _p("والسلام.")]
    return [_p("À l'attention du représentant légal de : %s" % titulaire),
            _p("Objet : notification du marché n° %s relatif à %s." % (ref, objet)),
            _p("Nous vous notifions le marché cité en objet, signé, pour un montant total de %s TTC." % montant),
            _p("Le cautionnement définitif doit être constitué dans le délai prévu par le cahier des charges. La date de "
               "commencement de l'exécution sera fixée par un ordre de service distinct."),
            _p("Veuillez agréer nos salutations distinguées.")]


def _variation(m):
    from . import execution
    return execution.variations_masse(m)


def _projet_avenant(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not m:
        return [_p("....")]
    v = _variation(m)
    taux = "%s %%" % v["taux_avenants"] if v.get("taux_avenants") is not None else "...."
    if ar:
        return [_p("ملحق عدد .... للصفقة عدد %s المتعلقة بـ %s المبرمة مع %s." % (ref, objet, e(m["titulaire"]))),
                _p("الفصل الأول - موضوع الملحق: ...."),
                _p("الفصل الثاني - الأثر المالي: .... (نسبة التغيير المتراكمة الحالية في حجم الصفقة: %s)." % taux),
                _p("الفصل الثالث - الأثر على الآجال: ...."),
                _p("الفصل الرابع - تبقى بقية أحكام الصفقة غير المخالفة لهذا الملحق سارية المفعول."),
                _p("يعرض هذا الملحق على لجنة مراقبة الصفقات المختصة قبل إمضائه (الفصلان 85 و87)."),
                _p("عن الوكالة العقارية الصناعية: ....      عن صاحب الصفقة: ....")]
    return [_p("Avenant n° .... au marché n° %s relatif à %s, conclu avec %s." % (ref, objet, e(m["titulaire"]))),
            _p("Article 1 - Objet de l'avenant : ...."),
            _p("Article 2 - Incidence financière : .... (variation cumulée actuelle dans la masse : %s)." % taux),
            _p("Article 3 - Incidence sur les délais : ...."),
            _p("Article 4 - Les autres clauses du marché non contraires au présent avenant demeurent applicables."),
            _p("Le présent avenant est soumis à la commission de contrôle des marchés compétente avant sa signature "
               "(art. 85 et 87)."),
            _p("Pour l'AFI : ....      Pour le titulaire : ....")]


def _demande_avis_avenant(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not m:
        return [_p("....")]
    v = _variation(m)
    taux = "%s %%" % v["taux_avenants"] if v.get("taux_avenants") is not None else "...."
    limite = v.get("limite", 20)
    pieces_l = ["Projet d'avenant", "Note de présentation et justification", "Marché initial et avenants antérieurs",
                "Situation financière et avancement", "Accord du titulaire"]
    if ar:
        return [_p("إلى السيد رئيس لجنة مراقبة الصفقات المختصة"),
                _p("الموضوع: طلب رأي مسبق حول مشروع ملحق للصفقة عدد %s (%s)." % (ref, objet)),
                _p("نسبة التغيير المتراكمة في حجم الصفقة: %s (الحد: %s %%، الفصل 84)." % (taux, limite)),
                "<table class='doc'><tr><th>الوثيقة</th><th>العدد</th></tr>%s</table>" % "".join(
                    "<tr><td>%s</td><td>....</td></tr>" % x for x in pieces_l)]
    return [_p("À Monsieur le Président de la commission de contrôle des marchés compétente"),
            _p("Objet : demande d'avis préalable sur un projet d'avenant au marché n° %s (%s)." % (ref, objet)),
            _p("Variation cumulée dans la masse : %s (limite : %s %%, art. 84). Toute variation au-delà de 20 %% ou tout "
               "changement dans la nature des prestations requiert l'avis préalable de la commission (art. 85)." % (
                   taux, limite)),
            "<table class='doc'><tr><th>Pièce</th><th>Nombre</th></tr>%s</table>" % "".join(
                "<tr><td>%s</td><td>....</td></tr>" % x for x in pieces_l)]


def _pv_reception(definitive):
    def generer_pv(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
        if not m:
            return [_p("....")]
        if ar:
            nature = "النهائي" if definitive else "الوقتي"
            return [_p("محضر الاستلام %s للصفقة عدد %s المتعلقة بـ %s المبرمة مع %s." % (
                        nature, ref, objet, e(m["titulaire"]))),
                    _p("إنه في يوم .... اجتمعت لجنة الاستلام المتركبة من: .... بحضور ممثل صاحب الصفقة ...."),
                    _p("بعد المعاينة الميدانية، تم التصريح بالاستلام %s %s." % (
                        nature, "دون تحفظ" if definitive else "مع أو دون تحفظات (تذكر التحفظات وأجل رفعها): ....")),
                    _p("ينطلق من تاريخ هذا المحضر %s." % (
                        "أجل عرض الختم النهائي على لجنة المراقبة (90 يوما، الفصل 104)" if definitive
                        else "أجل الضمان المنصوص عليه بالصفقة")),
                    _p("الإمضاءات: ....")]
        nature = "définitive" if definitive else "provisoire"
        return [_p("Procès-verbal de réception %s du marché n° %s relatif à %s, conclu avec %s." % (
                    nature, ref, objet, e(m["titulaire"]))),
                _p("Le ...., la commission de réception composée de : .... s'est réunie en présence du représentant du "
                   "titulaire ...."),
                _p("Après constatation sur place, la réception %s est prononcée %s." % (
                    nature, "sans réserve" if definitive
                    else "avec ou sans réserves (préciser les réserves et le délai de levée) : ....")),
                _p("Cette date fait courir %s." % (
                    "le délai de 90 jours de soumission du règlement définitif à la commission de contrôle (art. 104)"
                    if definitive else "le délai de garantie prévu au marché")),
                _p("Signatures : ....")]
    return generer_pv


def _mise_en_demeure(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not m:
        return [_p("....")]
    if ar:
        return [_p("إلى السيد(ة) الممثل القانوني لـ: %s - بالبريد مضمون الوصول" % e(m["titulaire"])),
                _p("الموضوع: تنبيه في إطار الصفقة عدد %s (%s)." % (ref, objet)),
                _p("وبعد، تبين أنكم لم تفوا بالتزاماتكم التالية: %s." % e(pieces)),
                _p("وعليه، ننبه عليكم بضرورة تدارك ذلك في أجل .... يوما، لا يقل عن عشرة أيام من تاريخ تبليغ هذا التنبيه "
                   "(الفصل 119)، وإلا فإنه يمكن للوكالة فسخ الصفقة أو إنجاز الخدمات على حسابكم طبقا للتراتيب الجاري بها العمل."),
                _p("والسلام.")]
    return [_p("À l'attention du représentant légal de : %s - par lettre recommandée" % e(m["titulaire"])),
            _p("Objet : mise en demeure, marché n° %s (%s)." % (ref, objet)),
            _p("Il a été constaté que vous n'avez pas rempli les obligations suivantes : %s." % e(pieces)),
            _p("Vous êtes mis en demeure d'y satisfaire dans un délai de .... jours, qui ne peut être inférieur à dix jours "
               "à compter de la notification de la présente (art. 119). Passé ce délai, l'AFI pourra résilier le marché ou "
               "faire exécuter les prestations à vos frais, conformément à la réglementation en vigueur."),
            _p("Veuillez agréer nos salutations distinguées.")]


def _mainlevee(p, m, lots, ar, ref, objet, soumissionnaire, pieces):
    if not m:
        return [_p("....")]
    from . import execution
    rc = execution.restitution_caution(m)
    date = cal.fr(rc["echeance"]) if rc else "...."
    g = db.ligne("SELECT * FROM garanties WHERE marche_id=? AND type LIKE 'definitive%' ORDER BY id", m["id"]) or {}
    if ar:
        return [_p("إلى: %s (الهيكل الضامن) وإلى صاحب الصفقة %s" % (e(g.get("banque")), e(m["titulaire"]))),
                _p("الموضوع: إرجاع الضمان النهائي عدد %s للصفقة عدد %s." % (e(g.get("reference")), ref)),
                _p("وبعد، باعتبار وفاء صاحب الصفقة بجميع التزاماته وانقضاء الأجل المنصوص عليه بالفصل 108 بتاريخ %s، "
                   "نعلمكم برفع اليد عن الضمان النهائي بمبلغ %s." % (date, regles.montant(g.get("montant")))),
                _p("قرار بشري: يمضيه الشخص المؤهل بعد التثبت من عدم وجود أي التزام عالق.")]
    return [_p("À : %s (organisme garant) et au titulaire %s" % (e(g.get("banque")), e(m["titulaire"]))),
            _p("Objet : restitution du cautionnement définitif n° %s, marché n° %s." % (e(g.get("reference")), ref)),
            _p("Le titulaire s'étant acquitté de toutes ses obligations et le délai prévu à l'article 108 étant expiré le "
               "%s, mainlevée est donnée du cautionnement définitif d'un montant de %s." % (
                   date, regles.montant(g.get("montant")))),
            _p("Décision humaine : à signer par la personne habilitée après vérification qu'aucune obligation n'est en "
               "suspens.")]


NOUVEAUX = {
    "avis_appel_offres": _avis_appel_offres, "convocation_commission": _convocation, "lettre_rejet": _lettre_rejet,
    "notification_marche": _notification, "projet_avenant": _projet_avenant,
    "demande_avis_avenant": _demande_avis_avenant, "pv_reception_provisoire": _pv_reception(False),
    "pv_reception_definitive": _pv_reception(True), "mise_en_demeure": _mise_en_demeure, "mainlevee_caution": _mainlevee,
}
