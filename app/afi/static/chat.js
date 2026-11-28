/* Assistant en bulle (et page Assistant) : ouverture, envoi sans rechargement, document joint, dictée.
   La conversation est gardée par le serveur ; elle suit l'utilisateur d'une page à l'autre. */
(function () {
  "use strict";
  var chat = document.querySelector("[data-chat]");
  if (!chat) return;
  var q = function (s) { return chat.querySelector(s); };
  var bulle = chat.getAttribute("data-mode") !== "page";
  var panneau = q(".chat-panneau"), fil = q("[data-chat-fil]"), messages = q("[data-chat-messages]");
  var accueil = q("[data-chat-accueil]"), attente = q("[data-chat-attente]");
  var form = q("[data-chat-form]"), zone = q("[data-chat-question]"), envoi = q("[data-chat-envoyer]");
  var lanceur = q("[data-chat-bascule]"), pastille = q("[data-chat-pastille]");
  var fichier = q("[data-joindre]"), puce = q("[data-puce-fichier]");
  var charge = !bulle, occupe = false, depart = false;
  var etroit = window.matchMedia("(max-width: 640px)");
  var DELAI_MAX = 180000;

  function memo(cle, valeur) {
    try {
      if (valeur === undefined) return sessionStorage.getItem(cle);
      if (valeur === null) sessionStorage.removeItem(cle); else sessionStorage.setItem(cle, valeur);
    } catch (e) { /* stockage indisponible : le chat fonctionne sans mémoire locale */ }
    return null;
  }
  function enBas() { fil.scrollTop = fil.scrollHeight; }
  function montrerDerniere() {
    var d = messages.querySelector(".echange:last-child");
    if (d) fil.scrollTop = Math.max(d.offsetTop - 12, 0); else enBas();
  }
  function dernierId() {
    var d = messages.querySelector(".echange:last-child");
    return d ? Number(d.getAttribute("data-echange")) : 0;
  }
  function preparer() {
    accueil.hidden = messages.children.length > 0 || attente.children.length > 0;
    if (navigator.clipboard) messages.querySelectorAll("[data-copier]").forEach(function (b) { b.hidden = false; });
  }
  function element(balise, classe, texte) {
    var e = document.createElement(balise);
    if (classe) e.className = classe;
    if (texte) e.textContent = texte;
    return e;
  }
  function afficherAttente(question) {
    attente.textContent = "";
    var a = element("div", "echange");
    var m = element("div", "q", question);
    m.dir = "auto";
    var r = element("div", "r frappe");
    r.setAttribute("role", "status");
    r.setAttribute("aria-label", "Réponse en cours");
    r.append(element("i"), element("i"), element("i"));
    a.append(m, r);
    attente.append(a);
    preparer();
    enBas();
  }
  function erreur(texte) {
    attente.textContent = "";
    var d = element("div", "danger chat-erreur", texte);
    d.setAttribute("role", "alert");
    attente.append(d);
    preparer();
    enBas();
  }
  function occuper(v) { occupe = v; envoi.disabled = v; chat.classList.toggle("occupe", v); }

  function charger() {
    return fetch("/assistant/fil", { headers: { "X-Requested-With": "fetch" } }).then(function (r) {
      if (!r.ok || r.redirected) throw new Error("session");
      return r.text();
    }).then(function (html) { messages.innerHTML = html; charge = true; preparer(); });
  }

  /* ---------- ouverture et fermeture de la bulle ---------- */
  function ouvrir(ouvert, focus) {
    if (!bulle) return;
    chat.classList.toggle("ouvert", ouvert);
    panneau.inert = !ouvert;
    lanceur.setAttribute("aria-expanded", ouvert ? "true" : "false");
    document.body.classList.toggle("chat-ouvert", ouvert);
    memo("chat-ouvert", ouvert ? "1" : null);
    if (ouvert) {
      pastille.hidden = true;
      if (!charge) {
        charger().then(montrerDerniere).catch(function () { erreur("Conversation indisponible : reconnectez-vous."); });
      }
      if (focus) setTimeout(function () { zone.focus({ preventScroll: true }); }, 60);
    } else if (focus) {
      lanceur.focus({ preventScroll: true });
    }
  }
  if (bulle) {
    lanceur.setAttribute("role", "button");
    lanceur.addEventListener("click", function (e) { e.preventDefault(); ouvrir(!chat.classList.contains("ouvert"), true); });
    q("[data-chat-fermer]").addEventListener("click", function () { ouvrir(false, true); });
    var agrandir = q("[data-chat-agrandir]");
    var taille = function (v) {
      chat.classList.toggle("grand", v);
      agrandir.setAttribute("aria-pressed", v ? "true" : "false");
      memo("chat-grand", v ? "1" : null);
    };
    agrandir.addEventListener("click", function () { taille(!chat.classList.contains("grand")); });
    taille(memo("chat-grand") === "1");
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && chat.classList.contains("ouvert")) ouvrir(false, true);
      if (e.altKey && e.code === "KeyA") { e.preventDefault(); ouvrir(!chat.classList.contains("ouvert"), true); }
    });
  }

  /* ---------- envoi ---------- */
  function envoyer() {
    if (occupe) return;
    var texte = zone.value.trim(), joint = fichier.files.length ? fichier.files[0].name : "";
    if (!texte && !joint) { zone.focus(); return; }
    arreterDictee();
    var donnees = new FormData(form);
    var affiche = (texte || "Analyse du document") + (joint ? "\n[Document joint : " + joint + "]" : "");
    occuper(true);
    (charge ? Promise.resolve() : charger()).then(function () {
      memo("chat-attente", JSON.stringify({ id: dernierId(), question: affiche, heure: Date.now() }));
      afficherAttente(affiche);
      zone.value = "";
      ajuster();
      return fetch("/assistant/envoyer", { method: "POST", body: donnees });
    }).then(function (r) {
      if (r.redirected || (r.headers.get("content-type") || "").indexOf("json") < 0) throw new Error("session");
      return r.json();
    }).then(function (j) {
      memo("chat-attente", null);
      occuper(false);
      if (!j.ok) { zone.value = texte; ajuster(); erreur(j.erreur); return; }
      attente.textContent = "";
      messages.innerHTML = j.html;
      preparer();
      viderFichier();
      montrerDerniere();
      if (bulle && !chat.classList.contains("ouvert")) pastille.hidden = false;
    }).catch(function (e) {
      if (depart) return; /* changement de page : la réponse sera reprise sur la page suivante */
      memo("chat-attente", null);
      occuper(false);
      zone.value = texte;
      ajuster();
      erreur(e.message === "session" ? "Session expirée : reconnectez-vous." : "Envoi impossible. Vérifiez que l'application est lancée.");
    });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); envoyer(); });
  zone.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); envoyer(); }
  });
  function ajuster() { zone.style.height = "auto"; zone.style.height = Math.min(zone.scrollHeight, 140) + "px"; }
  zone.addEventListener("input", ajuster);
  window.addEventListener("beforeunload", function () { depart = true; });
  window.addEventListener("pageshow", function () { depart = false; });

  chat.querySelectorAll("[data-suggestion]").forEach(function (b) {
    b.addEventListener("click", function () { zone.value = b.textContent.trim(); ajuster(); envoyer(); });
  });
  q("[data-chat-nouveau]").addEventListener("click", function () {
    if (occupe) return;
    var d = new FormData();
    d.append("effacer", "1");
    fetch("/assistant/envoyer", { method: "POST", body: d }).then(function (r) { return r.json(); }).then(function () {
      messages.textContent = "";
      attente.textContent = "";
      charge = true;
      preparer();
      zone.focus();
    }).catch(function () { erreur("Impossible de démarrer une nouvelle conversation."); });
  });

  /* ---------- actions dans les réponses : copier, signaler ---------- */
  messages.addEventListener("click", function (e) {
    var b = e.target.closest("[data-copier]");
    if (!b) return;
    var corps = b.closest(".r").cloneNode(true);
    corps.querySelectorAll("details, .pied").forEach(function (x) { x.remove(); });
    navigator.clipboard.writeText(corps.textContent.replace(/\n{3,}/g, "\n\n").trim()).then(function () {
      b.textContent = "Copié";
      setTimeout(function () { b.textContent = "Copier"; }, 1600);
    });
  });
  messages.addEventListener("submit", function (e) {
    var f = e.target.closest("[data-signaler]");
    if (!f) return;
    e.preventDefault();
    fetch(f.action, { method: "POST", body: new URLSearchParams(new FormData(f)) }).then(function (r) {
      if (!r.ok) throw new Error("echec");
      f.replaceWith(element("span", "", "Merci, le signalement est enregistré."));
    }).catch(function () { f.append(element("span", "", " Échec de l'envoi.")); });
  });

  /* ---------- document joint (bouton ou glisser-déposer) ---------- */
  var puceConf = q("[data-puce-confidentiel]");
  function viderFichier() {
    fichier.value = ""; puce.hidden = true;
    if (puceConf) { puceConf.hidden = true; puceConf.querySelector("input").checked = false; }
  }
  function montrerFichier() {
    puce.hidden = !fichier.files.length;
    if (puceConf) puceConf.hidden = !fichier.files.length;
    if (fichier.files.length) puce.querySelector("[data-joindre-nom]").textContent = "Joint : " + fichier.files[0].name;
  }
  fichier.addEventListener("change", function () { montrerFichier(); zone.focus(); });
  q("[data-retirer-fichier]").addEventListener("click", viderFichier);
  ["dragover", "drop"].forEach(function (type) {
    panneau.addEventListener(type, function (e) {
      if (!e.dataTransfer || Array.prototype.indexOf.call(e.dataTransfer.types, "Files") < 0) return;
      e.preventDefault();
      panneau.classList.toggle("depot", type === "dragover");
      if (type === "drop") { fichier.files = e.dataTransfer.files; montrerFichier(); }
    });
  });
  panneau.addEventListener("dragleave", function (e) {
    if (!panneau.contains(e.relatedTarget)) panneau.classList.remove("depot");
  });

  /* ---------- message vocal : enregistrement, transcription par le serveur, puis envoi ---------- */
  var zoneV = q("[data-vocal-zone]"), bV = q("[data-vocal-bouton]"), chrono = q("[data-vocal-chrono]");
  var enreg = null, morceaux = [], flux = null, minuteur = null, debutV = 0, annule = false;
  var DUREE_MAX = 300;
  function typeAudio() {
    var t = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4"];
    for (var i = 0; i < t.length; i++) if (window.MediaRecorder && MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(t[i])) return t[i];
    return "";
  }
  function etatVocal(actif) {
    bV.setAttribute("aria-pressed", actif ? "true" : "false");
    bV.classList.toggle("ecoute", actif);
    bV.setAttribute("aria-label", actif ? "Arrêter et envoyer le message vocal" : "Enregistrer un message vocal");
    chrono.hidden = !actif;
    if (!actif) { clearInterval(minuteur); chrono.textContent = "0:00"; }
  }
  function couperMicro() { if (flux) flux.getTracks().forEach(function (p) { p.stop(); }); flux = null; }
  function transcrire(blob) {
    var d = new FormData();
    d.append("audio", blob, "message." + (blob.type.indexOf("mp4") >= 0 ? "m4a" : blob.type.indexOf("ogg") >= 0 ? "ogg" : "webm"));
    afficherAttente("🎤 Message vocal…");
    occuper(true);
    fetch("/assistant/vocal", { method: "POST", body: d }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (j) {
      occuper(false);
      if (!j.ok) { erreur(j.erreur || "Transcription impossible."); return; }
      attente.textContent = "";
      zone.value = (zone.value ? zone.value.replace(/\s*$/, " ") : "") + j.texte;
      ajuster();
      envoyer();
    }).catch(function () { occuper(false); erreur("Message vocal non transmis : vérifiez la connexion."); });
  }
  function demarrerVocal() {
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (f) {
      flux = f; morceaux = []; annule = false;
      var t = typeAudio();
      enreg = t ? new MediaRecorder(f, { mimeType: t }) : new MediaRecorder(f);
      enreg.ondataavailable = function (e) { if (e.data && e.data.size) morceaux.push(e.data); };
      enreg.onstop = function () {
        couperMicro(); etatVocal(false);
        var blob = new Blob(morceaux, { type: (enreg.mimeType || t || "audio/webm").split(";")[0] });
        enreg = null;
        if (annule) return;
        if ((Date.now() - debutV) < 700 || blob.size < 800) { erreur("Message trop court : cliquez une fois pour parler, puis une seconde fois pour envoyer."); return; }
        transcrire(blob);
      };
      enreg.start(250);
      debutV = Date.now();
      etatVocal(true);
      minuteur = setInterval(function () {
        var s = Math.floor((Date.now() - debutV) / 1000);
        chrono.textContent = Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2);
        if (s >= DUREE_MAX && enreg) enreg.stop();
      }, 250);
    }).catch(function (e) {
      couperMicro(); etatVocal(false);
      erreur(e && e.name === "NotAllowedError" ? "Micro refusé : autorisez-le dans le navigateur (icône à gauche de l'adresse)."
        : e && e.name === "NotFoundError" ? "Aucun micro détecté sur cet ordinateur." : "Micro indisponible.");
    });
  }
  if (window.MediaRecorder && navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
    zoneV.hidden = false;
    bV.addEventListener("click", function () {
      if (occupe && !enreg) return;
      if (enreg) enreg.stop(); else demarrerVocal();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && enreg) { annule = true; enreg.stop(); } });
  } else if (!window.isSecureContext) {
    zoneV.hidden = false;
    bV.addEventListener("click", function () {
      erreur("Messages vocaux indisponibles : le navigateur n'autorise le micro qu'en HTTPS ou sur http://localhost.");
    });
  }
  function arreterDictee() { if (enreg) { annule = true; enreg.stop(); } }

  /* ---------- état initial et reprise après un changement de page ---------- */
  var enAttente = null;
  try { enAttente = JSON.parse(memo("chat-attente") || "null"); } catch (e) { enAttente = null; }
  if (enAttente && Date.now() - enAttente.heure > DELAI_MAX) { memo("chat-attente", null); enAttente = null; }
  preparer();
  if (bulle && memo("chat-ouvert") === "1" && !etroit.matches) {
    chat.classList.add("instantane");
    ouvrir(true, false);
    requestAnimationFrame(function () { requestAnimationFrame(function () { chat.classList.remove("instantane"); }); });
  } else if (!bulle) {
    montrerDerniere();
  }
  if (enAttente) {
    occuper(true);
    var sonder = function () {
      charger().then(function () {
        if (dernierId() > enAttente.id) {
          memo("chat-attente", null);
          attente.textContent = "";
          occuper(false);
          preparer();
          montrerDerniere();
          if (bulle && !chat.classList.contains("ouvert")) pastille.hidden = false;
        } else if (Date.now() - enAttente.heure > DELAI_MAX) {
          memo("chat-attente", null);
          occuper(false);
          erreur("La réponse n'est pas arrivée. Reposez la question.");
        } else {
          afficherAttente(enAttente.question);
          setTimeout(sonder, 3000);
        }
      }).catch(function () { memo("chat-attente", null); occuper(false); });
    };
    afficherAttente(enAttente.question);
    sonder();
  }
})();
