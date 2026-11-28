# Rapport de recette technique

Agent IA des marches publics de l'AFI. Genere le 27/11/2026 22:12 par `outils/recette.py`.

Cette recette technique est executee par l'integrateur. Elle **ne vaut pas recette de l'AFI** : la recette juridique et fonctionnelle (cahier des charges, section 13.3 et annexe 3) doit etre conduite et signee par les responsables designes de l'AFI, sur des scenarios qu'ils valident.

## 1. Synthese

| Controle | Resultat |
|---|---|
| Tests automatiques | **113 reussis sur 113** (74 s) |
| Analyse statique du code (bandit) | HIGH : 0, MEDIUM : 13, LOW : 3 |
| Vulnerabilites connues des dependances (pip-audit) | No known vulnerabilities found |
| Jeu de 90 questions (recherche seule) | voir section 4 |

Les constats bandit restants sont examines en section 5.

## 2. Controles de l'annexe 3

| Exigence | Test | Resultat |
|---|---|---|
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[travaux-199999-consultation]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[travaux-200000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[travaux-500000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[travaux-500001-appel_offres]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[etudes-49999-consultation]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[etudes-50000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[etudes-100000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[etudes-100001-appel_offres]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[fournitures_services-99999-consultation]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[fournitures_services-100000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[fournitures_services-300000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[fournitures_services-300001-appel_offres]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[logiciels_services_info-100000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[logiciels_services_info-200000-simplifiee]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[logiciels_services_info-200001-appel_offres]` | reussi |
| REC-03, PS-01, PS-02 | `test_seuils_aux_bornes[etudes_tic-99999-consultation]` | reussi |
| REC-02 | `test_organes_distincts` | reussi |
| REC-05 | `test_article_104_deux_delais` | reussi |
| A3-06 | `test_delai_interne_inactif_sans_note` | reussi |
| T2.2, REC-07 | `test_droits` | reussi |
| BF09, REC-07 | `test_critere_refuse_apres_date_limite` | reussi |
| A3-06 | `test_activation_delai_interne_refusee_sans_note` | reussi |
| REC-06, SEC-02, T5.1 | `test_aucune_fuite_vers_le_modele` | reussi |
| BF18, REC-07 | `test_aucune_action_reservee_automatique` | reussi |
| REC-06, T2.7 | `test_piece_confidentielle_chiffree_et_protegee` | reussi |
| A3-01 | `test_recette_hierarchie_des_sources` | reussi |
| A3-02 | `test_recette_version_temporelle` | reussi |
| A3-03, T3.9 | `test_recette_contradiction` | reussi |
| A3-04 | `test_recette_veille` | reussi |
| A3-05 | `test_recette_faq_question_sans_reponse` | reussi |
| A3-06 | `test_recette_delais_internes` | reussi |
| A3-07, REC-04 | `test_recette_delais_reglementaires` | reussi |
| A3-08 | `test_recette_calcul` | reussi |
| A3-09, REC-08 | `test_recette_audit` | reussi |
| REC-07, T8.3 | `test_tuneps_propositions_validees_par_un_humain` | reussi |
| REC-06, T8.4 | `test_api_lecture_seule` | reussi |

## 3. Tous les tests

| Fichier | Test | Exigences | Resultat |
|---|---|---|---|
| test_application | `test_seuils_aux_bornes[travaux-199999-consultation]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[travaux-200000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[travaux-500000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[travaux-500001-appel_offres]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[etudes-49999-consultation]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[etudes-50000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[etudes-100000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[etudes-100001-appel_offres]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[fournitures_services-99999-consultation]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[fournitures_services-100000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[fournitures_services-300000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[fournitures_services-300001-appel_offres]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[logiciels_services_info-100000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[logiciels_services_info-200000-simplifiee]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[logiciels_services_info-200001-appel_offres]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_seuils_aux_bornes[etudes_tic-99999-consultation]` | REC-03, PS-01, PS-02 | reussi |
| test_application | `test_organes_distincts` | REC-02 | reussi |
| test_application | `test_penalite_et_plafond` | T3.7, BF14 | reussi |
| test_application | `test_delais_calendaires_et_ouvrables` |  | reussi |
| test_application | `test_article_104_deux_delais` | REC-05 | reussi |
| test_application | `test_fin_contractuelle_avec_arret_et_avenant` | T7.2 | reussi |
| test_application | `test_delai_interne_inactif_sans_note` | A3-06 | reussi |
| test_application | `test_avis_commission_attend_dossier_complet` |  | reussi |
| test_application | `test_import` | T2.5 | reussi |
| test_application | `test_recherche` |  | reussi |
| test_application | `test_connexion_obligatoire` |  | reussi |
| test_application | `test_pages[/]` |  | reussi |
| test_application | `test_pages[/procedures]` |  | reussi |
| test_application | `test_pages[/procedures?statut=evaluation]` |  | reussi |
| test_application | `test_pages[/plan]` |  | reussi |
| test_application | `test_pages[/alertes]` |  | reussi |
| test_application | `test_pages[/echeancier]` |  | reussi |
| test_application | `test_pages[/marches]` |  | reussi |
| test_application | `test_pages[/outils]` |  | reussi |
| test_application | `test_pages[url8]` |  | reussi |
| test_application | `test_pages[/assistant]` |  | reussi |
| test_application | `test_pages[/referentiel]` |  | reussi |
| test_application | `test_pages[/referentiel?q=garantie]` |  | reussi |
| test_application | `test_pages[/referentiel/jort_2014_022_fr?article=72]` |  | reussi |
| test_application | `test_pages[/regles]` |  | reussi |
| test_application | `test_pages[/notes]` |  | reussi |
| test_application | `test_pages[/import]` |  | reussi |
| test_application | `test_pages[/veille]` |  | reussi |
| test_application | `test_pages[/onmp]` |  | reussi |
| test_application | `test_pages[/onmp?q=TUNEPS]` |  | reussi |
| test_application | `test_pages[/projets]` |  | reussi |
| test_application | `test_pages[/compte]` |  | reussi |
| test_application | `test_pages[/export/procedures.csv]` |  | reussi |
| test_application | `test_pages[/procedures/nouvelle]` |  | reussi |
| test_application | `test_pages[/marches/nouveau]` |  | reussi |
| test_application | `test_fiches` |  | reussi |
| test_application | `test_droits` | T2.2, REC-07 | reussi |
| test_application | `test_critere_refuse_apres_date_limite` | BF09, REC-07 | reussi |
| test_application | `test_activation_delai_interne_refusee_sans_note` | A3-06 | reussi |
| test_application | `test_journal_immuable` | T2.3 | reussi |
| test_application | `test_parcours_execution` |  | reussi |
| test_lot2 | `test_evaluation_controles_sans_elimination` | T6.4, EV-01 a EV-06, BF09 | reussi |
| test_lot2 | `test_evaluation_reservee` | T6.4, SEC | reussi |
| test_lot2 | `test_aucune_fuite_vers_le_modele` | REC-06, SEC-02, T5.1 | reussi |
| test_lot2 | `test_programmation_et_fractionnement` | T6.1, CV-1 | reussi |
| test_lot2 | `test_veille_rubriques_et_retraits` | T8.1, A1-02, A1-13 | reussi |
| test_lot2 | `test_registre_relecture_annuaire` | T0.4, T1.1, T2.6, T7.9 | reussi |
| test_lot2 | `test_toutes_les_routes_exigent_une_connexion` | T9.3 | reussi |
| test_lot2 | `test_chemin_original_protege` | T9.3 | reussi |
| test_lot2 | `test_aucune_action_reservee_automatique` | BF18, REC-07 | reussi |
| test_lot2 | `test_performance[/]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/procedures]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/alertes]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/plan]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/referentiel?q=garantie+definitive]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/coherence]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/historique?date=2026-06-30]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/entreprises]` | T9.2 (performance) | reussi |
| test_lot2 | `test_performance[/calendrier]` | T9.2 (performance) | reussi |
| test_modules | `test_piece_confidentielle_chiffree_et_protegee` | REC-06, T2.7 | reussi |
| test_modules | `test_piece_alteree_detectee` |  | reussi |
| test_modules | `test_piece_type_refuse` |  | reussi |
| test_modules | `test_extraction_formats` | T1.6, CBT-04 | reussi |
| test_modules | `test_depot_document_interne_inactif_avant_validation` | T1.6, T1.7, T5.6 | reussi |
| test_modules | `test_controle_clauses` | BF06, T6.2 | reussi |
| test_modules | `test_controle_dates` | T6.2, CBP-06 | reussi |
| test_modules | `test_quorum_et_convocation` | T4.4, PS-06 | reussi |
| test_modules | `test_commission_et_seance_par_l_interface` | T4.4, T4.5 | reussi |
| test_modules | `test_parcours_simplifiee` | T6.3, PS-03, PS-07 | reussi |
| test_modules | `test_regles_corrigees` | T3.1, PS-04 | reussi |
| test_modules | `test_recette_hierarchie_des_sources` | A3-01 | reussi |
| test_modules | `test_recette_version_temporelle` | A3-02 | reussi |
| test_modules | `test_recette_contradiction` | A3-03, T3.9 | reussi |
| test_modules | `test_recette_veille` | A3-04 | reussi |
| test_modules | `test_recette_faq_question_sans_reponse` | A3-05 | reussi |
| test_modules | `test_recette_delais_internes` | A3-06 | reussi |
| test_modules | `test_recette_delais_reglementaires` | A3-07, REC-04 | reussi |
| test_modules | `test_recette_calcul` | A3-08 | reussi |
| test_modules | `test_recette_audit` | A3-09, REC-08 | reussi |
| test_modules | `test_situation_a_une_date` | T3.3 | reussi |
| test_modules | `test_recapitulatifs_courriel` | T4.7 | reussi |
| test_modules | `test_scenarios` | T7.10 | reussi |
| test_modules | `test_rapprochement_financier` | T7.11 | reussi |
| test_modules | `test_tuneps_propositions_validees_par_un_humain` | REC-07, T8.3 | reussi |
| test_modules | `test_api_lecture_seule` | REC-06, T8.4 | reussi |
| test_modules | `test_securite_entetes_et_origine` | T9.3 | reussi |
| test_modules | `test_verrouillage_apres_echecs` | T9.3 | reussi |
| test_modules | `test_nouvelles_pages[/commissions]` |  | reussi |
| test_modules | `test_nouvelles_pages[/parcours]` |  | reussi |
| test_modules | `test_nouvelles_pages[/coherence]` |  | reussi |
| test_modules | `test_nouvelles_pages[/coherence?article=53&date=2015-01-01]` |  | reussi |
| test_modules | `test_nouvelles_pages[/historique]` |  | reussi |
| test_modules | `test_nouvelles_pages[/historique?date=2026-01-15]` |  | reussi |
| test_modules | `test_nouvelles_pages[/notifications]` |  | reussi |
| test_modules | `test_nouvelles_pages[/scenarios]` |  | reussi |
| test_modules | `test_nouvelles_pages[/rapprochement]` |  | reussi |
| test_modules | `test_nouvelles_pages[/connecteurs]` |  | reussi |
| test_modules | `test_pages_arabe` | T2.9 | reussi |

## 4. Jeu de questions (T1.8)

90 questions (30 francais, 30 arabe, 30 dialecte tunisien), chacune liee a l'article attendu du decret 2014-1039 (`app/tests/jeu_questions.csv`). Mesure : l'article attendu figure-t-il parmi les resultats de la recherche ?

```
  fr     top 1 :  53 %   top 5 :  83 %   (30 questions)
  ar     top 1 :  40 %   top 5 :  76 %   (30 questions)
  tn     top 1 :  33 %   top 5 :  66 %   (30 questions)
  total  top 1 :  42 %   top 5 :  75 %   (90 questions)
```

Detail par question : `corpus/evaluation_recherche.csv`. Le jeu doit etre relu et complete par l'AFI (80 a 100 questions relues, T1.8). L'evaluation de l'assistant complet (`--assistant N`) consomme le quota Gemini.

## 5. Securite

- Mots de passe PBKDF2-SHA256 (200 000 iterations), sessions signees de 12 heures, cookie SameSite strict, session renouvelee a la connexion.
- Verrouillage 15 minutes apres 5 echecs de connexion ; refus des requetes POST d'une autre origine.
- En-tetes : Content-Security-Policy, X-Frame-Options DENY, nosniff, Referrer-Policy, Cache-Control no-store.
- Pieces jointes chiffrees au repos (Fernet), empreinte SHA-256 verifiee a chaque lecture, acces aux pieces confidentielles journalise et refuse sans habilitation.
- Journal d'audit protege par la base (triggers) ; API en lecture seule par jeton dont seule l'empreinte est conservee.
- Constats bandit restants examines : construction SQL avec noms de tables et colonnes issus du code ou filtres par la liste des colonnes (pas de donnee utilisateur) ; ouverture d'URL limitee aux adresses https de Gemini et du portail national ; `Markup` applique a un texte echappe au prealable ; appel de Tesseract sans shell.
- Restent a faire par l'AFI : test d'intrusion independant, hebergement sur serveur HTTPS, conformite du decret-loi 2023-17, politique d'usage du modele externe.

## 6. Registre des anomalies

| N | Gravite | Domaine | Constat | Traitement | Etat |
|---|---|---|---|---|---|
| A01 | majeure | Juridique | Toutes les regles, seuils et etapes sont au statut 'non validee'. | Validation par l'administrateur juridique de l'AFI (page Regles et delais, Parcours). | ouverte - AFI |
| A02 | majeure | Juridique | Le cahier des charges attribue a l'art. 51 l'invitation de la commission d'achats 3 jours ouvrables avant l'ouverture ; ce delai ne figure pas dans le texte initial de l'art. 51 (JORT 22/2014). | Confirmer la source (manuel AFI ? modification ulterieure ?). Regle marquee 'a verifier'. | ouverte - AFI |
| A03 | majeure | Donnees | Aucune note DG, manuel de l'art. 51, decision de commission ni dossier de marche reel fourni. | Deposer ces documents (Referentiel, Notes internes, Commissions) puis valider. | ouverte - AFI |
| A04 | moyenne | Referentiel | Version consolidee du decret 2014-1039 absente : seules les modifications de 2018 (art. 53 et 77) sont enregistrees. | Le referent juridique verifie les autres modifications et les saisit (Coherence et versions). | ouverte - AFI |
| A05 | moyenne | Referentiel | Textes arabes issus de la reconnaissance de caracteres non relus (Gemini ; Tesseract pour quelques pages, qualite moindre). | Relecture prioritaire des CCAG et circulaires ; origine affichee a chaque citation. | ouverte |
| A06 | moyenne | Recherche | Jeu de questions : article attendu dans les 5 premiers resultats pour 83 % des questions en francais, 76 % en arabe, 66 % en dialecte tunisien (recherche seule). Le glossaire dialectal a ete ajuste sur ce meme jeu : le taux reel sur des questions nouvelles peut etre plus bas. | Faire relire et completer le jeu par l'AFI (T1.8) avec des questions nouvelles ; l'assistant complete par lire_article. | ouverte |
| A11 | moyenne | Juridique | Quorum de la commission d'achats : le decret (art. 51, texte initial) exige tous les membres, le guide HAICOP la majorite. | Le decret est applique ; point P-19 du registre a confirmer. | ouverte - AFI |
| A12 | mineure | Veille | Annonce HAICOP : droit de timbre de 20 DT par cahier des charges (loi de finances 2026, art. 20). | Nouveaute a examiner ; applicabilite a l'AFI a verifier (P-13). | ouverte - AFI |
| A07 | moyenne | Integration | TUNEPS : aucune API ni autorisation ; import d'export manuel seulement. | Demande d'acces a la HAICOP / unite d'achat en ligne. | ouverte - AFI |
| A08 | moyenne | Securite | Hebergement sur un poste ; trafic non chiffre en mode --reseau ; pas de test d'intrusion independant. | Serveur interne AFI derriere HTTPS, test d'intrusion, conformite decret-loi 2023-17. | ouverte - AFI |
| A09 | moyenne | Modele | Gemini gratuit : quotas, indisponibilites, donnees exploitables par le fournisseur. | Offre payante ou modele autorise ; ne pas saisir d'informations confidentielles. | ouverte - AFI |
| A10 | mineure | Calendrier | Fetes religieuses 2026-2027 estimees. | Confirmer chaque annee (Regles et delais). | ouverte - AFI |
| C01 | majeure | Referentiel | Articles 1 a 13 du decret melanges a un arrete publie dans le meme JORT. | Decoupage borne au texte du decret (FR et AR). | corrigee |
| C02 | majeure | Regles | Convocation de la commission d'ouverture en jours calendaires alors que l'art. 58 exige des jours ouvrables. | Regle corrigee (non validee). | corrigee |
| C03 | moyenne | Regles | Plafond des penalites superieur a 5 % signale comme anomalie alors que l'art. 171 autorise une derogation par les cahiers des charges. | Constat ramene a 'a verifier'. | corrigee |
| C04 | majeure | Securite | 51 vulnerabilites connues dans 6 dependances (starlette, jinja2, python-multipart...). | Dependances mises a jour ; pip-audit : aucune vulnerabilite connue. | corrigee |
| C05 | mineure | Securite | Caracteres de controle bidirectionnels litteraux dans le code (bandit B613). | Remplaces par des sequences d'echappement. | corrigee |
| C06 | majeure | Securite | Schema de l'API (/openapi.json) accessible sans connexion. | Desactive ; test sur toutes les routes. | corrigee |
| C07 | majeure | Referentiel | CCAG arabes : articles numerotes en lettres non reconnus, tout le CCAG etudes range sous l'art. 1. | Lecture des ordinaux arabes ; 25, 31 et 50 articles distincts. | corrigee |
| C08 | moyenne | Veille | Page arabe de la legislation introuvable (404) ; rubriques du portail suivies selon une liste figee ; retraits non signales. | Adresse corrigee, decouverte automatique des rubriques, retraits enregistres. | corrigee |

## 7. Signatures (recette AFI)

| Role | Nom | Date | Decision |
|---|---|---|---|
| Administrateur juridique | | | |
| Service des marches | | | |
| Direction technique | | | |
| Direction Generale | | | |
