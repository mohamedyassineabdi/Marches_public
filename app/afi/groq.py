"""Modele de secours (Groq, API compatible OpenAI) quand les quotas gratuits de Gemini sont epuises.

L'assistant construit ses requetes au format Gemini ; ce module les convertit, envoie a Groq et rend la reponse au
format Gemini, si bien que la boucle d'outils de assistant.repondre reste inchangee. Les donnees envoyees sont celles
deja filtrees par l'assistant (soumissionnaires et montants d'offre masques).

Le palier gratuit de Groq limite chaque modele a environ 8 000 jetons par minute : le contexte est raccourci
(historique ancien, resultats d'outils longs) pour tenir dans ce budget.
"""
import json
import time
import urllib.error
import urllib.request
import uuid

from . import config

API = "https://api.groq.com/openai/v1"
PREFIXE = "groq/"
MODELES = ["groq/openai/gpt-oss-120b", "groq/qwen/qwen3.8-27b"]
TRANSCRIPTION = "whisper-large-v3"
BUDGET_CAR = 17000      # contenu des messages hors consigne et outils (~4 500 jetons)
MAX_REPONSE = 2048
ATTENTE_MAX = 25        # secondes : au-dela, le modele est considere indisponible


def cle():
    return config.reglages().get("GROQ_API_KEY", "").strip()


def modeles():
    return MODELES if cle() else []


def est_groq(modele):
    return bool(modele) and modele.startswith(PREFIXE)


# ------------------------------------------------------------------ conversion Gemini -> OpenAI
def _texte(parts):
    return "\n".join(p["text"] for p in parts if p.get("text") and not p.get("thought")).strip()


def vers_openai(corps, modele):
    messages = []
    systeme = _texte((corps.get("systemInstruction") or {}).get("parts", []))
    if systeme:
        messages.append({"role": "system", "content": systeme})
    en_attente = []  # identifiants des appels d'outils du dernier tour du modele, dans l'ordre
    for c in corps.get("contents", []):
        parts = c.get("parts", [])
        if c.get("role") == "model":
            appels = [p["functionCall"] for p in parts if "functionCall" in p]
            m = {"role": "assistant", "content": _texte(parts) or None}
            if appels:
                en_attente = ["appel_" + uuid.uuid4().hex[:12] for _ in appels]
                m["tool_calls"] = [{"id": i, "type": "function", "function": {
                    "name": a["name"], "arguments": json.dumps(a.get("args") or {}, ensure_ascii=False)}}
                    for i, a in zip(en_attente, appels)]
            if m["content"] or appels:
                messages.append(m)
            continue
        reponses = [p["functionResponse"] for p in parts if "functionResponse" in p]
        for k, r in enumerate(reponses):
            ident = en_attente[k] if k < len(en_attente) else "appel_" + uuid.uuid4().hex[:12]
            messages.append({"role": "tool", "tool_call_id": ident,
                             "content": json.dumps(r.get("response"), ensure_ascii=False, default=str)})
        texte = _texte(parts)
        if texte:
            messages.append({"role": "user", "content": texte})
    compacter(messages)
    gen = corps.get("generationConfig") or {}
    req = {"model": modele[len(PREFIXE):], "messages": messages,
           "temperature": gen.get("temperature", 0.1), "max_tokens": min(gen.get("maxOutputTokens", MAX_REPONSE), MAX_REPONSE)}
    if corps.get("tools"):
        req["tools"] = [{"type": "function", "function": {"name": d["name"], "description": d.get("description", ""),
                                                          "parameters": d.get("parameters") or {"type": "object", "properties": {}}}}
                        for t in corps["tools"] for d in t.get("functionDeclarations", [])]
    if "gpt-oss" in modele:
        req["reasoning_effort"] = "low"
    elif "qwen" in modele:
        req["reasoning_effort"] = "none"
    return req


def _taille(messages):
    return sum(len(m.get("content") or "") + len(json.dumps(m.get("tool_calls") or "")) for m in messages
               if m["role"] != "system")


