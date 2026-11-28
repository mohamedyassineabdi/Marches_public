"""Habilitations par direction et par dossier (cahier des charges, section XI), en plus des droits par role.

Un compte marque « acces restreint » ne voit que les procedures et marches de sa direction et ceux qui lui ont ete
attribues nommement (un marche attribue ouvre aussi sa procedure, et inversement). Les roles de pilotage et de
controle (service des marches, Direction Generale, administrateur juridique, administrateur technique) voient tout.
La confidentialite des offres et des pieces reste regie par le role (voir_confidentiel) et le marquage des pieces.
"""
import re

from . import db

GLOBAUX = {"admin", "marches", "dg", "juridique"}


def restreint(u):
    return bool(u) and bool(u.get("acces_restreint")) and u.get("role") not in GLOBAUX


def _norm(t):
    return re.sub(r"\s+", " ", str(t or "")).strip().lower()


def attribues(u):
    """{'procedure': {ids}, 'marche': {ids}} attribues nommement, etendus aux objets lies."""
    res = {"procedure": set(), "marche": set()}
    for r in db.lignes("SELECT objet, objet_id FROM acces_objets WHERE utilisateur=?", u["login"]):
        res.setdefault(r["objet"], set()).add(r["objet_id"])
    if res["marche"]:
        res["procedure"] |= {r["procedure_id"] for r in db.lignes(
            "SELECT procedure_id FROM marches WHERE procedure_id IS NOT NULL AND id IN (%s)" %
            ",".join(map(str, res["marche"])))}
    if res["procedure"]:
        res["marche"] |= {r["id"] for r in db.lignes("SELECT id FROM marches WHERE procedure_id IN (%s)" %
                                                     ",".join(map(str, res["procedure"])))}
    return res


def visibles(u):
    """None si tout est visible, sinon {'procedure': ids, 'marche': ids}."""
    if not restreint(u):
        return None
    res = attribues(u)
    direction = _norm(u.get("direction"))
    if direction:
        for table, objet in (("procedures", "procedure"), ("marches", "marche")):
            res[objet] |= {r["id"] for r in db.lignes("SELECT id, direction FROM %s" % table)
                           if _norm(r["direction"]) == direction}
        # un marche de la direction ouvre sa procedure (et inversement)
        res["procedure"] |= {r["procedure_id"] for r in db.lignes("SELECT id, procedure_id FROM marches")
                             if r["id"] in res["marche"] and r["procedure_id"]}
        res["marche"] |= {r["id"] for r in db.lignes("SELECT id, procedure_id FROM marches")
                          if r["procedure_id"] in res["procedure"]}
    return res


def peut_voir(u, objet, oid, vis=None):
    vis = visibles(u) if vis is None else vis
    return vis is None or int(oid) in vis.get(objet, set())


def filtrer(u, lignes, objet, cle="id"):
    vis = visibles(u)
    return lignes if vis is None else [l for l in lignes if l.get(cle) in vis.get(objet, set())]


RE_LIEN = re.compile(r"^/(procedures|marches)/(\d+)")


def objet_du_lien(lien):
    m = RE_LIEN.match(lien or "")
    return (("procedure" if m.group(1) == "procedures" else "marche"), int(m.group(2))) if m else (None, None)


def filtrer_alertes(u, alertes):
    vis = visibles(u)
    if vis is None:
        return list(alertes)
    res = []
    for a in alertes:
        objet, oid = objet_du_lien(a.get("lien"))
        if objet and oid in vis[objet]:
            res.append(a)
    return res


def enregistrer_attributions(utilisateur, references, par):
    """Remplace les dossiers attribues a un compte a partir de references d'AO ou de marches. Renvoie les inconnues."""
    db.executer("DELETE FROM acces_objets WHERE utilisateur=?", utilisateur)
    inconnues = []
    for ref in [r.strip() for r in re.split(r"[,;\n]", references or "") if r.strip()]:
        pid = db.valeur("SELECT id FROM procedures WHERE reference=?", ref)
        mid = db.valeur("SELECT id FROM marches WHERE reference=?", ref)
        if not pid and not mid:
            inconnues.append(ref)
        for objet, oid in (("procedure", pid), ("marche", mid)):
            if oid:
                db.executer("INSERT OR IGNORE INTO acces_objets(utilisateur, objet, objet_id, accorde_par, accorde_le) "
                            "VALUES (?,?,?,?,?)", utilisateur, objet, oid, par, db.maintenant())
    db.journaliser(par, "attribution de dossiers", "utilisateurs", utilisateur, references=references,
                   inconnues=inconnues)
    return inconnues


def references_attribuees(login):
    refs = [r["reference"] for r in db.lignes(
        "SELECT p.reference FROM acces_objets a JOIN procedures p ON p.id=a.objet_id WHERE a.utilisateur=? "
        "AND a.objet='procedure' UNION SELECT m.reference FROM acces_objets a JOIN marches m ON m.id=a.objet_id "
        "WHERE a.utilisateur=? AND a.objet='marche'", login, login)]
    return ", ".join(r for r in refs if r)
