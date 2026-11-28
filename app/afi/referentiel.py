"""Referentiel documentaire : qualification des sources, decoupage par article, recherche arabe et francaise."""
import csv
import hashlib
import json
import pathlib
import re
import unicodedata
import zipfile

from . import config, db, textes

# Rang dans la hierarchie (1 = le plus fort). Sert a l'affichage et au classement, jamais a trancher un conflit.
NATURES = {
    "loi": ("Loi ou decret-loi", 1),
    "decret": ("Decret reglementaire", 2),
    "arrete": ("Arrete", 3),
    "ccag": ("CCAG (approuve par arrete)", 3),
    "circulaire": ("Circulaire", 4),
    "doctrine": ("Guide ou publication ONMP/HAICOP (doctrine)", 5),
    "faq": ("FAQ du portail national (eclairage officiel)", 5),
    "modele": ("Modele type (CCAP, plan)", 6),
    "interne": ("Document interne AFI", 6),
    "information": ("Document d'information (AFI ou autre)", 7),
}

STATUTS = {
    "mp_decret_2002_3158_ancien": ("abroge", "Remplace par le decret 2014-1039"),
    "jort_1990_067_fr": ("abroge", "Ancien CCAG travaux, remplace par l'arrete du 23/08/2011"),
    "mp_guide_risques_ancien_fr": ("remplace", "Remplace par le guide 2026"),
    "mp_circulaire_19_2011": ("remplace", "Fondee sur les decrets 2002-3158 et 2011-623, abroges par le decret 2014-1039 (art. 192)"),
    "mp_circulaire_26_2008": ("remplace", "Fondee sur le decret 3158 de 2002, remplace par le decret 2014-1039"),
    "mp_ccap_type_nettoyage": ("remplace", "CCAP type de 2008, approuve sous le decret 3158 de 2002, remplace "
                                         "par le decret 2014-1039"),
    "jort_2014_022_fr": ("en vigueur, modifie", "Version initiale ; modifiee notamment par le decret 2018-416"),
    "jort_2014_022_ar": ("en vigueur, modifie", "Version initiale ; modifiee notamment par le decret 2018-416"),
    "mp_decret_2014_1039_fr": ("en vigueur, modifie", "Version initiale ; modifiee notamment par le decret 2018-416"),
    "mp_decret_2014_1039_ar": ("en vigueur, modifie", "Version initiale ; modifiee notamment par le decret 2018-416"),
    "decret_2014_1039_ar_cgdp": ("en vigueur, modifie", "Version arabe ; consolidation a verifier"),
}


NON_INDEXES = {"mp_decret_2014_1039_fr": "texte extrait en deux colonnes ; voir jort_2014_022_fr (version lineaire)",
               "decret_2014_1039_ar_cgdp": "texte arabe extrait en ordre visuel inverse ; voir jort_2014_022_ar",
               "mp_decret_2014_1039_ar": "texte arabe extrait en formes de presentation et colonnes melangees ; "
                                         "voir jort_2014_022_ar (meme decret, decoupe par article)",
               "jort_2018_038_ar": "numero complet du JORT (textes sans rapport) ; le decret 2018-416 est indexe sous "
                                   "mp_decret_2018_416_ar et mp_decret_2018_416_fr"}


def nature_de(ident, categorie, titre):
    t = (ident + " " + titre).lower()
    if categorie == "01_afi":
        return "information"
    if categorie == "03_ccag":
        return "ccag" if "ccag" in ident and "arrete" not in ident and "jort" not in ident else "arrete"
    if categorie == "06_modeles":
        return "modele"
    if "faq" in ident:
        return "faq"
    if categorie == "04_guides":
        return "doctrine"
    if "circulaire" in t or "منشور" in t:
        return "circulaire"
    if "arrete" in t or "arrêté" in t or "قرار" in t or "jort_2018_070" in ident:
        return "arrete"
    if "loi" in ident:
        return "loi"
    if categorie == "05_securite":
        return "loi" if "decret_loi" in ident else "information"
    return "decret"


# ------------------------------------------------------------------ normalisation

ARTICLE_AR = re.compile(r"^(ال|وال|بال|لل|فال|كال)")


