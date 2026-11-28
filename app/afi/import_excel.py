"""Import repetable des fichiers Excel de l'AFI (suivi des appels d'offres, plan previsionnel) avec rapport d'anomalies.

Regle de reprise : une valeur presente dans Excel remplace la valeur en base ; une valeur absente d'Excel
ne supprime jamais une saisie faite dans l'application. Chaque modification est journalisee.
"""
import datetime
import difflib
import hashlib
import pathlib
import re
import unicodedata
import warnings

import openpyxl

from . import config, db, regles

warnings.filterwarnings("ignore", module="openpyxl")

MOIS = {"جانفي": 1, "حانفي": 1, "فيفري": 2, "مارس": 3, "أفريل": 4, "افريل": 4, "ماي": 5, "جوان": 6,
        "جويلية": 7, "أوت": 8, "اوت": 8, "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12}
ORDINAUX = {"الأول": 1, "الاول": 1, "الثاني": 2, "اثاني": 2, "الثالث": 3, "الرابع": 4, "الخامس": 5}
TYPES = {"عادية": "appel_offres", "عادي": "appel_offres", "وفق الإجراءات المبسطة": "simplifiee",
         "إجراءات مبسطة": "simplifiee", "إطارية": "appel_offres"}


def normaliser(t):
    t = unicodedata.normalize("NFKC", str(t or ""))
    t = re.sub("[ً-ٟـ]", "", t)
    t = re.sub("[أإآ]", "ا", t).replace("ى", "ي").replace("ة", "ه")
    t = re.sub(r"[^\w\s]", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()


class Rapport:
    def __init__(self, import_id, fichier):
        self.import_id, self.fichier, self.n = import_id, fichier, 0

    def __call__(self, feuille, ligne, colonne, gravite, message, valeur=""):
        self.n += 1
        db.executer("INSERT INTO anomalies(import_id, fichier, feuille, ligne, colonne, gravite, message, valeur) "
                    "VALUES (?,?,?,?,?,?,?,?)", self.import_id, self.fichier, feuille, ligne, colonne, gravite,
                    message, str(valeur)[:300])


def lettre(col):
    return openpyxl.utils.get_column_letter(col)


def en_date(v, rapport=None, feuille="", ligne=0, col=0, libelle=""):
    """Date ISO (avec heure si presente) ; signale les formats douteux."""
    if v in (None, "", "/") or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if rapport:
            rapport(feuille, ligne, lettre(col), "attention", "%s : nombre au lieu d'une date (valeur figee, "
                    "probablement =AUJOURDHUI() ou un calcul)" % libelle, v)
        return None
    if isinstance(v, datetime.datetime):
        if v.year < 1950:
            if rapport:
                rapport(feuille, ligne, lettre(col), "attention", "%s : date de 1900, artefact d'une formule "
                        "calculee sur une cellule vide" % libelle, v)
            return None
        return v.strftime("%Y-%m-%dT%H:%M") if (v.hour or v.minute) else v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    t = re.sub(r"\s+", " ", str(v)).strip()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})(?: (\d{1,2}):(\d{2}))?$", t)
    if m:
        j, mo, a = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            d = datetime.datetime(a, mo, j, int(m.group(4) or 0), int(m.group(5) or 0))
        except ValueError:
            d = None
        if d:
            if rapport:
                rapport(feuille, ligne, lettre(col), "info", "%s : date saisie comme texte (non exploitable par les "
                        "formules Excel)" % libelle, v)
            return d.strftime("%Y-%m-%dT%H:%M") if m.group(4) else d.date().isoformat()
    m = re.match(r"(\d{4})/(\d{2})/(\d{2})", t)
    if m:
        return "%s-%s-%s" % m.groups()
    if rapport:
        rapport(feuille, ligne, lettre(col), "erreur", "%s : valeur non reconnue comme date" % libelle, v)
    return None


def en_nombre(v):
    if v in (None, "", "/"):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).strip().replace(" ", "").replace(" ", "")
    if re.fullmatch(r"-?\d+(,\d+)?", t):
        return float(t.replace(",", "."))
    if re.fullmatch(r"-?\d+(\.\d+)?", t):
        return float(t)
    return None


