# Politique des données et d'usage du modèle externe

**Projet à valider par la Direction Générale de l'AFI** (point CONF-09 du registre). Livrable T0.3. Version du 27/11/2026.

## 1. Classification des données

| Classe | Données | Accès | Mesures dans l'application |
|---|---|---|---|
| Secret | Mots de passe, clé de chiffrement des pièces, clé Gemini, jeton d'API | Administrateur technique | Mots de passe hachés (PBKDF2) ; clés hors base, jamais affichées ; jeton conservé sous forme d'empreinte |
| Confidentiel | Offres, montants proposés, notes techniques, décisions de la commission avant publication, rapports d'évaluation, pièces marquées confidentielles | Service des marchés, commission, juridique, Direction Générale | Accès par rôle, journalisé ; pièces chiffrées ; jamais envoyés au modèle externe ni exposés par l'API |
| Interne | Procédures, plan, marchés, échéances, notes internes, correspondances, journal | Comptes de l'AFI selon le rôle | Authentification ; journal immuable |
| Public | Textes officiels, guides et FAQ de la HAICOP, avis publiés, attributaires publiés (art. 73) | Tous | Peut être cité et envoyé au modèle externe |

## 2. Modèle externe (Gemini, version gratuite)

**Constat** : dans la version gratuite, les questions peuvent être exploitées par le fournisseur. L'AFI a déclaré ses données non confidentielles et retenu un modèle gratuit en ligne.

**Règles appliquées par l'application :**
1. Seules partent vers le modèle la question, les extraits de textes et les résultats des outils.
2. **Filtre de non-fuite** : avant chaque envoi, les noms des soumissionnaires non attributaires et les montants des offres sont remplacés par « [DONNEE CONFIDENTIELLE MASQUEE] ». Chaque masquage est consigné dans le journal de l'assistant.
3. Les outils de l'assistant n'accèdent jamais aux offres ni aux pièces jointes.
4. Le modèle ne décide et ne calcule rien : les calculs sont faits par le moteur de règles.
5. Toutes les questions et réponses sont journalisées ; chacune peut être signalée comme erronée.

**Règles pour les utilisateurs :**
- Ne saisir dans l'assistant aucune donnée personnelle, aucun élément d'offre ni aucune délibération de commission.
- Vérifier les sources [S1]… avant tout usage d'une réponse.

**Décisions attendues de l'AFI :**
1. Confirmer l'usage du modèle gratuit, ou choisir une offre payante, sans réutilisation des données, ou un modèle autorisé (le paramètre `GEMINI_MODEL` permet de changer de modèle).
2. Désigner le responsable de la politique.
3. Vérifier l'applicabilité du décret-loi 2023-17 (hébergement) et de la loi organique 2004-63 (données personnelles).

## 3. Conservation

| Données | Durée proposée (à valider) |
|---|---|
| Journal d'audit | Illimitée (non modifiable) |
| Sauvegardes quotidiennes | 30 dernières |
| Journal de l'assistant | Illimitée, sauf décision contraire de l'AFI |
| Pièces jointes | Durée de conservation des dossiers de marchés de l'AFI (à préciser) |

## 4. Environnements

Les environnements de test et de formation n'utilisent que des copies anonymisées : noms des entreprises remplacés, offres et pièces supprimées, comptes recréés (`outils/anonymiser.py`).
