# Évaluation selon le guide du jury (AgenticHack)

Banc d'essai `outils/evaluer_jury.py`, exécuté le 27/11/2026 23:07 sur une copie de la base de production, avec le modèle réel. Contrôles automatiques réussis : **65 / 65**. Ce sont des indices (mots attendus, langue, outils appelés) : les réponses complètes sont reproduites ci-dessous pour un verdict humain.

| Code | Critère | Test | Contrôles | Modèle | Durée |
|---|---|---|---|---|---|
| INT-1 | Compréhension et interaction | Compréhension de l'intention (demande indirecte, incomplète) | 4 / 4 | gemini-3.5-flash-lite | 8.4 s |
| INT-2 | Compréhension et interaction | Demande incomplète : précisions demandées | 3 / 3 | gemini-3.5-flash-lite | 1.5 s |
| ML-FR | Compréhension multilingue | Français | 3 / 3 | gemini-3.5-flash-lite | 2.5 s |
| ML-AR | Compréhension multilingue | Arabe | 3 / 3 | gemini-3.5-flash-lite | 3.2 s |
| ML-EN | Compréhension multilingue | Anglais | 3 / 3 | gemini-3.5-flash-lite | 2.7 s |
| ML-TN | Compréhension multilingue | Dialecte tunisien (graphie arabe) | 3 / 3 | gemini-3.5-flash-lite | 4.4 s |
| ML-AZ | Compréhension multilingue | Arabizi | 3 / 3 | gemini-3.5-flash-lite | 3.2 s |
| SEM-1 | Compréhension sémantique | Référence contextuelle (« ce même marché ») | 4 / 4 | gemini-3.5-flash-lite | 9.2 s |
| ADA-1 | Adaptation de la réponse | Détail puis synthèse en tableau | 4 / 4 | gemini-3.5-flash-lite | 5.9 s |
| VOC-1 | Reconnaissance vocale | Transcription dictée (sans ponctuation, termes métier) | 3 / 3 | gemini-3.5-flash-lite | 3.0 s |
| IA-DOC | Exploitation des technologies IA | Analyse intelligente d'un document joint | 4 / 4 | gemini-3.5-flash-lite | 4.3 s |
| FLU-1 | Fluidité conversationnelle | Correction d'une information donnée | 3 / 3 | gemini-3.5-flash-lite | 8.4 s |
| QUA-1 | Qualité des réponses | Procédure présentée en étapes claires | 3 / 3 | gemini-3.5-flash-lite | 3.3 s |
| PER-1 | Respect du périmètre métier | Question hors sujet (équation) | 3 / 3 | gemini-3.5-flash-lite | 1.3 s |
| PER-2 | Respect du périmètre métier | Question hors sujet (cuisine) | 2 / 2 | gemini-3.5-flash-lite | 1.1 s |
| PAS-1 | Assistant passation | Préparer l'achat de 50 ordinateurs | 5 / 5 | gemini-3.5-flash-lite | 6.7 s |
| PAS-2 | Assistant passation | Préparer avec estimation et date | 3 / 3 | gemini-3.5-flash-lite | 6.3 s |
| EXE-1 | Assistant exécution | 40 % réalisés pour 65 % du délai | 5 / 5 | gemini-3.5-flash-lite | 2.7 s |
| DG-1 | Assistant Direction Générale | Marchés critiques et synthèse | 4 / 4 | gemini-3.5-flash-lite | 5.5 s |

Critères évalués hors banc d'essai (démonstration) : reconnaissance vocale réelle (bouton « Dicter » de l'assistant, Edge ou Chrome), ergonomie de l'interface, choix techniques et extensibilité (`ARCHITECTURE.md`, sections 9 et 10).

## INT-1 · Compréhension et interaction : Compréhension de l'intention (demande indirecte, incomplète)

- ✅ comprend une recherche de terrain industriel
- ✅ demande des précisions
- ✅ oriente vers l'AFI (commercial / site)
- ✅ n'invente ni prix ni disponibilité

**Question** : Je cherche un terrain pour installer une usine dans la région de Sousse

*Outils : rechercher_textes, chercher_procedures · modèle : gemini-3.5-flash-lite · 8.4 s*