def mois(v):
    """'فيفري 2026' -> '2026-02' ; renvoie (valeur, remarque)."""
    t = normaliser(v)
    ann = re.findall(r"(20\d\d)", t)
    noms = {normaliser(nom): n for nom, n in MOIS.items()}
    trouves = []
    for mot in t.split():
        if mot in noms:
            trouves.append(noms[mot])
        elif mot.startswith("و") and mot[1:] in noms:
            trouves.append(noms[mot[1:]])
    if not ann or not trouves:
        return None, "mois non reconnu"
    return "%s-%02d" % (ann[-1], trouves[0]), ("plusieurs mois indiques, le premier est retenu"
                                               if len(set(trouves)) > 1 else "")


def projet_de(objet):
    t = str(objet or "")
    m = re.search(r"(?:المنطقة|المنطقه|بالمنطقة|بالمناطق|المناطق)\s+(?:المنطقة\s+)?الصناعية\s+(?:ب|ب\s)?(.+)", t)
    if not m:
        return None
    nom = re.split(r"\s+من ولاية|\s*\(|\s+قسط|\s+القسط|\s+بعنوان|\s+و\s+تركيز|\s+وتركيز", m.group(1))[0]
    nom = re.sub(r"^(ب|بال)", "", nom.strip()).strip(" .")
    return nom[:60] or None


def projet_id(objet):
    nom = projet_de(objet)
    if not nom:
        return None
    pid = db.valeur("SELECT id FROM projets WHERE nom=?", nom)
    return pid or db.executer("INSERT INTO projets(nom) VALUES (?)", nom)


def references_externes(chemin, rapport):
    """Signale les formules qui pointent vers des feuilles absentes ou d'autres classeurs."""
    wb = openpyxl.load_workbook(chemin, data_only=False)
    noms = set(wb.sheetnames)
    vus = set()
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    for ext in re.findall(r"\[(\d+)\]", c.value):
                        cle = ("ext", ext)
                        if cle not in vus:
                            vus.add(cle)
                            rapport(ws.title, c.row, c.column_letter, "erreur",
                                    "Formule liee a un autre classeur (lien externe %s), absent du dossier" % ext,
                                    c.value[:120])
                    for nom in re.findall(r"'([^']+)'!|(?<![\w'])([^\W\d][\w ]*)!", c.value):
                        nom = nom[0] or nom[1]
                        if nom and nom not in noms and ("feuille", nom) not in vus:
                            vus.add(("feuille", nom))
                            rapport(ws.title, c.row, c.column_letter, "erreur",
                                    "Formule renvoyant a une feuille absente : %s" % nom, c.value[:120])
    # Boutons et formes avec liens (dessins) : feuilles absentes ou dossiers externes
    import urllib.parse
    import zipfile
    z = zipfile.ZipFile(chemin)
    for n in z.namelist():
        if n.startswith("xl/drawings/_rels/"):
            t = z.read(n).decode("utf-8", "replace")
            for cible, externe in re.findall(r'Target="([^"]+)"(\s+TargetMode="External")?', t):
                cible = urllib.parse.unquote(cible)
                if externe:
                    if ("lien", cible) not in vus:
                        vus.add(("lien", cible))
                        rapport("(boutons)", 0, "", "erreur", "Bouton renvoyant a un dossier ou fichier externe "
                                "absent : %s" % cible, cible)
                elif cible.startswith("#"):
                    feuille = cible[1:].split("!")[0].strip("'")
                    if feuille not in noms and ("bouton", feuille) not in vus:
                        vus.add(("bouton", feuille))
                        rapport("(boutons)", 0, "", "erreur", "Bouton renvoyant a une feuille absente : %s" % feuille,
                                cible)
    return wb


def debut_import(chemin, utilisateur):
    chemin = pathlib.Path(chemin)
    empreinte = hashlib.sha256(chemin.read_bytes()).hexdigest()
    i = db.executer("INSERT INTO imports(date, utilisateur, fichier, sha256, resume) VALUES (?,?,?,?,?)",
                    db.maintenant(), utilisateur, chemin.name, empreinte, "")
    return i, Rapport(i, chemin.name)


