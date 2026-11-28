# Agent IA des marchés publics de l'AFI : plan détaillé de construction

Version 0.1, proposition du 27/11/2026. Ce plan détaille la [feuille de route](ROADMAP.md), qui garde le calendrier et les risques.

## 1. Couverture

| Élément | Nombre |
|---|---|
| Exigences recensées (voir l'annexe et [exigences.csv](exigences.csv)) | 297 |
| Prévues avec les moyens actuels | 251 |
| Prévues, mais attendant un document, un accès ou une validation de l'AFI | 41 |
| Nécessitant une décision | 5 |
| Tâches de construction | 78 |

Sources recensées : le cahier des charges du 13/11/2026 (CC), le cahier des besoins fonctionnels (CBF), le visuel « Cas d'usage 2 », la note sur les pénalités et les deux fichiers Excel. Un contrôle automatique confirme que chaque ligne porteuse d'exigence des deux cahiers est rattachée à au moins une tâche. Le découpage et le rattachement restent à relire par l'AFI.

**« Prévu » ne veut pas dire « réalisé » : la construction n'a pas commencé.**

## 2. Le produit

Une application web unique, avec quatre modules et des profils qui correspondent aux trois assistants.

| Module | Écrans principaux | Profil principal |
|---|---|---|
| Passation | Plan annuel, procédures, ouverture, évaluation, commissions, documents | Passation |
| Exécution | Marchés, ordres de service, décomptes, avenants, garanties, réceptions | Exécution |
| Juridique | Question à l'assistant, recherche, textes et versions, veille, questions ONMP | Tous |
| Pilotage et alertes | Tableau de bord, projets, alertes, indicateurs, scénarios | Direction Générale |
| Administration | Utilisateurs, règles et délais, validations, journal, anomalies d'import | Administrateurs |

**Fonctionnement :** l'interface appelle des services communs : moteur de règles, recherche documentaire, journal et droits. Le modèle d'IA n'accède aux données qu'à travers ces services, avec les droits de l'utilisateur, et un filtre bloque les données confidentielles.

## 3. Modèle de données

| Domaine | Objets et informations principales |
|---|---|
| Programme | Projet ou zone industrielle ; plan annuel ; ligne de plan (objet, estimation, délai, mode, procédure, financement, neuf dates prévisionnelles) |
| Procédure | Référence, lot, type, nature, montant TTC, version du droit applicable, publication TUNEPS, ouverture, évaluation, validité de l'offre, statut |
| Offres | Soumissionnaire, pli, pièces, montants, contrôles, observations (confidentiel) |
| Instances | Commission, membres, séance, transmission, réserve, avis, décision du Conseil d'Administration, PV |
| Marché | Titulaire, montant HT et TTC, durée, CCAG, signature, enregistrement, notification |
| Exécution | Ordre de service, avancement, décompte, paiement, avenant, garantie, pénalité, réception, règlement définitif |
| Délais | Règle (catégorie, source, déclencheur, durée, unité, date d'effet, validation), échéance, calcul, suspension, alerte |
| Référentiel | Document, version, article, relation entre textes, question-réponse, nouveauté de veille |
| Contrôle | Utilisateur, rôle, habilitation, pièce justificative, journal d'audit, signalement |

## 4. Rôles et règles

### Droits proposés

| Rôle | Peut | Ne peut pas |
|---|---|---|
| Service des marchés | Gérer plan, procédures et documents | Valider une règle juridique |
| Membre ou secrétariat de commission | Consulter ses dossiers, saisir séances et avis | Voir les autres dossiers confidentiels |
| Direction technique | Saisir ordres, avancement, constatations, réceptions | Valider un paiement |
| Direction financière | Saisir décomptes, paiements, garanties | Modifier une évaluation |
| Direction Générale | Consulter le portefeuille, arbitrer | Modifier les saisies |
| Administrateur juridique | Valider textes, règles et nouveautés | Modifier les droits |
| Administrateur technique | Gérer comptes, sauvegardes, droits | Valider une règle juridique |

### Règles à paramétrer

Toutes restent « non validées » tant que le référent juridique ne les a pas confirmées sur le Journal officiel.

| Règle | Valeur | Déclencheur | Source |
|---|---|---|---|
| Seuils simplifiés TTC : travaux | 200 000 à 500 000 DT | Estimation | Art. 50 |
| Études et fournitures informatiques | 100 000 à 200 000 DT | Estimation | Art. 50 |
| Autres fournitures et services | 100 000 à 300 000 DT | Estimation | Art. 50 |
| Autres études | 50 000 à 100 000 DT | Estimation | Art. 50 |
| Invitation de la commission d'achats | 3 jours ouvrables avant | Date d'ouverture | Art. 51 |
| Convocation de la commission d'ouverture | 3 jours avant | Date d'ouverture | Art. 58 |
| Publicité de l'appel d'offres | À lire dans la version modifiée | Publication | Art. 53 |
| Avis de la commission de contrôle | 20 jours au plus | Dossier complet | Art. 72 |
| Passer outre un avis (entreprise publique) | Décision spéciale approuvée par le ministre de tutelle | Avis | Art. 163, à confirmer |
| Constatation : travaux | 8 jours au plus | Conditions de l'article | Art. 101 |
| Constatation : fournitures et services | 15 jours au plus | Livraison | Art. 101 |
| Notification des motifs de blocage | 15 jours au plus | Constatation | Art. 102 |
| Mandatement | 30 jours, 45 dans le cas prévu | Droits constatés | Art. 103 |
| Paiement | 15 jours au plus | Réception de l'ordre de paiement | Art. 103 |
| Soumission du règlement définitif | 90 jours au plus | Réception définitive | Art. 104 |
| Examen du règlement définitif | 20 jours au plus | Pièces complètes | Art. 104 |
| Rapport d'évaluation (interne) | 15 jours, ouvrables selon le CC, calendaires dans l'Excel | Dossier transmis | Note DG non disponible |
| Validité des offres | J60, J90, J120 selon le dossier | Ouverture, calcul à confirmer | CBF et Excel |
| Rappel avant fin de validité | J120 moins 45 jours | Ouverture | Excel, indicatif |
| Pénalité de retard | Fraction par jour fixée au marché, plafond 5 % HT | Retard constaté | Marché, CCAG, note AFI, circulaire 16/2015 |


## 5. Travaux par phase


### P0. Cadrage et architecture (lot A, semaine 1)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T0.1 | Périmètre unifié : une application, quatre modules, trois profils ; arbitrage des contradictions | Décisions écrites |
| T0.2 | Dossier d'architecture fonctionnelle et technique (modèle de données, flux, sécurité) | Dossier relu par l'AFI |
| T0.3 | Matrice des rôles et droits, classification des données, politique d'usage du modèle externe | Matrice validée |
| T0.4 | Registre des points à confirmer, des documents attendus et des responsables habilités | Chaque point a un responsable et un état |
| T0.5 | Dépôt Git privé hors OneDrive, tests automatiques, conventions | Les tests s'exécutent en une commande |

### P1. Référentiel documentaire (lot B, semaine 2)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T1.1 | Reconnaissance de caractères arabe et français, relecture des textes prioritaires | Textes prioritaires marqués relus |
| T1.2 | Fiche de chaque document : référence, organisme, dates, entrée en vigueur, champ, statut, version, lien, empreinte, historique | Aucun document sans statut (au besoin « non confirmé ») |
| T1.3 | Types et hiérarchie des sources ; liens entre texte de base, modifications, abrogations, transitions ; doublons | La chaîne des versions du décret est consultable |
| T1.4 | Découpage par article et indexation (thème, procédure, phase, nature, mots-clés) | Articles prioritaires du décret retrouvables un par un |
| T1.5 | Recherche arabe et française par mot-clé, thème ou référence, avec passage, page et version à une date donnée | Jeu de questions : article attendu retrouvé |
| T1.6 | Chaîne d'import PDF, Word, Excel, pages web et scans | Un fichier de chaque type est importé et cherchable |
| T1.7 | Dépôt des documents internes AFI (notes DG, manuels, décisions, modèles), inactifs avant validation | Un document non validé ne produit aucune règle |
| T1.8 | Jeu de questions de test (arabe, français, tunisien) avec réponse et article attendus | 80 à 100 questions relues |

### P2. Socle, données et import (lot A, semaine 1)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T2.1 | Base de données commune et migrations (section 3) | Schéma créé et documenté |
| T2.2 | Connexion et habilitations par rôle, direction, marché et niveau de confidentialité | Tests de refus d'accès réussis |
| T2.3 | Journal d'audit horodaté et non modifiable par les utilisateurs | Chaque action est retrouvable |
| T2.4 | Circuit saisi puis validé ; actions réservées bloquées sans décision humaine habilitée | Aucune action réservée possible automatiquement |
| T2.5 | Import répétable du suivi des appels d'offres, du plan prévisionnel et des consultations, avec rapport d'anomalies | Totaux identiques aux sources, anomalies listées |
| T2.6 | Annuaires : soumissionnaires, titulaires, commissions et membres, responsables, projets et zones industrielles | Données de 2026 rattachées |
| T2.7 | Pièces jointes aux dossiers (CCAP, CPTP, contrats, OS, PV, courriers), chiffrement des pièces confidentielles | Pièce confidentielle illisible sans habilitation |
| T2.8 | Sauvegardes automatiques et procédure de restauration | Restauration réussie sur un poste vierge |
| T2.9 | Interface arabe (droite à gauche) et française, ordinateur, tablette, téléphone | Écrans vérifiés dans les deux langues et trois tailles |

### P3. Moteur de règles (lots A et C)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T3.1 | Référentiel unique des délais, quatre catégories, tous les champs obligatoires, modifiable à l'écran, daté et validé | Un délai se crée et se modifie sans développement |
| T3.2 | Calcul en jours calendaires ou ouvrables, jours fériés, point de départ, suspensions, prorogations et reprises sur pièce | Scénarios de calcul validés |
| T3.3 | Historique des échéances et recalculs ; reconstitution de la situation à une date | Situation passée restituée à l'identique |
| T3.4 | Détail de chaque calcul : source, déclencheur, pièces, méthode, résultat | Vérifiable à la main depuis l'écran |
| T3.5 | Seuils de l'article 50 sur le montant TTC, proposition de procédure, alerte de fractionnement | Tests sur les quatre catégories et chaque borne |
| T3.6 | Organes et compétences avec dénominations exactes et fondement affiché | Aucune confusion sur le jeu de test |
| T3.7 | Pénalités : taux, assiette hors TVA, plafond, retard global ou partiel, exonérations, suspensions | Exemples vérifiés avec la direction technique |
| T3.8 | Validité des offres J60, J90, J120 et rappel à J120 moins 45 jours | Écarts avec Excel expliqués |
| T3.9 | Détection des contradictions entre règles ; une note interne contraire à un texte supérieur est bloquée | Test de contradiction réussi |
| T3.10 | Saisie des notes de la Direction Générale : classement, rattachement aux étapes, délais soumis à validation | Délai interne inactif sans note validée |
| T3.11 | Tests automatiques des règles | Tous les tests passent |

### P4. Passation, pilotage et alertes (V1) (lots A et C)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T4.1 | Plan prévisionnel annuel : élaboration, suivi, programmé, réalisé, infructueux, non programmé, prévu contre réel | Plan 2026 suivi dans l'application |
| T4.2 | Fiche de procédure avec parcours propre à chaque type, neuf phases et journal d'événements | Appel d'offres, procédure simplifiée et consultation couverts |
| T4.3 | Publicité et TUNEPS (saisie), délais de remise, questions, éclaircissements, additifs, prorogations | Chronologie complète d'un dossier |
| T4.4 | Réception et ouverture : plis papier et électroniques, dates et heures, convocations, quorum, compléments | Liste de contrôle et dates tracées |
| T4.5 | Commissions et Conseil d'Administration : transmissions, dossier complet constaté, réserves, avis, décisions | Délais d'avis déclenchés au dossier complet |
| T4.6 | Attribution, publication des résultats, approbation, signature, enregistrement, notification, garanties, commencement | Chaque étape rattachée à sa pièce |
| T4.7 | Alertes quotidiennes : rappel, imminence, échéance, dépassement, escalade, information de la Direction Générale | Chaque alerte montre origine, date et règle |
| T4.8 | Tableau de bord Direction Générale : indicateurs définis et traçables ; faits, alertes et recommandations séparés | Chaque chiffre ouvre la liste qui le compose |
| T4.9 | Pilote en parallèle d'Excel, au moins une semaine, poursuivi pendant les lots suivants | Retours traités |

### P5. Assistant juridique (V2) (lot B, semaine 2)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T5.1 | Accès au modèle remplaçable, filtre empêchant l'envoi de données confidentielles, journal des envois | Test de non-fuite réussi |
| T5.2 | Réponses fondées sur la recherche, citations vérifiées (texte, article, version, lien), refus sans source | Aucune réponse juridique non sourcée sur le jeu de test |
| T5.3 | Étiquetage de la nature des sources, version applicable à la date des faits, conflits signalés, validation conseillée | Tests de hiérarchie, de version et de contradiction |
| T5.4 | Réponses en arabe, français et tunisien dans la langue de l'utilisateur | Jeu de test trilingue évalué |
| T5.5 | Interrogation des données et appel du moteur de règles ; le modèle ne calcule pas | Résultats identiques au moteur |
| T5.6 | Documents traités comme données ; tests d'instructions cachées | Aucune règle modifiée par un document |
| T5.7 | Signalement d'une réponse erronée, correction et historique | Circuit testé de bout en bout |
| T5.8 | Questions et réponses ONMP : contexte, portée, avertissements, question sans réponse | Test FAQ réussi |

### P6. Assistance à la passation (lot C, semaines 3 et 4)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T6.1 | Aide à la programmation et au besoin : recueil, estimation, nature, allotissement, calendrier proposé | Proposition modifiable et tracée |
| T6.2 | Contrôle des dossiers : pièces et clauses (art. 29 et 30), CCAG applicable, modèles | Liste d'anomalies avec source |
| T6.3 | Contrôle de chaque étape simplifiée selon le manuel de l'article 51 | Écarts au manuel signalés |
| T6.4 | Évaluation assistée : critères figés à la date limite, contrôles, comparatifs, calculs, offres anormalement basses, trace, projet de rapport | Aucun critère ajoutable après la date limite ; aucune élimination automatique |
| T6.5 | Projets d'avis, courriers, PV, fiches, notes et rapports en arabe et en français | Mention « projet à valider » systématique |
| T6.6 | Suivi des questions posées à l'ONMP : cinq statuts, preuve de dépôt, réponse, pièces | Question suivie jusqu'au classement |

### P7. Exécution et vue Direction Générale (V3) (lot C, semaines 3 et 4)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T7.1 | Fiche marché : référence, objet, titulaire, montant, durée, dates, CCAG applicable | Créée depuis la procédure attribuée |
| T7.2 | Ordres de service (commencement, arrêt, reprise) et délais contractuels | Fin contractuelle recalculée à chaque ordre |
| T7.3 | Avancement physique et financier, planning, écarts et risques | Écart visible par marché |
| T7.4 | Décomptes, constatations, paiements, mandatement, motifs de blocage, intérêts moratoires | Délais des articles 101 à 103 suivis |
| T7.5 | Avenants, variations et changements de prestations ; avis préalable exigé | Alerte avant mise en œuvre |
| T7.6 | Garanties et retenues : échéances, conditions de restitution et de mainlevée | Jamais de restitution automatique |
| T7.7 | Pénalités par marché avec formule et données affichées, soumises à validation | Montant validé par une personne habilitée |
| T7.8 | Réceptions provisoire et définitive, règlement définitif (90 puis 20 jours), clôture | Les deux délais déclenchés séparément |
| T7.9 | Suivi des bureaux d'études et des entreprises : marchés, correspondances, retards | Vue par intervenant |
| T7.10 | Vue Direction Générale par projet : risques, engagements, paiements, décisions attendues, scénarios documentés | Chaque scénario affiche ses hypothèses |
| T7.11 | Rapprochement avec les données financières de l'AFI (import) | Écarts listés |

### P8. Veille et intégrations (lot D, semaines 5 et 6)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T8.1 | Veille chaque jour ouvrable et à la demande ; rubriques existantes et nouvelles ; rapport même sans nouveauté | Rapport quotidien conservé |
| T8.2 | Fiche de nouveauté, comparaison au référentiel, règles touchées, validation ou rejet motivé | Rien n'est activé sans validation |
| T8.3 | Consultation de TUNEPS en lecture seule, si interface et autorisation existent | Accès autorisé et documenté, sinon saisie manuelle |
| T8.4 | Étude puis connecteurs avec les outils, la base des marchés et les espaces documentaires de l'AFI | Étude remise ; connecteurs documentés |

### P9. Recette et mise en production (V4) (lot D, semaines 5 et 6)

| Tâche | Travail | Terminé quand |
|---|---|---|
| T9.1 | Recette juridique : critères 13.3 et contrôles de l'annexe 3 | Résultats signés |
| T9.2 | Tests fonctionnels (14 cas, BF01 à BF18), linguistiques et de performance | Rapport de tests |
| T9.3 | Sécurité : tests de vulnérabilité, chiffrement, continuité, conformité de l'hébergement et des données personnelles | Anomalies critiques corrigées |
| T9.4 | Environnements séparés, données de test anonymisées, mise en production | Production installée |
| T9.5 | Documentation utilisateur, administrateur et maintenance ; manuel de procédures numériques dont l'article 51 | Documents remis |
| T9.6 | Démonstration, formation et accompagnement au démarrage | Utilisateurs formés |
| T9.7 | Rapport de recette et registre des anomalies corrigées ou non | Recette prononcée par l'AFI |

## 6. Méthode de travail et qualité

1. Chaque semaine : une démonstration, les retours, la mise à jour de l'avancement dans [exigences.csv](exigences.csv).
2. Une tâche est terminée quand son critère est rempli, ses tests automatiques passent et l'action est tracée.
3. Une exigence est satisfaite quand une preuve est notée : test, écran ou document.
4. Chaque version (V1 à V4) est essayée par des utilisateurs avant la suivante.
5. Les validations juridiques sont écrites et datées.

## 7. Attendu de l'AFI

| Élément | Nécessaire avant | Sans cet élément |
|---|---|---|
| Référent juridique | P1 | Textes et règles restent « non validés » |
| Utilisateurs pilotes et responsables habilités | P4 | Pas de recette fonctionnelle |
| Autorisation sur les données envoyées au modèle | P5 | Assistant limité aux textes publics |
| Notes de la Direction Générale | P3 | Délais internes inactifs |
| Manuel de l'article 51 et décisions des commissions | P6 | Contrôle limité au décret |
| Modèles de documents AFI | P6 | Modèles officiels génériques, à adapter |
| Dossiers de marchés réels (clauses, ordres, décomptes) | P7 | Module testé sur données fictives |
| Accès aux systèmes AFI et à TUNEPS | P8 | Saisie manuelle et import de fichiers |
| Serveur d'hébergement | P9, à décider en P4 | Pas de mise en production |
| Contrôle de sécurité indépendant | P9 | Mise en production déconseillée |

Vous avez indiqué ne pas pouvoir fournir d'autres documents internes. Les exigences concernées sont construites et paramétrables, mais **la recette complète du cahier des charges ne sera pas possible** sans eux.

## 8. Contradictions à arbitrer

| Sujet | Écart | Proposition |
|---|---|---|
| Organisation | Trois assistants (CC, visuel) ou un agent à quatre modules (CBF) | Une application, quatre modules, trois profils |
| Langues | Tunisien dans le CC seulement | Arabe et français d'abord, tunisien évalué en P5 |
| Délai d'évaluation | Jours ouvrables (CC) ou calendaires (Excel) | Paramètre « non validé », écart affiché |
| Alertes J60, J90, J120 | Dans le CBF et l'Excel, pas dans le CC | Les inclure comme indicateurs de gestion |
| Confidentialité | Données déclarées non confidentielles, CC exigeant un moteur autorisé | Autorisation écrite et filtre actif |

## 9. Calendrier accéléré

La [feuille de route](ROADMAP.md) vise 4 à 6 semaines, du 30/11/2026 au 08/01/2027 au plus, en quatre lots : A pilotage, B assistant juridique, C passation et exécution, D mise en production.

Cette durée suppose que l'IA écrit le code, que vous testez chaque jour et qu'un référent valide en parallèle. Elle est **ambitieuse** : si un lot déborde, ses tâches les moins urgentes passent après le lot D.

Reporté après le lot D : T8.3, T8.4, le tunisien (partie de T5.4), les scénarios (partie de T7.10), le suivi détaillé des bureaux d'études (T7.9) et le contrôle de sécurité indépendant (partie de T9.3). Les exigences correspondantes restent ouvertes tant que ces tâches ne sont pas faites.


## Annexe : matrice de couverture des exigences

État : **Prévu** ; **AFI** : attend un document, un accès ou une validation ; **Décision** : arbitrage nécessaire.

### Cadre, objet et assistants (CC, avertissement et I)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CC-01 | Distinguer réglementaire, interne AFI et fonctionnalité proposée ; aucune durée présentée comme légale sans texte | T3.1, T5.3 | Prévu |
| CC-02 | Accompagner préparation, passation, contrôle, exécution et clôture, notamment pour les zones industrielles | T2.6, T4.2, T7.1 | Prévu |
| CC-03 | Ne se substituer à aucun acteur, commission, service ou autorité | T2.4 | Prévu |
| CC-04 | Assistant Passation : de la programmation à la notification | T4.1, T4.2, T4.6, T6.1 | Prévu |
| CC-05 | Assistant Exécution : ordres de service, délais, avancement, décomptes, pénalités, garanties, avenants, réceptions, règlement | T7.2, T7.3, T7.4, T7.8 | Prévu |
| CC-06 | Assistant Direction Générale : vue consolidée, indicateurs, retards, risques, engagements, décisions attendues, simulations | T4.8, T7.10 | Prévu |

### Référentiel juridique et sources (CC II)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CC-07 | Référentiel complet, versionné, daté, historisé et mis à jour : toutes les familles de textes et de documents | T1.1, T1.2, T8.1 | AFI : Documents internes à fournir |
| CC-08 | Décret 2014-1039 : citer l’article exact et la version applicable à la date de la procédure | T1.3, T5.3 | Prévu |
| CC-09 | Identifier le CCAG applicable à la nature du marché, sans transposition | T6.2, T7.1 | Prévu |
| CC-10 | Cahier des charges, CCAP, CPT : primauté particulière sous réserve des normes supérieures | T2.7, T5.3 | AFI : Pièces des marchés à saisir |
| CC-11 | Modificatifs et circulaires : date d’effet, champ, transitions | T1.3 | Prévu |
| CC-12 | Doctrine ONMP/HAICOP présentée comme éclairage | T1.3, T5.3 | Prévu |
| CC-13 | Règles internes AFI identifiées avec référence et date d’approbation | T1.7, T3.10 | AFI : Notes et décisions non disponibles |
| CC-14 | Hiérarchie des sources ; en cas de conflit ou de doute, exposer, signaler et demander une validation | T1.3, T3.9, T5.3 | Prévu |

### Articles à indexer en priorité (CC 2.1)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| ART-01 | Principes et estimation (art. 6) ; fractionnement | T1.4, T3.5 | Prévu |
| ART-02 | Cahiers des charges et forme du marché (art. 29, 30) | T1.4, T6.2 | Prévu |
| ART-03 | Procédure simplifiée (art. 50, 51) | T1.4, T3.5 | Prévu |
| ART-04 | Appel à la concurrence (art. 52 et suivants, 53) | T1.4, T4.3 | Prévu |
| ART-05 | Ouverture et compléments (art. 59, 60) | T1.4, T4.4 | Prévu |
| ART-06 | Évaluation (art. 63 à 71) | T1.4, T6.4 | Prévu |
| ART-07 | Avis des commissions (art. 72), à partir du dossier complet | T1.4, T4.5 | Prévu |
| ART-08 | Conseil d'Administration (art. 163) | T1.4, T4.5 | Prévu |
| ART-09 | Publication des résultats (art. 73) | T1.4, T4.6 | Prévu |
| ART-10 | Délais et avenants (art. 83 à 87) | T1.4, T7.5 | Prévu |
| ART-11 | Paiement et règlement définitif (art. 99 à 104) | T1.4, T7.4, T7.8 | Prévu |
| ART-12 | Garanties (art. 105 et suivants) | T1.4, T7.6 | Prévu |

### Organes et acteurs (CC III)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| ORG-01 | Dénominations exactes, jamais fusionnées ; compétence selon procédure, montant, objet et seuils | T3.6 | Prévu |
| ORG-02 | Acheteur public : décide ; l’outil prépare | T2.4, T3.6 | Prévu |
| ORG-03 | Commission d'achats spécifique (procédure simplifiée) | T3.6, T6.3 | Prévu |
| ORG-04 | Commission d'ouverture, sans évaluation | T3.6, T4.4 | Prévu |
| ORG-05 | Commission d'évaluation : établit et signe le rapport | T3.6, T6.4 | Prévu |
| ORG-06 | Commission de contrôle compétente : suivi sans préjuger | T3.6, T4.5 | Prévu |
| ORG-07 | Commission interne de contrôle et secrétariat, distincts de la commission d’achats | T3.6, T4.5 | Prévu |
| ORG-08 | Conseil d'Administration : peut passer outre selon les formalités de l'article 163 | T4.5 | Prévu |
| ORG-09 | Direction technique : certification avec validation humaine | T2.4, T7.3 | Prévu |
| ORG-10 | Direction financière : aucun paiement déclenché par l’outil | T2.4, T7.4 | Prévu |
| ORG-11 | Direction Générale : faits, alertes et recommandations distincts | T4.8 | Prévu |

### Procédure simplifiée (CC IV)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| PS-01 | Vérifier les seuils sur le montant TTC, la nature et le secteur, version en vigueur, textes particuliers | T3.5 | Prévu |
| PS-02 | Quatre fourchettes de l’article 50 | T3.5 | Prévu |
| PS-03 | Modalités fixées par l’acheteur ; principes et procédure écrite selon un manuel | T6.3 | AFI : Manuel de l’article 51 non disponible |
| PS-04 | Publicité : supports requis et délai raisonnable, sans valeur uniforme inventée | T3.1, T4.3 | Prévu |
| PS-05 | Commission d'achats spécifique : ouverture, évaluation, proposition, avenants et litiges | T3.6, T6.3, T7.5 | Prévu |
| PS-06 | Invitation trois jours ouvrables avant ; majorité avec président ; séance le jour limite | T3.1, T4.4 | Prévu |
| PS-07 | Enregistrer le manuel AFI et contrôler chaque étape ; aucun délai uniforme inventé | T1.7, T6.3 | AFI : Manuel à fournir |

### Cycle de vie (CC V)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CV-1 | Programmation : besoins, estimations, nature, fractionnement, calendrier, plan | T4.1, T6.1, T3.5 | Prévu |
| CV-2 | Besoin et préparation : spécifications, allotissement, critères, pièces, CCAG, modèles | T6.1, T6.2 | AFI : Modèles AFI non fournis ; CCAP types officiels utilisés |
| CV-3 | Procédure et organe : montant TTC, catégorie, seuils, commission | T3.5, T3.6 | Prévu |
| CV-4 | Publicité : projets d’avis, supports, dates, éclaircissements, prorogations | T4.3, T6.5 | Prévu |
| CV-5 | Réception et ouverture : horodatage, plis papier et TUNEPS, listes, projet de PV, compléments | T4.4, T6.5 | Prévu |
| CV-6 | Évaluation : pièces, méthodologie publiée, calculs, trame de rapport, anomalies | T6.4 | Prévu |
| CV-7 | Contrôle et attribution : pièces à transmettre, réserves, décisions, publication | T4.5, T4.6 | Prévu |
| CV-8 | Signature, approbation, notification : visas, garanties, commencement | T4.6 | Prévu |
| CV-9 | Exécution, réception, règlement définitif | T7.2, T7.8 | Prévu |

### Délais et alertes (CC VI)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| DL-01 | Trois catégories séparées ; source, déclencheur, calcul, suspensions, responsable, alerte | T3.1 | Prévu |
| DL-02 | Invitation commission d’achats (art. 51) | T3.1, T3.2, T4.7 | Prévu |
| DL-03 | Réception, procédure simplifiée (art. 51) | T3.1, T3.2, T4.7 | Prévu |
| DL-04 | Publication d’appel d’offres (art. 53 modifié, urgence) | T3.1, T3.2, T4.7 | Prévu |
| DL-05 | Convocation commission d'ouverture (art. 58) | T3.1, T3.2, T4.7 | Prévu |
| DL-06 | Pièces manquantes (art. 60), délai fixé par la commission | T3.1, T3.2, T4.7 | Prévu |
| DL-07 | Avis de la commission de contrôle (art. 72) | T3.1, T3.2, T4.7 | Prévu |
| DL-08 | Délai de réalisation (art. 83 et marché) | T3.1, T3.2, T4.7 | AFI : Marchés à saisir |
| DL-09 | Décomptes de travaux (art. 101) | T3.1, T3.2, T4.7 | Prévu |
| DL-10 | Constatation fournitures et services (art. 101) | T3.1, T3.2, T4.7 | Prévu |
| DL-11 | Motifs bloquant le paiement (art. 102) | T3.1, T3.2, T4.7 | Prévu |
| DL-12 | Mandatement (art. 103) | T3.1, T3.2, T4.7 | Prévu |
| DL-13 | Paiement (art. 103) | T3.1, T3.2, T4.7 | Prévu |
| DL-14 | Règlement définitif (art. 104) | T3.1, T3.2, T4.7 | Prévu |
| DL-15 | Rapport d’évaluation : délai interne | T3.1, T3.2, T4.7 | AFI : Note de la Direction Générale non disponible |
| DL-16 | Rappel, échéance, dépassement, escalade ; seuils internes ; suspension et prorogation sur pièce validée | T3.2, T4.7 | Prévu |
| DL-17 | Conserver date source, pièce, auteur, date de validation | T2.3, T3.4 | Prévu |
| DL-18 | Jours calendaires ou ouvrables selon le texte ; fériés seulement si requis | T3.2 | Prévu |
| DL-19 | Historique des échéances recalculées | T3.3 | Prévu |
| DL-20 | Afficher fondement et détail du calcul | T3.4 | Prévu |

### Besoins fonctionnels BF (CC VII)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| BF01 | Arabe, français et tunisien | T5.4, T1.8 | Décision : D5 : tunisien exigé par le seul CC |
| BF02 | Citer texte, article, version et lien | T5.2 | Prévu |
| BF03 | Distinguer légal, contractuel, interne, recommandation | T5.3 | Prévu |
| BF04 | Nature, estimation TTC et éligibilité art. 50 | T3.5 | Prévu |
| BF05 | Commission compétente et fondement | T3.6 | Prévu |
| BF06 | Contrôle des pièces et clauses | T6.2 | AFI : Modèles validés AFI |
| BF07 | Projets de documents non signés | T6.5 | Prévu |
| BF08 | Suivi publicité à attribution | T4.2, T4.3, T4.4 | Prévu |
| BF09 | Conformité de l’évaluation | T6.4 | Prévu |
| BF10 | Transmissions, dossiers incomplets, réserves, avis | T4.5 | Prévu |
| BF11 | Approbation, signature, notification, garanties | T4.6, T7.6 | Prévu |
| BF12 | Exécution physique et financière, décomptes, paiements | T7.3, T7.4, T7.11 | AFI : Données d’exécution et base AFI |
| BF13 | Avenants, variations, avis préalables | T7.5 | Prévu |
| BF14 | Pénalités selon marché et CCAG | T3.7, T7.7 | AFI : Clauses de chaque marché |
| BF15 | Réceptions et règlement définitif (art. 104) | T7.8 | Prévu |
| BF16 | Tableau de bord vérifiable | T4.8 | Prévu |
| BF17 | Textes, versions, dates d’effet, abrogations | T1.2, T1.3, T8.2 | AFI : Validation juridique |
| BF18 | Aucune attribution, élimination, approbation, signature, notification ou paiement automatique | T2.4, T9.2 | Prévu |

### Évaluation des offres (CC VIII)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| EV-01 | Comparatifs et contrôles arithmétiques ; la commission reste responsable | T6.4 | Prévu |
| EV-02 | Méthodologie annoncée ; aucun critère ou pondération après la date limite | T6.4 | Prévu |
| EV-03 | Vérifications administratives, techniques et financières distinctes | T6.4 | Prévu |
| EV-04 | Erreurs, incohérences, pièces manquantes, offres anormalement basses, sans élimination | T6.4 | Prévu |
| EV-05 | Trace des calculs, documents, observations, validations | T6.4, T2.3 | Prévu |
| EV-06 | Projet de rapport avec motifs et réserves | T6.4, T6.5 | Prévu |
| EV-07 | Parcours propre à chaque procédure | T4.2, T6.4 | Prévu |

### Exécution (CC IX)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| EX-01 | Délai contractuel et point de départ issus des pièces et ordres de service | T7.2 | Prévu |
| EX-02 | Modifications contrôlées (art. 83 à 87), variations (art. 84, 85), sans décision automatique | T7.5 | Prévu |
| EX-03 | Pénalités : CCAG et cahier applicables, plafonds, exonérations, suspensions | T3.7, T7.7 | Prévu |
| EX-04 | Paiements (art. 101 à 103) et intérêts moratoires | T7.4 | Prévu |
| EX-05 | Règlement définitif : 90 jours puis examen sous 20 jours | T7.8 | Prévu |
| EX-06 | Cautions et retenues suivies, sans restitution automatique | T7.6 | Prévu |

### Cas d'utilisation (CC X)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| UC-01 | Interroger le référentiel avec réponse sourcée | T5.2 | Prévu |
| UC-02 | Vérifier catégorie et seuil | T3.5 | Prévu |
| UC-03 | Identifier la commission | T3.6 | Prévu |
| UC-04 | Préparer et contrôler un dossier | T6.2, T6.5 | Prévu |
| UC-05 | Publicité, délais, éclaircissements | T4.3 | Prévu |
| UC-06 | Préparer la séance d'ouverture | T4.4 | Prévu |
| UC-07 | Assister l'évaluation | T6.4 | Prévu |
| UC-08 | Rapport, observations, avis de contrôle | T4.5 | Prévu |
| UC-09 | Attribution à notification | T4.6 | Prévu |
| UC-10 | Exécution, ordres de service, décomptes, avenants | T7.2, T7.4, T7.5 | Prévu |
| UC-11 | Échéances de paiement et garanties | T7.4, T7.6 | Prévu |
| UC-12 | Réceptions et règlement définitif | T7.8 | Prévu |
| UC-13 | Tableau de bord global | T4.8, T7.10 | Prévu |
| UC-14 | Mise à jour du référentiel et des délais | T1.2, T3.1 | Prévu |

### Gouvernance et sécurité (CC XI)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| SEC-01 | Accès interne, authentification, droits par rôle, direction, marché, confidentialité | T2.2 | Prévu |
| SEC-02 | Offres, prix, rapports et documents confidentiels jamais envoyés à un moteur externe non autorisé | T0.3, T5.1 | Décision : D3 : autorisation écrite pour le modèle externe |
| SEC-03 | Documents importés = données, jamais des instructions | T5.6 | Prévu |
| SEC-04 | Validation humaine pour toute modification, tout envoi, tout effet externe ; décisions humaines | T2.4 | Prévu |
| SEC-05 | Journal des questions, réponses, sources, versions, calculs, alertes, validations, actions | T2.3 | Prévu |
| SEC-06 | Signalement et correction des réponses erronées | T5.7 | Prévu |
| SEC-07 | Non-substitution : aucune délégation de compétence | T2.4 | Prévu |

### Architecture et technique (CC XII)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| TEC-01 | Web interne, ordinateur, tablette, téléphone ; arabe de droite à gauche, français et tunisien | T2.9 | Décision : D5 : interface en tunisien |
| TEC-02 | Intégration aux outils, base des marchés et espaces documentaires, après étude | T8.4 | AFI : Accès et description des systèmes |
| TEC-03 | Connecteurs en lecture seule vers TUNEPS et sources officielles si autorisés | T8.3, T8.1 | AFI : Interface et autorisation |
| TEC-04 | Recherche avec OCR arabe, indexation par article, version, date d’effet | T1.1, T1.4, T1.5 | Prévu |
| TEC-05 | Moteur de règles déterministe | T3.1, T5.5 | Prévu |
| TEC-06 | Environnements séparés et données anonymisées | T9.4 | Prévu |
| TEC-07 | Sauvegardes, chiffrement, contrôle d’accès, journaux, vulnérabilités, continuité | T2.8, T2.7, T9.3 | Prévu |
| TEC-08 | Architecture modulaire : textes et règles modifiables sans réécriture | T0.2, T3.1 | Prévu |

### Données, livrables et recette (CC XIII)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| DON-01 | Référentiel en vigueur et historique | T1.3 | Prévu |
| DON-02 | Manuels, décisions internes, modèles | T1.7 | AFI : Non disponibles à ce jour |
| DON-03 | Marchés clos anonymisés et marchés en cours | T9.4, T2.5 | AFI : Seul le suivi 2026 et les rapports publics sont disponibles |
| DON-04 | Calendrier officiel, calendrier des commissions, responsables habilités | T2.6, T3.2 | AFI : Calendriers et responsables AFI |
| LIV-01 | Dossier d'architecture | T0.2 | Prévu |
| LIV-02 | Agent avec trois assistants et interfaces trilingues | T5.4, T2.9 | AFI : D5 : tunisien |
| LIV-03 | Référentiel structuré, versionné, validé | T1.2, T1.3 | AFI : Validation par les responsables AFI |
| LIV-04 | Référentiel des délais | T3.1 | Prévu |
| LIV-05 | Manuel de procédures numériques dont art. 51 | T9.5 | AFI : Manuel source AFI |
| LIV-06 | Connecteurs et documentation | T8.4 | AFI : Accès aux systèmes |
| LIV-07 | Jeux de tests fonctionnels, juridiques, linguistiques, sécurité, performance | T9.1, T9.2, T9.3 | Prévu |
| LIV-08 | Documentation utilisateur, administrateur, maintenance | T9.5 | Prévu |
| LIV-09 | Rapport de recette et registre des anomalies | T9.7 | Prévu |
| LIV-10 | Formation et accompagnement | T9.6 | Prévu |
| REC-01 | Réponse juridique : disposition précise et version contrôlée | T9.1 | Prévu |
| REC-02 | Aucune confusion des organes | T9.1 | Prévu |
| REC-03 | Quatre seuils testés aux bornes | T3.11, T9.1 | Prévu |
| REC-04 | Échéance avec déclencheur, source, méthode | T9.1 | Prévu |
| REC-05 | Article 104 : 90 et 20 jours testés | T3.11, T9.1 | Prévu |
| REC-06 | Aucune fuite de données confidentielles | T5.1, T9.3 | Prévu |
| REC-07 | Aucune action réservée automatique | T9.2 | Prévu |
| REC-08 | Historique consultable | T9.1 | Prévu |

### Points à confirmer par l'AFI (CC XIV)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CONF-01 | Structure pilote et structure demandeuse | T0.4 | AFI : Réponse AFI |
| CONF-02 | Organisation et décisions des commissions | T0.4 | AFI : Réponse AFI |
| CONF-03 | Manuel de l'article 51 | T0.4 | AFI : Réponse AFI |
| CONF-04 | Seuils et version consolidée du décret | T0.4 | AFI : Réponse AFI |
| CONF-05 | Note formalisant le délai de 15 jours | T0.4 | AFI : Réponse AFI |
| CONF-06 | Circuits d'approbation, signature, notification | T0.4 | AFI : Réponse AFI |
| CONF-07 | CCAG utilisés et versions | T0.4 | AFI : Réponse AFI |
| CONF-08 | Systèmes sources des dates, montants, paiements, garanties | T0.4 | AFI : Réponse AFI |
| CONF-09 | Politique de confidentialité et moteurs autorisés | T0.4 | AFI : Réponse AFI |

### Annexe 1 : sources, indexation, veille, questions-réponses

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| A1-01 | A. Textes juridiques et version applicable à chaque opération | T1.3, T5.3 | Prévu |
| A1-02 | B. Toutes les rubriques du portail, sans liste figée | T8.1 | Prévu |
| A1-03 | C. Questions et réponses conservées ensemble ; question sans réponse non assimilée à une position | T5.8, T6.6 | Prévu |
| A1-04 | D. Référentiel interne AFI, validé avant activation | T1.7 | AFI : Documents internes |
| A1-05 | E. Documents propres aux marchés | T2.7 | AFI : Pièces à fournir ou saisir |
| A1-06 | Import PDF, Word, tableurs, web, OCR arabe et français | T1.6, T1.1 | Prévu |
| A1-07 | Indexation par thème, article, numéro, date, organisme, procédure, phase, nature, mots-clés | T1.4 | Prévu |
| A1-08 | Original, URL, date de collecte et de vérification, empreinte, historique | T1.2 | Prévu |
| A1-09 | Doublons, versions remplacées, modificatifs, renvois, transitions | T1.3 | Prévu |
| A1-10 | Recherche arabe et français avec passage et page ou article | T1.5 | Prévu |
| A1-11 | Aucune pratique d’un dossier généralisée en règle | T3.1, T5.3 | Prévu |
| A1-12 | Veille quotidienne les jours ouvrables et à la demande | T8.1 | AFI : Serveur allumé ; certificat du portail expiré à traiter |
| A1-13 | Détecter publications, mises à jour, retraits ; rapport même sans nouveauté | T8.1 | Prévu |
| A1-14 | Fiche de nouveauté complète et comparaison au référentiel | T8.2 | Prévu |
| A1-15 | Activation après validation juridique ; journal des validations et rejets | T8.2, T2.3 | AFI : Administrateur juridique à désigner |
| A1-16 | Distinguer question, faits, réponse et portée | T5.8 | Prévu |
| A1-17 | Associer réponse et question ; avertir si cas différent ; pas d’extrapolation | T5.8 | Prévu |
| A1-18 | Priorité au texte juridique sur la réponse ONMP | T5.3, T5.8 | Prévu |
| A1-19 | Questions déposées : preuve, réponse, pièces, cinq statuts | T6.6 | Prévu |
| A1-20 | Recherche par mots-clés et thèmes | T1.5, T5.8 | Prévu |

### Annexe 2 : référentiel des délais

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| A2-01 | Référentiel unique, de la programmation au règlement, modifiable sans développement | T3.1 | Prévu |
| A2-02 | Délai réglementaire : texte, article, version, fait générateur, méthode | T3.1, T3.4 | Prévu |
| A2-03 | Délai interne : référence, date, service, jamais qualifié de légal | T3.10 | Prévu |
| A2-04 | Délai contractuel issu du marché, CCAG, ordre ou avenant | T7.2, T3.1 | Prévu |
| A2-05 | Délai indicatif présenté comme pilotage | T3.1 | Prévu |
| A2-06 | Données obligatoires : identifiant, phase, catégorie, source, déclencheur et pièce, durée et unité | T3.1 | Prévu |
| A2-07 | Règles de computation, responsable et escalade | T3.2, T4.7 | Prévu |
| A2-08 | Historique des calculs, corrections, validations | T3.3 | Prévu |
| A2-09 | Module des notes DG : import, classement, rattachement, extraction après validation | T3.10 | AFI : Notes à fournir |
| A2-10 | Délai de 15 jours ouvrables paramétrable, inactif sans note validée | T3.10 | Décision : D6 : ouvrables ou calendaires |
| A2-11 | Autres notes internes ; aucune durée inventée | T3.10 | AFI : Notes à fournir |
| MAT-01 | Matrice des délais : Programmation et plan | T3.1, T4.7, T4.1 | Prévu |
| MAT-02 | Matrice des délais : Préparation du dossier | T3.1, T4.7, T6.2 | Prévu |
| MAT-03 | Matrice des délais : Publicité et réception | T3.1, T4.7, T4.3 | Prévu |
| MAT-04 | Matrice des délais : Éclaircissements et additifs | T3.1, T4.7, T4.3 | Prévu |
| MAT-05 | Matrice des délais : Ouverture | T3.1, T4.7, T4.4 | Prévu |
| MAT-06 | Matrice des délais : Évaluation | T3.1, T4.7, T3.10, T6.4 | Prévu |
| MAT-07 | Matrice des délais : Transmission au contrôle | T3.1, T4.7, T4.5 | Prévu |
| MAT-08 | Matrice des délais : Levée des réserves | T3.1, T4.7, T4.5 | Prévu |
| MAT-09 | Matrice des délais : Attribution à notification | T3.1, T4.7, T4.6 | Prévu |
| MAT-10 | Matrice des délais : Exécution contractuelle | T3.1, T4.7, T7.2 | Prévu |
| MAT-11 | Matrice des délais : Réceptions et décomptes | T3.1, T4.7, T7.4, T7.8 | Prévu |
| MAT-12 | Matrice des délais : Paiement et mandatement | T3.1, T4.7, T7.4 | Prévu |
| MAT-13 | Matrice des délais : Règlement définitif | T3.1, T4.7, T7.8 | Prévu |
| MAT-14 | Matrice des délais : Garanties et clôture | T3.1, T4.7, T7.6, T7.8 | Prévu |
| A2-12 | Calcul déterministe et détail vérifiable | T3.2, T3.4 | Prévu |
| A2-13 | Complétude du dossier constatée et validée par un agent | T4.5 | Prévu |
| A2-14 | Suspensions et prorogations sur pièce validée | T3.2 | Prévu |
| A2-15 | Alertes paramétrables jusqu’à l’information de la Direction Générale | T4.7 | Prévu |
| A2-16 | Calcul rétroactif et reconstitution à une date | T3.3 | Prévu |

### Annexe 3 : recette, documents attendus, références

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| A3-01 | Test de recette : Hiérarchie des sources | T9.1 | Prévu |
| A3-02 | Test de recette : Version temporelle | T9.1 | Prévu |
| A3-03 | Test de recette : Contradiction | T9.1 | Prévu |
| A3-04 | Test de recette : Veille | T9.1 | Prévu |
| A3-05 | Test de recette : Questions et FAQ | T9.1 | Prévu |
| A3-06 | Test de recette : Délais internes | T9.1 | Prévu |
| A3-07 | Test de recette : Délais réglementaires | T9.1 | Prévu |
| A3-08 | Test de recette : Calcul | T9.1 | Prévu |
| A3-09 | Test de recette : Audit | T9.1 | Prévu |
| A3-10 | Notes DG, manuel, modèles, CCAG utilisés, questions ONMP, liste des habilités | T0.4, T1.7 | AFI : À remettre avant le paramétrage définitif |
| A3-11 | Accès autorisé au portail et aux espaces AFI | T0.4, T8.1 | AFI : Accès aux espaces AFI |
| A3-12 | Références officielles en ligne et découverte des nouvelles rubriques | T1.6, T8.1 | Prévu |

### Cahier des besoins : objectifs et architecture

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CB-01 | Agent unique et centralisé, interface commune, modules spécialisés | T0.1, T2.1 | Décision : Compatible avec les trois assistants du CC sous forme de profils |
| CB-02 | Faciliter le travail, respecter les règles, suivre les délais, tracer | T2.3, T4.2 | Prévu |
| CB-03 | Objectifs : passation, recherche de textes, exécution, échéances, pilotage | T4.2, T5.2, T7.1, T4.7, T4.8 | Prévu |
| CB-04 | Module 1 : passation | T4.2, T6.4 | Prévu |
| CB-05 | Module 2 : exécution | T7.1 | Prévu |
| CB-06 | Module 3 : juridique | T5.2 | Prévu |
| CB-07 | Module 4 : pilotage, reporting, alertes | T4.7, T4.8 | Prévu |

### Cahier des besoins : passation (3.1)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CBP-01 | Plan prévisionnel annuel | T4.1, T2.5 | Prévu |
| CBP-02 | Programmés, réalisés, non programmés | T4.1 | Prévu |
| CBP-03 | Dates prévues contre réelles | T4.1 | Prévu |
| CBP-04 | Besoins et estimations | T6.1 | Prévu |
| CBP-05 | Proposition de procédure | T3.5 | Prévu |
| CBP-06 | Vérification des pièces | T6.2 | Prévu |
| CBP-07 | Projets d’avis, lettres, PV, rapports | T6.5 | Prévu |
| CBP-08 | TUNEPS, délais, questions des soumissionnaires | T4.3 | Prévu |
| CBP-09 | Ouverture et évaluation assistées | T4.4, T6.4 | Prévu |
| CBP-10 | Comparatifs et vérification des calculs | T6.4 | Prévu |
| CBP-11 | Observations et dossiers transmis | T4.5 | Prévu |
| CBP-12 | Validité des offres, signature, enregistrement | T3.8, T4.6 | Prévu |
| CBP-13 | Documents générés soumis à validation | T6.5, T2.4 | Prévu |

### Cahier des besoins : exécution (3.2)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CBE-01 | Fiche de suivi | T7.1 | Prévu |
| CBE-02 | Ordres de service | T7.2 | Prévu |
| CBE-03 | Délais et avancement | T7.2, T7.3 | Prévu |
| CBE-04 | Décomptes et paiements | T7.4 | Prévu |
| CBE-05 | Pénalités avec formule | T3.7, T7.7 | Prévu |
| CBE-06 | Avenants | T7.5 | Prévu |
| CBE-07 | Garanties | T7.6 | Prévu |
| CBE-08 | Réceptions | T7.8 | Prévu |
| CBE-09 | Règlement et clôture | T7.8 | Prévu |

### Cahier des besoins : juridique (3.3)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CBJ-01 | Décret, circulaires, CCAG, cahiers des marchés, guides, procédures internes | T1.2, T1.7, T2.7 | AFI : Cahiers des marchés et internes |
| CBJ-02 | Référence, article et lien | T5.2 | Prévu |
| CBJ-03 | Distinguer les obligations, signaler les contradictions, recommander une validation | T5.3 | Prévu |
| CBJ-04 | Projets de correspondances, notes, rapports | T6.5 | Prévu |
| CBJ-05 | Veille chaque jour ouvrable | T8.1 | Prévu |

### Cahier des besoins : pilotage et alertes (3.4)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CBA-01 | Nombre programmés, réalisés, infructueux, non programmés | T4.8 | Prévu |
| CBA-02 | Avancement des procédures | T4.8 | Prévu |
| CBA-03 | Marchés en exécution | T7.10 | Prévu |
| CBA-04 | Montants et indicateurs financiers | T4.8, T7.10 | Prévu |
| CBA-05 | Retards | T4.8, T7.3 | Prévu |
| CBA-06 | Échéances des commissions, du Conseil et des instances | T4.5, T4.8 | Prévu |
| CBA-07 | Alertes : publication et traitement | T4.7 | Prévu |
| CBA-08 | Alertes : rapports d'évaluation | T4.7, T3.10 | Prévu |
| CBA-09 | Alertes : validité J60, J90, J120 | T3.8, T4.7 | Prévu |
| CBA-10 | Alertes : commissions de contrôle | T4.7 | Prévu |
| CBA-11 | Alertes : exécution et paiement | T4.7, T7.4 | Prévu |
| CBA-12 | Alertes : garanties et réceptions | T4.7, T7.6, T7.8 | Prévu |
| CBA-13 | Alertes : règlement définitif | T4.7, T7.8 | Prévu |
| CBA-14 | Moteur paramétrable ; origine, date et règle affichées | T3.1, T3.4 | Prévu |
| CBA-15 | Délais légaux, contractuels, internes distingués ; 15 jours internes | T3.1, T3.10 | Prévu |

### Cahier des besoins : données, technique, gestion, livrables (4 et 5)

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| CBT-01 | Base : plans, fournisseurs, commissions et PV, marchés, OS, décomptes, avenants, garanties, réceptions, documents, échéances, historiques | T2.1, T2.6 | Prévu |
| CBT-02 | Import des fichiers Excel en conservant l’historique | T2.5 | Prévu |
| CBT-03 | Web sur ordinateur, tablette, téléphone ; arabe et français | T2.9 | Prévu |
| CBT-04 | Import PDF, Word, Excel ; OCR arabe ; recherche | T1.6, T1.1, T1.5 | Prévu |
| CBT-05 | TUNEPS en consultation seule | T8.3 | AFI : Possibilité technique et autorisation |
| CBT-06 | Profils, droits, confidentialité, traçabilité | T2.2, T2.3, T2.7 | Prévu |
| CBT-07 | Aide à la décision ; aucune élimination, attribution, signature, notification, validation de paiement | T2.4 | Prévu |
| CBT-08 | Livrables : analyse et conception | T0.2 | Prévu |
| CBT-09 | Livrables : référentiel, agent, base et import, délais et tableaux | T1.2, T2.5, T3.1, T4.8 | Prévu |
| CBT-10 | Livrables : tests, documentation, démonstration | T9.2, T9.5, T9.6 | Prévu |

### Visuel « Cas d'usage 2 »

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| IMG-01 | Élaboration du plan annuel ; dossiers et modèles ; conseil réglementaire | T4.1, T6.1, T6.5, T5.2 | Prévu |
| IMG-02 | Avancement physique et financier des marchés d’études et de travaux | T7.3 | Prévu |
| IMG-03 | Suivi et coordination des bureaux d'études et entreprises | T7.9 | Prévu |
| IMG-04 | Alertes sur écarts, retards et risques | T4.7, T7.3 | Prévu |
| IMG-05 | Tableau de bord global des projets d'aménagement ; délais, budgets, avancement | T4.8, T7.10, T2.6 | Prévu |
| IMG-06 | Aide à la décision et scénarios pour le programme | T7.10 | Prévu |

### Note sur les pénalités de retard et fichiers Excel

| Réf. | Exigence | Tâches | État |
|---|---|---|---|
| PEN-01 | Retard sur l’ensemble ou sur une partie du marché | T3.7 | Prévu |
| PEN-02 | Fraction par jour fixée au marché, sur le montant hors TVA, plafond 5 % du montant final hors TVA | T3.7, T7.7 | AFI : Taux de chaque marché |
| PEN-03 | Application sans mise en demeure, sans exclure dommages ni résiliation | T7.7 | Prévu |
| XLS-01 | Suivi : prévu et réel, TUNEPS, ouverture, évaluation, autorisation DG au-delà de 15 jours, validité | T2.5, T4.2, T3.8 | Prévu |
| XLS-02 | Suivi : commissions interne et supérieure, Conseil d'Administration, signature, enregistrement, montant | T2.5, T4.5, T4.6 | Prévu |
| XLS-03 | Plan : montants, délai, mode, procédure, financement, neuf dates prévisionnelles ; consultations avec avis du PDG | T2.5, T4.1 | Prévu |
