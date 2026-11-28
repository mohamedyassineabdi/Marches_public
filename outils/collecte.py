"""Collecte des documents officiels listes dans sources.csv.

Chaque document est range dans son propre dossier corpus/<categorie>/<id>/ et
trace dans corpus/manifest.csv (URL, date de collecte, taille, empreinte).
La verification des certificats HTTPS reste active. Seule exception : pour les
sites listes dans CERTIFICAT_EXPIRE_AUTORISE, un certificat dont la date est
depassee est tolere. La chaine de signature et le nom du site restent verifies,
et le manifeste signale chaque fichier obtenu de cette facon.

Usage : python -I outils/collecte.py
Relancer le script ne retelecharge que les documents absents ou en echec.
Avec --verifier, il retelecharge tout et signale les contenus qui ont change.
"""
import csv
import datetime
import hashlib
import io
import pathlib
import ssl
import sys
import time
import zipfile
import urllib.error
import urllib.parse
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parent.parent
SOURCES = RACINE / "outils" / "sources.csv"
CORPUS = RACINE / "corpus"
DEPOT = RACINE / "depot_manuel"
MANIFESTE = CORPUS / "manifest.csv"
AGENT = {"User-Agent": "DocCollector/1.0"}
PAUSE_SECONDES = 3
TAILLE_MAX = 60 * 1024 * 1024
CHAMPS = ["id", "categorie", "titre", "url", "editeur", "nature_source", "langue",
          "fichier", "date_collecte", "octets", "sha256", "certificat", "statut", "validation_juridique"]

# Autorisation donnee par l'equipe AFI le 27/11/2026, certificat expire le 16/11/2026.
# Retirer le site de cette liste des que son certificat est renouvele.
CERTIFICAT_EXPIRE_AUTORISE = {"www.marchespublics.gov.tn"}
DRAPEAU_SANS_DATE = 0x200000  # X509_V_FLAG_NO_CHECK_TIME d'OpenSSL
CERTIFICAT_PERIME = 10        # code d'erreur OpenSSL "certificate has expired"


def encoder_url(url):
    p = urllib.parse.urlsplit(url)
    chemin = urllib.parse.quote(p.path, safe="/%()")
    return urllib.parse.urlunsplit((p.scheme, p.netloc, chemin, p.query, ""))


class MemeSite(urllib.request.HTTPRedirectHandler):
    """Refuse qu'une redirection sorte du site pour lequel l'exception est accordee."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        cible = urllib.parse.urlsplit(newurl)
        if cible.scheme != "https" or cible.hostname not in CERTIFICAT_EXPIRE_AUTORISE:
            raise ValueError("redirection refusee vers %s" % newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def ouvrir(url, delai=120):
    """Renvoie (contenu, etat_du_certificat)."""
    requete = urllib.request.Request(encoder_url(url), headers=AGENT)
    try:
        with urllib.request.urlopen(requete, timeout=delai) as reponse:
            return reponse.read(TAILLE_MAX + 1), "valide"
    except urllib.error.URLError as erreur:
        perime = getattr(erreur.reason, "verify_code", None) == CERTIFICAT_PERIME
        if not (perime and urllib.parse.urlsplit(url).hostname in CERTIFICAT_EXPIRE_AUTORISE):
            raise
    contexte = ssl.create_default_context()
    contexte.verify_flags |= DRAPEAU_SANS_DATE
    ouvreur = urllib.request.build_opener(urllib.request.HTTPSHandler(context=contexte), MemeSite())
    with ouvreur.open(requete, timeout=delai) as reponse:
        return reponse.read(TAILLE_MAX + 1), "EXPIRE (exception autorisee)"


def extension(contenu):
    """Type reel du fichier d'apres ses premiers octets ; les pages web sont refusees."""
    if contenu.startswith(b"%PDF"):
        return "pdf"
    if contenu.startswith(b"\xd0\xcf\x11\xe0"):
        return "doc"
    if contenu.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if contenu.startswith(b"Rar!"):
        return "rar"
    if contenu.startswith(b"PK\x03\x04"):
        noms = zipfile.ZipFile(io.BytesIO(contenu)).namelist()
        if any(n.startswith("word/") for n in noms):
            return "docx"
        if any(n.startswith("xl/") for n in noms):
            return "xlsx"
        return "zip"
    raise ValueError("la reponse n'est pas un document")


def telecharger(url):
    if url.startswith("depot:"):
        # Fichier telecharge a la main et place dans depot_manuel/.
        chemin = DEPOT / pathlib.Path(url[len("depot:"):]).name
        contenu, certificat = chemin.read_bytes(), "non applicable (depot manuel)"
    else:
        contenu, certificat = ouvrir(url)
    if len(contenu) > TAILLE_MAX:
        raise ValueError("fichier trop volumineux")
    return contenu, extension(contenu), certificat


def lire_csv(chemin):
    if not chemin.exists():
        return []
    with chemin.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main():
    verifier = "--verifier" in sys.argv
    anciens = {ligne["id"]: ligne for ligne in lire_csv(MANIFESTE)}
    lignes = []
    for source in lire_csv(SOURCES):
        ancien = anciens.get(source["id"], {})
        dossier = CORPUS / source["categorie"] / source["id"]
        deja = RACINE / ancien["fichier"] if ancien.get("fichier") else None
        if deja and deja.exists() and ancien.get("statut") == "collecte" and not verifier:
            lignes.append(dict(ancien, certificat=ancien.get("certificat") or "valide", **source))
            continue
        ligne = dict(source, fichier="", date_collecte=datetime.datetime.now().isoformat(timespec="seconds"),
                     octets="", sha256="", validation_juridique=ancien.get("validation_juridique") or "non validee")
        try:
            contenu, ext, certificat = telecharger(source["url"])
            fichier = dossier / ("original." + ext)
            empreinte = hashlib.sha256(contenu).hexdigest()
            if ancien.get("sha256") and ancien["sha256"] != empreinte:
                # L'ancienne version est conservee a cote de la nouvelle.
                if deja and deja.exists():
                    deja.replace(dossier / ("version_%s%s" % (ancien["sha256"][:12], deja.suffix)))
                ligne["validation_juridique"] = "A REVALIDER : contenu modifie"
            fichier.parent.mkdir(parents=True, exist_ok=True)
            fichier.write_bytes(contenu)
            ligne.update(fichier=fichier.relative_to(RACINE).as_posix(), octets=str(len(contenu)),
                         sha256=empreinte, certificat=certificat, statut="collecte")
        except Exception as erreur:
            # Un echec ne doit pas effacer la trace d'une collecte precedente.
            if ancien.get("sha256"):
                ligne = dict(ancien, **source)
            ligne["statut"] = "echec : %s" % erreur
        print("%-32s %s %s" % (source["id"], ligne["statut"], ligne["octets"]), flush=True)
        lignes.append(ligne)
        time.sleep(PAUSE_SECONDES)

    CORPUS.mkdir(exist_ok=True)
    with MANIFESTE.open("w", encoding="utf-8-sig", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=CHAMPS, delimiter=";", extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
    reussis = sum(1 for ligne in lignes if ligne["statut"] == "collecte")
    print("%d documents sur %d disponibles. Manifeste : %s" % (reussis, len(lignes), MANIFESTE))


if __name__ == "__main__":
    main()
