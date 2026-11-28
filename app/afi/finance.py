"""Rapprochement avec les donnees financieres de l'AFI (T7.11) : import d'un export Excel ou CSV du systeme
financier (reference du marche, montant engage, montant paye) et liste des ecarts avec l'application."""
import csv
import hashlib
import io
import re

from . import db, regles

SYNONYMES = {
    "reference": ("reference", "ref", "marche", "n marche", "numero", "المرجع", "عدد الصفقة", "رقم الصفقة", "الصفقة"),
    "libelle": ("libelle", "objet", "designation", "الموضوع", "البيان"),
    "engage": ("engage", "engagement", "montant engage", "montant", "التعهد", "المبلغ المتعهد به", "المبلغ"),
    "paye": ("paye", "paiement", "montant paye", "regle", "mandate", "المدفوع", "الخلاص", "المبلغ المدفوع"),
    "date": ("date", "date paiement", "التاريخ"),
}


def _norm(x):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", str(x or "").lower())).strip()


def _nombre(v):
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace("\xa0", "").replace(" ", "").replace("DT", "").replace("دينار", "")
    if s.count(",") == 1 and s.count(".") >= 1:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def lire_tableau(nom, contenu):
    if nom.lower().endswith((".xlsx", ".xlsm")):
        import openpyxl
        ws = openpyxl.load_workbook(io.BytesIO(contenu), read_only=True, data_only=True).worksheets[0]
        return [list(r) for r in ws.iter_rows(values_only=True)]
    texte = contenu.decode("utf-8-sig", errors="replace")
    sep = ";" if texte.count(";") >= texte.count(",") else ","
    return list(csv.reader(io.StringIO(texte), delimiter=sep))


def colonnes(entete):
    res = {}
    for i, h in enumerate(entete):
        n = _norm(h)
        for cle, syn in SYNONYMES.items():
            if cle not in res and any(n == _norm(s) or (len(_norm(s)) > 3 and _norm(s) in n) for s in syn):
                res[cle] = i
                break
    return res


def importer(nom, contenu, utilisateur):
    lignes = lire_tableau(nom, contenu)
    debut = next((i for i, l in enumerate(lignes[:15]) if "reference" in colonnes(l)), None)
    if debut is None:
        raise ValueError("Colonne de reference du marche introuvable (en-tetes attendus : reference, engage, paye).")
    cols = colonnes(lignes[debut])
    imp = db.executer("INSERT INTO imports(date, utilisateur, fichier, sha256, resume) VALUES (?,?,?,?,?)",
                      db.maintenant(), utilisateur, "finance: " + nom, hashlib.sha256(contenu).hexdigest(), "")
    n = 0
    for l in lignes[debut + 1:]:
        ref = l[cols["reference"]] if cols["reference"] < len(l) else None
        if ref in (None, ""):
            continue
        val = lambda c: l[cols[c]] if c in cols and cols[c] < len(l) else None
        db.executer("INSERT INTO finance_lignes(import_id, reference, libelle, engage, paye, date) VALUES (?,?,?,?,?,?)",
                    imp, str(ref).strip(), str(val("libelle") or ""), _nombre(val("engage")), _nombre(val("paye")),
                    str(val("date") or ""))
        n += 1
    db.executer("UPDATE imports SET resume=? WHERE id=?", "%d lignes financieres ; colonnes : %s" % (
        n, ", ".join(sorted(cols))), imp)
    db.journaliser(utilisateur, "import financier", "finance_lignes", imp, lignes=n, colonnes=sorted(cols))
    return {"import_id": imp, "lignes": n, "colonnes": sorted(cols)}


def _cle(ref):
    return re.sub(r"[^0-9a-z]", "", str(ref or "").lower())


def rapprocher(import_id=None, tolerance=1.0):
    """Ecarts entre l'export financier (dernier import par defaut) et les marches et decomptes de l'application."""
    import_id = import_id or db.valeur("SELECT MAX(import_id) FROM finance_lignes")
    if not import_id:
        return {"import_id": None, "ecarts": [], "rapproches": 0}
    fin = {}
    for l in db.lignes("SELECT * FROM finance_lignes WHERE import_id=?", import_id):
        f = fin.setdefault(_cle(l["reference"]), {"reference": l["reference"], "engage": 0.0, "paye": 0.0, "lignes": 0})
        f["engage"] += l["engage"] or 0
        f["paye"] += l["paye"] or 0
        f["lignes"] += 1
    ecarts, rapproches = [], 0
    marches = db.lignes("SELECT * FROM marches")
    vus = set()
    for m in marches:
        k = _cle(m["reference"])
        paye_app = db.valeur("SELECT COALESCE(SUM(montant),0) FROM decomptes WHERE marche_id=? AND (statut='paye' OR "
                             "(date_paiement IS NOT NULL AND date_paiement<>''))", m["id"]) or 0
        f = fin.get(k)
        lien = "/marches/%d" % m["id"]
        if not f:
            ecarts.append({"reference": m["reference"], "type": "Absent de l'export financier", "lien": lien,
                           "detail": "Marche %s (%s) sans ligne financiere." % (m["reference"], regles.montant(m["montant_ttc"]))})
            continue
        vus.add(k)
        rapproches += 1
        if m["montant_ttc"] and f["engage"] and abs(f["engage"] - m["montant_ttc"]) > tolerance:
            ecarts.append({"reference": m["reference"], "type": "Montant engage different", "lien": lien,
                           "detail": "Engage : %s ; montant TTC du marche : %s ; ecart %s." % (
                               regles.montant(f["engage"]), regles.montant(m["montant_ttc"]),
                               regles.montant(f["engage"] - m["montant_ttc"]))})
        if abs(f["paye"] - paye_app) > tolerance:
            ecarts.append({"reference": m["reference"], "type": "Paiements differents", "lien": lien,
                           "detail": "Paye selon la finance : %s ; decomptes payes dans l'application : %s." % (
                               regles.montant(f["paye"]), regles.montant(paye_app))})
        if m["montant_ttc"] and f["paye"] > m["montant_ttc"] + tolerance:
            ecarts.append({"reference": m["reference"], "type": "Paye superieur au montant du marche", "lien": lien,
                           "detail": "Verifier les avenants (art. 87) et les revisions de prix."})
    for k, f in fin.items():
        if k not in vus:
            ecarts.append({"reference": f["reference"], "type": "Absent de l'application", "lien": "",
                           "detail": "Ligne financiere sans marche correspondant (engage %s, paye %s)." % (
                               regles.montant(f["engage"]), regles.montant(f["paye"]))})
    return {"import_id": import_id, "ecarts": ecarts, "rapproches": rapproches, "lignes_finance": len(fin),
            "marches": len(marches)}
