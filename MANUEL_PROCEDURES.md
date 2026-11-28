# Manuel de procedures numeriques des marches publics de l'AFI

Version generee le 27/11/2026 a partir de l'application (pages *Parcours et manuel art. 51* et *Regles et delais*). Statut : **projet a valider** par l'administrateur juridique de l'AFI.

Ce manuel decrit le parcours numerique de chaque type de procedure dans l'application : etapes, fondement, piece justificative et controle automatique. Il ne remplace pas le manuel de procedures specifique a la procedure simplifiee que l'art. 51 impose a l'AFI d'adopter : ce manuel n'a pas ete fourni ; ses etapes propres seront ajoutees dans l'application (categorie *interne*) des sa reception.

## Principes communs

- Chaque etape est saisie dans la fiche de la procedure (dates, evenements, pieces jointes) par une personne habilitee ; l'application ne decide, n'attribue, n'elimine ni ne notifie rien.
- Les delais sont calcules par le moteur de regles (jours calendaires ou ouvrables, feries tunisiens) et chaque echeance affiche sa source et son calcul.
- Les pieces sont deposees chiffrees ; les offres et rapports d'evaluation sont confidentiels.
- Le controle du dossier (bouton *Controle du dossier et parcours*) signale les pieces manquantes, les mentions obligatoires absentes (art. 30), les dates non conformes (art. 53, 54, 57, 58, 74) et les seances irregulieres (quorum, convocation).

## Appel d'offres (procedure normale)

