"""Initialisation : schema, regles, jours feries, comptes, import initial et index documentaire."""
import secrets

from . import auth, calendrier, coherence, config, controles, db, evaluation, notifications, referentiel, regles

COMMISSIONS = [
    ("Commission d'ouverture des offres", "ouverture", "Art. 58 a 60"),
    ("Commission d'evaluation des offres", "evaluation", "Art. 63 a 71"),
    ("Commission d'achats specifique aux marches a procedure simplifiee", "achats_simplifiee", "Art. 51"),
    ("Commission interne de controle des marches de l'AFI", "controle_interne", "Art. 161, 163, 164"),
    ("Commission superieure de controle et d'audit des marches", "controle_superieure", "Art. 148, 163, 164"),
    ("Conseil d'administration de l'AFI", "conseil", "Art. 163"),
]


def initialiser(afficher=print):
    db.initialiser()
    regles.semer()
    calendrier.semer_feries()
    controles.semer_parcours()
    notifications.semer()
    coherence.semer_versions()
    evaluation.semer()
    referentiel.appliquer_statuts()
    if not db.valeur("SELECT COUNT(*) FROM commissions"):
        for nom, type_, fond in COMMISSIONS:
            db.executer("INSERT INTO commissions(nom, type, fondement, notes) VALUES (?,?,?,?)", nom, type_, fond,
                        "Composition et decision de creation a renseigner (non fournies).")
    if not db.valeur("SELECT COUNT(*) FROM utilisateurs"):
        mdp = secrets.token_urlsafe(9)
        auth.creer_utilisateur("admin", "Administrateur", "admin", mdp)
        fichier = config.DONNEES / "premier_mot_de_passe.txt"
        fichier.write_text("Compte : admin\nMot de passe : %s\nChangez-le apres la premiere connexion.\n" % mdp,
                           encoding="utf-8")
        afficher("Compte administrateur cree. Identifiants dans : %s" % fichier)
    if not db.parametre("secret_session"):
        db.executer("INSERT INTO parametres(cle, valeur, libelle) VALUES ('secret_session', ?, 'Cle des sessions')",
                    secrets.token_hex(32))