# --------------------------------------------------------------- plan previsionnel

def importer_plan(chemin, utilisateur="import", annee=2026):
    import_id, rapport = debut_import(chemin, utilisateur)
    wb = openpyxl.load_workbook(chemin, data_only=True)
    resume = {}
    feuilles = [("طلبات العروض", "AO", 16), ("الإستشارات", "consultation", 14)]
    for nom, type_, derniere in feuilles:
        if nom not in wb.sheetnames:
            rapport(nom, 0, "", "erreur", "Feuille attendue absente")
            continue
        ws = wb[nom]
        n, total = 0, 0.0
        for r in range(9, ws.max_row + 1):
            v = [ws.cell(r, c).value for c in range(1, derniere + 1)]
            if isinstance(v[0], str) and "الكلفة" in v[0]:
                declare = en_nombre(v[2])
                if declare is not None and abs(declare - total) > 0.5:
                    rapport(nom, r, "C", "erreur", "Total declare (%s kDT) different de la somme des lignes (%s kDT)"
                            % (declare, total), declare)
                else:
                    rapport(nom, r, "C", "info", "Total declare conforme a la somme des lignes : %s kDT" % declare)
                break
            if not isinstance(v[0], (int, float)) or not v[1]:
                continue
            numero = int(v[0])
            est = en_nombre(v[2])
            total += est or 0
            if type_ == "AO":
                mode, proc, fin = v[4], v[5], v[6]
                dates = v[7:16]
            else:
                mode, proc, fin = "استشارة", "consultation", v[4]
                dates = v[5:14]
            d = {"annee": annee, "type": type_, "numero": numero, "objet": str(v[1]).strip(), "estimation_kdt": est,
                 "delai_jours": en_nombre(v[3]), "mode": str(mode or "").strip(), "procedure": str(proc or "").strip(),
                 "financement": str(fin or "").strip(), "source": "%s / %s / ligne %d" % (pathlib.Path(chemin).name, nom, r)}
            # Pour les consultations, les colonnes 5 et 6 sont la transmission au PDG et son avis.
            champs = ["d_cahier", "d_annonce", "d_ouverture", "d_commission_achats", "d_transmission_cm",
                      "d_reponse_cm", "d_publication", "d_notification", "d_demarrage"]
            precedent = None
            for champ, brut, col in zip(champs, dates, range(8 if type_ == "AO" else 6, 30)):
                val, remarque = mois(brut) if brut else (None, "")
                if brut and not val:
                    rapport(nom, r, lettre(col), "erreur", "Date prevue non reconnue", brut)
                if remarque and val:
                    rapport(nom, r, lettre(col), "attention", "Date prevue : %s" % remarque, brut)
                if val and precedent and val < precedent:
                    rapport(nom, r, lettre(col), "erreur", "Chronologie incoherente : %s (%s) avant l'etape "
                            "precedente (%s)" % (champ, val, precedent), brut)
                if val and val[:4] == str(annee + 1) and champ in ("d_publication", "d_notification") and \
                        dates[-1] and (mois(dates[-1])[0] or "9999") < val:
                    pass
                d[champ] = val
                precedent = val or precedent
            if type_ == "AO" and d["mode"] and "طلب عروض" not in d["mode"]:
                rapport(nom, r, "E", "attention", "Colonne 'mode de passation' : '%s' semble etre une source de "
                        "financement (decalage de colonne ?)" % d["mode"], d["mode"])
            if est is not None:
                nature = regles.deduire_nature(d["objet"])
                verif = regles.verifier_seuil(nature, est * 1000)
                prevu = "simplifiee" if "مبسط" in d["procedure"] else ("consultation" if type_ == "consultation"
                                                                       else "appel_offres")
                if verif["ok"] and verif["procedure"] != prevu and not (prevu == "appel_offres" and
                                                                       verif["procedure"] == "simplifiee"):
                    rapport(nom, r, "F", "attention", "Procedure prevue (%s) differente de la procedure indiquee par "
                            "les seuils pour une estimation de %s kDT, nature deduite '%s' (%s). Hypothese : "
                            "estimation TTC." % (prevu, est, nature, verif["procedure"]), d["procedure"])
            d["projet_id"] = projet_id(d["objet"])
            existant = db.ligne("SELECT id FROM plan_lignes WHERE annee=? AND type=? AND numero=?", annee, type_, numero)
            if existant:
                db.modifier("plan_lignes", existant["id"], d, utilisateur)
            else:
                db.inserer("plan_lignes", d, utilisateur)
            n += 1
        resume[type_] = {"lignes": n, "total_kdt": round(total, 3)}
    db.executer("UPDATE imports SET resume=? WHERE id=?", str(resume), import_id)
    db.journaliser(utilisateur, "import", "plan", import_id, resume=resume, anomalies=rapport.n)
    return {"import_id": import_id, "resume": resume, "anomalies": rapport.n}


