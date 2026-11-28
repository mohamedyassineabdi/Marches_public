"""Lance l'application : python -I lancer.py [--reseau] [--port 8000] [--reindexer] [--reimporter] [--env test]

--reseau     ecoute sur toutes les interfaces (acces depuis d'autres postes du reseau interne)
--reindexer  reconstruit l'index documentaire (apres une nouvelle reconnaissance de caracteres)
--reimporter reimporte les fichiers Excel du dossier du projet
--env NOM    environnement separe (test, formation) : base %LOCALAPPDATA%\afi-agent\donnees_NOM, port 8001 par
             defaut, bandeau visible. Creer d'abord la base anonymisee : python -I outils/anonymiser.py NOM
"""
import os
import pathlib
import sys
import threading

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
if "--env" in sys.argv:
    _env = sys.argv[sys.argv.index("--env") + 1]
    if _env not in ("test", "formation"):
        sys.exit("--env : test ou formation")
    os.environ["AFI_ENV"] = _env
    os.environ["AFI_DONNEES"] = str(pathlib.Path(os.environ.get("LOCALAPPDATA", ".")) / "afi-agent" / ("donnees_" + _env))

import uvicorn  # noqa: E402

from afi import config, db, import_excel, installation, referentiel, web  # noqa: E402


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    installation.initialiser()
    if "--reimporter" in args or not db.valeur("SELECT COUNT(*) FROM procedures"):
        print("Import des fichiers Excel...", flush=True)
        print(import_excel.tout_importer("installation"))
    if "--reindexer" in args or not db.valeur("SELECT COUNT(*) FROM passages"):
        print("Indexation du referentiel documentaire...", flush=True)
        referentiel.indexer()
    port = int(args[args.index("--port") + 1]) if "--port" in args else (8001 if config.ENV != "production" else 8000)
    hote = "0.0.0.0" if "--reseau" in args else "127.0.0.1"
    if config.ENV == "production":
        threading.Thread(target=web.taches_de_fond, daemon=True).start()  # pas de courriels ni de veille en test
    print("Donnees : %s" % config.DONNEES)
    print("Application disponible sur http://%s:%d" % ("localhost" if hote == "127.0.0.1" else "<adresse-du-poste>", port), flush=True)
    uvicorn.run(web.creer_app(), host=hote, port=port, log_level="warning")


if __name__ == "__main__":
    main(sys.argv[1:])