def normaliser(texte):
    t = unicodedata.normalize("NFKC", texte or "")
    t = re.sub("[\u064b-\u0670\u065f\u0640\u200c-\u200f\u202a-\u202e\u2066-\u2069]", "", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    mots = []
    for m in re.findall(r"\w+", t.lower()):
        if re.match(r"[؀-ۿ]", m):
            if len(m) > 4:
                m = ARTICLE_AR.sub("", m)
            if len(m) > 4 and m.endswith(("ات", "ين", "ون")):
                m = m[:-2]
        elif len(m) > 4 and m.endswith(("s", "x")) and not m.endswith("ss"):
            m = m[:-1]
        mots.append(m)
    return " ".join(mots)


VIDES = set(normaliser(
    "le la les de des du un une et ou en a au aux pour par sur dans est sont ce cette que qui quel quelle "
    "quels quelles comment combien delai délai il elle on se ne pas plus avec selon "
    "في من على الى إلى عن او أو ما هو هي هل كيف كم التي الذي ان أن مع حسب").split())


# ------------------------------------------------------------------ decoupage

# Numerotation arabe en lettres (CCAG) : الفصل الثاني, الفصل الحادي عشر, الفصل الخامس والعشرون...
UNITES_AR = {"الأول": 1, "الاول": 1, "الحادي": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4, "الخامس": 5, "السادس": 6,
             "السابع": 7, "الثامن": 8, "التاسع": 9, "العاشر": 10}
DIZAINES_AR = {"العشرون": 20, "العشرين": 20, "الثلاثون": 30, "الثلاثين": 30, "الأربعون": 40, "الاربعون": 40,
               "الأربعين": 40, "الخمسون": 50, "الخمسين": 50, "الستون": 60, "الستين": 60, "السبعون": 70, "السبعين": 70}
_U = "|".join(sorted(UNITES_AR, key=len, reverse=True))
_D = "|".join(sorted(DIZAINES_AR, key=len, reverse=True))
ORDINAL_AR = r"(?:(?:%s)(?:\s+عشر)?(?:\s+و\s*(?:%s))?|(?:%s))" % (_U, _D, _D)

RE_ART = re.compile(r"^\s*(?:Art(?:icle)?\.?\s*(premier|\d+)(?:\s*\(?(?:bis|ter|nouveau)\)?)?\s*[-–.:]"
                    r"|(?:ال)?فصل\s+(" + ORDINAL_AR + r"|\d+)\s*(?:\(جديد\))?\s*[-–:.]?)", re.M)


def ordinal_ar(texte):
    """'الحادي عشر' -> 11 ; 'الخامس والعشرون' -> 25 ; None si non reconnu."""
    n, i = 0, 0
    mots = [m for m in re.split(r"\s+", texte.strip()) if m]
    while i < len(mots):
        m = mots[i]
        if m in UNITES_AR:
            n += UNITES_AR[m]
            if i + 1 < len(mots) and mots[i + 1] == "عشر":
                n += 10 if UNITES_AR[m] != 10 else 0
                i += 1
        elif m.startswith("و") and m[1:] in DIZAINES_AR:
            n += DIZAINES_AR[m[1:]]
        elif m == "و" and i + 1 < len(mots) and mots[i + 1] in DIZAINES_AR:
            n += DIZAINES_AR[mots[i + 1]]
            i += 1
        elif m in DIZAINES_AR:
            n += DIZAINES_AR[m]
        i += 1
    return n or None


def pages_du_document(dossier):
    """[(page, texte, origine)] depuis le meilleur texte disponible."""
    lin = dossier / "texte_lineaire.txt"
    ocr = dossier / "texte_ocr.md"
    brut = dossier / "texte.txt"
    if lin.exists():
        return [(n, t, "texte natif") for n, t in enumerate(lin.read_text(encoding="utf-8", errors="replace")
                                                            .split("\f"), 1)]
    if ocr.exists():
        t = ocr.read_text(encoding="utf-8", errors="replace")
        morceaux = re.split(r"<<<PAGE (\d+) \| ([^>]+)>>>", t)
        res = []
        for i in range(1, len(morceaux) - 2, 3):
            origine = morceaux[i + 1].strip()
            if "tesseract" in origine:
                origine = "ocr tesseract (qualite moindre)"
            res.append((int(morceaux[i]), morceaux[i + 2], origine))
        return res
    if brut.exists():
        texte = brut.read_text(encoding="utf-8", errors="replace")
        if "=== page" in texte:
            parts = re.split(r"=== page (\d+)[^\n]*\n", texte)
            return [(int(parts[i]), parts[i + 1], "page web") for i in range(1, len(parts) - 1, 2)]
        return [(n, t, "texte natif") for n, t in enumerate(texte.split("\f"), 1)]
    return []


# Un numero du JORT contient d'autres textes (arretes, decrets) dont les "Art. 1 a 13" se melangeraient aux
# articles du decret : on ne garde que le texte du decret, de son intitule a sa formule de signature.
BORNES = {
    "jort_2014_022_fr": (r"2014-1039\s+du\s+13\s+mars\s+2014,\s+portant\s+r\S+glementation\s+des\s+march\S+s\s+publics\.\s+Le\s+chef\s+du\s+gouvernement",
                         r"Tunis, le 13 mars 2014\."),
    "jort_2014_022_ar": (r"أمر\s+عدد\s+1039\s+لسنة\s+2014\s+مؤرخ\s+في\s+13\s+مارس\s+2014\s+يتعلق\s+بتنظيم\s+الصفقات\s+العمومية\.\s+إن.{0,3}\s*رئيس\s+الحكومة",
                         r"تونس\s+في\s+13\s+مارس\s+\.?2014"),
}


def restreindre(pages, debut, fin):
    """Garde la partie des pages comprise entre deux motifs (le premier apres le debut pour la fin)."""
    sep = "\n\x00\n"
    tout = sep.join(t for _, t, _ in pages)
    m = re.search(debut, tout)
    if not m:
        return pages
    f = re.search(fin, tout[m.start():])
    a, b = m.start(), (m.start() + f.end()) if f else len(tout)
    res, pos = [], 0
    for n, texte, origine in pages:
        d0, d1 = pos, pos + len(texte)
        pos = d1 + len(sep)
        x0, x1 = max(a, d0), min(b, d1)
        if x0 < x1:
            res.append((n, texte[x0 - d0:x1 - d0], origine))
    return res


def numero_article(m):
    v = m.group(1) or m.group(2)
    if v == "premier":
        return "1"
    if v and not v.isdigit():
        n = ordinal_ar(v)
        return str(n) if n else v
    return v


def articles_manquants(passages):
    """Titre d'article place en milieu de ligne (ex. « ... marchés Art. 52 Les marchés » ou « ... spécialisée. Art. 152 - »
    dans le JORT 22/2014) : quand la numerotation saute, le titre manquant est cherche dans le passage precedent."""
    res = []
    for i, p in enumerate(passages):
        res.append(p)
        if not p["article"].isdigit():
            continue
        suivant = next((x["article"] for x in passages[i + 1:] if x["article"].isdigit()), None)
        if not suivant or not (int(p["article"]) + 1 < int(suivant) <= int(p["article"]) + 3):
            continue
        for n in range(int(p["article"]) + 1, int(suivant)):
            courant = res[-1]
            m = re.search(r"(?<![\w.])Art(?:icle)?\.?\s*%d(?!\d)\s*[-–.:]?\s" % n, courant["texte"][30:])
            if not m:
                continue
            coupe = 30 + m.start()
            res[-1] = dict(courant, texte=courant["texte"][:coupe])
            res.append(dict(courant, article=str(n), texte=courant["texte"][coupe:]))
    return res


def decouper(pages, taille=1600):
    """Passages par article quand la structure est detectee, sinon par blocs de paragraphes."""
    passages, courant = [], None
    for page, texte, origine in pages:
        texte = re.sub(r"[ \t]+", " ", texte.replace("\r", ""))
        positions = list(RE_ART.finditer(texte))
        if positions:
            avant = texte[:positions[0].start()]
            if courant and avant.strip():
                courant["texte"] += "\n" + avant
            elif avant.strip():
                passages.append({"page": page, "article": "", "texte": avant, "origine": origine})
            for i, m in enumerate(positions):
                fin = positions[i + 1].start() if i + 1 < len(positions) else len(texte)
                courant = {"page": page, "article": numero_article(m), "texte": texte[m.start():fin],
                           "origine": origine}
                passages.append(courant)
        elif courant:
            courant["texte"] += "\n" + texte
        else:
            passages.append({"page": page, "article": "", "texte": texte, "origine": origine})
    passages = articles_manquants(passages)
    res = []
    for p in passages:
        t = re.sub(r"\n{3,}", "\n\n", p["texte"]).strip()
        if len(t) < 25:
            continue
        if len(t) <= taille * 1.5:
            res.append(dict(p, texte=t))
            continue
        blocs, morceau = re.split(r"\n\s*\n|(?<=\.)\n", t), ""
        for b in blocs:
            if len(morceau) + len(b) > taille and morceau:
                res.append(dict(p, texte=morceau.strip()))
                morceau = morceau[-200:]  # chevauchement pour ne pas couper une phrase utile
            morceau += "\n" + b
        if morceau.strip():
            res.append(dict(p, texte=morceau.strip()))
    return res


def texte_docx(chemin):
    with zipfile.ZipFile(chemin) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
    return "\n".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paras)


