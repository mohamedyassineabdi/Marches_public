"""Coherence du referentiel : contradictions entre regles, notes internes, seuils et sources (T3.9, annexe 3),
et version d'un article applicable a la date des faits (test de version temporelle).

Principe du cahier des charges : en cas de contradiction, le systeme expose les sources en presence, signale le
conflit et demande une validation humaine ; il ne tranche pas silencieusement. Une note interne contraire a un
texte superieur est bloquee : elle ne peut pas etre presentee comme regle applicable.
"""
import datetime

from . import calendrier as cal
from . import db

REF = datetime.date(2026, 1, 5)  # date de reference fixe pour comparer des durees exprimees en unites differentes


def _fin(duree, unite, sens):
    d, _ = cal.decaler(REF, int(duree), unite or "calendaires", sens or "apres")
    return d


def conflit_note(note, regles=None):
    """Explication du conflit entre une note interne et les regles superieures, ou '' s'il n'y en a pas."""
    if not note.get("duree_proposee"):
        return ""
    R = regles or {r["code"]: r for r in db.lignes("SELECT * FROM regles")}
    conflits = []
    for code in [c.strip() for c in (note.get("regles_liees") or "").replace(";", ",").split(",") if c.strip()]:
        r = R.get(code)
        if not r:
            continue
        sup = R.get(r.get("regle_superieure") or "") if r["categorie"] != "reglementaire" else r
        if not sup or sup.get("duree") is None:
            continue
        note_fin = _fin(note["duree_proposee"], note.get("unite"), sup["sens"])
        sup_fin = _fin(sup["duree"], sup["unite"], sup["sens"])
        if sup["sens"] == "apres" and note_fin > sup_fin:
            conflits.append("%s : la note fixe %s jours %s, plus long que le maximum de %s jours %s (%s %s)." % (
                code, note["duree_proposee"], note.get("unite"), sup["duree"], sup["unite"], sup["source"], sup["article"]))
        if sup["sens"] == "avant" and note_fin > sup_fin:
            conflits.append("%s : la note fixe %s jours %s avant, moins que le minimum de %s jours %s (%s %s)." % (
                code, note["duree_proposee"], note.get("unite"), sup["duree"], sup["unite"], sup["source"], sup["article"]))
    return " ".join(conflits)


