"""Verification d'une offre recue (decret 2014-1039), duree de validite par defaut et textes remplaces."""
from conftest import connecter
from afi import assistant, controles, db, moteur, referentiel

PROC = {"nature": "fournitures_services", "type_procedure": "appel_offres"}
COMPLETE = {"limite": "2026-08-21T09:30", "arrivee": "2026-08-20T15:00", "caution": "oui", "cahier_signe": "oui",
            "validite_exigee": "90", "validite_offre": "90", "couverture": "totale",
            **{"piece_" + c: "oui" for c, _, _ in controles.PIECES_OFFRE}}


def resultats(r):
    return {x["point"]: x["resultat"] for x in r["points"]}


def test_offre_complete_sans_motif_de_rejet():
    r = controles.verifier_offre(PROC, COMPLETE)
    assert r["ton"] == "ok" and r["non_renseignes"] == 0
    assert set(resultats(r).values()) == {"ok"}


def test_offre_hors_delai_sans_caution_et_validite_courte():
    r = controles.verifier_offre(PROC, dict(COMPLETE, arrivee="2026-08-21T11:15", caution="non", validite_offre="60",
                                            couverture="partielle", piece_fiscale="non"))
    x = resultats(r)
    assert r["ton"] == "danger" and r["points"][0]["resultat"] == "rejet"
    assert x["Réception dans le délai"] == "rejet" and x["Cautionnement provisoire"] == "rejet"
    assert x["Durée de validité de l'offre"] == "ecart" and x["Couverture de l'objet"] == "ecart"
    assert x["Attestation de situation fiscale"] == "regulariser"


def test_offre_cas_limites():
    # a l'heure limite exacte : dans le delai ; une minute apres : rejet
    assert resultats(controles.verifier_offre(PROC, dict(COMPLETE, arrivee="2026-08-21T09:30")))["Réception dans le délai"] == "ok"
    assert resultats(controles.verifier_offre(PROC, dict(COMPLETE, arrivee="2026-08-21T09:31")))["Réception dans le délai"] == "rejet"
    # rien de saisi, valeurs illisibles : jamais de rejet ni de conformite supposee
    for saisie in ({}, {"arrivee": "hier", "limite": "demain", "validite_offre": "²", "validite_exigee": "-5"}):
        r = controles.verifier_offre(PROC, saisie)
        assert {x["resultat"] for x in r["points"]} == {"incomplet"} and r["ton"] == "info"
    # duree exigee inconnue : pas de conclusion sur la duree
    x = resultats(controles.verifier_offre(PROC, dict(COMPLETE, validite_exigee="", validite_offre="30")))
    assert x["Durée de validité de l'offre"] == "incomplet"
    # dispense de caution : bureaux d'etudes seulement
    sans = dict(COMPLETE, caution="dispense")
    assert resultats(controles.verifier_offre(PROC, sans))["Cautionnement provisoire"] == "incomplet"
    assert resultats(controles.verifier_offre({"nature": "etudes"}, sans))["Cautionnement provisoire"] == "ok"


def test_duree_par_defaut_distinguee_de_la_duree_du_cahier():
    assert moteur.validite_offres({}) == (120, False)
    assert moteur.validite_offres({"validite_offres_jours": 120, "validite_confirmee": 0}) == (120, False)
    assert moteur.validite_offres({"validite_offres_jours": 120, "validite_confirmee": 1}) == (120, True)
    assert moteur.validite_offres({"validite_offres_jours": 90}) == (90, True)
    assert moteur.validite_offres({"validite_offres_jours": None, "validite_confirmee": 1}) == (120, False)


def test_assistant_prevenu_de_la_valeur_par_defaut(client):
    pid = db.valeur("SELECT id FROM procedures WHERE date_ouverture IS NOT NULL ORDER BY id")
    r = assistant.Session("test").executer("details_procedure", {"id": pid})
    assert "validite_offres_jours" not in r["procedure"]
    assert r["validite_des_offres"]["valeur_par_defaut_application"] == 120
    assert any(moteur.NOTE_VALIDITE_DEFAUT in e["note"] for e in r["echeances"])
    db.executer("UPDATE procedures SET validite_confirmee=1 WHERE id=?", pid)
    try:
        r = assistant.Session("test").executer("details_procedure", {"id": pid})
        assert r["validite_des_offres"] == {"jours": 120, "origine": "reprise du cahier des charges"}
        assert not any(moteur.NOTE_VALIDITE_DEFAUT in e["note"] for e in r["echeances"])
    finally:
        db.executer("UPDATE procedures SET validite_confirmee=0 WHERE id=?", pid)


def test_page_verifier_offre_sans_enregistrement_ni_modele(client, monkeypatch):
    def interdit(*a, **k):
        raise AssertionError("aucun appel au modele attendu")
    monkeypatch.setattr(assistant, "appeler", interdit)
    connecter(client, "lecteur")
    pid = db.valeur("SELECT id FROM procedures WHERE date_ouverture IS NOT NULL ORDER BY id")
    url = "/procedures/%d/verifier-offre" % pid
    assert url in client.get("/procedures/%d" % pid).text
    assert "valeur par défaut" in client.get("/procedures/%d" % pid).text
    r = client.get(url)
    assert r.status_code == 200 and 'name="validite_exigee" value=""' in r.text and 'id="resultat"' not in r.text
    compte = lambda: [db.valeur("SELECT COUNT(*) FROM %s" % t) for t in ("offres", "journal", "assistant_journal")]
    avant = compte()
    r = client.post(url, data={"limite": "2026-08-21T09:30", "arrivee": "2026-08-21T11:15", "caution": "non"})
    assert r.status_code == 200 and "Motif de rejet constaté" in r.text and "art. 60" in r.text
    assert 'value="2026-08-21T11:15"' in r.text and compte() == avant
    assert client.get("/procedures/999999/verifier-offre").status_code == 404
    client.cookies.clear()
    assert client.get(url, follow_redirects=False).status_code in (302, 303, 401, 403)


def test_textes_remplaces_ecartes_de_l_assistant(client):
    remplaces = ("mp_circulaire_19_2011", "mp_circulaire_26_2008", "mp_ccap_type_nettoyage", "mp_decret_2002_3158_ancien")
    for ident in remplaces:
        assert db.valeur("SELECT statut FROM documents WHERE id=?", ident) in ("remplace", "abroge"), ident
    for question in ("لجنة فتح الظروف الضمان الوقتي", "التزود بمادتي الخبز والزيت النباتي المدعمين",
                     "ضمان وقتي العروض كراس الشروط التنظيف"):
        trouves = referentiel.rechercher(question, 20, pour_assistant=True)
        assert not [t for t in trouves if t["document_id"] in remplaces]
    # base existante : le statut est reporte, sauf si le juriste a qualifie le texte
    db.executer("UPDATE documents SET statut='non confirme', notes='' WHERE id='mp_circulaire_19_2011'")
    db.executer("UPDATE documents SET statut='non confirme', notes='maintenu par le juriste' WHERE id='mp_circulaire_26_2008'")
    referentiel.appliquer_statuts()
    assert db.valeur("SELECT statut FROM documents WHERE id='mp_circulaire_19_2011'") == "remplace"
    assert db.valeur("SELECT statut FROM documents WHERE id='mp_circulaire_26_2008'") == "non confirme"