# ------------------------------------------------------------------ indexation

def appliquer_statuts():
    """Reporte sur une base existante les textes remplaces, sans ecraser une qualification saisie par le juriste."""
    for ident, (statut, note) in STATUTS.items():
        if statut in ("abroge", "remplace"):
            db.executer("UPDATE documents SET statut=?, notes=? WHERE id=? AND statut='non confirme' "
                        "AND COALESCE(notes,'')=''", statut, note, ident)


def indexer(afficher=print):
    c = db.connexion()
    c.execute("DROP TABLE IF EXISTS passages_fts")
    c.execute("CREATE VIRTUAL TABLE passages_fts USING fts5(contenu, content='', tokenize='unicode61 remove_diacritics 2')")
    c.execute("DELETE FROM passages")
    c.commit()
    manifeste = list(csv.DictReader(open(config.CORPUS / "manifest.csv", encoding="utf-8-sig"), delimiter=";"))
    vus, total = set(), 0
    for l in manifeste:
        if l["statut"] != "collecte":
            continue
        dossier = (config.PROJET / l["fichier"]).parent
        nature = nature_de(l["id"], l["categorie"], l["titre"])
        statut, note = STATUTS.get(l["id"], ("non confirme", ""))
        pages = pages_du_document(dossier)
        qualite = ("ocr" if any(o.startswith("ocr") for _, _, o in pages) else "natif") if pages else "aucun texte"
        doc = {"id": l["id"], "titre": l["titre"], "categorie": l["categorie"], "nature": nature,
               "rang": NATURES[nature][1], "langue": l["langue"], "url": l["url"], "editeur": l["editeur"],
               "fichier": l["fichier"], "sha256": l["sha256"], "date_collecte": l["date_collecte"],
               "statut": statut, "validation": l.get("validation_juridique") or "non validee", "notes": note,
               "qualite_texte": qualite}
        existant = db.ligne("SELECT id FROM documents WHERE id=?", l["id"])
        if existant:
            # Les qualifications saisies par le juriste (statut, validation, dates) ne sont pas ecrasees.
            db.executer("UPDATE documents SET titre=?, fichier=?, sha256=?, url=?, qualite_texte=? WHERE id=?",
                        doc["titre"], doc["fichier"], doc["sha256"], doc["url"], qualite, l["id"])
        else:
            db.inserer("documents", doc)
        if l["sha256"] in vus or l["id"] in NON_INDEXES:
            continue  # copie identique, ou texte en deux colonnes illisible (version lineaire indexee a part)
        vus.add(l["sha256"])
        if l["id"] in BORNES:
            pages = restreindre(pages, *BORNES[l["id"]])
        for p in decouper(pages):
            i = c.execute("INSERT INTO passages(document_id, page, article, texte, origine) VALUES (?,?,?,?,?)",
                          (l["id"], p["page"], p["article"], p["texte"], p["origine"])).lastrowid
            c.execute("INSERT INTO passages_fts(rowid, contenu) VALUES (?,?)", (i, normaliser(p["texte"])))
            total += 1
    total += indexer_documents_afi(c)
    total += indexer_versions(c)
    total += indexer_depots(c)
    from . import faq_onmp
    total += faq_onmp.indexer_faq(c)
    c.commit()
    afficher("Referentiel indexe : %d passages, %d documents." % (total, db.valeur("SELECT COUNT(*) FROM documents")))
    return total


