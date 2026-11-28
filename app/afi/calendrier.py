"""Calcul de dates : jours calendaires ou ouvrables, jours feries, detail verifiable."""
import contextvars
import datetime

from . import db

# Jours feries tunisiens. Les fetes religieuses dependent de l'observation lunaire :
# dates estimees, a confirmer par le calendrier officiel (statut "a confirmer").
FERIES_PAR_DEFAUT = {
    "fixes": [("01-01", "Jour de l'an"), ("03-20", "Fete de l'independance"), ("04-09", "Fete des martyrs"),
              ("05-01", "Fete du travail"), ("07-25", "Fete de la Republique"), ("08-13", "Fete de la femme"),
              ("10-15", "Fete de l'evacuation"), ("12-17", "Fete de la revolution")],
    "mobiles": [("2026-03-20", "Aid el Fitr (estime)"), ("2026-03-21", "Aid el Fitr, 2e jour (estime)"),
                ("2026-05-27", "Aid el Idha (estime)"), ("2026-05-28", "Aid el Idha, 2e jour (estime)"),
                ("2026-06-16", "Ras el Am el Hijri (estime)"), ("2026-08-25", "Mouled (estime)"),
                ("2027-03-10", "Aid el Fitr (estime)"), ("2027-03-11", "Aid el Fitr, 2e jour (estime)"),
                ("2027-05-17", "Aid el Idha (estime)"), ("2027-05-18", "Aid el Idha, 2e jour (estime)"),
                ("2027-06-06", "Ras el Am el Hijri (estime)"), ("2027-08-15", "Mouled (estime)")],
}


def semer_feries(annees=(2025, 2026, 2027, 2028)):
    for a in annees:
        for md, lib in FERIES_PAR_DEFAUT["fixes"]:
            db.executer("INSERT OR IGNORE INTO jours_feries(date, libelle, statut) VALUES (?,?,?)",
                        "%d-%s" % (a, md), lib, "a confirmer")
    for d, lib in FERIES_PAR_DEFAUT["mobiles"]:
        db.executer("INSERT OR IGNORE INTO jours_feries(date, libelle, statut) VALUES (?,?,?)", d, lib, "a confirmer")


def feries():
    return {r["date"]: r["libelle"] for r in db.lignes("SELECT date, libelle FROM jours_feries")}


def jours_repos():
    """Jours de la semaine non ouvrables (0 = lundi). Parametre, par defaut samedi et dimanche."""
    v = db.parametre("jours_repos", "5,6")
    return {int(x) for x in v.split(",") if x.strip() != ""}


def en_date(valeur):
    if valeur in (None, ""):
        return None
    if isinstance(valeur, datetime.datetime):
        return valeur.date()
    if isinstance(valeur, datetime.date):
        return valeur
    texte = str(valeur).strip()[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d"):
        try:
            return datetime.datetime.strptime(texte, fmt).date()
        except ValueError:
            pass
    return None


def ouvrable(d, fer=None, repos=None):
    fer = feries() if fer is None else fer
    repos = jours_repos() if repos is None else repos
    return d.weekday() not in repos and d.isoformat() not in fer


def decaler(depart, duree, unite="calendaires", sens="apres", report_ferie=False):
    """Renvoie (date, etapes) ; etapes explique le calcul pour verification humaine."""
    depart = en_date(depart)
    if depart is None or duree is None:
        return None, ["Date de depart ou duree manquante : calcul impossible."]
    fer, repos = feries(), jours_repos()
    pas = 1 if sens == "apres" else -1
    etapes = ["Point de depart : %s (jour non compte)." % depart.strftime("%d/%m/%Y")]
    if unite == "ouvrables":
        d, comptes, sautes = depart, 0, []
        while comptes < duree:
            d += datetime.timedelta(days=pas)
            if ouvrable(d, fer, repos):
                comptes += 1
            else:
                sautes.append(d)
        etapes.append("%d jours ouvrables %s ; jours non ouvrables ignores : %d%s." % (
            duree, "apres" if pas > 0 else "avant", len(sautes),
            " (dont feries : %s)" % ", ".join(fer[x.isoformat()] for x in sautes if x.isoformat() in fer)
            if any(x.isoformat() in fer for x in sautes) else ""))
    else:
        d = depart + datetime.timedelta(days=pas * duree)
        etapes.append("%d jours calendaires %s." % (duree, "apres" if pas > 0 else "avant"))
        if report_ferie:
            initial = d
            while not ouvrable(d, fer, repos):
                d += datetime.timedelta(days=pas)
            if d != initial:
                etapes.append("Echeance un jour non ouvrable (%s) : reportee au %s." % (
                    initial.strftime("%d/%m/%Y"), d.strftime("%d/%m/%Y")))
    etapes.append("Echeance : %s." % d.strftime("%d/%m/%Y"))
    return d, etapes


def ecart_jours(debut, fin):
    a, b = en_date(debut), en_date(fin)
    return None if a is None or b is None else (b - a).days


def jours_ouvrables_entre(debut, fin):
    a, b = en_date(debut), en_date(fin)
    if a is None or b is None:
        return None
    fer, repos = feries(), jours_repos()
    n, d = 0, a
    while d < b:
        d += datetime.timedelta(days=1)
        n += ouvrable(d, fer, repos)
    return n


# Date de reference d'un calcul (reconstitution de la situation a une date passee) : propre a chaque requete.
DATE_REFERENCE = contextvars.ContextVar("date_reference", default=None)


def aujourdhui():
    ref = DATE_REFERENCE.get()
    if ref:
        return ref
    forcee = db.parametre("date_du_jour")
    return en_date(forcee) if forcee else datetime.date.today()


def fr(d):
    d = en_date(d)
    return d.strftime("%d/%m/%Y") if d else ""
