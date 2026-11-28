"""Genere MANUEL_PROCEDURES.md (manuel de procedures numeriques, dont la procedure simplifiee de l'art. 51) a partir
des etapes parametrees dans l'application et du referentiel des delais.   python -I outils/manuel.py"""
import datetime
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "app"))

from afi import db, installation  # noqa: E402

TITRES = {"appel_offres": "Appel d'offres (procedure normale)", "simplifiee": "Procedure simplifiee (art. 50 et 51)",
          "consultation": "Consultation (sous le seuil du marche ecrit, art. 5)"}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    installation.initialiser(lambda *a: None)
    L = ["# Manuel de procedures numeriques des marches publics de l'AFI", "",
         "Version generee le %s a partir de l'application (pages *Parcours et manuel art. 51* et *Regles et delais*). "
         "Statut : **projet a valider** par l'administrateur juridique de l'AFI." % datetime.date.today().strftime("%d/%m/%Y"), "",
         "Ce manuel decrit le parcours numerique de chaque type de procedure dans l'application : etapes, fondement, piece "
         "justificative et controle automatique. Il ne remplace pas le manuel de procedures specifique a la procedure "
         "simplifiee que l'art. 51 impose a l'AFI d'adopter : ce manuel n'a pas ete fourni ; ses etapes propres seront "
         "ajoutees dans l'application (categorie *interne*) des sa reception.", "",
         "## Principes communs", "",
         "- Chaque etape est saisie dans la fiche de la procedure (dates, evenements, pieces jointes) par une personne habilitee ; "
         "l'application ne decide, n'attribue, n'elimine ni ne notifie rien.",
         "- Les delais sont calcules par le moteur de regles (jours calendaires ou ouvrables, feries tunisiens) et chaque "
         "echeance affiche sa source et son calcul.",
         "- Les pieces sont deposees chiffrees ; les offres et rapports d'evaluation sont confidentiels.",
         "- Le controle du dossier (bouton *Controle du dossier et parcours*) signale les pieces manquantes, les mentions "
         "obligatoires absentes (art. 30), les dates non conformes (art. 53, 54, 57, 58, 74) et les seances irregulieres "
         "(quorum, convocation).", ""]
    for type_, titre in TITRES.items():
        L += ["## %s" % titre, "", "| # | Etape | Categorie | Fondement | Piece | Controle automatique | Statut |", "|---|---|---|---|---|---|---|"]
        for e in db.lignes("SELECT * FROM etapes_parcours WHERE type_procedure=? AND actif=1 ORDER BY ordre", type_):
            L.append("| %s | %s | %s | %s %s | %s | %s | %s |" % (e["ordre"], e["libelle"], e["categorie"], e["source"],
                                                                  e["article"], e["piece"], e["controle"] or "saisie manuelle",
                                                                  e["statut"]))
        L.append("")
    L += ["## Delais du referentiel", "", "| Code | Delai | Categorie | Source | Duree | Declencheur | Statut |",
          "|---|---|---|---|---|---|---|"]
    for r in db.lignes("SELECT * FROM regles ORDER BY phase, code"):
        L.append("| %s | %s | %s | %s %s | %s %s %s | %s | %s%s |" % (
            r["code"], r["libelle"], r["categorie"], r["source"], r["article"], r["duree"] if r["duree"] is not None else "variable",
            r["unite"], r["sens"], r["declencheur"], r["statut"], "" if r["actif"] else ", inactive"))
    L += ["", "## Points a confirmer par l'AFI", "",
          "1. Manuel de la procedure simplifiee (art. 51 al. 4) et decision de creation de la commission d'achats.",
          "2. Source du delai d'invitation de trois jours ouvrables de la commission d'achats (cite comme art. 51 par le cahier "
          "des charges, absent du texte initial de l'art. 51).",
          "3. Note de la Direction Generale fixant le delai interne d'evaluation (15 jours ouvrables selon le cahier des charges, "
          "calendaires selon le fichier Excel).",
          "4. Regles internes des consultations (sous le seuil de l'art. 5).", ""]
    (RACINE / "MANUEL_PROCEDURES.md").write_text("\n".join(L), encoding="utf-8")
    print("Ecrit : MANUEL_PROCEDURES.md")


if __name__ == "__main__":
    main()
