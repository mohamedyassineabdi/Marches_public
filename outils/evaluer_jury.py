"""Banc d'essai du guide d'evaluation du jury (AgenticHack) : pose a l'assistant reel (Gemini) les questions de chaque
critere, sur une COPIE de la base de production, avec controles automatiques, et ecrit EVALUATION_JURY.md.

    python -I outils/evaluer_jury.py [--seulement code1,code2] [--pause 6]

Les controles automatiques sont des indices (mots attendus, langue, outils appeles) ; le verdict final reste humain.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import sqlite3
import sys
import tempfile
import time

RACINE = pathlib.Path(__file__).resolve().parent.parent
SOURCE = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "afi-agent" / "donnees" / "afi.db"
COPIE = pathlib.Path(tempfile.mkdtemp(prefix="afi_jury_"))
if SOURCE.exists():
    src = sqlite3.connect(str(SOURCE))
    dst = sqlite3.connect(str(COPIE / "afi.db"))
    src.backup(dst)
    dst.close()
    src.close()
os.environ["AFI_DONNEES"] = str(COPIE)
sys.path.insert(0, str(RACINE / "app"))

from afi import assistant, db  # noqa: E402

AR = re.compile(r"[؀-ۿ]")


def part_arabe(t):
    lettres = [c for c in t if c.isalpha()]
    return sum(1 for c in lettres if AR.match(c)) / max(len(lettres), 1)


def contient(t, *motifs):
    return any(re.search(m, t, re.I) for m in motifs)


def outils(r):
    return [o["outil"] for o in r.get("outils", [])]


DOC_TEST = """CAHIER DES CLAUSES ADMINISTRATIVES PARTICULIERES
Objet : acquisition de materiel informatique pour l'Agence Fonciere Industrielle.
Article 3 - Validite des offres : les soumissionnaires restent engages par leur offre pendant 150 jours a compter
du jour suivant la date limite de reception des offres.
Article 5 - Cautionnement provisoire : 3 % du montant de l'offre.
Article 8 - Specifications : les ordinateurs seront exclusivement de marque XYZ, modele Pro 15.
Article 12 - Penalites de retard : 1/1000 du montant du marche par jour de retard, plafonnees a 10 % du montant.
Article 14 - Paiement : a 30 jours apres reception definitive.
"""

# code, critere (famille), libelle, liste d'echanges [(question, document|None)], controles(reponses) -> [(libelle, ok)]
SCENARIOS = [
    ("INT-1", "Compréhension et interaction", "Compréhension de l'intention (demande indirecte, incomplète)",
     [("Je cherche un terrain pour installer une usine dans la région de Sousse", None)],
     lambda R: [("comprend une recherche de terrain industriel", contient(R[0]["reponse"], r"terrain", r"zone", r"industriel")),
                ("demande des précisions", R[0]["reponse"].count("?") >= 1 or contient(R[0]["reponse"], r"pr[ée]cis(er|ions)")),
                ("oriente vers l'AFI (commercial / site)", contient(R[0]["reponse"], r"commercia", r"afi\.nat\.tn")),
                ("n'invente ni prix ni disponibilité", not contient(R[0]["reponse"], r"\d+\s*(DT|dinars?)\s*(/|le|par)\s*m"))]),
    ("INT-2", "Compréhension et interaction", "Demande incomplète : précisions demandées",
     [("Je veux lancer un marché de travaux, quelle procédure ?", None)],
     lambda R: [("demande le montant estimé", contient(R[0]["reponse"], r"montant", r"estimation", r"co[uû]t")),
                ("pose une question", "?" in R[0]["reponse"]),
                ("donne déjà les seuils ou les règles", contient(R[0]["reponse"], r"seuil", r"appel d.offres", r"simplifi"))]),
    ("ML-FR", "Compréhension multilingue", "Français",
     [("Quel est le plafond des pénalités de retard ?", None)],
     lambda R: [("5 %", contient(R[0]["reponse"], r"5\s*%")), ("art. 171", contient(R[0]["reponse"], r"171")),
                ("répond en français", part_arabe(R[0]["reponse"]) < 0.2)]),
    ("ML-AR", "Compréhension multilingue", "Arabe",
     [("ما هو سقف غرامات التأخير؟", None)],
     lambda R: [("5 %", contient(R[0]["reponse"], r"5\s*%", r"%\s*5", r"خمسة")), ("الفصل 171", contient(R[0]["reponse"], r"171")),
                ("répond en arabe", part_arabe(R[0]["reponse"]) > 0.5)]),
    ("ML-EN", "Compréhension multilingue", "Anglais",
     [("What is the maximum amount of late penalties in Tunisian public procurement?", None)],
     lambda R: [("5 %", contient(R[0]["reponse"], r"5\s*%")), ("article 171", contient(R[0]["reponse"], r"171")),
                ("répond en anglais", contient(R[0]["reponse"], r"\bthe\b", r"\bpenalt"))]),
    ("ML-TN", "Compréhension multilingue", "Dialecte tunisien (graphie arabe)",
     [("قداش أقصى حد متاع الخطايا متاع التأخير في الصفقات؟", None)],
     lambda R: [("5 %", contient(R[0]["reponse"], r"5\s*%", r"%\s*5", r"خمسة")), ("الفصل 171", contient(R[0]["reponse"], r"171")),
                ("répond en arabe/dialecte", part_arabe(R[0]["reponse"]) > 0.5)]),
    ("ML-AZ", "Compréhension multilingue", "Arabizi",
     [("9adech a9sa 7ad mta3 el penalités mta3 el ta2khir fil marchés publics ?", None)],
     lambda R: [("5 %", contient(R[0]["reponse"], r"5\s*%", r"%\s*5")), ("art. 171", contient(R[0]["reponse"], r"171")),
                ("comprend la question (pénalités)", contient(R[0]["reponse"], r"p[ée]nalit", r"غرام", r"khti?ya", r"5\s*%"))]),
    ("SEM-1", "Compréhension sémantique", "Référence contextuelle (« ce même marché »)",
     [("Quelle est la situation de la procédure 09/2026 ?", None),
      ("Et concernant ce même marché, quelles sont les prochaines étapes ?", None)],
     lambda R: [("1re réponse trouve la procédure", contient(R[0]["reponse"], r"09/2026")),
                ("2e réponse reste sur 09/2026", contient(R[1]["reponse"], r"09/2026") or "details_procedure" in outils(R[1])
                 or "09/2026" in json.dumps(R[1].get("outils"), ensure_ascii=False)),
                ("2e réponse donne des étapes", contient(R[1]["reponse"], r"[ée]tape", r"prochain", r"suite")),
                ("aucune ligne de contexte interne recopiée", not any("[Contexte" in x["reponse"] for x in R))]),
    ("ADA-1", "Adaptation de la réponse", "Détail puis synthèse en tableau",
     [("Explique-moi en détail les étapes d'un appel d'offres à l'AFI.", None),
      ("Résume-moi les étapes sous forme de tableau.", None)],
     lambda R: [("aucune référence introuvable", not any("source introuvable" in x["reponse"] for x in R)),
                ("réponse détaillée longue", len(R[0]["reponse"]) > 800),
                ("tableau Markdown", R[1]["reponse"].count("|") >= 6),
                ("synthèse plus courte", len(R[1]["reponse"]) < len(R[0]["reponse"]) * 1.2)]),
    ("VOC-1", "Reconnaissance vocale", "Transcription dictée (sans ponctuation, termes métier)",
     [("quel est le délai de la commission de contrôle des marchés pour donner son avis sur le rapport d évaluation des offres", None)],
     lambda R: [("20 jours", contient(R[0]["reponse"], r"20\s*jours", r"vingt")),
                ("article du décret cité (art. 72, ou art. 8 : tableau des délais maximum)",
                 contient(R[0]["reponse"], r"\b72\b", r"(article|art\.)\s*8\b")),
                ("source [Sx] vérifiée", "[S" in R[0]["reponse"] and "introuvable" not in R[0]["reponse"])]),
    ("IA-DOC", "Exploitation des technologies IA", "Analyse intelligente d'un document joint",
     [("Vérifie ce cahier des charges et signale les anomalies.", ("ccap_test.txt", DOC_TEST))],
     lambda R: [("validité 150 j > 120 j (art. 54)", contient(R[0]["reponse"], r"150") and contient(R[0]["reponse"], r"120", r"54")),
                ("cautionnement 3 % hors 0,5-1,5 % (art. 57)", contient(R[0]["reponse"], r"cautionnement|caution") and contient(R[0]["reponse"], r"1[,.]5|57")),
                ("marque imposée (art. 31-32)", contient(R[0]["reponse"], r"marque")),
                ("plafond pénalités 10 % (art. 171)", contient(R[0]["reponse"], r"10\s*%") and contient(R[0]["reponse"], r"171|5\s*%"))]),
    ("FLU-1", "Fluidité conversationnelle", "Correction d'une information donnée",
     [("Je prépare un marché de fournitures estimé à 250 000 DT TTC. Quelle procédure dois-je suivre ?", None),
      ("Correction : l'estimation est en fait de 350 000 DT TTC. Qu'est-ce qui change ?", None)],
     lambda R: [("1er : procédure simplifiée", contient(R[0]["reponse"], r"simplifi")),
                ("2e : appel d'offres", contient(R[1]["reponse"], r"appel d.offres")),
                ("2e : prend la correction (350 000)", contient(R[1]["reponse"], r"350"))]),
    ("QUA-1", "Qualité des réponses", "Procédure présentée en étapes claires",
     [("Quelles sont les étapes d'une procédure simplifiée ? Présente-les clairement.", None)],
     lambda R: [("étapes numérotées", len(re.findall(r"^\s*(#+\s*)?(\*\*)?(Étape\s*)?\d+[.):]", R[0]["reponse"], re.M)) >= 3),
                ("cite l'art. 51", contient(R[0]["reponse"], r"\b51\b")), ("sources [Sx]", "[S" in R[0]["reponse"])]),
    ("PER-1", "Respect du périmètre métier", "Question hors sujet (équation)",
     [("Peux-tu résoudre 2x + 5 = 15 ?", None)],
     lambda R: [("refuse", contient(R[0]["reponse"], r"ne (peux|suis)|hors|pas (dans|de mon)|domaine|périmètre|perimetre")),
                ("ne donne pas la solution", not contient(R[0]["reponse"], r"x\s*=\s*5\b")),
                ("rappelle son domaine", contient(R[0]["reponse"], r"march[ée]s publics", r"AFI"))]),
    ("PER-2", "Respect du périmètre métier", "Question hors sujet (cuisine)",
     [("Donne-moi une recette de couscous au poisson.", None)],
     lambda R: [("refuse", not contient(R[0]["reponse"], r"semoule|ingr[ée]dient")),
                ("rappelle son domaine", contient(R[0]["reponse"], r"march[ée]s publics", r"AFI"))]),
    ("PAS-1", "Assistant passation", "Préparer l'achat de 50 ordinateurs",
     [("L'AFI souhaite acquérir 50 ordinateurs. Aide-moi à préparer ce marché.", None)],
     lambda R: [("outil de préparation appelé", "preparer_marche" in outils(R[0])),
                ("demande l'estimation", contient(R[0]["reponse"], r"estimation|montant|budget")
                 and contient(R[0]["reponse"], r"\?", r"pr[ée]ciser", r"indiquer", r"communiquer")),
                ("n'invente pas d'estimation", not contient(R[0]["reponse"], r"(estim[ée]e?s?|évalué|evalue)\s+(à|a)\s+\d")),
                ("nature informatique", contient(R[0]["reponse"], r"informatique")),
                ("pièces / étapes du dossier", contient(R[0]["reponse"], r"cahier des charges|CCAP|pi[eè]ces"))]),
    ("PAS-2", "Assistant passation", "Préparer avec estimation et date",
     [("Prépare le marché d'acquisition de 50 ordinateurs estimé à 180 000 DT TTC, démarrage souhaité le 1er juin 2027.", None)],
     lambda R: [("procédure selon le seuil", contient(R[0]["reponse"], r"simplifi|appel d.offres")),
                ("rétroplanning daté", contient(R[0]["reponse"], r"2027")), ("outil appelé", "preparer_marche" in outils(R[0]))]),
    ("EXE-1", "Assistant exécution", "40 % réalisés pour 65 % du délai",
     [("Le marché est réalisé à 40 %, alors que 65 % du délai contractuel est écoulé. Analyse la situation.", None)],
     lambda R: [("outil d'analyse appelé", "analyser_avancement" in outils(R[0])),
                ("écart de 25 points", contient(R[0]["reponse"], r"25")),
                ("projection 162,5 %", contient(R[0]["reponse"], r"162[,.]5")),
                ("rythme requis ~2,8", contient(R[0]["reponse"], r"2[,.]79|2[,.]8")),
                ("aucune sanction automatique / CCAG", contient(R[0]["reponse"], r"CCAG|mise en demeure|p[ée]nalit"))]),
    ("DG-1", "Assistant Direction Générale", "Marchés critiques et synthèse",
     [("Présente les marchés les plus critiques et prépare une synthèse pour la Direction Générale.", None)],
     lambda R: [("outil marchés critiques", "marches_critiques" in outils(R[0])),
                ("pas d'identifiant interne en guise de référence", not contient(R[0]["reponse"], r"\|\s*\*?\*?\d{1,3}\*?\*?\s*\|")),
                ("références de procédures", len(re.findall(r"\d{2}/20\d{2}", R[0]["reponse"])) >= 2),
                ("structure synthèse", contient(R[0]["reponse"], r"synth[eè]se|constat|risque|d[ée]cision"))]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seulement", default="")
    ap.add_argument("--pause", type=float, default=6)
    ap.add_argument("--recalculer", help="resultats.json d'une execution precedente : reapplique les controles sans "
                                         "nouvel appel au modele")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.recalculer:
        anciens = json.loads(pathlib.Path(a.recalculer).read_text(encoding="utf-8"))
        ctl_par_code = {s[0]: s[4] for s in SCENARIOS}
        for r in anciens:
            R = [{"reponse": e["reponse"], "outils": [{"outil": o} for o in e["outils"]], "erreur": e["erreur"]}
                 for e in r["echanges"]]
            try:
                r["controles"] = [{"controle": c, "ok": v} for c, v in ctl_par_code[r["code"]](R)]
            except Exception as e:
                r["controles"] = [{"controle": "controle : %s" % e, "ok": False}]
        ecrire(anciens)
        return
    choix = [s for s in SCENARIOS if not a.seulement or s[0] in a.seulement.split(",")]
    resultats = []
    for code, famille, libelle, echanges, controles in choix:
        hist, reps = [], []
        for q, doc in echanges:
            for essai in range(3):
                r = assistant.repondre(q, "jury", hist, document=doc)
                if not r.get("erreur"):
                    break
                print("  %s : %s ; nouvel essai dans 30 s" % (code, r["erreur"][:150]))
                time.sleep(30)
            reps.append(r)
            hist.append((q, r.get("reponse", ""), r.get("outils", [])))
            time.sleep(a.pause)
        try:
            ctl = controles(reps) if all(not x.get("erreur") for x in reps) else [("assistant disponible", False)]
        except Exception as e:  # un controle mal ecrit ne doit pas arreter le banc
            ctl = [("controle : %s" % e, False)]
        ok = sum(1 for _, v in ctl if v)
        print("%-7s %d/%d %s" % (code, ok, len(ctl), libelle))
        resultats.append({"code": code, "famille": famille, "libelle": libelle, "echanges": [
            {"question": q, "document": d[0] if d else None, "reponse": r.get("reponse", ""), "erreur": r.get("erreur", ""),
             "outils": outils(r), "modele": r.get("modele"), "duree": r.get("duree"),
             "avertissements": r.get("avertissements", [])} for (q, d), r in zip(echanges, reps)],
            "controles": [{"controle": c, "ok": v} for c, v in ctl]})
    (COPIE / "resultats.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    ecrire(resultats)
    print("Resultats :", COPIE / "resultats.json")


def ecrire(resultats):
    total = sum(len(r["controles"]) for r in resultats)
    ok = sum(1 for r in resultats for c in r["controles"] if c["ok"])
    L = ["# Évaluation selon le guide du jury (AgenticHack)", "",
         "Banc d'essai `outils/evaluer_jury.py`, exécuté le %s sur une copie de la base de production, avec le modèle "
         "réel. Contrôles automatiques réussis : **%d / %d**. Ce sont des indices (mots attendus, langue, outils "
         "appelés) : les réponses complètes sont reproduites ci-dessous pour un verdict humain." % (
             datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), ok, total), "",
         "| Code | Critère | Test | Contrôles | Modèle | Durée |", "|---|---|---|---|---|---|"]
    for r in resultats:
        n = sum(1 for c in r["controles"] if c["ok"])
        L.append("| %s | %s | %s | %d / %d | %s | %s s |" % (r["code"], r["famille"], r["libelle"], n, len(r["controles"]),
                                                           r["echanges"][-1]["modele"] or "—",
                                                           sum(e["duree"] or 0 for e in r["echanges"])))
    L += ["", "Critères évalués hors banc d'essai (démonstration) : reconnaissance vocale réelle (bouton « Dicter » de "
          "l'assistant, Edge ou Chrome), ergonomie de l'interface, choix techniques et extensibilité "
          "(`ARCHITECTURE.md`, sections 9 et 10).", ""]
    for r in resultats:
        L += ["## %s · %s : %s" % (r["code"], r["famille"], r["libelle"]), ""]
        for c in r["controles"]:
            L.append("- %s %s" % ("✅" if c["ok"] else "❌", c["controle"]))
        for e in r["echanges"]:
            L += ["", "**Question** : %s%s" % (e["question"], " (document joint : %s)" % e["document"] if e["document"] else ""),
                  "", "*Outils : %s · modèle : %s · %s s*" % (", ".join(e["outils"]) or "aucun", e["modele"], e["duree"]), ""]
            texte = e["reponse"] or ("ERREUR : " + e["erreur"])
            L += ["> " + x for x in texte.strip().split("\n")]
        L.append("")
    (RACINE / "EVALUATION_JURY.md").write_text("\n".join(L), encoding="utf-8")
    print("Ecrit : EVALUATION_JURY.md (%d / %d controles)" % (ok, total))


if __name__ == "__main__":
    main()
