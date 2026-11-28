# Agent IA des marchés publics de l'AFI : feuille de route

Version 0.1, proposition du 27/11/2026. Les durées et les dates sont des estimations à confirmer.

## 1. En bref

- **Produit :** une application web interne en arabe et en français, pour préparer, passer, suivre et clôturer les marchés, avec un assistant qui cite ses sources.
- **Méthode :** livrer d'abord ce qui repose sur des données existantes (suivi Excel, plan prévisionnel), puis l'assistant juridique, puis l'exécution, pour laquelle aucune donnée n'est disponible.
- **Calendrier accéléré (révisé le 27/11/2026) :** 4 à 6 semaines pour une version complète prête à être recettée, du 30/11/2026 au 08/01/2027 au plus. La mise en production dépend ensuite des conditions côté AFI : serveur, validation juridique, autorisations.
- **Hypothèses :** l'IA écrit le code ; vous testez et répondez chaque jour pendant plusieurs heures ; un référent juridique valide en parallèle. Les limites d'utilisation de Claude peuvent ralentir le travail. C'est une estimation, non un engagement.

## 2. Règles de conception

1. **Les calculs ne passent pas par le modèle d'IA.** Délais, seuils et pénalités sont calculés par un moteur de règles vérifiable.
2. **Chaque règle porte sa source** et sa nature : réglementaire, contractuelle, interne AFI ou indicative.
3. **Une règle non validée par le référent juridique est affichée « non validée ».**
4. **Chaque réponse juridique cite** le texte, l'article et la version. Sans source, l'assistant le dit.
5. **Aucune décision automatique :** ni attribution, ni élimination, ni signature, ni notification, ni paiement.
6. **Les offres, prix non publics et rapports d'évaluation ne sont pas envoyés au modèle externe** sans autorisation écrite.
7. **Tout est tracé :** saisies, calculs, versions, validations, questions et réponses.

## 3. Choix techniques proposés

| Élément | Proposition | Raison |
|---|---|---|
| Application | Python et FastAPI | Même langage que les outils déjà écrits |
| Interface | Pages générées côté serveur (HTMX), arabe de droite à gauche | Maintenance possible par une seule personne |
| Base de données | SQLite en développement, PostgreSQL en production | Démarrage simple, montée en charge prévue |
| Recherche documentaire | Mots-clés (arabe normalisé et français) et recherche par le sens | Retrouver l'article exact |
| Modèle d'IA | Gemini, derrière une couche permettant de changer de fournisseur | Quotas gratuits limités, politique de données à arbitrer |
| Hébergement | Serveur AFI de préférence | Voir la décision D2 |
| Code | Dépôt Git privé, hors du dossier OneDrive | Historique, retour arrière, secrets protégés |

## 4. Phases

### Calendrier

| Lot | Phases | Semaines | Dates visées | Livraison |
|---|---|---|---|---|
| A. Pilotage | P0, P2, essentiel de P3 et P4 | 1 | 30/11 au 04/12/2026 | Import Excel, délais, alertes, tableau de bord |
| B. Assistant | P1, P5 | 2 | 07/12 au 11/12/2026 | Assistant juridique avec sources |
| C. Cycle complet | Reste de P3 et P4, P6, P7 | 3 et 4 | 14/12 au 25/12/2026 | Passation et exécution |
| D. Mise en production | P8, P9 | 5 et 6 | 28/12/2026 au 08/01/2027 | Veille, tests, documentation, installation |

**Reporté après le lot D,** car dépendant de l'AFI ou secondaire : consultation de TUNEPS, liaison avec les systèmes existants, dialecte tunisien, scénarios de la Direction Générale, suivi détaillé des bureaux d'études, contrôle de sécurité indépendant. Ces points restent exigés par les cahiers des charges.

### P0. Cadrage et architecture

- Rapprocher les deux cahiers : une application, quatre modules, trois profils (Passation, Exécution, Direction Générale).
- Définir les rôles, les droits et la classification des données.
- Rédiger le dossier d'architecture et le modèle de données.
- **Terminé quand :** le périmètre et les décisions D1, D3 et D8 sont notés par écrit.

### P1. Référentiel documentaire