def indexer_documents_afi(c):
    """Documents fournis par l'AFI dans le dossier du projet (note sur les penalites)."""
    n = 0
    for f in config.PROJET.glob("*.docx"):
        if "غرامات" not in f.name:
            continue
        ident = "afi_note_penalites"
        texte = texte_docx(f)
        db.executer("INSERT OR REPLACE INTO documents(id, titre, categorie, nature, rang, langue, url, editeur, fichier, "
                    "statut, validation, notes, qualite_texte) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    ident, "Note AFI sur les penalites de retard (clause type)", "00_interne", "interne", 6, "ar", "",
                    "AFI", f.name, "non confirme", "non validee", "Fournie par l'equipe AFI ; reference et date "
                    "inconnues", "natif")
        i = c.execute("INSERT INTO passages(document_id, page, article, texte, origine) VALUES (?,?,?,?,?)",
                      (ident, 1, "", texte, "texte natif")).lastrowid
        c.execute("INSERT INTO passages_fts(rowid, contenu) VALUES (?,?)", (i, normaliser(texte)))
        n += 1
    return n


def _inserer_passages(c, ident, pages):
    n = 0
    for p in decouper(pages):
        i = c.execute("INSERT INTO passages(document_id, page, article, texte, origine) VALUES (?,?,?,?,?)",
                      (ident, p["page"], p["article"], p["texte"], p["origine"])).lastrowid
        c.execute("INSERT INTO passages_fts(rowid, contenu) VALUES (?,?)", (i, normaliser(p["texte"])))
        n += 1
    return n


