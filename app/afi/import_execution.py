"""Import Excel des marches en execution : fiches marche, ordres de service, decomptes, avenants, garanties et
avancements, a partir d'un modele telechargeable.

Memes regles que l'import du suivi des appels d'offres : une valeur presente dans le fichier remplace la valeur en
base, une cellule vide n'efface jamais une saisie, chaque modification est journalisee et chaque ligne refusee est
expliquee dans le rapport d'anomalies. Le mode simulation verifie le fichier sans rien enregistrer.
"""
import datetime
import hashlib
import io
import pathlib

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from . import db, execution, regles
from .import_excel import Rapport, en_date, en_nombre, lettre, normaliser

REF = ("marche_ref", "Référence du marché", "texte", True)

# feuille -> (table, colonnes (champ, entete, type, obligatoire), cle d'unicite)
FEUILLES = {
    "Marchés": ("marches", [
        ("reference", "Référence du marché", "texte", True), ("objet", "Objet", "texte", True),
        ("titulaire", "Titulaire", "texte", False), ("nature", "Nature", "nature", False),
        ("procedure_ref", "Référence de l'appel d'offres (ex. 12/2026)", "texte", False),
        ("montant_ht", "Montant HT (DT)", "nombre", False), ("montant_ttc", "Montant TTC (DT)", "nombre", False),
        ("delai_jours", "Délai d'exécution (jours)", "entier", False), ("ccag", "CCAG", "ccag", False),
        ("penalite_fraction", "Pénalité : fraction journalière (ex. 1000)", "entier", False),
        ("penalite_plafond_pct", "Plafond des pénalités (%)", "nombre", False),
        ("limite_variation_pct", "Limite de variation dans la masse (%)", "nombre", False),
        ("regime_garantie", "Régime de garantie", "regime", False),
        ("mod_batiment_civil", "Bâtiment civil par maître d'ouvrage délégué (oui/non)", "oui_non", False),
        ("direction", "Direction gestionnaire", "texte", False),
        ("date_signature", "Signature", "date", False), ("date_enregistrement", "Enregistrement", "date", False),
        ("date_notification", "Notification", "date", False),
        ("date_reception_provisoire", "Réception provisoire", "date", False),
        ("date_reception_definitive", "Réception définitive", "date", False),
        ("date_depot_reglement", "Règlement définitif soumis à la commission", "date", False),
        ("date_dossier_reglement_complet", "Dossier de règlement complet le", "date", False),
        ("date_reglement_definitif", "Règlement définitif examiné le", "date", False),
        ("statut", "Statut", "statut_marche", False)], ("reference",)),
    "Ordres de service": ("ordres_service", [
        REF, ("numero", "N° de l'OS", "texte", False), ("type", "Type", "type_os", True), ("date", "Date", "date", True),
        ("objet", "Objet", "texte", False), ("piece", "Pièce", "texte", False)], ("numero", "type", "date")),
    "Décomptes": ("decomptes", [
        REF, ("numero", "N° du décompte", "texte", True), ("type", "Type", "type_decompte", False),
        ("date_depot", "Dépôt", "date", False), ("date_constatation", "Constatation", "date", False),
        ("montant", "Montant (DT)", "nombre", False), ("penalites_indiquees", "Pénalités indiquées (DT)", "nombre", False),
        ("date_motifs", "Motifs de non-paiement notifiés", "date", False),
        ("date_regularisation", "Dossier régularisé", "date", False), ("date_mandatement", "Mandatement", "date", False),
        ("date_ordre_paiement", "Ordre de paiement reçu", "date", False), ("date_paiement", "Paiement", "date", False),
        ("statut", "Statut", "statut_decompte", False)], ("numero",)),
    "Avenants": ("avenants", [
        REF, ("numero", "N° de l'avenant", "texte", True), ("objet", "Objet", "texte", False),
        ("montant", "Montant (DT, négatif si diminution)", "nombre", False),
        ("delai_supplementaire_jours", "Délai supplémentaire (jours)", "entier", False),
        ("changement_nature", "Changement de nature des prestations (oui/non)", "oui_non", False),
        ("avis_requis", "Avis préalable requis (oui/non)", "oui_non", False), ("date_avis", "Date de l'avis", "date", False),
        ("avis", "Avis", "texte", False), ("date_signature", "Signature", "date", False)], ("numero",)),
    "Garanties": ("garanties", [
        REF, ("type", "Type", "type_garantie", True), ("reference", "Référence de la caution", "texte", False),
        ("montant", "Montant (DT)", "nombre", False), ("banque", "Banque", "texte", False),
        ("date_emission", "Émission", "date", False), ("date_echeance", "Échéance", "date", False),
        ("date_mainlevee", "Mainlevée", "date", False), ("statut", "Statut", "statut_garantie", False)],
        ("type", "reference")),
    "Avancements": ("avancements", [
        REF, ("date", "Date", "date", True), ("physique_pct", "Avancement physique (%)", "nombre", False),
        ("financier_pct", "Avancement financier (%)", "nombre", False), ("prevu_pct", "Prévu (%)", "nombre", False),
        ("commentaire", "Commentaire", "texte", False)], ("date",)),
}

