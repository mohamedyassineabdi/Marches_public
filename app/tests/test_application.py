"""Tests de l'application : regles (bornes des seuils, delais, penalites), import, droits et toutes les pages.

Lancement : python -I -m pytest app/tests -q   (base temporaire, aucune donnee reelle modifiee)
"""
import datetime

import pytest  # noqa: E402

from afi import auth, calendrier as cal, db, import_excel, installation, moteur, referentiel, regles, web  # noqa: E402,F401
from conftest import connecter  # noqa: E402


# ------------------------------------------------------------------ regles

@pytest.mark.parametrize("nature,montant,attendu", [
    ("travaux", 199_999, "consultation"), ("travaux", 200_000, "simplifiee"), ("travaux", 500_000, "simplifiee"),
    ("travaux", 500_001, "appel_offres"),
    ("etudes", 49_999, "consultation"), ("etudes", 50_000, "simplifiee"), ("etudes", 100_000, "simplifiee"),
    ("etudes", 100_001, "appel_offres"),
    ("fournitures_services", 99_999, "consultation"), ("fournitures_services", 100_000, "simplifiee"),
    ("fournitures_services", 300_000, "simplifiee"), ("fournitures_services", 300_001, "appel_offres"),
    ("logiciels_services_info", 100_000, "simplifiee"), ("logiciels_services_info", 200_000, "simplifiee"),
    ("logiciels_services_info", 200_001, "appel_offres"), ("etudes_tic", 99_999, "consultation"),
])
def test_seuils_aux_bornes(client, nature, montant, attendu):
    assert regles.verifier_seuil(nature, montant)["procedure"] == attendu


def test_organes_distincts(client):
    noms = [o["organe"] for o in regles.organes("simplifiee", "travaux", 400_000)]
    assert noms[0].startswith("Commission d'achats spécifique")
    assert not any("ouverture" in n.lower() for n in noms)
    noms = [o["organe"] for o in regles.organes("appel_offres", "travaux", 12_000_000)]
    assert "Commission d'ouverture des offres" in noms and "Commission d'évaluation des offres" in noms
    assert any("supérieure" in n for n in noms)
    assert any("interne" in n for n in (o["organe"] for o in regles.organes("appel_offres", "etudes", 300_000)))
    assert any("supérieure" in n for n in (o["organe"] for o in regles.organes("appel_offres", "etudes", 300_001)))


def test_penalite_et_plafond(client):
    r = regles.penalite(1_000_000, 1000, 10)
    assert r["montant"] == 10_000
    r = regles.penalite(1_000_000, 1000, 100)
    assert r["montant"] == 50_000 and r["brut"] == 100_000
    r = regles.penalite(500_000, 400, 30, montant_final_ht=600_000)
    assert r["montant"] == 30_000  # 500000*30/400 = 37500 > plafond 5 % de 600000


def test_delais_calendaires_et_ouvrables(client):
    d, etapes = cal.decaler("2026-12-01", 20)
    assert d == datetime.date(2026, 12, 21)
    d, _ = cal.decaler("2026-12-11", 3, "ouvrables")  # vendredi -> lun 14, mar 15, mer 16
    assert d == datetime.date(2026, 12, 16)
    d, _ = cal.decaler("2026-12-16", 1, "ouvrables")  # 17/12 ferie -> vendredi 18
    assert d == datetime.date(2026, 12, 18)
    d, _ = cal.decaler("2026-11-20", 3, "ouvrables", "avant")
    assert d == datetime.date(2026, 11, 17)


def test_article_104_deux_delais(client):
    mid = db.inserer("marches", {"reference": "T-104", "objet": "test", "delai_jours": 100,
                                 "date_reception_definitive": "2026-01-10", "date_dossier_reglement_complet": "2026-05-01"})
    m = db.ligne("SELECT * FROM marches WHERE id=?", mid)
    ech = {e["code"]: e for e in moteur.echeances_marche(m)}
    assert ech["RD_SOUMISSION"]["echeance"] == datetime.date(2026, 4, 10)
    assert ech["RD_EXAMEN"]["echeance"] == datetime.date(2026, 5, 21)
    assert "Art. 104" in ech["RD_SOUMISSION"]["article"]


