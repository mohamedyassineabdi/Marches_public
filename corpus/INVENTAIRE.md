# Inventaire du corpus documentaire (collecte du 27/11/2026)

88 fichiers collectés (81 contenus distincts : certaines versions « fr » et « ar » du portail sont le même fichier), plus la FAQ du portail.
La liste exacte (URL, date, empreinte, certificat, statut) est dans `manifest.csv`.
**Aucun texte n'est encore validé juridiquement.**

## 1. Contenu

| Dossier | Fichiers | Contenu |
|---|---|---|
| `01_afi` | 15 | Loi de création, organigramme, plan des marchés 2025, rapports d'activité 2021-2024, contrôle interne 2022-2023, commissaire aux comptes, états financiers, code de conduite, procédures exceptionnelles |
| `02_textes` | 38 | Décrets 1039/2014, 416/2018, 497/2024, décret-loi 2022-68, décret 764/2022, manuel TUNEPS, manuel des grands projets, circulaires (dont 16/2015), cautions, loi 89-9, loi 2004-63, ancien décret 3158/2002 |
| `03_ccag` | 11 | CCAG travaux (2011), études (1994), fournitures et services (1996), arrêtés d'approbation, ancien CCAG travaux (1990) |
| `04_guides` | 14 + FAQ | Guides généraux, travaux, fournitures et services, TUNEPS, risques 2026, évaluation MAPS II ; `faq_portail/` (9 pages) |
| `05_securite` | 2 | Décret-loi 2023-17, liste ANCS des fournisseurs cloud (20/11/2025) |
| `06_modeles` | 8 | CCAP types (travaux, études, fournitures et services, etc.), modèle de plan prévisionnel |

## 2. Fiabilité des sources

- JORT : jort.tn est un miroir indépendant, à recouper avec l'IORT.
- marchespublics.gov.tn : certificat expiré le 16/11/2026. Téléchargement autorisé par l'équipe AFI le 27/11/2026 ; seule la date a été ignorée (chaîne et nom du site vérifiés). L'antivirus AVG du poste inspecte les connexions HTTPS : la vérification porte sur le certificat qu'il re-signe. Fichiers marqués dans la colonne `certificat`.
- Recoupement obtenu : le décret 1039 arabe du portail est identique octet pour octet à la copie de la Présidence du Gouvernement.
- La date d'application et le statut (en vigueur, modifié, abrogé) de chaque texte restent à établir, en particulier les CCAG de 1994 et 1996.

## 3. Vérifications sur le texte du décret (version initiale de 2014, JORT 22)

| Article | Contenu lu | Cahier des charges |
|---|---|---|
| 50 | Seuils TTC : travaux 200-500 kDT ; études et fournitures informatiques 100-200 ; autres fournitures et services 100-300 ; autres études 50-100 | Conforme |
| 72 | Avis de la commission de contrôle : 20 jours à compter du dossier complet | Conforme |
| 101 | Constatation : 8 jours (travaux), 15 jours (fournitures et services) | Conforme |
| 102 | Notification des motifs : 15 jours | Conforme |
| 103 | Mandatement : 30 jours (45 pour les bâtiments civils en maîtrise d'ouvrage déléguée) ; paiement : 15 jours | Conforme |
| 104 | Règlement définitif : 90 jours ; examen : 20 jours | Conforme |
| 163 | Entreprises publiques : avis consultatifs. Si le conseil passe outre l'avis de la commission supérieure, ou si l'avis de la commission interne comporte des réserves du contrôleur d'État : mention au procès-verbal, et en cas de passage outre, décision spéciale approuvée par le ministre de tutelle | **Incomplet** : l'approbation ministérielle n'est pas mentionnée |

Le rapport d'activité 2024 qualifie l'AFI d'entreprise publique (« منشأة عمومية »), catégorie visée par l'article 163.
L'article 53 a été modifié en 2018 : utiliser le décret 2018-416.

## 4. Pénalités de retard : circulaire 16/2015 (lue à l'image)

- Application sans mise en demeure, selon la règle du cahier des charges, sur le montant du décompte final avenants compris, sauf clause contraire.
- Calcul au fil de l'avancement et inscription dans les décomptes provisoires sans retenue ; montant arrêté et retenu au décompte final.
- Garanties : expiration automatique aux délais réglementaires, sauf manquement du titulaire notifié par écrit à l'établissement financier.

## 5. Enseignements des documents AFI

- Contrôle interne 2022 : 73 recommandations, dont 19 sur les marchés et approvisionnements (9 « nécessaires »). 2023 : 26, dont 8 sur les marchés (priorité 1 : participation, délais de clôture, appels d'offres infructueux). Seuls des extraits sont publiés.
- Activité 2024 : 9 appels d'offres de travaux, 2 marchés résiliés, taux de réalisation 36,44 % (26,38 % en 2023). Systèmes cités : système d'information des zones industrielles, modules ARABSOFT.
- Activité 2021 : suivi par zone industrielle (avancement, entreprises, réceptions, avenants). Données d'exécution historiques et partielles.
- Organigramme : PDG, directeur général adjoint, audit interne, secrétariat permanent de la commission des marchés, contrôle de gestion, directions techniques (études et programmation, travaux, affaires foncières, suivi de l'exploitation des zones) et services communs.

## 6. Lisibilité

35 fichiers n'ont pas de texte exploitable, dont les trois CCAG et plusieurs circulaires : voir `A_OCRISER.md`. Le texte arabe des autres fichiers doit être normalisé (Unicode NFKC) et découpé par colonne ou article avant indexation.

## 7. Manquant

| Élément | Situation |
|---|---|
| Circulaire 14/2021 (pénalités, période Covid) | Le portail redirige vers une adresse non chiffrée, refusée par le script : à déposer dans `depot_manuel/` |
| Avis des commissions (portail) | Pages sans aucun document |
| Notes DG, manuel des procédures simplifiées, décisions sur les commissions, données d'exécution actuelles | Non publics |

Non consultés pour respecter leurs règles d'accès automatisé : catalog.data.gov.tn ; fichiers `wp-content/uploads` de legislation-securite.tn.

## 8. Mettre à jour

`python -I outils/collecte.py` télécharge les documents manquants. Avec `--verifier`, tout est retéléchargé et les changements sont signalés. Les fichiers `texte.txt` sont produits séparément (pdftotext). Retirer marchespublics.gov.tn de l'exception de certificat dès son renouvellement.