def compacter(messages, budget=BUDGET_CAR):
    """Raccourcit en place, du moins utile au plus utile : resultats d'outils tres longs, anciens echanges, resultats
    d'outils de la question en cours, enfin la question elle-meme (document joint). La consigne n'est jamais touchee."""
    def tronquer(limite):
        for m in messages:
            if m["role"] == "tool" and len(m["content"]) > limite:
                m["content"] = m["content"][:limite] + " …[resultat tronque pour le modele de secours]"

    for limite in (6000, 3500):
        if _taille(messages) > budget:
            tronquer(limite)
    # anciens echanges retires (en gardant le dernier message utilisateur et sa suite)
    dernier = max(i for i, m in enumerate(messages) if m["role"] == "user")
    while _taille(messages) > budget:
        i = next((i for i, m in enumerate(messages[:dernier]) if m["role"] != "system"), None)
        if i is None:
            break
        del messages[i]
        dernier -= 1
    # un message d'outil orphelin (son appel retire) serait refuse par l'API
    appels = {tc["id"] for m in messages for tc in (m.get("tool_calls") or [])}
    messages[:] = [m for m in messages if m["role"] != "tool" or m["tool_call_id"] in appels]
    for limite in (2000, 1200):
        if _taille(messages) > budget:
            tronquer(limite)
    exces = _taille(messages) - budget
    if exces > 0:  # question tres longue (document joint) : fin du texte coupee
        dernier = max(i for i, m in enumerate(messages) if m["role"] == "user")
        texte = messages[dernier]["content"]
        messages[dernier]["content"] = texte[:max(2000, len(texte) - exces)] + " …[document tronque pour le modele de secours]"
    return messages


# ------------------------------------------------------------------ reponse OpenAI -> Gemini
FIN = {"stop": "STOP", "tool_calls": "STOP", "length": "MAX_TOKENS", "content_filter": "SAFETY"}


def depuis_openai(rep):
    choix = (rep.get("choices") or [{}])[0]
    msg = choix.get("message") or {}
    parts = []
    if msg.get("content"):
        parts.append({"text": msg["content"]})
    for tc in msg.get("tool_calls") or []:
        f = tc.get("function") or {}
        try:
            args = json.loads(f.get("arguments") or "{}")
        except ValueError:
            args = {}
        parts.append({"functionCall": {"name": f.get("name", ""), "args": args if isinstance(args, dict) else {}}})
    return {"candidates": [{"content": {"role": "model", "parts": parts},
                            "finishReason": FIN.get(choix.get("finish_reason"), choix.get("finish_reason") or "?")}]}


# ------------------------------------------------------------------ envoi
def _envoyer(chemin, donnees, entetes, delai):
    req = urllib.request.Request(API + chemin, donnees, dict(entetes, **{
        "Authorization": "Bearer " + cle(), "User-Agent": "afi-agent"}))
    with urllib.request.urlopen(req, timeout=delai) as r:
        return json.load(r)


def _attente(e):
    try:
        return float(e.headers.get("retry-after") or 0)
    except (TypeError, ValueError):
        return 0


def appeler(modele, corps, delai=120):
    """Meme contrat que assistant.appeler (leve urllib.error.HTTPError) ; une attente courte de quota est absorbee."""
    donnees = json.dumps(vers_openai(corps, modele), ensure_ascii=False).encode()
    for essai in range(2):
        try:
            return depuis_openai(_envoyer("/chat/completions", donnees, {"Content-Type": "application/json"}, delai))
        except urllib.error.HTTPError as e:
            attente = _attente(e)
            if e.code == 429 and essai == 0 and 0 < attente <= ATTENTE_MAX:
                time.sleep(attente + 0.5)
                continue
            raise


def transcrire(audio, type_mime, delai=90):
    """Transcription Whisper (multipart) ; renvoie le texte ou leve urllib.error.HTTPError."""
    ext = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/mpeg": "mp3", "audio/wav": "wav",
           "audio/x-wav": "wav", "audio/aac": "m4a", "audio/flac": "flac"}.get(type_mime, "webm")
    borne = "afi" + uuid.uuid4().hex
    champs = [("model", TRANSCRIPTION), ("response_format", "json"), ("temperature", "0")]
    corps = b"".join(b"--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (
        borne.encode(), k.encode(), v.encode()) for k, v in champs)
    corps += b"--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"message.%s\"\r\nContent-Type: %s\r\n\r\n" % (
        borne.encode(), ext.encode(), type_mime.encode()) + audio + b"\r\n--%s--\r\n" % borne.encode()
    rep = _envoyer("/audio/transcriptions", corps, {"Content-Type": "multipart/form-data; boundary=" + borne}, delai)
    return (rep.get("text") or "").strip()