def test_fin_contractuelle_avec_arret_et_avenant(client):
    mid = db.inserer("marches", {"reference": "T-EXE", "objet": "test", "delai_jours": 100, "montant_ht": 1_000_000,
                                 "penalite_fraction": 1000})
    for t, d in [("commencement", "2026-01-01"), ("arret", "2026-02-01"), ("reprise", "2026-02-11")]:
        db.inserer("ordres_service", {"marche_id": mid, "type": t, "date": d})
    db.inserer("avenants", {"marche_id": mid, "numero": "1", "delai_supplementaire_jours": 15, "avis_requis": 1,
                            "avis": "favorable", "date_signature": "2026-03-01"})
    r = moteur.retard_execution(db.ligne("SELECT * FROM marches WHERE id=?", mid))
    assert r["fin"] == datetime.date(2026, 1, 1) + datetime.timedelta(days=125)


def test_delai_interne_inactif_sans_note(client):
    r = db.ligne("SELECT * FROM regles WHERE code='EVAL_RAPPORT'")
    assert r["actif"] == 0 and r["categorie"] == "interne"
    assert "legal" in r["commentaire"]


def test_avis_commission_attend_dossier_complet(client):
    p = db.ligne("SELECT * FROM procedures WHERE reference='01/2025'")
    e = next(x for x in moteur.echeances_procedure(p) if x["code"] == "AVIS_CONTROLE")
    assert "Completude" in e["note"]


# ------------------------------------------------------------------ import

def test_import(client):
    assert db.valeur("SELECT COUNT(*) FROM plan_lignes WHERE type='AO'") == 26
    assert db.valeur("SELECT SUM(estimation_kdt) FROM plan_lignes WHERE type='AO'") == 61206
    assert db.valeur("SELECT COUNT(*) FROM procedures") == 38
    p = db.ligne("SELECT * FROM procedures WHERE reference='04/2026'")
    assert db.valeur("SELECT COUNT(*) FROM lots WHERE procedure_id=?", p["id"]) == 10
    assert db.valeur("SELECT COUNT(*) FROM lots WHERE procedure_id=? AND infructueux=1", p["id"]) == 5
    assert db.valeur("SELECT COUNT(*) FROM anomalies WHERE message LIKE '%#NUM!%'") >= 19
    assert db.valeur("SELECT COUNT(*) FROM anomalies WHERE message LIKE '%feuille absente%'") >= 3
    assert db.ligne("SELECT * FROM procedures WHERE reference='03/2026'")["nature"] == "etudes"
    avant = db.valeur("SELECT COUNT(*) FROM procedures")
    import_excel.tout_importer("test")  # import repetable, sans doublon
    assert db.valeur("SELECT COUNT(*) FROM procedures") == avant


def test_recherche(client):
    r = referentiel.rechercher("article 104")
    assert r and r[0]["article"] == "104"
    assert any(x["article"] == "72" for x in referentiel.rechercher("délai avis commission de contrôle rapport d'évaluation"))


# ------------------------------------------------------------------ web et droits

def test_connexion_obligatoire(client):
    client.cookies.clear()
    assert client.get("/", follow_redirects=False).status_code == 303


PAGES = ["/", "/procedures", "/procedures?statut=evaluation", "/plan", "/alertes", "/echeancier", "/marches", "/outils",
         "/outils?nature=travaux&montant=400000&type_procedure=simplifiee&base=1000000&fraction=1000&jours=12&depart=2026-12-01&duree=15&unite=ouvrables",
         "/assistant", "/referentiel", "/referentiel?q=garantie", "/referentiel/jort_2014_022_fr?article=72", "/regles", "/notes",
         "/import", "/veille", "/onmp", "/onmp?q=TUNEPS", "/projets", "/compte", "/export/procedures.csv",
         "/procedures/nouvelle", "/marches/nouveau"]