LISTES = {
    "nature": list(regles.NATURES.items()),
    "ccag": [("travaux_2011", "CCAG travaux 2011"), ("etudes_1994", "CCAG études 1994"),
             ("fournitures_1996", "CCAG fournitures et services 1996")],
    "regime": [(k, v) for k, v in execution.REGIMES_GARANTIE if k],
    "oui_non": [(1, "oui"), (0, "non")],
    "statut_marche": [(x, x) for x in ("en cours", "suspendu", "receptionne", "clos", "resilie")],
    "type_os": [("commencement", "commencement"), ("arret", "arrêt"), ("reprise", "reprise"), ("autre", "autre")],
    "type_decompte": [("provisoire", "provisoire"), ("final", "final"), ("facture", "facture")],
    "statut_decompte": [(x, x) for x in ("depose", "constate", "bloque", "mandate", "paye")],
    "type_garantie": [("provisoire", "provisoire"), ("definitive", "définitive"), ("retenue", "retenue de garantie"),
                      ("avance", "restitution d'avance")],
    "statut_garantie": [(x, x) for x in ("en cours", "restituee", "liberee", "saisie")],
}


def _cle(t):
    return normaliser(t).replace(" ", "")


def _choix(type_, v):
    """Valeur codee a partir du code ou du libelle (sans accents ni casse) ; None si inconnue."""
    t = _cle(v)
    for code, lib in LISTES[type_]:
        if t in (_cle(code), _cle(lib)) or (type_ == "oui_non" and t in ({"1": "1", "o": "1", "x": "1", "vrai": "1"}
                                                                          if code == 1 else {"0": "0", "faux": "0"})):
            return code
        if type_ == "regime" and t and _cle(lib).startswith(t):
            return code
    return None


def generer_modele():
    wb = openpyxl.Workbook()
    aide = wb.active
    aide.title = "Mode d'emploi"
    lignes = [
        ["Import des marchés en exécution - Agent marchés publics AFI"], [],
        ["1. Une ligne par marché dans « Marchés » ; la référence du marché relie toutes les autres feuilles."],
        ["2. Dates au format JJ/MM/AAAA (ou cellules de type date). Montants en dinars, sans séparateur de milliers."],
        ["3. Une cellule vide n'efface jamais une valeur déjà saisie dans l'application."],
        ["4. Réimporter le fichier met à jour les lignes existantes (mêmes clés) au lieu de les dupliquer."],
        ["5. Cochez « simulation » à l'import pour vérifier le fichier sans rien enregistrer."], [],
        ["Valeurs acceptées (code ou libellé)"]]
    for type_, valeurs in LISTES.items():
        lignes.append([type_, " ; ".join(str(lib) for _, lib in valeurs)])
    for l in lignes:
        aide.append(l)
    aide["A1"].font = Font(bold=True, size=13)
    aide.column_dimensions["A"].width = 24
    aide.column_dimensions["B"].width = 120
    entete = PatternFill("solid", fgColor="17598B")
    for nom, (_, colonnes, _) in FEUILLES.items():
        ws = wb.create_sheet(nom)
        for i, (champ, lib, type_, obligatoire) in enumerate(colonnes, 1):
            c = ws.cell(row=1, column=i, value=lib + (" *" if obligatoire else ""))
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = entete
            c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.column_dimensions[lettre(i)].width = 22 if type_ != "texte" else 30
            if type_ in LISTES and type_ != "nature":
                dv = DataValidation(type="list", allow_blank=True,
                                    formula1='"%s"' % ",".join(str(lib) for _, lib in LISTES[type_])[:250])
                ws.add_data_validation(dv)
                dv.add("%s2:%s1000" % (lettre(i), lettre(i)))
        ws.freeze_panes = "A2"
        ws.row_dimensions[1].height = 45
    flux = io.BytesIO()
    wb.save(flux)
    return flux.getvalue()