# --------------------------------------------------------------- suivi des appels d'offres

def lire_reference(texte):
    """'01/2025' -> (1, 2025, None) ; 'القسط 1 04/2026' -> (4, 2026, 1) ; '11/2026 القسط الثاني' -> (11, 2026, 2)."""
    t = str(texte or "").strip()
    m = re.search(r"(\d{1,2})\s*/\s*(20\d\d)", t)
    if not m:
        return None, None, None
    lot = None
    if "قسط" in t:
        chiffre = re.search(r"القسط\s+(\d+)", t)
        if chiffre:
            lot = int(chiffre.group(1))
        else:
            lot = next((n for mot, n in ORDINAUX.items() if mot in t), None)
    return int(m.group(1)), int(m.group(2)), lot


COLS = {  # colonne Excel -> champ (feuille آجال الصفقات)
    12: "date_plan", 14: "date_insertion_tuneps", 15: "date_ouverture", 17: "date_envoi_evaluation",
    19: "date_rapport_evaluation",
}
LIBELLES = {12: "Date d'insertion au plan", 14: "Insertion TUNEPS", 15: "Ouverture", 17: "Envoi pour evaluation",
            19: "Reception du rapport", 28: "Soumission commission", 32: "Date CA", 34: "Signature PDG",
            35: "Enregistrement"}