- Terminer la reconnaissance de caractères (en cours).
- Relire en priorité : décret 2014-1039 et ses modificatifs, les trois CCAG, les circulaires 16/2015 et 14/2021.
- Enregistrer pour chaque texte : référence, dates, statut (en vigueur, modifié, abrogé), version et lien.
- Découper par article, indexer, construire la recherche.
- Constituer 80 à 100 questions de test avec la réponse et l'article attendus.
- **Terminé quand :** une recherche en arabe ou en français retrouve l'article attendu sur le jeu de test.
- **Attendu de l'AFI :** relecture et validation du statut des textes prioritaires.

### P2. Socle et import Excel

- Base de données : plans, consultations, appels d'offres, soumissionnaires, commissions, marchés, documents, échéances.
- Connexion des utilisateurs, droits par rôle, journal d'audit, sauvegardes.
- Import du suivi 2026 et du plan prévisionnel, avec rapport d'anomalies (erreurs de formules, valeurs saisies en dur, écarts entre plan et suivi, feuilles manquantes).
- **Terminé quand :** les totaux importés correspondent aux fichiers sources et chaque anomalie est listée.

### P3. Moteur de règles

- Délais en jours calendaires ou ouvrables, jours fériés, suspensions, prorogations, historique des recalculs.
- Seuils de la procédure simplifiée (article 50), choix de la commission compétente.
- Pénalités : taux journalier, plafond et assiette propres à chaque marché.
- Alertes de validité des offres J60, J90 et J120.
- Écran permettant de modifier les délais sans développement.
- Versions des règles selon la date d'effet (le décret est en cours de révision).
- **Terminé quand :** les tests aux bornes des seuils et les délais des articles 72 et 101 à 104 passent, et le référent juridique les a revus.

### P4. Suivi de la passation, tableau de bord, alertes (V1)

- Fiche de chaque procédure : étapes, dates prévues et réelles, pièces, commissions, réserves, avis.
- Tableau de bord de la Direction Générale, chaque indicateur étant défini et vérifiable.
- Alertes quotidiennes dans l'application, puis par courriel si un serveur est disponible.
- Interface arabe et française, utilisable sur ordinateur, tablette et téléphone.
- **Terminé quand :** les utilisateurs pilotes suivent leurs dossiers réels en parallèle d'Excel pendant au moins une semaine, poursuivie pendant les lots suivants.

### P5. Assistant juridique (V2)

- Questions et réponses sur le référentiel, avec citations cliquables.
- Distinction entre texte réglementaire, doctrine, clause contractuelle et règle interne ; signalement des contradictions.
- Interrogation des données des marchés et appel du moteur de règles.
- Protection contre les instructions cachées dans les documents importés.
- Bouton de signalement d'une réponse erronée.
- **Terminé quand :** aucune réponse juridique non sourcée sur le jeu de test et le taux de bonnes citations fixé avec le référent est atteint.

### P6. Assistance à la passation

- Contrôle des pièces et clauses d'un dossier (articles 29 et 30, CCAG, modèles).
- Tableaux comparatifs des offres et contrôles arithmétiques, sans création de critère.
- Projets d'avis, courriers, procès-verbaux et rapports, marqués « projet à valider ».
- Suivi des questions posées à l'ONMP et de leurs réponses.
- **Terminé quand :** les scénarios validés par les utilisateurs passent, y compris le refus des actions réservées.

### P7. Suivi de l'exécution (V3)

- Fiche marché, ordres de service, délais, avancement physique et financier.
- Décomptes, paiements, avenants, garanties, réceptions, règlement définitif.
- Pénalités calculées avec formule et données affichées, à valider.
- Saisie dans l'application et modèle Excel d'import.
- **Terminé quand :** trois marchés réels sont saisis et leurs échéances vérifiées à la main.

### P8. Veille et intégrations

- Contrôle chaque jour ouvrable des sources officielles, rapport même sans nouveauté.
- Toute nouvelle règle attend la validation du référent juridique.
- TUNEPS en lecture seule, **uniquement** si un accès autorisé existe.
- Liaison avec les outils existants de l'AFI, après étude de faisabilité et de sécurité. Cette étude et ces liaisons peuvent demander plus d'une semaine.
- **Terminé quand :** une nouveauté simulée produit une fiche avec lien, résumé, règles touchées et statut.