| # | Etape | Categorie | Fondement | Piece | Controle automatique | Statut |
|---|---|---|---|---|---|---|
| 1 | Besoin inscrit au plan previsionnel annuel | reglementaire | Decret 2014-1039 Art. 8 | Plan previsionnel | plan | non validee |
| 2 | Cahier des charges etabli (CCAP avec derogations au CCAG, clauses techniques, methodologie d'evaluation) | reglementaire | Decret 2014-1039 Art. 27 a 29, 64 | Cahier des charges | piece:cahier | non validee |
| 3 | Avis publie sur TUNEPS, par voie de presse et sur le site des marches publics, 30 jours au moins avant la date limite (15 en urgence) | reglementaire | Decret 2014-1039 Art. 53 (decret 2018-416) | Avis publie | echeance:PUB_AVIS | non validee |
| 4 | Questions des soumissionnaires et eclaircissements ou additifs communiques a tous | reglementaire | Decret 2014-1039  | Reponses, additifs | saisie manuelle | non validee |
| 5 | Membres de la commission d'ouverture invites trois jours ouvrables au moins avant | reglementaire | Decret 2014-1039 Art. 58 | Convocation | seance:ouverture | non validee |
| 6 | Seance d'ouverture le jour de la date limite, quorum atteint, PV signe | reglementaire | Decret 2014-1039 Art. 58 a 61 | PV d'ouverture | piece:pv_ouverture | non validee |
| 7 | Pieces manquantes demandees par ecrit avec un delai (si necessaire) | reglementaire | Decret 2014-1039 Art. 56 et 60 | Courriers | saisie manuelle | non validee |
| 8 | Evaluation selon la methodologie du cahier des charges et rapport d'evaluation | reglementaire | Decret 2014-1039 Art. 63 a 67 | Rapport d'evaluation | piece:rapport | non validee |
| 9 | Dossier transmis a la commission de controle competente et completude constatee | reglementaire | Decret 2014-1039 Art. 72, 164, 165 | Bordereau, constat de completude | date:date_dossier_complet | non validee |
| 10 | Avis de la commission dans les 20 jours (sinon repute favorable) | reglementaire | Decret 2014-1039 Art. 72 et 168 | Avis | echeance:AVIS_CONTROLE | non validee |
| 11 | Decision d'attribution ; passer outre a un avis : decision speciale du CA approuvee par le ministre de tutelle | reglementaire | Decret 2014-1039 Art. 163 | Decision | piece:decision | non validee |
| 12 | Avis d'attribution affiche et publie sur le site des marches publics | reglementaire | Decret 2014-1039 Art. 73 | Avis d'attribution | date:date_publication_resultats | non validee |
| 13 | Signature au plus tot cinq jours ouvrables apres l'avis d'attribution, puis notification avant tout commencement | reglementaire | Decret 2014-1039 Art. 74 | Marche signe, notification | piece:contrat | non validee |
| 14 | Cautionnement definitif constitue ; cautionnements provisoires restitues | reglementaire | Decret 2014-1039 Art. 76 | Caution definitive | saisie manuelle | non validee |

## Procedure simplifiee (art. 50 et 51)

| # | Etape | Categorie | Fondement | Piece | Controle automatique | Statut |
|---|---|---|---|---|---|---|
| 1 | Montant dans la fourchette de la procedure simplifiee (montant TTC, nature) | reglementaire | Decret 2014-1039 Art. 50 | Estimation | seuil | non validee |
| 2 | Modalites et procedures fixees dans les documents de mise en concurrence (caracteristiques principales et criteres de choix) | reglementaire | Decret 2014-1039 Art. 28 al. 2 et 51 al. 2 | Documents de mise en concurrence | piece:cahier | non validee |
| 3 | Appel a la concurrence publie par voie de presse et sur le site des marches publics, avec un delai raisonnable fixe par l'acheteur | reglementaire | Decret 2014-1039 Art. 51 al. 3 | Avis publie | piece:avis | non validee |
| 4 | Procedure ecrite suivie selon le manuel de procedures specifique de l'AFI (manuel non fourni : etapes a completer) | interne | Manuel AFI de la procedure simplifiee (non fourni) Art. 51 al. 4 | Manuel | saisie manuelle | non validee |
| 5 | Commission d'achats designee par decision, au moins quatre membres y compris le president | reglementaire | Decret 2014-1039 Art. 51 al. 5 et 7 | Decision de designation | commission:achats_simplifiee | non validee |
| 6 | Membres invites trois jours ouvrables avant l'ouverture (cahier des charges AFI ; source a confirmer) | interne | Cahier des charges AFI Art. 51 (a verifier) | Invitation | seance:achats_simplifiee | non validee |
| 7 | Ouverture et evaluation par la commission d'achats en presence de tous ses membres ; proposition d'attribution | reglementaire | Decret 2014-1039 Art. 51 al. 5 et 7 | PV de la commission | piece:pv_ouverture | non validee |
| 8 | Principes de l'article 6 respectes (egalite, transparence, concurrence) | reglementaire | Decret 2014-1039 Art. 6 et 51 al. 4 |  | saisie manuelle | non validee |
| 9 | Avis d'attribution publie, puis signature et notification | reglementaire | Decret 2014-1039 Art. 73 et 74 | Avis, marche signe | piece:contrat | non validee |
| 10 | Avenants, litiges et reglement definitif examines par la commission d'achats | reglementaire | Decret 2014-1039 Art. 51 al. 6 | Avis de la commission d'achats | saisie manuelle | non validee |

## Consultation (sous le seuil du marche ecrit, art. 5)

| # | Etape | Categorie | Fondement | Piece | Controle automatique | Statut |
|---|---|---|---|---|---|---|
| 1 | Montant inferieur au seuil du marche ecrit obligatoire (montant TTC, nature) | reglementaire | Decret 2014-1039 Art. 5 | Estimation | seuil | non validee |
| 2 | Mise en concurrence et choix documentes selon les regles internes de l'AFI (non fournies) | interne | Regles internes AFI (non fournies)  | Consultation, PV | saisie manuelle | non validee |
| 3 | Bon de commande ou contrat et reception des prestations | interne | Regles internes AFI (non fournies)  | Bon de commande | saisie manuelle | non validee |

## Delais du referentiel

| Code | Delai | Categorie | Source | Duree | Declencheur | Statut |
|---|---|---|---|---|---|---|
| SIGN_DELAI | Signature au plus tot apres l'avis d'attribution | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 74 (et 73, 75) | 5 ouvrables apres | Publication de l'avis d'attribution (art. 73) | non validee |
| RD_EXAMEN | Examen du reglement definitif par la commission | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 104 | 20 calendaires apres | Reception de toutes les pieces et eclaircissements | non validee |
| RD_SOUMISSION | Soumission du reglement definitif a la commission | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 104 | 90 calendaires apres | Reception definitive | non validee |
| AVIS_CONTROLE | Avis de la commission de controle sur le rapport d'evaluation | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 72 (et art. 168) | 20 calendaires apres | Reception du dossier complet par la commission | non validee |
| EVAL_RAPPORT | Etablissement du rapport d'evaluation | interne | Note de la Direction Generale (non fournie)  | 15 ouvrables apres | Envoi ou transfert du dossier pour evaluation | non validee, inactive |
| EXEC_FIN | Fin du delai contractuel d'execution | contractuelle | Marche, CCAG applicable, ordres de service et avenants Art. 83 a 87 (cadre) | variable calendaires apres | Ordre de service de commencement | non validee |
| RECEPTION_DEF | Reception definitive (fin du delai de garantie) | contractuelle | Marche et CCAG applicable  | 365 calendaires apres | Reception provisoire | non validee |
| GARANTIE_ECH | Echeance d'une garantie | indicative | Marche, CCAG, arrete du 2023 sur les modeles de cautions  | 0 calendaires apres | Date d'echeance de la garantie | non validee |
| CONV_ACHATS | Invitation de la commission d'achats specifique (procedure simplifiee) | reglementaire | Cahier des charges AFI (tableau des delais), qui cite l'art. 51 Art. 51 (a verifier) | 3 ouvrables avant | Date d'ouverture des offres | non validee |
| CONV_OUVERTURE | Convocation de la commission d'ouverture des offres | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 58 | 3 ouvrables avant | Date d'ouverture des offres | non validee |
| CONSTAT_FOURN | Constatation des prestations (fournitures et services) | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 101 | 15 calendaires apres | Livraison ou depot de la facture | non validee |
| CONSTAT_TRAVAUX | Constatation et acceptation du decompte provisoire (travaux) | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 101 | 8 calendaires apres | Depot du decompte | non validee |
| MANDATEMENT | Mandatement (ordonnancement) | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 103 | 30 calendaires apres | Constatation des droits ou regularisation du dossier | non validee |
| MOTIFS | Notification des motifs empechant l'acompte ou le solde | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 102 | 15 calendaires apres | Constatation | non validee |
| PAIEMENT | Paiement par le comptable | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 103 | 15 calendaires apres | Reception de l'ordre de paiement | non validee |
| PLAN_ANNONCE | Lancement prevu au plan annuel | indicative | Plan previsionnel annuel 2026 (fichier AFI)  | 0 calendaires apres | Mois prevu pour l'annonce | non validee |
| PUB_AVIS | Publication de l'avis d'appel a la concurrence | reglementaire | Decret n 2014-1039 du 13/03/2014 (JORT n 22 du 18/03/2014) Art. 53 (par. 1 a 3 remplaces par le decret 2018-416) | 30 calendaires avant | Date limite de reception des offres | non validee |
| VAL_FIN | Fin de validite des offres | contractuelle | Dossier d'appel d'offres (duree propre a chaque procedure, 120 jours par defaut)  | 120 calendaires apres | Lendemain de l'ouverture (pratique du fichier Excel) | non validee |
| VAL_J60 | Validite des offres : 60 jours | indicative | Fichier Excel AFI et cahier des besoins  | 60 calendaires apres | Lendemain de l'ouverture (pratique du fichier Excel) | non validee |
| VAL_J90 | Validite des offres : 90 jours | indicative | Fichier Excel AFI et cahier des besoins  | 90 calendaires apres | Lendemain de l'ouverture (pratique du fichier Excel) | non validee |
| VAL_RAPPEL45 | Rappel avant fin de validite (J-45) | indicative | Fichier Excel AFI (colonne J120 -45j)  | 45 calendaires avant | Fin de validite des offres | non validee |

## Points a confirmer par l'AFI

1. Manuel de la procedure simplifiee (art. 51 al. 4) et decision de creation de la commission d'achats.
2. Source du delai d'invitation de trois jours ouvrables de la commission d'achats (cite comme art. 51 par le cahier des charges, absent du texte initial de l'art. 51).
3. Note de la Direction Generale fixant le delai interne d'evaluation (15 jours ouvrables selon le cahier des charges, calendaires selon le fichier Excel).
4. Regles internes des consultations (sous le seuil de l'art. 5).
