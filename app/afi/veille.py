"""Veille du portail national de la commande publique (annexe 1.3) : releve chaque jour ouvrable, meme sans nouveaute.

La collecte ne vaut pas validation : chaque nouveaute attend la decision de l'administrateur juridique.
"""
import hashlib
import html
import json
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request

from . import calendrier as cal
from . import db

AGENT = {"User-Agent": "DocCollector/1.0"}
# Exception accordee par l'equipe AFI le 27/11/2026 (certificat expire le 16/11/2026) : seule la date est ignoree.
CERTIFICAT_EXPIRE_AUTORISE = {"www.marchespublics.gov.tn"}
SOURCES = [
    ("Legislation", "https://www.marchespublics.gov.tn/fr/legislation", "legislation"),
    ("Documentation", "https://www.marchespublics.gov.tn/fr/documentation", "documentation"),
    ("Guides acheteurs", "https://www.marchespublics.gov.tn/fr/guides-pour-les-acheteurs-publics", "guides"),
    ("FAQ", "https://www.marchespublics.gov.tn/fr/faq-84", "faq"),
    ("Plan du site", "https://www.marchespublics.gov.tn/fr/plan-du-site", "rubriques"),
    ("الإطار القانوني والترتيبي", "https://www.marchespublics.gov.tn/ar/الإطار-القانوني-والترتيبي-", "legislation"),
    ("وثائق نموذجية", "https://www.marchespublics.gov.tn/ar/وثائق-نموذجية", "modeles"),
]


class MemeSite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        cible = urllib.parse.urlsplit(newurl)
        if cible.scheme != "https" or cible.hostname not in CERTIFICAT_EXPIRE_AUTORISE:
            raise ValueError("redirection refusee vers %s" % newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def ouvrir(url, delai=60):
    p = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(p.path, safe="/%()-"), p.query, ""))
    req = urllib.request.Request(url, headers=AGENT)
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            return r.read(5_000_000).decode("utf-8", "replace"), "valide"
    except urllib.error.URLError as e:
        if not (getattr(e.reason, "verify_code", None) == 10 and p.hostname in CERTIFICAT_EXPIRE_AUTORISE):
            raise
    ctx = ssl.create_default_context()
    ctx.verify_flags |= 0x200000  # X509_V_FLAG_NO_CHECK_TIME : seule la date d'expiration est ignoree
    with urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), MemeSite()).open(req, timeout=delai) as r:
        return r.read(5_000_000).decode("utf-8", "replace"), "expire (exception autorisee)"


def liens(page, base):
    res = {}
    for href, texte in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', page, re.S | re.I):
        url = urllib.parse.urljoin(base, html.unescape(href))
        if urllib.parse.urlsplit(url).hostname != urllib.parse.urlsplit(base).hostname:
            continue
        titre = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", texte))).strip()
        if titre and len(titre) > 3 and not re.search(r"(facebook|twitter|login|connexion|search|recherche)", url, re.I):
            res[url] = titre[:250]
    return res


MAX_SOURCES = 40
# Pages de rubrique (liste de documents) reperees dans le plan du site : chemins courts, sans fichier a telecharger.
RE_RUBRIQUE = re.compile(r"^/(fr|ar)/[^/?]+/?$")


def incidence_proposee(titre):
    """Dispositions et regles potentiellement affectees par une nouveaute (proposition a valider)."""
    from . import referentiel
    try:
        res = referentiel.rechercher(titre, 5, natures=["loi", "decret", "arrete", "ccag", "circulaire"])
    except Exception:
        return ""
    arts = sorted({"%s art. %s" % (r["titre"][:60], r["article"]) for r in res if r.get("article")})[:4]
    regles = []
    for r in db.lignes("SELECT code, article FROM regles"):
        for a in arts:
            num = a.split("art. ")[-1]
            if re.search(r"\b%s\b" % re.escape(num), r["article"] or "") and "2014" in a:
                regles.append(r["code"])
    txt = ("Textes proches : " + " ; ".join(arts)) if arts else "Aucun texte proche trouve automatiquement"
    if regles:
        txt += ". Regles a revoir : " + ", ".join(sorted(set(regles)))
    return txt + " (proposition automatique, a valider)."