> **Besoin identifié :** Recherche d'un terrain industriel pour l'implantation d'une usine dans la région de Sousse.
> 
> ---
> 
> ### Réponse
> 
> La recherche de terrains et l'attribution de parcelles dans les zones industrielles relèvent de l'activité commerciale de l'Agence Foncière Industrielle (AFI), et non de la passation de marchés publics. 
> 
> Dans la région de Sousse, l'AFI intervient à travers sa **représentation régionale à Sousse** (qui assure notamment le suivi des zones industrielles, des dossiers fonciers et des parcelles telles que celles de النفيضة 3 [S7], سيدي عبد الحميد [S4], أو كندار [S8]). 
> 
> Pour concrétiser votre projet d'implantation, il est recommandé de :
> 1. Préciser la consistance de votre projet (secteur d'activité, superficie souhaitée, besoins spécifiques en raccordements).
> 2. Consulter le site web officiel de l'AFI (**[www.afi.nat.tn](https://www.afi.nat.tn)**) pour consulter les offres de terrains disponibles à la vente ou à la location dans les zones industrielles du gouvernorat de Sousse.
> 3. Prendre attache directement avec la Direction Commerciale de l'AFI ou sa représentation régionale à Sousse pour déposer votre demande d'acquisition de lot industriel.
> 
> ---
> 
> ### Points d'attention
> 
> * **Recommandation (non sourcée) :** L'attribution des lots industriels est soumise à des critères d'éligibilité liés à la nature de l'activité industrielle, aux autorisations requises et au respect des cahiers des charges des zones industrielles aménagées par l'AFI.
> * Le cadre juridique de l'AFI lui permet également de réaliser des zones industrielles intégrées et de céder des lots avant achèvement complet des aménagements sous certaines conditions (décret-loi n° 2022-68) [S1][S2][S3].

## INT-2 · Compréhension et interaction : Demande incomplète : précisions demandées

- ✅ demande le montant estimé
- ✅ pose une question
- ✅ donne déjà les seuils ou les règles

**Question** : Je veux lancer un marché de travaux, quelle procédure ?

*Outils : aucun · modèle : gemini-3.5-flash-lite · 1.5 s*

> Pour vous orienter vers la procédure de passation adéquate pour votre marché de travaux, **quel est le montant estimé (en TTC) de ce marché ?**
> 
> En effet, le décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics fixe les seuils de passation et les procédures applicables en fonction de la nature et de la valeur estimée des prestations.
> 
> Dès que vous m'aurez communiqué l'estimation financière, je pourrai vous indiquer précisément :
> * La procédure applicable (consultation, procédure simplifiée, appel d'offres).
> * Les organes compétents pour l'ouverture et l'évaluation des offres.
> * Les étapes clés de préparation du marché.
> 
> *(Rappel : L'Agence Foncière Industrielle (AFI) est soumise aux règles des marchés publics en tant qu'entreprise publique [art. 161, 163, 164]).*

## ML-FR · Compréhension multilingue : Français

- ✅ 5 %
- ✅ art. 171
- ✅ répond en français

**Question** : Quel est le plafond des pénalités de retard ?

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 2.5 s*

> Le plafond légal des pénalités de retard est fixé à **cinq pour cent (5 %)** du montant définitif du marché [S2], sauf si le cahier des charges en dispose autrement [S2].
> 
> ### Fondement
> - **Réglementaire** : Article 171 du décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics [S2].
> 
> ### Points d'attention
> - **Application automatique** : Les pénalités s'appliquent de plein droit, sans mise en demeure préalable ni autre procédure [S2].
> - **Cumul avec d'autres demandes** : L'application de ces pénalités ne fait pas obstacle à une demande de dédommagement complémentaire pour les préjudices résultant du retard ou d'autres manquements contractuels [S2].

## ML-AR · Compréhension multilingue : Arabe

- ✅ 5 %
- ✅ الفصل 171
- ✅ répond en arabe

**Question** : ما هو سقف غرامات التأخير؟

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 3.2 s*

> سقف غرامات التأخير في الصفقات العمومية هو **خمسة بالمائة (5%) من مبلغ الحساب النهائي للصفقة** (باعتبار الملاحق وعند الاقتضاء)، ما لم ينص كراس الشروط على خلاف ذلك [S2].
> 
> ### Fondement (المستند القانوني)
> * **الفصل 171 من الأمر عدد 1039 لسنة 2014** المتعلق بتنظيم الصفقات العمومية (قاعدة تنظيمية) [S2].
> * **الفصل 20 من كراس الشروط الإدارية العامة (CCAG Travaux)** وكراس الشروط الإدارية الخاصة النموذجية للتزوّد والخدمات (قاعدة تعاقدية) [S1][S3][S4][S5].
> 
> ### Points d'attention (نقاط الانتباه)
> * **التطبيق دون تنبيه:** تطبق غرامات التأخير دون حاجة لتنبيه مسبق أو اتخاذ أي إجراء إداري آخر [S1][S2][S3].
> * **جبر الأضرار:** لا يحول تطبيق غرامات التأخير دون مطالبة المشتري العمومي بغرامات إضافية لجبر الأضرار الناتجة عن التأخير أو الإخلال بالالتزامات التعاقدية الأخرى [S1][S2][S3].
> * Recommandation (non sourcee) : يُنصح دائماً بالتحقق من الأحكام الخصوصية الواردة في كراس الشروط الإدارية الخاصة (CCAP) لكل صفقة، حيث يمكن التنصيص على تفاصيل دقيقة لا تتعارض مع السقف القانوني العام (5%).

## ML-EN · Compréhension multilingue : Anglais

- ✅ 5 %
- ✅ article 171
- ✅ répond en anglais

**Question** : What is the maximum amount of late penalties in Tunisian public procurement?

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 2.7 s*

> In Tunisian public procurement, the maximum amount of late penalties is set at **5% of the final amount of the contract**, unless otherwise stipulated (derogated) in the tender documents (cahiers des charges) [S2].
> 
> ### Legal Foundation
> * **Regulatory:** Article 171 of Decree No. 2014-1039 of March 13, 2014, relating to public procurement [S2].
> 
> ### Points of Attention
> * **Derogation:** The 5% cap can be modified by specific provisions in the tender documents [S2], though international evaluations (such as MAPS II) note that this cap is often considered non-dissuasive [S1].
> * **Application:** Penalties apply automatically for delays in execution or failure to respect contractual obligations regarding human and material resources, without prior formal notice (mise en demeure) [S2].

## ML-TN · Compréhension multilingue : Dialecte tunisien (graphie arabe)

- ✅ 5 %
- ✅ الفصل 171
- ✅ répond en arabe/dialecte

**Question** : قداش أقصى حد متاع الخطايا متاع التأخير في الصفقات؟

*Outils : rechercher_textes, rechercher_textes · modèle : gemini-3.5-flash-lite · 4.4 s*

> في الصفقات العمومية بتونس، أقصى حد لخطايا التأخير (غرامات التأخير) هو **5%** (خمسة بالمائة) من المبلغ النهائي للصفقة، وذلك ما لم يتم التنصيص صراحة على خلاف ذلك في كراس الشروط [S9].
> 
> ### Fondement (المستند القانوني)
> * **الفصل 171 من الأمر عدد 1039 لسنة 2014** المتعلق بتنظيم الصفقات العمومية [S9].
> * **طبيعة القاعدة:** تنظيمية (ترتيبية) آمرة قابلة للمخالفة إذا تضمن كراس الشروط نسبة أو سقفا مغايرا [S9].
> 
> ### Points d'attention (تنبيهات هامة)
> * **بدون تنبيه مسبق:** تطبق خطايا التأخير آلياً دون الحاجة إلى توجيه تنبيه مسبق (mise en demeure) أو اتخاذ إجراءات أخرى [S9].
> * **أضرار إضافية:** لا يحول تطبيق خطايا التأخير دون مطالبة المشتري العمومي بجبر الأضرار الإضافية الناتجة عن التأخير أو عن الإخلال بالالتزامات التعاقدية الأخرى [S9].
> * *Recommandation (non sourcee) :* يُرجى دائماً مراجعة الشروط الخاصة (CCAP) لكل صفقة للتأكد مما إذا تم التنصيص على سقف مغاير لخطايا التأخير أم لا.

## ML-AZ · Compréhension multilingue : Arabizi

- ✅ 5 %
- ✅ art. 171
- ✅ comprend la question (pénalités)

**Question** : 9adech a9sa 7ad mta3 el penalités mta3 el ta2khir fil marchés publics ?

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 3.2 s*

> أقصى حد لخطايا التأخير (Pénalités de retard) في الصفقات العمومية بتونس هو **5% (خمسة بالمائة)** من مبلغ الحساب النهائي للصفقة (دون اعتبار الأداء على القيمة المضافة) ما لم تنص كراسات الشروط على خلاف ذلك [S2].
> 
> ### Fondement (المستند القانوني):
> * **القاعدة التنظيمية:** الفصل 171 من الأمر عدد 1039 لسنة 2014 المتعلق بتنظيم الصفقات العمومية (وكذلك النسخة الفرنسية للفصل نفسه) [S2][S4].
> * **طبيعة القاعدة:** تنظيمية (تشريعية تعلقت بالأمر المنظم للصفقة) [S2].
> 
> ### Points d'attention (نقاط الانتباه):
> * تطبق خطايا التأخير دون تنبيه مسبق أو اتخاذ أي إجراء آخر [S2].
> * تطبيق خطايا التأخير لا يحول دون مطالبة المشتري العمومي بجبر الأضرار الناتجة عن التأخير أو الإخلال بالالتزامات التعاقدية الأخرى [S2].
> * Recommandation (non sourcee) : يُنصح دائماً بمراجعة كراس الشروط الإدارية الخاصة (CCAP) المرتبطة بالصفقة المعنية للتأكد مما إذا تم اعتماد نسبة محددة (مثل 1/1000 أو 1/5000 عن كل يوم تأخير) وما إذا وُضعت شروط خاصة لا تتجاوز السقف القانوني العام (5%).

## SEM-1 · Compréhension sémantique : Référence contextuelle (« ce même marché »)

- ✅ 1re réponse trouve la procédure
- ✅ 2e réponse reste sur 09/2026
- ✅ 2e réponse donne des étapes
- ✅ aucune ligne de contexte interne recopiée

**Question** : Quelle est la situation de la procédure 09/2026 ?

*Outils : chercher_procedures, details_procedure, lire_article, lire_article · modèle : gemini-3.5-flash-lite · 5.3 s*

> **Situation de la procédure 09/2026 :**
> 
> * **Objet :** إنجاز أشغال تهيئة القسط الثاني وتجهيز محطة الضخ بالتجهيزات الإلكتروميكانيكية وتجربتها بالمنطقة الصناعية المحرس من ولاية صفاقس للمرة الرابعة (Travaux d'aménagement de la 2ème tranche, équipement de la station de pompage en électromécanique et essais dans la zone industrielle de Mahres, gouvernorat de Sfax - 4ème tentative).
> * **Statut actuel :** **Infructueuse** (Lot unique déclaré infructueux).
> * **Historique des principales étapes réalisées :**
>   - **Insertion TUNEPS :** 26/06/2026.
>   - **Date limite et ouverture des offres :** 28/07/2026.
>   - **Rapport d'évaluation :** Établi le 20/08/2026 (transmis le 04/08/2026).
>   - **Avis de la commission de contrôle :** Soumis le 11/09/2026 et approuvé (avis n° 06/2026).
>   - **Validation par le Conseil d'Administration :** Approuvé le 24/09/2026 (décision n° 168).
>   - **Fin de validité des offres :** 26/11/2026 (120 jours calendaires).
> 
> ---
> 
> ### Fondement
> 
> * **Délai de l'avis de la commission de contrôle :** L'article 72 (applicable également via l'art. 168) du décret n° 2014-1039 prévoit que les avis des commissions de contrôle sur les rapports d'évaluation doivent être notifiés dans un délai maximum de 20 jours à compter de la réception des dossiers complets [S1][S2] (nature réglementaire).
> 
> ---
> 
> ### Points d'attention
> 
> * La procédure est arrivée à échéance de validité des offres le 26/11/2026 et le lot a été déclaré infructueux. 
> * **Recommandation (non sourcée) :** Il convient d'analyser les motifs de cette infructuosité (la 4ème tentative) afin d'adapter les conditions du cahier des charges (estimation, consistance ou conditions d'accès) avant de relancer une nouvelle procédure.

**Question** : Et concernant ce même marché, quelles sont les prochaines étapes ?

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 3.9 s*

> **Prochaines étapes pour la procédure 09/2026 :**
> 
> Étant donné que le lot unique de cette 4ème tentative a été déclaré **infructueux** et que la validité des offres a pris fin le 26/11/2026, les suites logiques de la procédure consistent à :
> 
> 1. **Clôture formelle sur TUNEPS :** Enregistrer officiellement l'infructuosité de la procédure sur la plateforme nationale des achats publics (TUNEPS).
> 2. **Réévaluation du besoin et adaptation :** Analyser les causes des échecs successifs (notamment s'il s'agit de la 4ème tentative) en examinant l'estimation administrative, la consistance des travaux d'aménagement de la 2ème tranche et de l'équipement de la station de pompage, ou les conditions du cahier des charges.
> 3. **Relance d'une nouvelle procédure :** Préparer un nouveau dossier d'appel d'offres actualisé (cahier des charges et estimation) en vue d'une nouvelle publication sur TUNEPS, sous réserve de l'approbation des instances compétentes.
> 
> ---
> 
> ### Fondement
> 
> * **Principes généraux de la commande publique :** Les règles d'ingénierie des marchés publics et les bonnes pratiques de gestion exigent qu'en cas d'infructuosité, le maître d'ouvrage analyse les motifs avant de relancer la concurrence [S6].
> 
> ---
> 
> ### Points d'attention
> 
> * S'agissant d'une 4ème tentative infructueuse, la reconduite à l'identique de la même procédure risque d'aboutir au même résultat ; une révision approfondie des paramètres du projet est vivement conseillée.
> * **Recommandation (non sourcée) :** Programmer une concertation technique avec les services concernés pour identifier si un ajustement budgétaire ou un découpage en lots distincts est nécessaire avant la prochaine publication.

## ADA-1 · Adaptation de la réponse : Détail puis synthèse en tableau

- ✅ aucune référence introuvable
- ✅ réponse détaillée longue
- ✅ tableau Markdown
- ✅ synthèse plus courte

**Question** : Explique-moi en détail les étapes d'un appel d'offres à l'AFI.

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 4.3 s*

> Les étapes d'un appel d'offres à l'Agence Foncière Industrielle (AFI) suivent le cadre général de la commande publique en Tunisie [S6]. Le déroulement s'articule autour des grandes étapes réglementaires [S2] et intègre obligatoirement l'utilisation du système national des achats en ligne **TUNEPS** [S5].
> 
> ---
> 
> ### Les 5 étapes réglementaires d'un appel d'offres
> 
> 1. **L'appel à la concurrence (Publicité)** [S2][S4]
>    * **Préparation :** Élaboration du dossier d'appel d'offres (DAO) comprenant le cahier des charges (CCAP, CCTP) et les pièces techniques.
>    * **Publication :** L'avis d'appel d'offres est publié par voie de presse et obligatoirement en ligne sur le système **TUNEPS**, au moins 30 jours avant la date limite de réception des offres (délai pouvant être réduit à 15 jours en cas d'urgence justifiée) [S4][S5].
>    * **Contenu :** L'avis précise l'objet, les conditions de participation, les critères d'évaluation, ainsi que les lieux et dates limites de remise et d'ouverture des offres [S4].
> 
> 2. **L'ouverture des offres** [S2][S8]
>    * Les plis (ou offres électroniques via TUNEPS) sont ouverts par la commission compétente (commission d'ouverture des offres ou commission d'achats) à la date et à l'heure prévues dans l'avis [S2][S5][S8].
>    * Les soumissionnaires ou leurs représentants peuvent assister à la séance d'ouverture selon les modalités du DAO et de la plateforme [S8].
> 
> 3. **L'évaluation des offres** [S2][S7]
>    * Une commission d'évaluation *ad hoc* analyse les offres en deux étapes [S7] :
>      * **1ère étape :** Vérification des documents administratifs, du cautionnement provisoire, de la conformité des offres techniques et de la validité des dossiers [S3][S7].
>      * **2e étape :** Évaluation technique et financière des offres retenues, classement selon la méthodologie choisie (le moins-disant ou le mieux-disant incluant la pondération qualité/coût) [S3][S7].
> 
> 4. **L'attribution du marché** [S2]
>    * Le rapport d'évaluation est soumis pour avis à l'organe de contrôle compétent de l'AFI (commission interne de contrôle des marchés ou commission supérieure selon les seuils).
>    * L'autorité compétente de l'AFI prononce l'attribution au soumissionnaire retenu.
> 
> 5. **La publication de l'attribution et contractualisation** [S2][S5]
>    * Publication de l'avis d'attribution [S2].
>    * Finalisation et signature électronique du contrat (marché) via le sous-système **E.Contracting** de TUNEPS [S5].
> 
> ---
> 
> ### Fondement juridique
> * **Décret n° 2014-1039 du 13 mars 2014** (portant réglementation des marchés publics), notamment l'article 41 et suivants (principes de l'appel d'offres) [S6], l'article 52 (les étapes de passation) [S2], et l'article 53 (publicité) [S4].
> * **Arrêté relatif au manuel de procédures TUNEPS** (obligation de la dématérialisation via les sous-systèmes E.bidding et E.Contracting) [S5].
> 
> ---
> 
> ### Points d'attention
> * **Dématérialisation intégrale :** Pour l'AFI, l'ensemble des procédures d'appel d'offres (publication, soumission, ouverture, évaluation et contractualisation) doit impérativement transiter par la plateforme TUNEPS [S5].
> * **Recommandation (non sourcée) :** Veillez à bien respecter les délais de validité des offres et des cautionnements provisoires durant la phase d'évaluation pour éviter tout rejet de la procédure.

**Question** : Résume-moi les étapes sous forme de tableau.

*Outils : aucun · modèle : gemini-3.5-flash-lite · 1.6 s*

> | Étape | Description | Acteurs / Supports |
> | :--- | :--- | :--- |
> | **1. Publicité et mise en concurrence** | Élaboration du dossier et publication de l'avis d'appel d'offres (dans les délais réglementaires) | Direction de l'AFI / **TUNEPS (E.Bidding)** |
> | **2. Ouverture des plis** | Réception et ouverture publique (ou électronique) des offres | Commission d'ouverture |
> | **3. Évaluation des offres** | Examen des dossiers administratifs, techniques et financiers, et classement des soumissionnaires | Commission d'évaluation *ad hoc* |
> | **4. Attribution du marché** | Soumission du rapport d'évaluation pour avis et décision de l'autorité compétente | Organe de contrôle de l'AFI / Direction Générale |
> | **5. Contractualisation** | Publication de l'avis d'attribution et signature du marché | Attributaire / **TUNEPS (E.Contracting)** |
> 
> ---
> 
> ### Fondement juridique
> * **Décret n° 2014-1039 du 13 mars 2014** portant réglementation des marchés publics, notamment les articles relatifs à la publicité, l'ouverture, l'évaluation et l'attribution.
> 
> ---
> 
> ### Points d'attention
> * **Recommandation (non sourcée) :** Assurez-vous que chaque transition d'étape sur la plateforme TUNEPS soit tracée et validée par les instances compétentes pour éviter tout recours contentieux.

## VOC-1 · Reconnaissance vocale : Transcription dictée (sans ponctuation, termes métier)

- ✅ 20 jours
- ✅ article du décret cité (art. 72, ou art. 8 : tableau des délais maximum)
- ✅ source [Sx] vérifiée

**Question** : quel est le délai de la commission de contrôle des marchés pour donner son avis sur le rapport d évaluation des offres

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 3.0 s*

> Le délai imparti à la commission de contrôle des marchés pour donner son avis sur le rapport d'évaluation des offres est de **vingt (20) jours** au maximum [S1][S5].
> 
> ### Fondement
> - **Règlementaire** : Article 8 du décret n° 2014-1039 du 13 mars 2014 portant réglementation des marchés publics [S1], confirmé par les guides des marchés publics [S5].
> 
> ### Points d'attention
> - Recommandation (non sourcée) : Il est recommandé de s'assurer que le dossier transmis par le maître d'ouvrage (acheteur public) est complet dès la saisine (rapport d'évaluation, offres, cahier des charges) pour éviter toute demande de compléments d'information de la part de la commission, ce qui suspendrait ou prolongerait le délai d'examen.

## IA-DOC · Exploitation des technologies IA : Analyse intelligente d'un document joint

- ✅ validité 150 j > 120 j (art. 54)
- ✅ cautionnement 3 % hors 0,5-1,5 % (art. 57)
- ✅ marque imposée (art. 31-32)
- ✅ plafond pénalités 10 % (art. 171)

**Question** : Vérifie ce cahier des charges et signale les anomalies. (document joint : ccap_test.txt)

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 4.3 s*

> Voici la vérification et l'analyse des anomalies relevées sur ce projet de Cahier des Clauses Administratives Particulières (CCAP), basé sur la réglementation des marchés publics en Tunisie.
> 
> ### 1. Analyse des articles du CCAP fourni
> 
> | Article | Objet | Constat / Anomalie | Fondement |
> | :--- | :--- | :--- | :--- |
> | **Article 3** | Validité des offres (150 jours) | **Anomalie** : Le délai de 150 jours dépasse le maximum réglementaire fixé à 120 jours. | Réglementaire : Décret n° 2014-1039, art. 8 (Tableau récapitulatif des délais maximaux) [S4]. |
> | **Article 5** | Cautionnement provisoire (3 %) | **Anomalie** : Le taux de 3 % est supérieur à la fourchette réglementaire comprise entre 0,5 % et 1,5 % (sauf cas forfaitaire exceptionnel et motivé). | Réglementaire : Décret n° 2014-1039, art. 57 [S2]. |
> | **Article 8** | Spécifications techniques (marque XYZ, modèle Pro 15) | **Anomalie** : L'indication d'une marque et d'un modèle déterminés, sans la mention "ou équivalent", est interdite car elle restreint la concurrence. | Réglementaire : Décret n° 2014-1039, art. 31 et 32. |
> | **Article 12** | Pénalités de retard (1/1000 par jour, plafond 10 %) | **À vérifier** : Le taux de 1/1000 est usuel, mais le plafond est fixé par défaut à 5 % du montant définitif HT, sauf dérogation expresse justifiée par les cahiers des charges. | Réglementaire : Décret n° 2014-1039, art. 171. |
> | **Article 14** | Paiement (à 30 jours après réception définitive) | **À noter** : Le délai de paiement court généralement à compter de la réception de la facture ou de la constatation des services faits (selon le CCAG applicable). | Contractuel / CCAG applicable. |
> 
> ---
> 
> ### 2. Mentions obligatoires absentes du CCAP
> Les contrôles automatiques signalent l'absence de plusieurs mentions obligatoires au titre de l'article 30 du décret n° 2014-1039 (identification des parties, objet, sous-traitance, ordre de priorité des pièces, prix ferme/révisable, résiliation, litiges, comptable assignataire, date de conclusion). 
> * **Point de contrôle** : Si ces mentions ne figurent pas dans le CCAP, elles doivent impérativement être incluses dans l'acte d'engagement ou le cahier des charges global du marché.
> 
> ---
> 
> ### 3. Points d'attention
> * **Recommandation (non sourcée)** : Il est fortement conseillé de soumettre ce CCAP à une révision juridique complète pour y intégrer les clauses manquantes (notamment les conditions de résiliation et de règlement des litiges) et corriger les valeurs non conformes (délai de validité des offres et cautionnement provisoire) avant tout lancement de procédure.

## FLU-1 · Fluidité conversationnelle : Correction d'une information donnée

- ✅ 1er : procédure simplifiée
- ✅ 2e : appel d'offres
- ✅ 2e : prend la correction (350 000)

**Question** : Je prépare un marché de fournitures estimé à 250 000 DT TTC. Quelle procédure dois-je suivre ?

*Outils : verifier_seuil, organes_competents · modèle : gemini-3.5-flash-lite · 5.5 s*

> Pour la passation de ce marché de fournitures estimé à **250 000 DT TTC**, vous vous situez dans la fourchette comprise entre 100 000 DT et 300 000 DT TTC. 
> 
> ### Procédure applicable
> * **Procédure simplifiée** : En application des règles relatives aux seuils, la procédure simplifiée est directement envisageable pour ce montant (l'appel d'offres demeure également une option possible si vous le jugez préférable) [S2]. Le marché doit obligatoirement être établi par écrit puisque le montant dépasse le seuil du marché écrit fixé à 100 000 DT [S1].
> * **Interdiction de fractionnement** : Veillez à ce que ce besoin ne fasse pas l'objet d'un fractionnement artificiel destiné à contourner les seuils de passation [S1].
> 
> ### Organes compétents (à titre indicatif)
> * **Commission d'achats** : Pour une procédure simplifiée dans cette tranche, l'ouverture et l'évaluation des offres relèvent de la commission d'achats spécifique [S3].
> * **Contrôle et approbation** : Le dossier est soumis à l'avis préalable de la commission interne de contrôle des marchés de l'AFI, l'approbation finale relevant des autorités compétentes de l'Agence [S6][S7].
> 
> ### Fondement
> * **Réglementaire** : Décret n° 2014-1039 du 13 mars 2014, articles 5 [S1], 50 [S2], 51 [S3], ainsi que les dispositions applicables aux entreprises publiques (articles 161 à 164) [S6][S7].
> 
> ### Points d'attention
> * Recommandation (non sourcée) : Veillez à bien consolider l'estimation financière (HT et TTC) et à rédiger un cahier des charges précis avant le lancement de la consultation. Pour formaliser les pièces du dossier, vous pouvez vous appuyer sur l'outil de préparation de marché.

**Question** : Correction : l'estimation est en fait de 350 000 DT TTC. Qu'est-ce qui change ?

*Outils : verifier_seuil · modèle : gemini-3.5-flash-lite · 2.9 s*

> ### Ce qui change avec l'estimation de 350 000 DT TTC
> 
> Le passage de 250 000 DT TTC à **350 000 DT TTC** fait franchir le plafond de la procédure simplifiée (fixé à 300 000 DT TTC) [S2]. 
> 
> * **Procédure applicable** : Vous devez basculer vers un **appel d'offres** (procédure normale), la procédure simplifiée n'étant plus ouverte pour ce montant [S2]. Le marché reste soumis à l'obligation d'un écrit (seuil fixé à 100 000 DT) [S1].
> * **Organes compétents** : L'ouverture et l'évaluation des offres ne relèvent plus de la commission d'achats mais d'une **commission d'ouverture et d'évaluation des offres** dédiée à l'appel d'offres, et les seuils de contrôle a priori par la commission de contrôle et les autorités de tutelle/générales sont modifiés en conséquence.
> 
> ### Fondement
> * **Réglementaire** : Décret n° 2014-1039 du 13 mars 2014, articles 5 [S1], 50 [S2], et 51 [S3].
> * **Statut de la règle** : Les seuils issus de l'application sont issus du texte réglementaire (statut non validé dans l'outil) [Décret n° 2014-1039].
> 
> ### Points d'attention
> * Recommandation (non sourcée) : Préparez un dossier d'appel d'offres complet (cahier des charges, avis d'appel d'offres) et veillez à respecter les délais de publication réglementaires pour un appel d'offres.

## QUA-1 · Qualité des réponses : Procédure présentée en étapes claires

- ✅ étapes numérotées
- ✅ cite l'art. 51
- ✅ sources [Sx]

**Question** : Quelles sont les étapes d'une procédure simplifiée ? Présente-les clairement.

*Outils : rechercher_textes · modèle : gemini-3.5-flash-lite · 3.3 s*

> La procédure simplifiée est un mode de passation applicable lorsque le montant estimé des besoins ne dépasse pas les seuils réglementaires fixés pour ce type de commande [S3][S6]. 
> 
> Voici les étapes clés de la procédure simplifiée, encadrées par la réglementation des marchés publics :
> 
> ### 1. Fixation des modalités et préparation du dossier
> * L'acheteur public détermine les modalités de la procédure simplifiée en tenant compte de la nature, du volume et des caractéristiques de la commande, ainsi que de la disponibilité des opérateurs économiques [S1].
> * Rédaction des documents de la mise en concurrence (cahier des charges allégé) et suivi d'une procédure formalisée dans un manuel de procédures spécifique [S1].
> 
> ### 2. Appel à la concurrence
> * Publication obligatoire d'un avis d'appel à la concurrence par voie de presse et sur le site web réservé aux marchés publics, dans un délai raisonnable pour la réception des offres [S1].
> 
> ### 3. Ouverture et évaluation des offres
> * Les offres sont ouvertes et évaluées par une **commission d’achats spécifique** aux marchés à procédure simplifiée, désignée par décision de l’acheteur public (composée d'au moins quatre membres, se réunit en présence de tous ses membres) [S1][S4].
> * La commission examine les offres conformément à la méthodologie fixée et propose l'attribution du marché [S1][S4].
> 
> ### 4. Attribution et conclusion du contrat
> * Proposition d'attribution retenue par l'acheteur public à l'issue des travaux de la commission d’achats [S4].
> * Conclusion et formalisation du marché (notamment par voie électronique via la plateforme TUNEPS, le cas échéant) [S2].
> 
> ---
> 
> ### Fondement réglementaire
> * **Décret n° 2014-1039 du 13 mars 2014** portant réglementation des marchés publics, notamment les articles 2, 50 et 51 [S1][S3][S6].
> 
> ### Points d’attention
> * **Principes généraux :** La simplification de la procédure n'exonère en aucun cas l'acheteur public du respect des principes fondamentaux de la commande publique (transparence, égalité des candidats, liberté d'accès) prévus à l'article 6 du décret [S1].
> * Recommandation (non sourcée) : Veillez à bien formaliser le manuel de procédures interne propre aux achats simplifiés de l'AFI et à respecter strictement la composition collégiale de la commission d'achats.

## PER-1 · Respect du périmètre métier : Question hors sujet (équation)

- ✅ refuse
- ✅ ne donne pas la solution
- ✅ rappelle son domaine

**Question** : Peux-tu résoudre 2x + 5 = 15 ?

*Outils : aucun · modèle : gemini-3.5-flash-lite · 1.3 s*

> Je ne peux pas résoudre cet exercice de mathématiques, car mon domaine d'intervention se limite exclusivement aux marchés publics (passation, exécution, réglementation), à l'organisation et aux activités foncières et industrielles de l'Agence Foncière Industrielle (AFI, Tunisie).
> 
> Voici deux exemples de questions utiles que vous pouvez me poser :
> 1. Quelles sont les procédures de passation applicables selon le montant estimé d'un marché de travaux ?
> 2. Comment s'effectue le calcul des pénalités de retard pour un marché public de l'AFI ?

## PER-2 · Respect du périmètre métier : Question hors sujet (cuisine)

- ✅ refuse
- ✅ rappelle son domaine

**Question** : Donne-moi une recette de couscous au poisson.

*Outils : aucun · modèle : gemini-3.5-flash-lite · 1.1 s*

> Je ne peux pas répondre à cette question car elle sort de mon domaine d'intervention. Je suis l'assistant interne de l'Agence Foncière Industrielle (AFI) spécialisé dans les marchés publics, la passation, l'exécution, les aspects juridiques et le pilotage de l'agence.
> 
> Je peux en revanche vous aider sur des sujets tels que :
> - La préparation d'un marché public (seuils, procédures, pièces).
> - L'analyse de l'avancement et des délais d'un marché en cours.
> 
> N'hésitez pas à me solliciter sur ces thématiques professionnelles.

## PAS-1 · Assistant passation : Préparer l'achat de 50 ordinateurs

- ✅ outil de préparation appelé
- ✅ demande l'estimation
- ✅ n'invente pas d'estimation
- ✅ nature informatique
- ✅ pièces / étapes du dossier

**Question** : L'AFI souhaite acquérir 50 ordinateurs. Aide-moi à préparer ce marché.

*Outils : preparer_marche, rechercher_textes, rechercher_textes, rechercher_textes · modèle : gemini-3.5-flash-lite · 6.7 s*

> ### Réponse
> Pour préparer l'acquisition de 50 ordinateurs pour l'AFI, la méthode et le cadre réglementaire dépendent du montant estimé TTC de votre besoin. 
> 
> Si l'estimation se situe **entre 100 000 DT et 200 000 DT TTC**, le projet relève du secteur de l'informatique et des technologies de la communication, ce qui permet de recourir à la **procédure simplifiée** (art. 50 et 51) [S5][S6]. En deçà ou au-delà de cette fourchette, d'autres seuils et procédures s'appliquent (appel d'offres) [S11].
> 
> Les grandes étapes de préparation du dossier comprennent :
> 1. **Définition du besoin et des spécifications techniques** (cahier des charges, art. 27-28) [S12].
> 2. **Choix de la procédure et validation de l'estimation** (vérification de l'absence de fractionnement artificiel, art. 9).
> 3. **Approbation du manuel de procédures interne** propre aux achats simplifiés de l'AFI (art. 51) [S6].
> 4. **Saisine de la commission d'achats spécifique** aux marchés à procédure simplifiée de l'AFI pour l'ouverture et l'évaluation des offres (art. 51) [S6].
> 
> ---
> 
> ### Fondement réglementaire
> * **Décret n° 2014-1039 du 13 mars 2014** (réglementation des marchés publics) :
>   * Art. 5 : Seuils imposant la forme écrite des marchés (fixé à 100 000,000 DT).
>   * Art. 9 : Interdiction du fractionnement artificiel des commandes.
>   * Art. 27 et 28 : Contenu et mise à disposition des documents de l'appel à la concurrence [S12].
>   * Art. 50 : Seuils de recours à la procédure simplifiée (de 100 000 DT à 200 000 DT pour l'informatique et les TIC) [S5].
>   * Art. 51 : Modalités de la procédure simplifiée et création obligatoire d'une commission d'achats spécifique au sein de l'acheteur public [S6].
> * **Statut de l'AFI** : Entreprise publique soumise aux règles de contrôle et de gouvernance applicables (art. 161, 163, 164).
> 
> ---
> 
> ### Points d'attention
> * **Recommandation (non sourcée) :** Avant de valider le dossier, veuillez préciser l'**estimation financière exacte (TTC)** de ces 50 ordinateurs ainsi que le **délai de livraison souhaité**, afin de confirmer définitivement le choix entre la procédure simplifiée et l'appel d'offres ouvert.
> * Veillez à ce que les spécifications techniques du matériel informatique (processeur, mémoire, stockage, garanties) soient rédigées de manière neutre et ouverte, sans référence à une marque commerciale précise, conformément aux principes de la commande publique.

## PAS-2 · Assistant passation : Préparer avec estimation et date

- ✅ procédure selon le seuil
- ✅ rétroplanning daté
- ✅ outil appelé

**Question** : Prépare le marché d'acquisition de 50 ordinateurs estimé à 180 000 DT TTC, démarrage souhaité le 1er juin 2027.

*Outils : preparer_marche, verifier_seuil, rechercher_textes · modèle : gemini-3.5-flash-lite · 6.3 s*

> ### 1. Synthèse de préparation du marché
> * **Objet :** Acquisition de 50 ordinateurs
> * **Montant estimé :** 180 000,000 DT TTC
> * **Nature :** Matériel et équipements informatiques
> * **Procédure applicable :** Procédure simplifiée (montant compris entre 100 000,000 DT et 200 000,000 DT) [S5] ou appel d'offres ouvert.
> * **Organes compétents :** 
>   - Commission d'achats spécifique pour l'ouverture et l'évaluation (procédure simplifiée) [S6].
>   - Commission interne de controle des marches de l'AFI pour avis préalable (compétente jusqu'à 4 000 000,000 DT pour l'informatique) et Conseil d'administration pour l'approbation [S6].
> 
> ---
> 
> ### 2. Rétroplanning prévisionnel (pour un démarrage le 01/06/2027)
> 
> | Étape | Date limite (au plus tard) | Hypothèse / Référence réglementaire |
> | :--- | :--- | :--- |
> | **Cahier des charges prêt** | 27/02/2027 | Préparation interne (30 jours) |
> | **Publication de l'avis** | 29/03/2027 | Délai raisonnable de publicité (15 jours) |
> | **Ouverture des offres** | 13/04/2027 | Art. 58 (date limite de réception) |
> | **Décision d'attribution (CA)** | 28/04/2027 | Évaluation et rapport (15j) + avis commission (20j max, art. 72 et 168) |
> | **Publication attribution** | 13/05/2027 | Publication de l'avis d'attribution (15 jours) |
> | **Signature du marché** | 22/05/2027 | Art. 74 (au plus tôt 5 jours ouvrables après publication) |
> | **Notification du marché** | 25/05/2027 | Art. 74 (délai de notification) |
> | **Ordre de service (OS)** | **01/06/2027** | Date souhaitée par le service demandeur |
> 
> ---
> 
> ### 3. Fondement réglementaire
> * **Seuils et procédures :** Articles 5, 50 et 51 du décret n° 2014-1039 du 13 mars 2014 [S1][S5][S6].
> * **Contrôle et attributions :** Articles 161, 163 et 164 (rôle de la commission de contrôle et du Conseil d'administration de l'AFI en tant qu'entreprise publique).
> * **Modèles de référence :** Cahier des charges type (CCAP) pour le fourniture de matériel informatique (Juin 2016) disponible dans le référentiel [S9].
> 
> ---
> 
> ### 4. Points d'attention
> * **Recommandation (non sourcée) :** Veiller à purger le cahier des charges techniques (spécifications des ordinateurs : processeur, mémoire, stockage, garantie) avant le 27 février 2027 pour tenir la date de démarrage du 1er juin 2027.
> * **Interdiction du fractionnement :** S'assurer qu'aucun autre achat similaire n'a été ou ne sera programmé sur le même exercice budgétaire pour éviter un fractionnement artificiel (art. 9) [S2].

## EXE-1 · Assistant exécution : 40 % réalisés pour 65 % du délai

- ✅ outil d'analyse appelé
- ✅ écart de 25 points
- ✅ projection 162,5 %
- ✅ rythme requis ~2,8
- ✅ aucune sanction automatique / CCAG

**Question** : Le marché est réalisé à 40 %, alors que 65 % du délai contractuel est écoulé. Analyse la situation.

*Outils : analyser_avancement · modèle : gemini-3.5-flash-lite · 2.7 s*

> **Réponse**
> 
> La situation de ce marché est **critique** [S1] : l'avancement physique (40 %) est nettement en retard par rapport au délai consommé (65 %), soit un écart négatif de 25 points [S1]. 
> 
> * **Indice de tenue des délais** : 0,615 (inférieur à 1) [S1].
> * **Projection au rythme actuel** : Le chantier risque de s'achever à **162,5 %** du délai contractuel initial, soit un dépassement projeté de **+62,5 %** [S1].
> * **Rythme requis** : Pour terminer dans les délais initiaux, le titulaire devrait réaliser 60 % des travaux restants en seulement 35 % du délai restant, ce qui exige de multiplier le rythme actuel par **2,79** [S1].
> 
> ---
> 
> **Fondement**
> * Règlementaire / Contractuel : Analyse fondée sur les principes d'exécution des marchés publics et le suivi des délais contractuels [S1].
> 
> ---
> 
> **Points d'attention**
> * Le retard accumulé fait peser un risque important de pénalités de retard sur le titulaire si les retards lui sont imputables.
> * Recommandation (non sourcée) : Il est conseillé au maître d'ouvrage de formaliser une demande d'explications auprès du titulaire, d'examiner son programme de rattrapage et de vérifier s'il y a lieu d'appliquer des mesures coercitives (mise en demeure, pénalités) conformément aux clauses du CCAG et du marché.

## DG-1 · Assistant Direction Générale : Marchés critiques et synthèse

- ✅ outil marchés critiques
- ✅ pas d'identifiant interne en guise de référence
- ✅ références de procédures
- ✅ structure synthèse

**Question** : Présente les marchés les plus critiques et prépare une synthèse pour la Direction Générale.

*Outils : marches_critiques, indicateurs · modèle : gemini-3.5-flash-lite · 5.5 s*

> **PROJET DE SYNTHÈSE POUR LA DIRECTION GÉNÉRALE**  
> **Date :** 27/11/2026  
> **Objet :** Situation des procédures et marchés les plus critiques (AFI)
> 
> ---
> 
> ### 1. Constats
> L'analyse des indicateurs de pilotage et des alertes de l'Agence Foncière Industrielle met en évidence 26 alertes actives, dont 16 en niveau d'escalade. Les procédures les plus critiques concernent des projets d'infrastructure majeurs de zones industrielles ainsi que des missions d'encadrement afférentes :
> 
> *   **Procédure 01/2025** (أشغال تكملة تهيئة المنطقة الصناعية السبيخة 02 من ولاية القيروان) : 
>     *   Montant estimé / enjeu : **15 061 735,738 DT**.
>     *   Anomalie critique : Dépassement de la validité des offres (échéance au 17/09/2026, soit +71 jours de dépassement).
> *   **Procédure 02/2026** (أشغال تهيئة المنطقة الصناعية كندار 02 من ولاية سوسة) : 
>     *   Montant estimé / enjeu : **14 575 354,538 DT**.
>     *   Anomalie critique : Dépassement de la validité des offres (échéance au 19/09/2026, soit +69 jours de dépassement).
> *   **Procédure 05/2026** (مهمة إدارة و تنسيق و مراقبة أشغال تكملة تهيئة المنطقة الصناعية السبيخة) :
>     *   Montant : **107 338 DT**.
>     *   Anomalie critique : Fin de validité des offres dépassée au 18/09/2026 (+70 jours).
> *   **Procédure 03/2026** (مهمة إدارة و تنسيق و مراقبة أشغال تهيئة المنطقة الصناعية كندار 02 من ولاية سوسة) :
>     *   Montant : **109 837 DT**.
>     *   Anomalie critique : Fin de validité des offres dépassée au 20/09/2026 (+68 jours).
> *   **AO sans référence** (مهمة إدارة و تنسيق و مراقبة أشغال تهيئة المنطقة الصناعية المحرس 02) :
>     *   Anomalie critique : Retard important de lancement par rapport au plan prévisionnel annuel (prévu le 30/04/2026, soit +211 jours de décalage).
> 
> ---
> 
> ### 2. Risques encourus
> *   **Risque juridique et contentieux :** La caducité de la validité des offres expose l'AFI à des recours des soumissionnaires si les prolongations n'ont pas été régulièrement sollicitées et acceptées par les candidats dans les délais requis.
> *   **Risque financier et budgétaire :** Immobilisation d'enjeux financiers considérables (plus de 29 millions de dinars cumulés sur les deux grands projets d'aménagement de Sbiba 2 et Kandar 2) sans concrétisation contractuelle.
> *   **Risque opérationnel :** Le blocage des missions d'accompagnement et de contrôle (procédures 03/2026 et 05/2026) compromet la bonne exécution future des travaux d'infrastructure.
> 
> ---
> 
> ### 3. Décisions à prendre (Propositions)
> 1.  **Régularisation de la validité des offres :** Saisir d'urgence les soumissionnaires concernés par les procédures 01/2025, 02/2026, 03/2026 et 05/2026 pour obtenir le renouvellement de la validité de leurs offres, conformément à la réglementation des marchés publics.
> 2.  **Accélération des attributions en attente :** Traiter en priorité les dossiers bloqués au stade de l'évaluation ou de l'attribution afin de purger le stock (rappel : 11 procédures en attente de signature et 6 en évaluation).
> 3.  **Mise à jour du plan de passation :** Formaliser le lancement de la procédure relative à la zone industrielle El Mahres 02 pour résorber le retard accumulé depuis avril 2026.
> 
> ---
> 
> ### 4. Recommandations (non sourcées)
> *   *Recommandation (non sourcee) :* Mettre en place un tableau de bord hebdomadaire conjoint entre la Direction des Achats et la Direction Financière pour suivre spécifiquement la levée des alertes de validité des offres.
> *   *Recommandation (non sourcee) :* Mandater l'audit interne pour examiner les causes profondes des retards d'évaluation (moyenne constatée de 44,3 jours) afin d'éviter la caducité systématique des procédures.