def indexer_versions(c):
    """Articles modifies (texte verifie sur le JORT) indexes sous le document modificatif."""
    from . import coherence
    coherence.semer_versions()
    n = 0
    for v in db.lignes("SELECT * FROM versions_articles WHERE extrait<>'' AND document_id<>'jort_2014_022_fr'"):
        if not db.valeur("SELECT COUNT(*) FROM documents WHERE id=?", v["document_id"]):
            continue
        texte = "Article %s (paragraphe %s, version en vigueur depuis le %s) - %s" % (
            v["article"], v["paragraphe"], v["date_debut"], v["extrait"])
        i = c.execute("INSERT INTO passages(document_id, page, article, texte, origine) VALUES (?,?,?,?,?)",
                      (v["document_id"], 3, v["article"], texte, "extrait verifie")).lastrowid
        c.execute("INSERT INTO passages_fts(rowid, contenu) VALUES (?,?)", (i, normaliser(texte)))
        n += 1
    return n


# ------------------------------------------------------------------ depot de documents par l'interface (T1.6, T1.7)
DOSSIER_DEPOTS = config.DONNEES / "depots"


def deposer(nom, contenu, titre, nature, langue, utilisateur, reference="", date_texte="", url="", ocr=True):
    """Enregistre un document (PDF, Word, Excel, page web, texte, scan), extrait son texte et l'indexe.
    Un document depose reste inactif (exclu des reponses de l'assistant) tant qu'il n'est pas valide."""
    if nature not in NATURES:
        raise ValueError("nature inconnue")
    pages = textes.extraire(nom, contenu, ocr=ocr)
    empreinte = hashlib.sha256(contenu).hexdigest()
    existant = db.ligne("SELECT id FROM documents WHERE sha256=?", empreinte)
    if existant:
        raise ValueError("Document deja present dans le referentiel (%s)." % existant["id"])
    ident = "depot_%s" % empreinte[:12]
    dossier = DOSSIER_DEPOTS / ident
    dossier.mkdir(parents=True, exist_ok=True)
    ext = pathlib.Path(nom).suffix.lower()
    (dossier / ("original" + ext)).write_bytes(contenu)
    (dossier / "pages.json").write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    suspect = textes.instructions_suspectes(textes.texte_complet(pages))
    qualite = "aucun texte" if not any(t.strip() for _, t, _ in pages) else (
        "ocr" if any(o.startswith("ocr") for _, _, o in pages) else "natif")
    notes = "Depose par %s." % utilisateur
    if suspect:
        notes += " Formules d'instruction detectees (%s) : traitees comme donnees, jamais comme consignes." % "; ".join(suspect)
    notes += " Inactif pour l'assistant tant qu'il n'est pas valide par l'administrateur juridique."
    db.inserer("documents", {
        "id": ident, "titre": titre or nom, "categorie": "07_depot", "nature": nature, "rang": NATURES[nature][1],
        "langue": langue or "", "url": url, "editeur": "AFI" if nature == "interne" else "",
        "fichier": str(dossier / ("original" + ext)), "sha256": empreinte, "date_collecte": db.maintenant(),
        "statut": "non confirme", "validation": "non validee", "reference": reference, "date_texte": date_texte,
        "notes": notes, "qualite_texte": qualite, "depose_par": utilisateur}, utilisateur)
    c = db.connexion()
    n = _inserer_passages(c, ident, pages)
    c.commit()
    return {"id": ident, "pages": len(pages), "passages": n, "qualite": qualite, "instructions_suspectes": suspect}