def _lire(ws, colonnes, rapport):
    """Lignes du fichier converties ; une ligne avec une erreur bloquante est ignoree et signalee."""
    entetes = {_cle(str(c.value or "").rstrip(" *")): i for i, c in enumerate(ws[1], 1)}
    positions = {}
    for champ, lib, type_, obligatoire in colonnes:
        if _cle(lib) in entetes:
            positions[champ] = entetes[_cle(lib)]
        elif obligatoire:
            rapport(ws.title, 1, "", "erreur", "Colonne obligatoire absente : %s" % lib)
            return []
    res = []
    for n, ligne in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(v not in (None, "") for v in ligne):
            continue
        d, valide = {}, True
        for champ, lib, type_, obligatoire in colonnes:
            col = positions.get(champ)
            v = ligne[col - 1] if col and col - 1 < len(ligne) else None
            if v in (None, "") or (isinstance(v, str) and not v.strip()):
                if obligatoire:
                    rapport(ws.title, n, lettre(col) if col else "", "erreur", "%s obligatoire : ligne ignorée" % lib)
                    valide = False
                continue
            if type_ == "date":
                x = en_date(v, rapport, ws.title, n, col, lib)
                if x is None:
                    valide = valide and not obligatoire
                    continue
            elif type_ in ("nombre", "entier"):
                x = en_nombre(v)
                if x is None:
                    rapport(ws.title, n, lettre(col), "erreur", "%s : nombre attendu, valeur ignorée" % lib, v)
                    continue
                if type_ == "entier":
                    x = int(round(x))
            elif type_ in LISTES:
                x = _choix(type_, v)
                if x is None:
                    rapport(ws.title, n, lettre(col), "erreur", "%s : valeur non reconnue (voir le mode d'emploi)" % lib, v)
                    valide = valide and not obligatoire
                    continue
            else:
                x = str(v).strip()
            d[champ] = x
        if valide:
            res.append((n, d))
    return res


def importer_execution(chemin, utilisateur, simulation=False):
    chemin = pathlib.Path(chemin)
    contenu = chemin.read_bytes()
    import_id = db.executer("INSERT INTO imports(date, utilisateur, fichier, sha256, resume) VALUES (?,?,?,?,?)",
                            db.maintenant(), utilisateur, chemin.name + (" (simulation)" if simulation else ""),
                            hashlib.sha256(contenu).hexdigest(), "")
    rapport = Rapport(import_id, chemin.name)
    wb = openpyxl.load_workbook(io.BytesIO(contenu), data_only=True)
    bilan = {}
    marches = {}  # reference -> id (existant ou cree dans ce fichier)
    for r in db.lignes("SELECT id, reference FROM marches"):
        marches[_cle(r["reference"])] = r["id"]
    for nom, (table, colonnes, cles) in FEUILLES.items():
        ws = next((w for w in wb.worksheets if _cle(w.title) == _cle(nom)), None)
        if ws is None:
            continue
        crees = maj = ignores = 0
        for n, d in _lire(ws, colonnes, rapport):
            if table == "marches":
                ref = d["reference"]
                if d.get("procedure_ref"):
                    pid = db.valeur("SELECT id FROM procedures WHERE reference=?", d["procedure_ref"])
                    if pid:
                        d["procedure_id"] = pid
                    else:
                        rapport(nom, n, "", "attention", "Appel d'offres %s introuvable : marché non rattaché" %
                                d["procedure_ref"], d["procedure_ref"])
                d.pop("procedure_ref", None)
                existant = marches.get(_cle(ref))
                if existant:
                    maj += 1
                    if not simulation:
                        db.modifier("marches", existant, d, utilisateur)
                else:
                    crees += 1
                    marches[_cle(ref)] = -n if simulation else db.inserer("marches", d, utilisateur)
                continue
            mid = marches.get(_cle(d.pop("marche_ref")))
            if not mid:
                rapport(nom, n, "A", "erreur", "Marché inconnu (absent de la feuille Marchés et de la base) : ligne ignorée")
                ignores += 1
                continue
            d["marche_id"] = mid
            existant = None
            if mid > 0 and all(d.get(k) not in (None, "") for k in cles):
                existant = db.valeur("SELECT id FROM %s WHERE marche_id=? AND %s" % (
                    table, " AND ".join("COALESCE(%s,'')=?" % k for k in cles)), mid, *[str(d[k]) for k in cles])
            if existant:
                maj += 1
                if not simulation:
                    db.modifier(table, existant, d, utilisateur)
            else:
                crees += 1
                if not simulation:
                    db.inserer(table, d, utilisateur)
        bilan[nom] = {"crees": crees, "mis_a_jour": maj, "ignores": ignores}
    if not bilan:
        rapport("", 0, "", "erreur", "Aucune feuille reconnue : utilisez le modèle téléchargeable.")
    resume = {"simulation": simulation, "feuilles": bilan, "anomalies": rapport.n}
    db.executer("UPDATE imports SET resume=? WHERE id=?", str(resume), import_id)
    if not simulation:
        db.journaliser(utilisateur, "import des marches en execution", "imports", import_id, donnees=bilan)
    return {"import_id": import_id, "resume": resume}
