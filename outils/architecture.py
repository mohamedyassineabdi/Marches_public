"""Genere ARCHITECTURE.md (dossier d'architecture, T0.2 / LIV-01) ; le modele de donnees est lu dans la base.
    python -I outils/architecture.py"""
import datetime
import os
import pathlib
import sys
import tempfile

RACINE = pathlib.Path(__file__).resolve().parent.parent
os.environ.setdefault("AFI_DONNEES", tempfile.mkdtemp(prefix="afi_archi_"))
sys.path.insert(0, str(RACINE / "app"))

from afi import auth, db, installation  # noqa: E402

TEXTE = """# Dossier d'architecture : Agent IA des marchés publics de l'AFI

Version du {date}. Livrable T0.2 / LIV-01, à relire par l'AFI. Le modèle de données (section 6) est généré à partir
de la base par `outils/architecture.py`.

## 1. Vue d'ensemble

Une application web interne unique (un agent, quatre modules : passation, exécution, juridique, pilotage ; trois
assistants : passation, exécution, juridique), en arabe et en français, accessible par navigateur sur ordinateur,
tablette et téléphone.

```
 Navigateur (AR / FR)
        |  HTTP (HTTPS derrière le serveur de l'AFI en production)
 +------v--------------------------------------------------------------+
 | FastAPI / Starlette : pages Jinja, sessions signées, droits, CSRF    |
 |  web.py, extensions.py, extensions2.py                               |
 +----+-----------+-------------+--------------+--------------+--------+
      |           |             |              |              |
  Moteur de    Contrôles    Référentiel    Assistant      Connecteurs
  règles       (dossiers,   (FTS5, versions, (Gemini +      (TUNEPS import,
  (délais,     séances,     dépôts, OCR     outils, filtre  API lecture,
  seuils,      évaluation,  Tesseract)      de non-fuite)   finance, veille)
  pénalités)   parcours)
      |           |             |              |              |
 +----v-----------v-------------v--------------v--------------v--------+
 | SQLite (WAL) : %LOCALAPPDATA%\\afi-agent\\donnees\\afi.db             |
 | Pièces chiffrées (Fernet) : donnees\\pieces ; clé : cle_pieces.key   |
 | Sauvegardes quotidiennes : donnees\\sauvegardes (30)                 |
 +--------------------------------------------------------------------+
        |                                   |
 Corpus juridique (corpus/, OneDrive)   Service externe : Gemini (HTTPS),
 textes, OCR, manifeste                 portail marchespublics.gov.tn
```

## 2. Principes de conception

| Principe | Mise en œuvre |
|---|---|
| Aucune décision automatique (BF18) | Aucune route ni tâche ne modifie une décision ; données externes en propositions ; test `test_aucune_action_reservee_automatique` |
| Calcul déterministe | `calendrier.py`, `regles.py`, `moteur.py` ; le modèle appelle ces fonctions comme outils |
| Règles modifiables sans développement (TEC-08) | Tables `regles`, `seuils`, `etapes_parcours`, `parametres`, `jours_feries`, `versions_articles` éditables à l'écran, historisées, validées |
| Hiérarchie des sources | Nature et rang de chaque document ; contradictions signalées (`coherence.py`) ; note contraire bloquée |
| Traçabilité | Journal protégé par triggers ; historiques des règles, des échéances, des saisies d'évaluation, des envois |
| Confidentialité | Rôles ; pièces chiffrées ; filtre de non-fuite avant le modèle externe ; API sans données confidentielles |

## 3. Modules applicatifs

| Module | Rôle |
|---|---|
| `config.py` | Chemins, environnement (production, test, formation), lecture du `.env` sans affichage |
| `db.py` | Schéma, migrations automatiques, accès, journal |
| `auth.py` | Comptes (PBKDF2), rôles, droits |
| `calendrier.py` | Jours calendaires et ouvrables, fériés, date de référence |
| `regles.py` | Délais (annexe 2), seuils (art. 5, 50, 164), organes, pénalités |
| `moteur.py` | Échéances, alertes, retard d'exécution, situation à une date |
| `controles.py` | Pièces attendues, clauses (art. 29, 30, 31, 54, 57, 171), dates, séances, parcours |
| `evaluation.py` | Vérifications administratives, techniques et financières ; comparatif ; projet de rapport |
| `programmation.py` | Besoin, procédure proposée, fractionnement, rétroplanning |
| `coherence.py` | Contradictions, versions des articles |
| `referentiel.py`, `textes.py` | Indexation par article, recherche bilingue et dialectale, dépôt, extraction (PDF, Word, Excel, web, scans) |
| `assistant.py`, `confidentialite.py` | Gemini avec outils, citations vérifiées, filtre de non-fuite |
| `pieces.py` | Pièces jointes chiffrées |
| `notifications.py` | Récapitulatifs quotidiens (courriel, application) |
| `scenarios.py`, `pilotage.py` | Scénarios et indicateurs de la Direction Générale |
| `finance.py`, `connecteurs.py`, `veille.py` | Rapprochement financier, TUNEPS, API, veille du portail |
| `import_excel.py` | Import répétable du suivi et du plan, anomalies |
| `documents.py` | Projets de documents AR/FR |

## 4. Flux principaux

1. **Import** : fichiers Excel de l'AFI → `import_excel` → procédures, lots, plan, anomalies.
2. **Saisie** : agents habilités → fiches → journal → recalcul immédiat des échéances (aucune donnée de calcul stockée).
3. **Alertes** : tâche de fond toutes les 15 minutes → sauvegarde quotidienne, veille et récapitulatif (jours ouvrables).
4. **Assistant** : question → filtre de non-fuite → Gemini → appels d'outils (recherche, calculs, données non confidentielles) → citations vérifiées → journal.
5. **Veille** : portail national → nouveautés et retraits → validation par le juriste → dépôt au référentiel.
6. **Référentiel** : dépôt → extraction et OCR local → indexation → inactif jusqu'à validation.

## 5. Sécurité

Voir `POLITIQUE_DONNEES.md` et `RECETTE.md` (section 5). En résumé : sessions de 12 h renouvelées à la connexion,
verrouillage après 5 échecs, refus des requêtes d'une autre origine, en-têtes CSP et anti-cadre, schéma de l'API non
publié, pièces chiffrées avec intégrité vérifiée, journal immuable, dépendances sans vulnérabilité connue (pip-audit).

## 6. Modèle de données

{tables}

## 7. Rôles

{roles}

## 8. Environnements et exploitation

| Environnement | Données | Lancement |
|---|---|---|
| Production | `donnees\\afi.db` | `Lancer l'application.bat` (port 8000) |
| Test | copie anonymisée `donnees_test` | `outils\\anonymiser.py test` puis `--env test` (port 8001) |
| Formation | copie anonymisée `donnees_formation` | `outils\\anonymiser.py formation` puis `--env formation` |

Installation sur serveur : `INSTALLATION_SERVEUR.md`. Contrôles : `outils\\recette.py`.

## 9. Choix techniques et justification

| Choix | Pourquoi | Alternative écartée |
|---|---|---|
| Modèle de langage (Gemini) **pour comprendre et rédiger**, moteur de règles **pour calculer** | Un délai, un seuil ou une pénalité faux engage l'AFI : ils sont calculés par du code testé (`regles.py`, `moteur.py`), que le modèle appelle comme outils. Le modèle comprend la demande (français, arabe, anglais, dialecte, arabizi), choisit les outils et rédige. | Laisser le modèle calculer : erreurs non reproductibles, invérifiables |
| Recherche documentaire **découpée par article** (SQLite FTS5) avec citations [Sx] vérifiées | Chaque affirmation renvoie à l'article exact ; les références inventées sont retirées automatiquement | Base vectorielle seule : moins précise sur les numéros d'articles, dépendance supplémentaire |
| Glossaire dialectal et arabizi + normalisation arabe | Les agents écrivent en tunisien ; la recherche relie « قداش », « 9adech » aux termes du décret | Traduction systématique par le modèle : coût et latence à chaque requête |
| Filtre de non-fuite avant tout envoi externe | La version gratuite du modèle peut exploiter les données : noms de soumissionnaires et montants d'offres sont masqués | Envoi brut |
| FastAPI + Jinja + SQLite, sans framework JavaScript | Un poste ou un petit serveur suffit ; pages accessibles sans installation ; sauvegarde = un fichier | Architecture micro-services : disproportionnée pour l'AFI |
| Dictée vocale par le navigateur (Web Speech) | Aucun composant à installer ; le texte dicté est relu avant envoi | Moteur de transcription local : lourd à installer et à maintenir |
| Pièces chiffrées (Fernet), journal immuable (triggers) | Confidentialité des offres et traçabilité exigées par le cahier des charges | Fichiers en clair |

## 10. Extensibilité : ajouter un assistant ou un service

L'application est un agent unique dont les capacités sont des **outils** déclarés dans `assistant.py` et des
**modules métier** indépendants. Pour couvrir un nouveau processus (par exemple le foncier, la gestion des
réclamations ou les ressources humaines) :

1. **Module métier** : créer `afi/<processus>.py` avec des fonctions déterministes testables (calculs, contrôles,
   lecture des données). Exemple récent : `scenarios.analyse_avancement` (avancement d'un marché).
2. **Données** : ajouter les tables dans `db.SCHEMA` (ou une migration dans `db.MIGRATIONS`, appliquée automatiquement
   au démarrage) ; les règles paramétrables vont dans `regles`/`parametres`, modifiables à l'écran.
3. **Outil de l'assistant** : déclarer l'outil dans `OUTILS` (nom, description, paramètres) et la méthode `o_<nom>`
   dans `Session` ; ajouter une ligne dans la consigne (section F) pour dire quand l'utiliser.
4. **Documents de référence** : déposer les textes du processus au référentiel (page Référentiel → Déposer) ; ils
   deviennent cherchables et citables après validation.
5. **Écrans** : ajouter les routes dans un fichier `extensions<N>.py` installé par `web.py`, les gabarits dans
   `templates/` et un lien dans le groupe adéquat de la barre latérale (`base.html`) ; les droits dans `auth.DROITS`.
6. **Tests** : un test par règle dans `app/tests/`, et les questions du processus dans `tests/jeu_questions.csv` pour
   mesurer la recherche (`outils/evaluer_recherche.py`) et l'assistant (`outils/evaluer_jury.py`).

Un assistant « spécialisé » distinct n'est qu'une consigne et une sélection d'outils : la fonction
`assistant.repondre` peut recevoir une autre consigne et une autre liste d'outils sans modifier le reste.
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    installation.initialiser(lambda *a: None)
    blocs = []
    for (nom,) in db.connexion().execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
                                         "AND name NOT LIKE 'passages_fts%' ORDER BY name").fetchall():
        cols = db.connexion().execute("PRAGMA table_info(%s)" % nom).fetchall()
        blocs.append("- **%s** : %s" % (nom, ", ".join(c[1] for c in cols)))
    roles = "\n".join("- **%s** (%s) : %s" % (k, v, ", ".join(a for a, rs in auth.DROITS.items() if k in rs))
                      for k, v in auth.ROLES.items())
    (RACINE / "ARCHITECTURE.md").write_text(TEXTE.replace("{date}", datetime.date.today().strftime("%d/%m/%Y"))
                                            .replace("{tables}", "\n".join(blocs)).replace("{roles}", roles), encoding="utf-8")
    print("Ecrit : ARCHITECTURE.md (%d tables)" % len(blocs))


if __name__ == "__main__":
    main()