def indexer_depots(c):
    n = 0
    for d in db.lignes("SELECT id FROM documents WHERE categorie='07_depot'"):
        f = DOSSIER_DEPOTS / d["id"] / "pages.json"
        if f.exists():
            n += _inserer_passages(c, d["id"], [tuple(x) for x in json.loads(f.read_text(encoding="utf-8"))])
    return n


# ------------------------------------------------------------------ recherche

# Glossaire bilingue : une question en francais retrouve aussi les textes arabes, et inversement.
GLOSSAIRE = [
    ("penalite", "penalites de retard", "غرامة", "غرامات التأخير"), ("delai", "أجل", "آجال"),
    ("garantie", "cautionnement", "ضمان", "الضمان"), ("caution", "كفالة", "الكفيل"), ("commission", "لجنة"),
    ("appel d'offres", "طلب العروض", "طلب عروض"), ("procedure simplifiee", "simplifiee", "الإجراءات المبسطة", "مبسطة"),
    ("evaluation", "depouillement", "تقييم", "فرز"), ("ouverture des offres", "فتح العروض"), ("avenant", "ملحق"),
    ("ordre de service", "إذن إداري", "الإذن بالانطلاق"), ("decompte", "كشف حساب", "الكشف"),
    ("reception provisoire", "استلام وقتي", "الاستلام الوقتي"), ("reception definitive", "استلام نهائي", "الاستلام النهائي"),
    ("reglement definitif", "ختم نهائي", "الختم النهائي"), ("titulaire", "صاحب الصفقة"), ("soumissionnaire", "عارض", "المشاركين"),
    ("avance", "تسبقة"), ("acompte", "دفعة على الحساب", "الدفعات"), ("retenue de garantie", "حجز بعنوان الضمان", "الحجز"),
    ("resiliation", "فسخ"), ("sous-traitance", "مناولة", "جزء من الخدمة", "شركة أخرى"), ("validite des offres", "صلوحية العروض", "صلاحية العروض"),
    ("cahier des charges", "كراس الشروط"), ("marche", "صفقة", "الصفقات"), ("consultation", "استشارة"),
    ("plan previsionnel", "المخطط التقديري"), ("revision des prix", "مراجعة الأثمان"), ("interets moratoires", "فوائض التأخير"),
    ("mise en demeure", "تنبيه", "إنذار"), ("travaux", "أشغال"), ("etudes", "دراسات"), ("fournitures", "تزود", "التزود"),
    ("offre anormalement basse", "منخفض بشكل مفرط"), ("conseil d'administration", "مجلس الإدارة"),
    ("rapport d'evaluation", "تقرير التقييم", "تقرير الفرز"), ("paiement", "خلاص", "الدفع"), ("mandatement", "الإذن بالدفع"),
    ("commission de controle", "لجنة مراقبة الصفقات"), ("seuil", "سقف", "مبلغ"), ("tuneps", "تونيبس", "الشراء العمومي على الخط"),
]