@pytest.mark.parametrize("url", PAGES)
def test_pages(client, url):
    connecter(client, "marches")
    r = client.get(url)
    assert r.status_code == 200, (url, r.text[:500])


def test_fiches(client):
    connecter(client, "marches")
    for p in db.lignes("SELECT id FROM procedures"):
        assert client.get("/procedures/%d" % p["id"]).status_code == 200
    for m in db.lignes("SELECT id FROM marches"):
        assert client.get("/marches/%d" % m["id"]).status_code == 200
    pid = db.valeur("SELECT id FROM procedures WHERE reference='16/2026'")
    for k in ("fiche_suivi", "pv_ouverture", "prorogation_validite", "transmission_commission", "trame_rapport", "pieces_manquantes"):
        for lang in ("ar", "fr"):
            r = client.get("/documents/%s?procedure_id=%d&langue=%s" % (k, pid, lang))
            assert r.status_code == 200 and ("PROJET A VALIDER" in r.text or "مشروع للمصادقة" in r.text)


def test_droits(client):
    connecter(client, "lecteur")
    assert client.post("/procedures/1", data={"objet": "x"}).status_code == 403
    assert client.get("/journal").status_code == 403
    connecter(client, "marches")
    assert client.post("/regles/MANDATEMENT", data={"duree": "10"}).status_code == 403
    connecter(client, "tech")
    pid = db.valeur("SELECT id FROM procedures WHERE reference='16/2026'")
    assert "confidentiel" in client.get("/procedures/%d" % pid).text
    assert client.post("/procedures/%d/offres" % pid, data={"soumissionnaire": "X"}).status_code == 403


def test_critere_refuse_apres_date_limite(client):
    connecter(client, "marches")
    pid = db.valeur("SELECT id FROM procedures WHERE reference='01/2025'")
    avant = db.valeur("SELECT COUNT(*) FROM criteres WHERE procedure_id=?", pid)
    client.post("/procedures/%d/criteres" % pid, data={"libelle": "nouveau critere", "type": "note"})
    assert db.valeur("SELECT COUNT(*) FROM criteres WHERE procedure_id=?", pid) == avant


def test_activation_delai_interne_refusee_sans_note(client):
    connecter(client, "juriste")
    client.post("/regles/EVAL_RAPPORT", data={"actif": "1", "duree": "15", "unite": "ouvrables"})
    assert db.valeur("SELECT actif FROM regles WHERE code='EVAL_RAPPORT'") == 0
    client.post("/regles/MANDATEMENT", data={"duree": "30", "actif": "1", "valider": "1"})
    assert db.valeur("SELECT statut FROM regles WHERE code='MANDATEMENT'") == "validee"


def test_journal_immuable(client):
    db.journaliser("test", "essai")
    with pytest.raises(Exception):
        db.executer("DELETE FROM journal")
    connecter(client, "juriste")
    assert client.get("/journal").status_code == 200


def test_parcours_execution(client):
    connecter(client, "marches")
    pid = db.valeur("SELECT id FROM procedures WHERE reference='01/2025'")
    lot = db.valeur("SELECT id FROM lots WHERE procedure_id=?", pid)
    r = client.post("/procedures/%d/marche" % pid, data={"lot_id": lot}, follow_redirects=False)
    mid = int(r.headers["location"].split("/")[-1])
    client.post("/marches/%d/ordres_service" % mid, data={"type": "commencement", "date": "2026-10-01"})
    client.post("/marches/%d" % mid, data={"reference": "01/2025", "objet": "x", "delai_jours": "30", "montant_ht": "1000000",
                                          "penalite_fraction": "1000", "penalite_plafond_pct": "5"})
    page = client.get("/marches/%d" % mid).text
    assert "retard" in page and "Penalite" in page or "pénalité" in page.lower()
