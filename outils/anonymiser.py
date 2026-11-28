"""Copie anonymisee de la base de production pour les environnements de test et de formation (T9.4).

    python -I outils/anonymiser.py test        -> %LOCALAPPDATA%\\afi-agent\\donnees_test\\afi.db
    python -I outils/anonymiser.py formation   -> %LOCALAPPDATA%\\afi-agent\\donnees_formation\\afi.db

Remplace : noms des titulaires, soumissionnaires, intervenants, membres de commissions, correspondants ;
supprime : offres (montants confidentiels), pieces jointes, notifications, journal de l'assistant, comptes
utilisateurs (un compte admin est recree), jeton d'API, cle des sessions. Les montants des marches sont
arrondis au millier. Les procedures, dates et regles sont conservees pour que les tests restent realistes.
Ensuite : Lancer l'application.bat --env test   (port 8001 par defaut, bandeau "ENVIRONNEMENT DE TEST").
"""
import os
import pathlib
import secrets
import shutil
import sqlite3
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent


def main(env):
    if env not in ("test", "formation"):
        sys.exit("Environnement : test ou formation")
    base = pathlib.Path(os.environ.get("LOCALAPPDATA", RACINE)) / "afi-agent"
    source = base / "donnees" / "afi.db"
    cible_dir = base / ("donnees_%s" % env)
    cible_dir.mkdir(parents=True, exist_ok=True)
    cible = cible_dir / "afi.db"
    src = sqlite3.connect(source)
    dst = sqlite3.connect(cible)
    src.backup(dst)
    src.close()
    c = dst
    noms = {}

    def alias(prefixe, nom):
        if not nom:
            return nom
        cle = (prefixe, nom)
        if cle not in noms:
            noms[cle] = "%s %03d" % (prefixe, len([k for k in noms if k[0] == prefixe]) + 1)
        return noms[cle]

    for table, col, prefixe in [("lots", "titulaire", "Entreprise"), ("marches", "titulaire", "Entreprise"),
                                ("intervenants", "nom", "Intervenant"), ("membres_commission", "nom", "Membre"),
                                ("correspondances", "correspondant", "Correspondant"), ("soumissionnaires", "nom", "Soumissionnaire")]:
        for rowid, v in c.execute("SELECT rowid, %s FROM %s" % (col, table)).fetchall():
            c.execute("UPDATE %s SET %s=? WHERE rowid=?" % (table, col), (alias(prefixe, v), rowid))
    c.execute("UPDATE soumissionnaires SET identifiant_fiscal='', adresse=''")
    c.execute("UPDATE seances SET presents=''")
    c.execute("UPDATE marches SET montant_ht=ROUND(montant_ht, -3), montant_ttc=ROUND(montant_ttc, -3)")
    for table in ("offres", "pieces", "notifications", "assistant_journal", "signalements", "connexions_echecs", "utilisateurs"):
        c.execute("DELETE FROM %s" % table)
    c.execute("DELETE FROM parametres WHERE cle IN ('secret_session', 'api_jeton_empreinte', 'smtp_utilisateur')")
    c.execute("UPDATE parametres SET valeur='' WHERE cle='smtp_hote'")
    # Le journal de production n'est pas copie (triggers d'immuabilite : on recree une table vide).
    c.executescript("DROP TRIGGER IF EXISTS journal_immuable_maj; DROP TRIGGER IF EXISTS journal_immuable_sup; DELETE FROM journal;")
    c.commit()
    c.execute("VACUUM")
    c.close()
    for f in ("premier_mot_de_passe.txt", "cle_pieces.key"):
        try:
            (cible_dir / f).unlink()
        except FileNotFoundError:
            pass
    shutil.rmtree(cible_dir / "pieces", ignore_errors=True)
    sys.path.insert(0, str(RACINE / "app"))
    os.environ["AFI_DONNEES"] = str(cible_dir)
    from afi import auth, db, installation  # noqa: E402
    installation.initialiser(print)  # recree triggers, compte admin, secret de session
    mdp = secrets.token_urlsafe(9)
    db.executer("UPDATE utilisateurs SET mot_de_passe=? WHERE login='admin'", auth.hacher(mdp))
    (cible_dir / "premier_mot_de_passe.txt").write_text("Compte : admin\nMot de passe : %s\n" % mdp, encoding="utf-8")
    db.journaliser("anonymisation", "copie anonymisee de la production", "", "", environnement=env, noms_remplaces=len(noms))
    print("Base anonymisee : %s (%d noms remplaces). Identifiants dans premier_mot_de_passe.txt." % (cible, len(noms)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "test")
