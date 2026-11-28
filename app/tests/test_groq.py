"""Modele de secours Groq : conversion des requetes Gemini <-> OpenAI, budget de contexte, ordre des modeles (hors ligne)."""
import io
import json
import time
import urllib.error

from afi import assistant, groq


def corps_avec_outils():
    return {
        "systemInstruction": {"parts": [{"text": "Consigne"}]},
        "contents": [
            {"role": "user", "parts": [{"text": "Ancienne question"}]},
            {"role": "model", "parts": [{"text": "Ancienne reponse"}]},
            {"role": "user", "parts": [{"text": "Article 76 ?"}]},
            {"role": "model", "parts": [{"thought": True, "text": "reflexion"},
                                        {"functionCall": {"name": "lire_article", "args": {"numero": 76}}},
                                        {"functionCall": {"name": "rechercher_textes", "args": {"requete": "caution"}}}]},
            {"role": "user", "parts": [{"functionResponse": {"name": "lire_article", "response": {"resultat": "texte 76"}}},
                                       {"functionResponse": {"name": "rechercher_textes", "response": {"resultat": "x" * 9000}}}]},
        ],
        "tools": [{"functionDeclarations": [{"name": "lire_article", "description": "d",
                                             "parameters": {"type": "object", "properties": {"numero": {"type": "integer"}}}}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 4096},
    }


def test_conversion_vers_openai():
    req = groq.vers_openai(corps_avec_outils(), "groq/openai/gpt-oss-120b")
    assert req["model"] == "openai/gpt-oss-120b" and req["max_tokens"] == groq.MAX_REPONSE
    roles = [m["role"] for m in req["messages"]]
    assert roles == ["system", "user", "assistant", "user", "assistant", "tool", "tool"]
    appel = req["messages"][4]
    assert appel["content"] is None  # la reflexion interne n'est pas renvoyee
    ids = [tc["id"] for tc in appel["tool_calls"]]
    assert [m["tool_call_id"] for m in req["messages"][5:]] == ids
    assert json.loads(appel["tool_calls"][0]["function"]["arguments"]) == {"numero": 76}
    assert req["tools"][0]["function"]["name"] == "lire_article"
    assert req["reasoning_effort"] == "low"


def test_budget_tronque_les_resultats_et_les_anciens_echanges():
    c = corps_avec_outils()
    c["contents"][0]["parts"][0]["text"] = "a" * 15000
    req = groq.vers_openai(c, "groq/qwen/qwen3.8-27b")
    assert groq._taille(req["messages"]) <= groq.BUDGET_CAR
    assert "Article 76 ?" in [m.get("content") for m in req["messages"]]  # la question en cours est gardee
    assert all(len(m["content"]) < 7000 for m in req["messages"] if m["role"] == "tool")
    assert "a" * 15000 not in [m.get("content") for m in req["messages"]]


def test_reponse_openai_vers_gemini():
    rep = groq.depuis_openai({"choices": [{"finish_reason": "tool_calls", "message": {"content": None, "tool_calls": [
        {"id": "1", "type": "function", "function": {"name": "verifier_seuil", "arguments": '{"nature": "travaux"}'}}]}}]})
    parts = rep["candidates"][0]["content"]["parts"]
    assert parts == [{"functionCall": {"name": "verifier_seuil", "args": {"nature": "travaux"}}}]
    rep = groq.depuis_openai({"choices": [{"finish_reason": "stop", "message": {"content": "Bonjour"}}]})
    assert rep["candidates"][0]["content"]["parts"] == [{"text": "Bonjour"}]


def test_ordre_des_modeles_et_secours(monkeypatch):
    monkeypatch.setattr(groq, "cle", lambda: "gsk_essai")
    monkeypatch.setattr(assistant, "_indisponibles", {})
    c = assistant.candidats_modeles("cle_gemini")
    assert c[:len(assistant.MODELES)] == assistant.MODELES and c[-2:] == groq.MODELES
    assert assistant.candidats_modeles("") == groq.MODELES  # sans cle Gemini : Groq seul
    monkeypatch.setattr(groq, "cle", lambda: "")
    assert not any(groq.est_groq(m) for m in assistant.candidats_modeles("cle_gemini"))


def test_bascule_sur_groq_quand_gemini_est_epuise(client, monkeypatch):
    appels = []

    def faux_appeler(cle, modele, corps, delai=120):
        appels.append(modele)
        if not groq.est_groq(modele):
            raise urllib.error.HTTPError("u", 429, "quota", {}, io.BytesIO(b"GenerateRequestsPerDay"))
        return {"candidates": [{"content": {"role": "model", "parts": [{"text": "Reponse de secours."}]},
                                "finishReason": "STOP"}]}
    monkeypatch.setattr(groq, "cle", lambda: "gsk_essai")
    monkeypatch.setattr(assistant, "appeler", faux_appeler)
    monkeypatch.setattr(assistant, "_indisponibles", {})
    monkeypatch.setattr(assistant.config, "reglages", lambda: {"GEMINI_API_KEY": "cle", "GEMINI_MODEL": ""})
    r = assistant.repondre("Bonjour", utilisateur="essai")
    assert r["erreur"] == "" and r["modele"] == groq.MODELES[0]
    assert all(m in appels for m in assistant.MODELES)
    assert all(assistant._indisponibles[m] > time.time() + 3000 for m in assistant.MODELES)  # quota du jour : 1 h