# Dialecte tunisien -> arabe standard (mots les plus frequents des questions sur les marches).
DIALECTE = {
    "قداش": "كم", "قدش": "كم", "وقت": "اجل مده", "يلزمنا": "ملزم يلزم", "ملزمه": "ملزم",
    "خدمش": "اخلال التزاماته تنبيه", "طويلة": "تاجيل توقف", "شركة": "مؤسسه", "اخرى": "مناوله", "نجمو": "يمكن يجوز", "نجم": "يمكن", "ينجم": "يمكن يجوز",
    "شنوة": "ما", "شنية": "ما هي", "شنو": "ما", "وقتاش": "متى اجل", "علاش": "لماذا", "كيفاش": "كيف",
    "لازم": "يجب وجوبا", "لازمنا": "يجب", "مكتوب": "كتابية", "مكتوبة": "كتابية", "الاسوام": "الاسعار الاثمان",
    "اسوام": "اسعار", "ماركة": "علامة تجارية", "رخيص": "منخفض بشكل مفرط", "برشا": "كثيرا",
    "نمضيو": "امضاء ابرام", "نرجعو": "ارجاع استرجاع", "نفسخو": "فسخ", "نقسمو": "تجزئة تقسيم",
    "نتفاوضو": "التفاوض", "ننشرو": "نشر", "نستدعيو": "دعوة استدعاء", "نعملو": "اعداد ابرام", "نعرضوه": "عرض",
    "الخدمة": "التنفيذ الخدمات", "المقاول": "صاحب الصفقة", "العارض": "العارض المشارك", "وقفت": "توقف تعطيل",
    "المية": "بالمائة", "نهار": "يوم ايام", "يوم": "ايام", "حد": "سقف", "اقصى": "سقف", "يقعدو": "ملزمين",
    "ملتزمين": "ملزمين صلوحية", "تنشرت": "نشرت", "نخدموها": "تطبق", "الكمية": "حجم الاشغال", "تزيد": "زيادة تغيير",
    "نبدلو": "تغيير تعديل", "بنود": "بنود احكام", "يطلع": "اطلاع", "السرية": "سرية كتمان", "شكون": "من",
    "يحطها": "ترفق", "متاعو": "", "متاع": "", "باش": "", "كان": "اذا", "ولا": "او", "توة": "الان",
}


def etendre(question):
    q = normaliser(question)
    carte = {normaliser(k): v for k, v in DIALECTE.items()}
    dial = [carte[m] for m in q.split() if carte.get(m)]
    if dial:
        question = question + " " + " ".join(dial)
        q = normaliser(question)
    ajouts = []
    for groupe in GLOSSAIRE:
        formes = [normaliser(g) for g in groupe]
        if any(f and f in q for f in formes):
            ajouts += formes
    return question + " " + " ".join(ajouts)


def requete_fts(question):
    mots = [m for m in normaliser(etendre(question)).split() if m not in VIDES and len(m) > 1]
    mots = list(dict.fromkeys(mots))[:24]
    return " OR ".join('"%s"' % m.replace('"', "") for m in mots), mots