def contradictions():
    """Liste des incoherences : [{type, gravite, objet, lien, detail}]."""
    res = []
    R = {r["code"]: r for r in db.lignes("SELECT * FROM regles")}

    def ajoute(type_, gravite, objet, lien, detail):
        res.append({"type": type_, "gravite": gravite, "objet": objet, "lien": lien, "detail": detail})

    # 1. Notes internes contraires a un texte superieur
    for n in db.lignes("SELECT * FROM notes_internes"):
        c = conflit_note(n, R)
        if c:
            ajoute("Note interne contraire a un texte superieur", "bloquant", "Note %s" % (n["reference"] or n["id"]),
                   "/notes", c + " La note ne peut pas etre appliquee ; validation juridique requise.")
    # 2. Regles internes plus longues que la regle superieure liee ; regle active dont la source est abrogee
    for r in R.values():
        sup = R.get(r.get("regle_superieure") or "")
        if sup and r.get("duree") is not None and sup.get("duree") is not None:
            if _fin(r["duree"], r["unite"], sup["sens"]) > _fin(sup["duree"], sup["unite"], sup["sens"]):
                ajoute("Regle interne contraire a la regle superieure", "bloquant", r["code"], "/regles#%s" % r["code"],
                       "%s (%s jours %s) depasse %s (%s jours %s, %s)." % (r["code"], r["duree"], r["unite"], sup["code"],
                                                                         sup["duree"], sup["unite"], sup["article"]))
        if r["code"] == "EVAL_RAPPORT" and r["actif"] and not db.valeur(
                "SELECT COUNT(*) FROM notes_internes WHERE statut='validee' AND regles_liees LIKE '%EVAL_RAPPORT%'"):
            ajoute("Delai interne actif sans note validee", "bloquant", r["code"], "/regles#EVAL_RAPPORT",
                   "Le delai interne de 15 jours ne peut etre actif qu'avec une note de la DG validee (annexe 3).")
        if r["statut"] == "validee" and "a verifier" in (r["article"] or ""):
            ajoute("Regle validee dont la source est marquee a verifier", "attention", r["code"], "/regles#%s" % r["code"],
                   "Article indique : %s." % r["article"])
    # 3. Seuils : bornes incoherentes, fourchettes qui ne se suivent pas
    seuils = db.lignes("SELECT * FROM seuils")
    for s in seuils:
        if s["minimum"] is not None and s["maximum"] is not None and s["minimum"] > s["maximum"]:
            ajoute("Seuil incoherent", "bloquant", "%s / %s" % (s["type"], s["nature"]), "/regles#seuils",
                   "Minimum %s superieur au maximum %s." % (s["minimum"], s["maximum"]))
    ecrit = {s["nature"]: s for s in seuils if s["type"] == "marche_ecrit"}
    for s in (x for x in seuils if x["type"] == "simplifiee"):
        e = ecrit.get(s["nature"])
        if e and e["minimum"] is not None and s["minimum"] is not None and e["minimum"] != s["minimum"]:
            ajoute("Fourchettes non contigues", "attention", s["nature"], "/regles#seuils",
                   "Seuil du marche ecrit (%s) different du bas de la procedure simplifiee (%s) : zone non couverte "
                   "ou chevauchement." % (e["minimum"], s["minimum"]))
    # 4. Sources : documents remplaces encore marques en vigueur, doublons, documents internes valides non dates
    docs = {d["id"]: d for d in db.lignes("SELECT * FROM documents")}
    for d in docs.values():
        if d.get("remplace_par") and d["statut"] not in ("abroge", "remplace"):
            ajoute("Source remplacee encore en vigueur", "attention", d["titre"], "/referentiel/%s" % d["id"],
                   "Le document est indique comme remplace par %s mais son statut est '%s'." % (d["remplace_par"], d["statut"]))
        if d["nature"] == "interne" and (d.get("validation") or "").startswith("validee") and not d.get("date_texte"):
            ajoute("Document interne valide sans date", "attention", d["titre"], "/referentiel/%s" % d["id"],
                   "Date et reference de la note a renseigner pour l'appliquer a la date des faits.")
    vus = {}
    for d in docs.values():
        if d.get("sha256"):
            vus.setdefault(d["sha256"], []).append(d)
    for groupe in vus.values():
        if len(groupe) > 1 and len({g["statut"] for g in groupe}) > 1:
            ajoute("Doublon avec statuts differents", "attention", ", ".join(g["id"] for g in groupe), "/referentiel",
                   "Fichiers identiques qualifies differemment : %s." % ", ".join("%s=%s" % (g["id"], g["statut"]) for g in groupe))
    # 5. Regles citant une version modifiee : rappel des articles modifies
    for v in db.lignes("SELECT * FROM versions_articles WHERE date_fin IS NULL OR date_fin=''"):
        for r in R.values():
            if r["article"].replace(" ", "").lower().startswith("art.%s" % v["article"]) and v["date_debut"] > (r.get("date_effet") or "") \
                    and v["document_id"] != "jort_2014_022_fr" and "2018-416" not in (r["article"] + r["version"]):
                ajoute("Regle fondee sur un article modifie", "attention", r["code"], "/regles#%s" % r["code"],
                       "L'art. %s a une version en vigueur depuis le %s (%s)." % (v["article"], cal.fr(v["date_debut"]), v["source"]))
    return res


