# Connecteurs : étude et documentation

Livrables T8.3, T8.4, TEC-02, TEC-03 et LIV-06 du plan. État au 27/11/2026.

## 1. Constat

| Système | Interface disponible | Autorisation | Solution retenue |
|---|---|---|---|
| TUNEPS (achats publics en ligne) | Aucune API publique documentée trouvée | Aucune | Import de l'export téléchargé par un agent habilité, puis propositions validées par une personne |
| Portail national marchespublics.gov.tn | Pages publiques | Robots.txt respecté | Veille automatique chaque jour ouvrable (module Veille), documents officiels seulement |
| Système financier de l'AFI | Inconnue | Aucune | Import d'un export Excel ou CSV (page Rapprochement financier) |
| Base des marchés et espaces documentaires de l'AFI | Inconnue | Aucune | API JSON en lecture seule fournie par l'application ; dépôt de documents par l'interface |

Aucun connecteur n'écrit dans un système externe. Aucune donnée reçue n'est appliquée sans validation humaine.

## 2. TUNEPS en lecture seule

1. Un agent habilité télécharge depuis TUNEPS la liste des consultations de l'AFI (Excel ou CSV).
2. Page **Connecteurs**, bloc TUNEPS : déposer le fichier (rôle service des marchés ou administrateur).
3. Les colonnes sont reconnues en français et en arabe : référence (ex. `16/2026`), objet, date de publication, date limite, date d'ouverture.
4. Pour chaque procédure retrouvée par sa référence, chaque date différente devient une **proposition** (valeur actuelle, valeur proposée, source).
5. Le service des marchés accepte ou rejette chaque proposition ; l'acceptation modifie la procédure et est journalisée.

Pour un accès direct ultérieur, il faudra demander à l'unité d'achat public en ligne (art. 77 du décret 2014-1039) un accès technique en lecture seule, puis l'autorisation de l'AFI. Le connecteur actuel (module `app/afi/connecteurs.py`) pourra alors être alimenté automatiquement par la même voie de propositions.

## 3. API en lecture seule pour les outils de l'AFI

| Point d'accès | Contenu |
|---|---|
| `GET /api/v1/procedures` | Procédures : référence, objet, nature, type, estimation, dates clés, statut calculé, lots (titulaire, montant, signature) |
| `GET /api/v1/alertes` | Alertes en cours : règle, source, article, statut de validation, départ, échéance, état, responsable |
| `GET /api/v1/marches` | Marchés : référence, titulaire, montants, délai, dates, fin contractuelle et retard calculés |

- **Authentification** : en-tête `X-API-Jeton: <jeton>` (ou `Authorization: Bearer <jeton>`). Le jeton est créé par l'administrateur technique (page Connecteurs), affiché une seule fois ; seule son empreinte SHA-256 est conservée.
- **Confidentialité** : les offres, les notes techniques et les pièces jointes ne sont jamais exposées.
- **Exemple** (PowerShell) : `Invoke-RestMethod http://serveur:8000/api/v1/alertes -Headers @{"X-API-Jeton"="..."}`

## 4. Rapprochement financier

Page **Rapprochement financier** : export du système financier avec au moins la référence du marché, et si possible le montant engagé, le montant payé, le libellé et la date. Écarts listés : marché absent de l'export, ligne financière sans marché, montant engagé différent du montant TTC, paiements différents des décomptes payés, payé supérieur au montant du marché.

## 5. Suite à donner par l'AFI

1. Désigner l'interlocuteur technique de chaque système (finance, gestion documentaire, base des marchés).
2. Demander l'accès en lecture seule à TUNEPS.
3. Fournir un export type du système financier pour figer le format.
4. Héberger l'application sur un serveur interne derrière HTTPS avant d'ouvrir l'API à d'autres outils.