def importer_suivi(chemin, utilisateur="import"):
    import_id, rapport = debut_import(chemin, utilisateur)
    references_externes(chemin, rapport)
    wb = openpyxl.load_workbook(chemin, data_only=True)
    nom = "آجال الصفقات"
    ws = wb[nom]
    parent, n_proc, n_lots, vus = None, 0, 0, set()
    for r in range(8, ws.max_row + 1):
        v = {c: ws.cell(r, c).value for c in range(1, 41)}
        if isinstance(v[4], str) and "عدد طلبات" in v[4]:
            break
        for c, x in v.items():
            if isinstance(x, str) and x.strip().startswith("#") and x.strip().endswith("!"):
                rapport(nom, r, lettre(c), "erreur", "Erreur de formule Excel %s (colonne %s)" % (
                    x.strip(), "J120 / jours restants" if c == 5 else lettre(c)), x)
        ref = v[3]
        numero, annee, lot = lire_reference(ref)
        if v[2] in (None, "") and not ref:
            continue
        if v[2] not in (None, "") and (lot in (None, 1)):
            # Nouvelle procedure
            objet = str(v[4] or "").strip()
            if not objet:
                rapport(nom, r, "D", "erreur", "Ligne numerotee sans objet", v[2])
                continue
            type_brut = str(v[6] or "").strip()
            d = {"reference": ("%02d/%d" % (numero, annee)) if numero else None, "numero": numero, "annee": annee,
                 "objet": objet, "type_procedure": TYPES.get(type_brut, ""), "forme": "cadre" if "إطار" in type_brut else "",
                 "delai_execution_jours": en_nombre(v[7]), "nature": regles.deduire_nature(objet),
                 "progression": " ".join(str(v[c]).replace("\n", " ") for c in (8, 9, 10) if v[c]).strip(),
                 "source": "%s / ligne %d" % (pathlib.Path(chemin).name, r), "projet_id": projet_id(objet)}
            if type_brut and type_brut not in TYPES:
                rapport(nom, r, "F", "attention", "Nature d'appel d'offres non reconnue", type_brut)
            if not numero:
                rapport(nom, r, "C", "attention", "Appel d'offres sans reference (procedure non lancee ?)", v[2])
            if isinstance(v[12], str) and "غير مبرمج" in v[12]:
                d["non_programme"] = 1
                rapport(nom, r, "L", "info", "Procedure signalee comme non programmee au plan", v[12])
                v[12] = None
            for c, champ in COLS.items():
                d[champ] = en_date(v[c], rapport, nom, r, c, LIBELLES[c])
            d["date_soumission_commission"] = en_date(v[28], rapport, nom, r, 28, LIBELLES[28])
            d["num_commission"] = str(v[27] or "").strip() or None
            d["avis_commission"] = str(v[29] or "").strip() or None
            d["num_ca"] = str(v[31] or "").strip() or None
            d["date_ca"] = en_date(v[32], rapport, nom, r, 32, LIBELLES[32])
            d["avis_ca"] = str(v[33] or "").strip() or None
            if d["date_ouverture"]:
                d["date_limite_offres"] = d["date_ouverture"]
            if isinstance(v[20], (int, float)) and v[20] > 40000:
                rapport(nom, r, "T", "attention", "Duree de depouillement egale a un numero de date Excel (%s) : "
                        "calcul fige ou cellule de depart vide" % v[20], v[20])
            if d["avis_commission"] and not d["date_soumission_commission"]:
                rapport(nom, r, "AC", "attention", "Avis de commission sans date de soumission", d["avis_commission"])
            if d["avis_ca"] and not v[34]:
                rapport(nom, r, "AH", "info", "Approbation du CA enregistree mais date de signature PDG vide", "")
            cle = d["reference"] or ("sans-ref:" + normaliser(objet)[:80])
            if cle in vus:
                rapport(nom, r, "C", "erreur", "Reference en double dans le fichier", cle)
            vus.add(cle)
            existant = db.ligne("SELECT id FROM procedures WHERE reference=?", d["reference"]) if d["reference"] else \
                db.ligne("SELECT id FROM procedures WHERE reference IS NULL AND source LIKE ? AND objet=?",
                         "%" + pathlib.Path(chemin).name + "%", objet)
            garde = {k: x for k, x in d.items() if x not in (None, "")}
            if existant:
                pid = existant["id"]
                db.modifier("procedures", pid, dict(garde, modifie_le=db.maintenant()), utilisateur)
            else:
                pid = db.inserer("procedures", garde, utilisateur)
                n_proc += 1
            parent = {"id": pid, "numero": numero, "annee": annee}
            if lot:
                lot_no = lot
            else:
                lot_no = 1
            _lot(pid, lot_no, v, rapport, nom, r, utilisateur, chemin)
            n_lots += 1
        elif lot and parent:
            if numero and parent["numero"] and numero != parent["numero"]:
                rapport(nom, r, "C", "attention", "Lot rattache a une reference differente de la ligne precedente", ref)
            _lot(parent["id"], lot, v, rapport, nom, r, utilisateur, chemin)
            n_lots += 1
        else:
            rapport(nom, r, "C", "attention", "Ligne non interpretee (ni procedure, ni lot)", ref or v[2])
    controler_synthese(ws, rapport, nom)
    rapport(nom, 0, "R", "info", "Le fichier calcule les 15 jours de depouillement en jours calendaires (Q+15) ; le "
            "cahier des charges parle de 15 jours ouvrables (delai interne a confirmer par la note de la DG).")
    resume = {"procedures_nouvelles": n_proc, "lots": n_lots}
    db.executer("UPDATE imports SET resume=? WHERE id=?", str(resume), import_id)
    db.journaliser(utilisateur, "import", "suivi", import_id, resume=resume, anomalies=rapport.n)
    return {"import_id": import_id, "resume": resume, "anomalies": rapport.n}


