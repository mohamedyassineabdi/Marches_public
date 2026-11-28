"""FAQ officielle du portail national de la commande publique (HAICOP/ONMP), en arabe : collecte, conservation et
indexation dans le referentiel (cahier des charges, annexe 1, points B et C).

Chaque question est conservee avec sa reponse, son theme, la page source et la date de collecte. Les reponses sont
presentees comme un eclairage officiel sur un cas, jamais comme un texte reglementaire (annexe 1.4).
"""
import datetime
import hashlib
import html
import json
import re
import time
import urllib.parse

from . import config, db

BASE = "https://www.marchespublics.gov.tn/ar/" + urllib.parse.quote("أسئلة-متداولة‎")
DOCUMENT = "onmp_faq_ar"
FICHIER = config.CORPUS / "04_guides" / DOCUMENT / "faq.json"
TITRE = "FAQ officielle du portail national de la commande publique (HAICOP/ONMP)"
RE_ITEM = re.compile(r'<a class="dropper[^"]*"[^>]*>(.*?)</a>\s*<div class="collapse"[^>]*>\s*<div class="gray-box[^"]*">(.*?)'
                     r'</div>\s*</div>\s*</div>', re.S)
RE_THEME = re.compile(r'<option value="(\d+)"\s*>\s*(.*?)\s*</option>', re.S)


def _texte(fragment):
    t = re.sub(r"<li[^>]*>", "\n- ", fragment)
    t = re.sub(r"<br\s*/?>|</p>|</li>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", t)).strip()


def _pages(url, ouvrir, pause, max_pages):
    """Questions de toutes les pages d'une liste (arret a la premiere page vide ou deja vue)."""
    res, vues = [], set()
    for n in range(1, max_pages + 1):
        page, _ = ouvrir(url + ("&" if "?" in url else "?") + "page=%d" % n if n > 1 else url)
        items = [(_texte(q), _texte(r)) for q, r in RE_ITEM.findall(page)]
        nouvelles = [i for i in items if i[0] not in vues]
        if not nouvelles:
            break
        for i in nouvelles:
            vues.add(i[0])
        res += [(q, r, n) for q, r in nouvelles]
        time.sleep(pause)
    return res


def collecter(ouvrir=None, pause=1.0, max_pages=60):
    from . import veille
    ouvrir = ouvrir or veille.ouvrir
    premiere, _ = ouvrir(BASE)
    themes = {k: _texte(v) for k, v in RE_THEME.findall(premiere)}
    toutes = _pages(BASE, ouvrir, pause, max_pages)
    theme_de = {}
    for cle, nom in themes.items():
        for q, _, _ in _pages(BASE + "?category=" + cle, ouvrir, pause, max_pages):
            theme_de.setdefault(q, nom)
    items = [{"question": q, "reponse": r, "theme": theme_de.get(q, ""), "page": n,
              "url": BASE + ("?page=%d" % n if n > 1 else "")} for q, r, n in toutes if q and r]
    return {"source": BASE, "collecte_le": datetime.datetime.now().isoformat(timespec="seconds"), "items": items}


def enregistrer(donnees):
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    FICHIER.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")


def _document(donnees):
    brut = json.dumps(donnees["items"], ensure_ascii=False).encode("utf-8")
    existant = db.ligne("SELECT id FROM documents WHERE id=?", DOCUMENT)
    champs = {"titre": TITRE, "categorie": "04_guides", "nature": "faq", "rang": 5, "langue": "ar",
              "url": donnees["source"], "editeur": "HAICOP / Observatoire national des marchés publics",
              "fichier": str(FICHIER.relative_to(config.PROJET)) if FICHIER.is_relative_to(config.PROJET) else str(FICHIER),
              "sha256": hashlib.sha256(brut).hexdigest(), "date_collecte": donnees["collecte_le"],
              "qualite_texte": "natif"}
    if existant:  # statut et validation saisis par le juriste conserves
        db.modifier("documents", DOCUMENT, champs, cle="id")
    else:
        db.inserer("documents", dict(champs, id=DOCUMENT, statut="non confirme", validation="non validee",
                                     notes="Réponses publiées par l'ONMP : éclairage officiel, pas un texte réglementaire."))


def _passages(c, donnees):
    from .referentiel import normaliser
    n = 0
    for i, it in enumerate(donnees["items"], 1):
        texte = "سؤال: %s\nالموضوع: %s\nجواب: %s" % (it["question"], it["theme"] or "-", it["reponse"])
        pid = c.execute("INSERT INTO passages(document_id, page, article, texte, origine) VALUES (?,?,?,?,?)",
                        (DOCUMENT, it.get("page") or 1, "", texte, "page web officielle")).lastrowid
        c.execute("INSERT INTO passages_fts(rowid, contenu) VALUES (?,?)", (pid, normaliser(texte)))
        n += 1
    return n


def indexer_faq(c):
    """Appele par referentiel.indexer : reindexe la FAQ deja collectee (aucun acces reseau)."""
    if not FICHIER.exists():
        return 0
    donnees = json.loads(FICHIER.read_text(encoding="utf-8"))
    _document(donnees)
    return _passages(c, donnees)


def mettre_a_jour(utilisateur, ouvrir=None, pause=1.0):
    """Collecte la FAQ en ligne, remplace ses passages dans l'index et renvoie le bilan."""
    from .referentiel import normaliser
    donnees = collecter(ouvrir, pause)
    if not donnees["items"]:
        raise RuntimeError("aucune question trouvée sur la page de la FAQ (structure du portail modifiée ?)")
    avant = {json.dumps(x, ensure_ascii=False, sort_keys=True) for x in (
        json.loads(FICHIER.read_text(encoding="utf-8"))["items"] if FICHIER.exists() else [])}
    enregistrer(donnees)
    c = db.connexion()
    for r in db.lignes("SELECT id, texte FROM passages WHERE document_id=?", DOCUMENT):
        c.execute("INSERT INTO passages_fts(passages_fts, rowid, contenu) VALUES ('delete', ?, ?)",
                  (r["id"], normaliser(r["texte"])))
    c.execute("DELETE FROM passages WHERE document_id=?", (DOCUMENT,))
    _document(donnees)
    n = _passages(c, donnees)
    c.commit()
    nouvelles = sum(1 for x in donnees["items"] if json.dumps(x, ensure_ascii=False, sort_keys=True) not in avant)
    bilan = {"questions": n, "nouvelles_ou_modifiees": nouvelles,
             "themes": len({x["theme"] for x in donnees["items"] if x["theme"]})}
    db.journaliser(utilisateur, "mise a jour de la FAQ ONMP", "documents", DOCUMENT, donnees=bilan)
    return bilan