# ------------------------------------------------------------------ versions des articles
# Verifiees sur le JORT n 22 du 18/03/2014 et sur le decret 2018-416 (JORT n 38 du 11/05/2018, page 1412).
VERSIONS = [
    ("decret_2014_1039", "53", "1 a 3", "jort_2014_022_fr", "2014-03-18", "2018-05-10",
     "Publicite : presse et site des marches publics, 30 jours au moins avant la date limite (15 en urgence) ; "
     "TUNEPS pour les achats electroniques.", "", "Decret 2014-1039, version initiale (JORT n 22/2014)"),
    ("decret_2014_1039", "53", "1 a 3", "mp_decret_2018_416_fr", "2018-05-11", None,
     "Publicite a travers TUNEPS, par voie de presse et sur le site des marches publics, 30 jours au moins avant la "
     "date limite (15 en urgence).",
     "L'avis d'appel a la concurrence est publie trente (30) jours au moins avant la date limite fixee de reception des "
     "offres a travers le systeme d'achat en ligne TUNEPS et par voie de presse et sur le site web des marches publics "
     "de la haute instance de la commande publique. Ce delai peut etre ramene a 15 jours en cas d'urgence dument "
     "justifiee. Le lancement de l'appel a la concurrence a travers le systeme en ligne TUNEPS est effectue "
     "conformement aux articles 77 et suivants du present decret gouvernemental.",
     "Decret 2018-416 du 11/05/2018, art. 1 (JORT n 38/2018) ; date d'effet a confirmer (publication)"),
    ("decret_2014_1039", "77", "2", "mp_decret_2018_416_fr", "2018-09-01", None,
     "Passation obligatoire a travers TUNEPS pour les entreprises publiques, selon le manuel de procedures approuve, "
     "sauf empechement technique, urgent et imprevisible.",
     "Sont passes obligatoirement a travers le systeme d'achat en ligne TUNEPS, les marches publics des ministeres, des "
     "collectivites locales, des etablissements publics, des etablissements publics a caractere non administratif et "
     "des entreprises publiques conformement a un manuel de procedures elabore par la haute instance de la commande "
     "publique, et approuve par arrete du president du gouvernement publie au JORT, sauf les cas d'empechements d'ordre "
     "technique, urgent et imprevisible.",
     "Decret 2018-416, art. 2 et 3 (en vigueur le 1er septembre 2018 pour les entreprises publiques)"),
]


def semer_versions():
    for texte, art, par, doc, debut, fin, resume, extrait, source in VERSIONS:
        db.executer("INSERT OR IGNORE INTO versions_articles(texte, article, paragraphe, document_id, date_debut, date_fin, "
                    "resume, extrait, source) VALUES (?,?,?,?,?,?,?,?,?)", texte, art, par, doc, debut, fin, resume,
                    extrait, source)


def version_applicable(article, date_faits, texte="decret_2014_1039"):
    """Versions de l'article applicables a la date des faits ; [] si l'article n'a pas de version enregistree
    (on suppose alors la version initiale, avec un avertissement)."""
    d = cal.en_date(date_faits) or cal.aujourdhui()
    res = []
    for v in db.lignes("SELECT * FROM versions_articles WHERE texte=? AND article=? ORDER BY date_debut", texte, str(article)):
        debut, fin = cal.en_date(v["date_debut"]), cal.en_date(v["date_fin"]) if v["date_fin"] else None
        v["applicable"] = bool(debut <= d and (fin is None or d <= fin))
        res.append(v)
    return res


def versions_pour_date(article, date_faits):
    vs = version_applicable(article, date_faits)
    if not vs:
        return {"article": article, "date": cal.fr(date_faits), "versions": [],
                "conclusion": "Aucune modification enregistree pour cet article : version initiale (JORT n 22/2014), "
                              "sous reserve d'une consolidation verifiee par le referent juridique."}
    app = [v for v in vs if v["applicable"]]
    return {"article": article, "date": cal.fr(date_faits), "versions": vs,
            "conclusion": ("Version applicable au %s : %s." % (cal.fr(date_faits), app[0]["source"])) if app else
            "Aucune version enregistree ne couvre cette date : verifier."}