def rechercher(question, limite=8, natures=None, document=None, inclure_abroges=False, pour_assistant=False,
               date_faits=None):
    """pour_assistant : exclut les documents deposes non valides (inactifs avant validation, T1.7).
    date_faits : exclut les documents entres en vigueur apres cette date et signale la version des articles."""
    fts, mots = requete_fts(question)
    resultats = []
    art = re.search(r"(?:art(?:icle)?\.?|الفصل|فصل)\s*(\d+)", question, re.I)
    if art and not document:
        # Recherche directe d'un article du decret 2014-1039 (versions francaise et arabe).
        for r in db.lignes("SELECT p.*, d.titre, d.nature, d.rang, d.statut, d.url, d.langue FROM passages p "
                           "JOIN documents d ON d.id=p.document_id WHERE p.article=? AND d.id IN "
                           "('jort_2014_022_fr','jort_2014_022_ar') LIMIT 3",
                           art.group(1)):
            resultats.append(dict(r, score=100.0))
    if not fts:
        return resultats
    sql = ("SELECT p.*, d.titre, d.nature, d.rang, d.statut, d.url, d.langue, bm25(passages_fts) AS bm "
           "FROM passages_fts JOIN passages p ON p.id = passages_fts.rowid JOIN documents d ON d.id = p.document_id "
           "WHERE passages_fts MATCH ?")
    args = [fts]
    if natures:
        sql += " AND d.nature IN (%s)" % ",".join("?" * len(natures))
        args += list(natures)
    if document:
        sql += " AND d.id = ?"
        args.append(document)
    if not inclure_abroges and not date_faits:
        sql += " AND d.statut NOT IN ('abroge','remplace')"
    if pour_assistant:
        sql += " AND NOT (d.categorie='07_depot' AND d.validation NOT LIKE 'validee%')"
    if date_faits:
        sql += " AND (d.date_effet IS NULL OR d.date_effet='' OR d.date_effet<=?)"
        sql += " AND (d.date_fin IS NULL OR d.date_fin='' OR d.date_fin>=?)"
        args += [str(date_faits)[:10], str(date_faits)[:10]]
    sql += " ORDER BY bm LIMIT 60"
    vus = {r["id"] for r in resultats}
    candidats = []
    for r in db.lignes(sql, *args):
        if r["id"] in vus:
            continue
        couverts = sum(1 for m in mots if m in normaliser(r["texte"]).split())
        score = -r["bm"] * (1 + couverts / max(len(mots), 1)) * (1.4 if r["rang"] <= 2 and r["article"] else
                                                                     1.25 if r["rang"] <= 4 else 1.0)
        if r["origine"].startswith("ocr tesseract"):
            score *= 0.85
        candidats.append(dict(r, score=round(score, 3)))
    candidats.sort(key=lambda r: -r["score"])
    par_doc = {}
    for r in candidats:
        if par_doc.get(r["document_id"], 0) >= 3:
            continue
        par_doc[r["document_id"]] = par_doc.get(r["document_id"], 0) + 1
        resultats.append(r)
        if len(resultats) >= limite:
            break
    if art and not document and db.valeur("SELECT COUNT(*) FROM versions_articles WHERE article=?", art.group(1)):
        from . import coherence
        v = coherence.versions_pour_date(art.group(1), date_faits)
        for r in resultats:
            if r.get("article") == art.group(1) and r["document_id"] in ("jort_2014_022_fr", "jort_2014_022_ar"):
                r["version"] = v["conclusion"]
        deja = {r["id"] for r in resultats}
        for x in db.lignes("SELECT p.*, d.titre, d.nature, d.rang, d.statut, d.url, d.langue FROM passages p JOIN documents d "
                           "ON d.id=p.document_id WHERE p.article=? AND p.origine='extrait verifie'", art.group(1)):
            if x["id"] not in deja:
                resultats.insert(0, dict(x, score=101.0, version=v["conclusion"]))
    for r in resultats:
        r["nature_libelle"] = NATURES.get(r["nature"], (r["nature"], 9))[0]
        r["extrait"] = extrait(r["texte"], mots)
        r["depot"] = str(r.get("document_id", "")).startswith("depot_")
    return resultats


def extrait(texte, mots, longueur=420):
    norm = texte.lower()
    pos = min([norm.find(m) for m in mots if m and norm.find(m) >= 0] or [0])
    debut = max(0, pos - 120)
    t = texte[debut:debut + longueur].replace("\n", " ")
    return ("... " if debut else "") + t + (" ..." if debut + longueur < len(texte) else "")


def citation(r):
    art = (" art. %s" % r["article"]) if r.get("article") else ""
    return "%s%s, p. %s [%s ; %s ; %s]" % (r["titre"], art, r["page"], r.get("nature_libelle") or r["nature"],
                                         r["statut"], r["origine"])
