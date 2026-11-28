"""Evaluation du jeu de questions de test (T1.8) : l'article attendu est-il retrouve par la recherche ?

    python -I outils/evaluer_recherche.py              recherche seule (aucun appel externe)
    python -I outils/evaluer_recherche.py --assistant 10   en plus, 10 questions posees a l'assistant (Gemini)

Resultats : corpus/evaluation_recherche.csv et resume affiche (taux par langue, top 1 et top 5).
La recherche porte sur la base de l'application (variable AFI_DONNEES pour une autre base).
"""
import csv
import pathlib
import re
import sys
import time

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "app"))

from afi import assistant, db, referentiel  # noqa: E402

DECRET = {"jort_2014_022_fr", "jort_2014_022_ar", "mp_decret_2018_416_fr"}


def evaluer(questions, k=5):
    res = []
    for q in questions:
        r = referentiel.rechercher(q["question"], 8)
        rangs = [i for i, x in enumerate(r[:k], 1) if x["document_id"] in DECRET and x["article"] == q["article"]]
        res.append(dict(q, rang=rangs[0] if rangs else "", top1=bool(rangs and rangs[0] == 1), top5=bool(rangs),
                        premier="%s art. %s" % (r[0]["document_id"], r[0]["article"]) if r else ""))
    return res


def evaluer_assistant(questions):
    res = []
    for q in questions:
        debut = time.time()
        r = assistant.repondre(q["question"], "evaluation", [])
        texte = r.get("reponse") or r.get("erreur") or ""
        cite = bool(re.search(r"(art(icle)?\.?|الفصل|فصل)\s*%s\b" % q["article"], texte, re.I))
        res.append({"id": q["id"], "langue": q["langue"], "article": q["article"], "article_cite": cite,
                    "modele": r.get("modele", ""), "duree": round(time.time() - debut, 1), "erreur": r.get("erreur", "")})
    return res


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    db.initialiser()
    questions = list(csv.DictReader(open(RACINE / "app" / "tests" / "jeu_questions.csv", encoding="utf-8-sig"), delimiter=";"))
    res = evaluer(questions)
    sortie = RACINE / "corpus" / "evaluation_recherche.csv"
    with open(sortie, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]), delimiter=";")
        w.writeheader()
        w.writerows(res)
    print("Questions : %d" % len(res))
    for langue in ("fr", "ar", "tn", None):
        sel = [x for x in res if langue is None or x["langue"] == langue]
        print("  %-6s top 1 : %3d %%   top 5 : %3d %%   (%d questions)" % (
            langue or "total", 100 * sum(x["top1"] for x in sel) / len(sel), 100 * sum(x["top5"] for x in sel) / len(sel), len(sel)))
    rates = [x for x in res if not x["top5"]]
    if rates:
        print("Non retrouvees en top 5 : " + ", ".join("%s (art. %s ; 1er : %s)" % (x["id"], x["article"], x["premier"]) for x in rates))
    print("Detail : %s" % sortie)
    if "--assistant" in args:
        n = int(args[args.index("--assistant") + 1])
        pas = max(1, len(questions) // n)
        echantillon = questions[::pas][:n]
        ra = evaluer_assistant(echantillon)
        ok = sum(x["article_cite"] for x in ra)
        print("Assistant : article attendu cite dans %d reponses sur %d" % (ok, len(ra)))
        for x in ra:
            print("  %s %s art. %s : %s (%s, %s s) %s" % (x["id"], x["langue"], x["article"], "oui" if x["article_cite"] else "NON",
                                                     x["modele"], x["duree"], x["erreur"]))
        with open(RACINE / "corpus" / "evaluation_assistant.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ra[0]), delimiter=";")
            w.writeheader()
            w.writerows(ra)
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