def _lot(pid, numero, v, rapport, feuille, r, utilisateur, chemin):
    titulaire = str(v[30] or "").strip()
    montant_brut = v[36]
    infructueux = 1 if ("مثمر" in titulaire or "مثمر" in str(montant_brut or "") or "مثمر" in str(v[11] or "")) else 0
    montant = en_nombre(montant_brut)
    if montant_brut not in (None, "") and montant is None and not infructueux:
        rapport(feuille, r, "AJ", "erreur", "Montant du contrat non numerique", montant_brut)
    d = {"procedure_id": pid, "numero": numero, "intitule": str(v[3] or "").strip(),
         "titulaire": "" if infructueux else titulaire, "montant_ttc": montant, "infructueux": infructueux,
         "date_soumission_commission": en_date(v[28], None), "avis_commission": str(v[29] or "").strip() or None,
         "date_signature": en_date(v[34], rapport, feuille, r, 34, LIBELLES[34]),
         "date_enregistrement": en_date(v[35], rapport, feuille, r, 35, LIBELLES[35]),
         "source": "%s / ligne %d" % (pathlib.Path(chemin).name, r)}
    existant = db.ligne("SELECT id FROM lots WHERE procedure_id=? AND numero=?", pid, numero)
    garde = {k: x for k, x in d.items() if x not in (None, "") or k == "infructueux"}
    if existant:
        db.modifier("lots", existant["id"], garde, utilisateur)
    else:
        db.inserer("lots", garde, utilisateur)


def controler_synthese(ws, rapport, nom):
    """Compare le tableau recapitulatif du fichier aux donnees importees."""
    for r in range(55, min(ws.max_row, 90) + 1):
        lib = ws.cell(r, 4).value
        if isinstance(lib, str) and "عدد طلبات عروض" in lib:
            realise, prevu = ws.cell(r, 5).value, ws.cell(r, 6).value
            nature = "etudes" if "الدراسات" in lib else ("travaux" if "الأشغال" in lib else "fournitures_services")
            if nature == "fournitures_services":
                cond = "nature NOT IN ('travaux','etudes')"
            else:
                cond = "nature='%s'" % nature
            lances = db.valeur("SELECT COUNT(*) FROM procedures WHERE %s AND date_insertion_tuneps IS NOT NULL" % cond)
            plan = db.valeur("SELECT COUNT(*) FROM plan_lignes WHERE type='AO'")
            rapport(nom, r, "E", "info", "Recapitulatif du fichier : %s realises / %s prevus (%s). Calcul de "
                    "l'application, nature deduite de l'objet : %s procedures lancees. Ecart possible : le fichier "
                    "semble compter les lots." % (realise, prevu, lib.strip(), lances), realise)


# --------------------------------------------------------------- rapprochement plan / suivi

def rapprocher(utilisateur="import"):
    plan = db.lignes("SELECT * FROM plan_lignes WHERE type='AO'")
    procs = db.lignes("SELECT * FROM procedures WHERE non_programme=0")
    paires = []
    for p in procs:
        for l in plan:
            a, b = normaliser(p["objet"]), normaliser(l["objet"])
            score = difflib.SequenceMatcher(None, a, b).ratio()
            ta, tb = set(a.split()), set(b.split())
            score = max(score, len(ta & tb) / max(len(ta | tb), 1) + 0.1)
            paires.append((score, p["id"], l["id"]))
    paires.sort(reverse=True)
    pris_p, pris_l, liens = set(), set(), 0
    for score, pid, lid in paires:
        if score < 0.62 or pid in pris_p or lid in pris_l:
            continue
        pris_p.add(pid)
        pris_l.add(lid)
        db.executer("UPDATE procedures SET plan_ligne_id=? WHERE id=?", lid, pid)
        liens += 1
    non_lies = [l for l in plan if l["id"] not in pris_l]
    db.journaliser(utilisateur, "rapprochement", "plan", "", liens=liens, lignes_plan_sans_procedure=len(non_lies))
    return {"liens": liens, "plan_sans_procedure": len(non_lies), "procedures_sans_plan": len(procs) - liens}


def tout_importer(utilisateur="import"):
    res = {}
    plan = next((f for f in config.PROJET.glob("*.xlsx") if config.FICHIER_PLAN_MOTIF in f.name), None)
    if plan:
        res["plan"] = importer_plan(plan, utilisateur)
    if config.FICHIER_SUIVI.exists():
        res["suivi"] = importer_suivi(config.FICHIER_SUIVI, utilisateur)
    res["rapprochement"] = rapprocher(utilisateur)
    return res
