# Installation sur un serveur de l'AFI

Livrable T9.4. Procédure pour passer du poste actuel à un serveur Windows interne. Aucune étape n'a encore été exécutée : elles demandent un serveur et des droits d'administration de l'AFI.

## 1. Prérequis

- Windows Server, ou un poste Windows dédié et allumé en permanence.
- Python 3.11 ; Tesseract 5 (arabe et français) pour les scans déposés.
- Un serveur web de l'AFI pour le HTTPS (IIS avec ARR, ou Nginx), avec un certificat interne.
- Un compte de service sans droits d'administration.

## 2. Installation

```powershell
# 1. Copier le dossier du projet (sans le fichier .env) dans D:\afi-agent
# 2. Environnement Python
py -3.11 -m venv D:\afi-agent\venv
D:\afi-agent\venv\Scripts\python.exe -m pip install -r D:\afi-agent\app\requirements.txt
# 3. Emplacement des données (hors dossier synchronisé)
setx AFI_DONNEES "D:\afi-donnees" /M
setx AFI_CLE_PIECES "E:\cles\cle_pieces.key" /M     # support distinct des données si possible
# 4. Fichier D:\afi-agent\.env : GEMINI_API_KEY=... et SMTP_MOT_DE_PASSE=...
#    Droits NTFS : lecture pour le compte de service uniquement.
# 5. Reprise des données du poste : arrêter l'application sur le poste, copier afi.db, le dossier pieces et la clé
# 6. Démarrage automatique
powershell -ExecutionPolicy Bypass -File D:\afi-agent\outils\installer_tache.ps1 -Dossier D:\afi-agent -Compte "AFI\svc-marches"
```

## 3. HTTPS

L'application écoute en local (`127.0.0.1:8000`). Le serveur web de l'AFI la publie en HTTPS : proxy inverse vers `http://127.0.0.1:8000`, en transmettant l'en-tête `Host`. Ne pas utiliser `--reseau` en production.

## 4. Vérifications après installation

1. `D:\afi-agent\venv\Scripts\python.exe -m pytest D:\afi-agent\app\tests -q` : tous les tests passent.
2. Se connecter en HTTPS depuis un poste utilisateur ; vérifier qu'une connexion en HTTP direct est impossible depuis le réseau.
3. Déposer une pièce, puis vérifier la présence de la clé à l'emplacement prévu et l'enregistrer dans le coffre de l'AFI.
4. Créer une sauvegarde (page Utilisateurs), puis tester une restauration sur l'environnement de test.
5. Configurer le serveur SMTP (page Alertes par courriel) et générer un récapitulatif d'essai.
6. `python -I outils\recette.py` : rapport de recette à jour.

## 5. Continuité

| Risque | Mesure |
|---|---|
| Panne du serveur | Sauvegarde quotidienne, à copier aussi sur un autre support (tâche de l'AFI) ; restauration documentée dans le guide |
| Perte de la clé des pièces | Copie dans le coffre de l'AFI dès le premier dépôt |
| Indisponibilité de Gemini | L'application reste utilisable sans l'assistant ; calculs et alertes sont locaux |
| Mise à jour des dépendances | `pip-audit` chaque mois ; tests avant toute mise à jour |