def decouvrir_rubriques(actuels, rid, signaler=True, deja_vus=()):
    """Ajoute comme sources les nouvelles rubriques du plan du site (aucune liste figee, annexe 1, B)."""
    connues = {s["url"] for s in db.lignes("SELECT url FROM veille_sources")}
    n = 0
    for url, titre in actuels.items():
        chemin = urllib.parse.urlsplit(url).path
        if url in connues or not RE_RUBRIQUE.match(urllib.parse.unquote(chemin)) or len(connues) + n >= MAX_SOURCES:
            continue
        db.executer("INSERT OR IGNORE INTO veille_sources(nom, url, rubrique, statut) VALUES (?,?,?,?)", titre[:80], url,
                    "decouverte", "nouvelle rubrique")
        if signaler and url not in deja_vus:
            db.executer("INSERT INTO veille_nouveautes(releve_id, source, titre, url, detecte_le, categorie, resume) VALUES "
                    "(?,?,?,?,?,?,?)", rid, "Plan du site", "Nouvelle rubrique : %s" % titre, url, db.maintenant(),
                    "rubrique", "Rubrique ajoutee automatiquement a la veille.")
        n += 1
    return n


def semer():
    for nom, url, rub in SOURCES:
        db.executer("INSERT OR IGNORE INTO veille_sources(nom, url, rubrique) VALUES (?,?,?)", nom, url, rub)


def releve(declenche_par="automatique"):
    semer()
    details, nouveautes, erreurs = [], 0, 0
    rid = db.executer("INSERT INTO veille_releves(date, resume, details, declenche_par) VALUES (?,?,?,?)",
                      db.maintenant(), "en cours", "[]", declenche_par)
    for s in db.lignes("SELECT * FROM veille_sources"):
        try:
            page, certificat = ouvrir(s["url"])
        except Exception as e:
            erreurs += 1
            details.append({"source": s["nom"], "etat": "inaccessible", "erreur": str(e)[:200]})
            db.executer("UPDATE veille_sources SET derniere_verification=?, statut=? WHERE id=?", db.maintenant(),
                        "inaccessible", s["id"])
            continue
        actuels = liens(page, s["url"])
        anciens = json.loads(s["liens"] or "[]")
        premier = not anciens
        nouveaux = [u for u in actuels if u not in set(anciens)]
        retires = [u for u in anciens if u not in actuels]
        if not premier:
            for u in nouveaux:
                db.executer("INSERT INTO veille_nouveautes(releve_id, source, titre, url, detecte_le, categorie, incidence) "
                            "VALUES (?,?,?,?,?,?,?)", rid, s["nom"], actuels[u], u, db.maintenant(), s["rubrique"],
                            incidence_proposee(actuels[u]))
                nouveautes += 1
            for u in retires:
                db.executer("INSERT INTO veille_nouveautes(releve_id, source, titre, url, detecte_le, categorie, resume) "
                            "VALUES (?,?,?,?,?,?,?)", rid, s["nom"], "Lien retire de la page : %s" % u, u, db.maintenant(),
                            "retrait", "Publication retiree ou deplacee : verifier si un texte du referentiel est abroge.")
                nouveautes += 1
        if s["rubrique"] == "rubriques":
            nouveautes += decouvrir_rubriques(actuels, rid, deja_vus=set(anciens)) if not premier else 0
            if premier:
                decouvrir_rubriques(actuels, rid, signaler=False)
        empreinte = hashlib.sha256(page.encode()).hexdigest()
        db.executer("UPDATE veille_sources SET empreinte=?, liens=?, derniere_verification=?, statut=? WHERE id=?",
                    empreinte, json.dumps(sorted(actuels), ensure_ascii=False), db.maintenant(),
                    "certificat " + certificat, s["id"])
        details.append({"source": s["nom"], "etat": "etat initial enregistre" if premier else "verifiee",
                        "liens": len(actuels), "nouveaux": 0 if premier else len(nouveaux),
                        "retires": 0 if premier else len(retires), "page_modifiee": empreinte != s["empreinte"],
                        "certificat": certificat})
    resume = ("Aucune nouvelle publication detectee." if not nouveautes else "%d nouveaute(s) a examiner." % nouveautes)
    if erreurs:
        resume += " %d source(s) inaccessible(s)." % erreurs
    db.executer("UPDATE veille_releves SET resume=?, details=? WHERE id=?", resume,
                json.dumps(details, ensure_ascii=False), rid)
    db.journaliser("veille", "releve", "veille", rid, resume=resume)
    return {"id": rid, "resume": resume, "details": details}


def releve_du_jour_fait():
    return bool(db.valeur("SELECT COUNT(*) FROM veille_releves WHERE substr(date,1,10)=? AND resume!='en cours'",
                          cal.aujourdhui().isoformat()))


def a_faire_aujourdhui():
    return cal.ouvrable(cal.aujourdhui()) and not releve_du_jour_fait()
