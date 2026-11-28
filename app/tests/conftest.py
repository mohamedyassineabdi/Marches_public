"""Preparation commune des tests : base temporaire, import des fichiers Excel, index, comptes de test."""
import os
import pathlib
import sys
import tempfile

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
os.environ["AFI_DONNEES"] = tempfile.mkdtemp(prefix="afi_test_")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from afi import auth, db, import_excel, installation, referentiel, web  # noqa: E402


@pytest.fixture(scope="session")
def client():
    installation.initialiser(lambda *a: None)
    db.executer("INSERT OR REPLACE INTO parametres(cle, valeur, libelle) VALUES ('date_du_jour', '2026-11-27', '')")
    import_excel.tout_importer("test")
    referentiel.indexer(lambda *a: None)
    for login, role in [("juriste", "juridique"), ("marches", "marches"), ("lecteur", "lecteur"), ("tech", "technique")]:
        auth.creer_utilisateur(login, login, role, "motdepasse-test")
    c = TestClient(web.creer_app())
    return c


def connecter(c, login):
    c.cookies.clear()
    r = c.post("/login", data={"login": login, "mot_de_passe": "motdepasse-test"}, follow_redirects=False)
    assert r.status_code == 303, r.text[:300]
    return c