### P9. Recette, sécurité, mise en production (V4)

- Tests de recette du cahier des charges : hiérarchie des sources, version applicable à une date, contradictions, délais, audit.
- Tests de sécurité, restauration d'une sauvegarde, plan de continuité.
- Environnements séparés (développement, test, production).
- Guides utilisateur et administrateur, formation, rapport de recette.
- **Terminé quand :** l'AFI signe la recette.

## 5. Couverture des exigences

| Exigence | Sujet | Phases |
|---|---|---|
| BF01 | Arabe, français, tunisien | P5 (tunisien : décision D5) |
| BF02, BF03 | Citations et nature des règles | P1, P3, P5 |
| BF04, BF05 | Seuils et commission compétente | P3 |
| BF06, BF07, BF09 | Contrôle des dossiers, projets de documents, évaluation | P6 |
| BF08, BF10 | Suivi des opérations et des commissions | P4 |
| BF11 | Approbation, signature, notification, garanties | P4, P7 |
| BF12, BF13 | Exécution, paiements, avenants | P7 |
| BF14, BF15 | Pénalités, réceptions, règlement définitif | P3, P7 |
| BF16 | Tableau de bord Direction Générale | P4 |
| BF17 | Référentiel des textes et versions | P1, P8 |
| BF18 | Aucune décision automatique | P2, vérifié en P9 |
| Cahier fonctionnel | Import Excel, alertes J60/J90/J120, veille, TUNEPS | P2, P3, P8 |

## 6. Décisions à prendre

| N° | Décision | Au plus tard | Proposition par défaut |
|---|---|---|---|
| D1 | Qui valide les textes et les règles ? | Démarrage | Sans référent, tout reste « non validé » |
| D2 | Où héberger ? Le décret-loi 2023-17 (art. 14) peut imposer un cloud labellisé : applicabilité à l'AFI à vérifier | Début du lot C | Serveur interne AFI |
| D3 | Quelles données peuvent aller au modèle externe ? La version gratuite de Gemini les exploite et des personnes peuvent les relire | Avant le lot B | Textes publics et données non sensibles seulement |
| D4 | Budget pour un modèle payant ? | Lot B | Prévoir une offre payante pour la production |
| D5 | Dialecte tunisien : exigé par un seul des deux cahiers | Lot B | Arabe et français d'abord, tunisien testé ensuite |
| D6 | Rapport d'évaluation : 15 jours ouvrables (cahier des charges) ou calendaires (Excel) ? | Lot A | Ouvrables, « non validé », écart affiché |
| D7 | Service pilote et utilisateurs | Lot A | Service des marchés |
| D8 | Votre temps disponible chaque jour | Démarrage | Hypothèses de la section 1 |

## 7. Risques

| Risque | Effet | Réponse |
|---|---|---|
| Notes internes et manuel de l'article 51 indisponibles | Délais internes non applicables | Paramètres vides ou « non validés », activables plus tard |
| Quotas gratuits et surcharge du modèle (constatés le 27/11/2026) | Assistant lent ou indisponible | Fonctions de suivi indépendantes du modèle ; offre payante (D4) |
| Erreurs de reconnaissance de caractères en arabe | Citation ou chiffre faux | Relecture des textes prioritaires, lien vers l'original |
| Révision du décret 2014-1039 | Règles dépassées | Règles datées et versionnées, veille |
| Aucune donnée d'exécution | Module P7 peu alimenté | Saisie simple, démarrage sur trois marchés |
| Retour à Excel | Données incomplètes | Pilote avec utilisateurs réels, import répétable |
| Un seul développeur | Dépendance à une personne | Code documenté, tests automatiques, guide d'exploitation |

## 8. Prochaines étapes

1. Terminer la reconnaissance de caractères avec [outils/ocr.py](outils/ocr.py).
2. Répondre aux décisions D1, D3 et D8.
3. Démarrer P0, puis P2 : modèle de données et import Excel, qui ne nécessitent pas le modèle d'IA.
