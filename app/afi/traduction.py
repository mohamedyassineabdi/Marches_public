"""Interface arabe : les textes fixes des gabarits (noeuds de texte, infobulles, libelles affiches entre guillemets)
sont remplaces par leur traduction au chargement du gabarit, sans toucher aux expressions Jinja ni aux codes.

Le dictionnaire traductions_ar.json associe chaque texte francais (espaces normalises) a sa traduction. Un texte
absent du dictionnaire reste en francais : rien n'est traduit automatiquement par un modele.
"""
import json
import pathlib
import re

import jinja2

FICHIER = pathlib.Path(__file__).with_name("traductions_ar.json")
LETTRES = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
RE_BLOC_BRUT = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|\{#.*?#\})", re.S)
RE_JINJA = re.compile(r"(\{\{.*?\}\}|\{%.*?%\})", re.S)
RE_ATTR = re.compile(r'((?:title|placeholder|aria-label)=")([^"{}]*)(")')
RE_LITTERAL = re.compile(r"""(?P<q>['"])(?P<t>(?:(?!(?P=q)).)*?[A-Za-zÀ-ÿ](?:(?!(?P=q)).)*?)(?P=q)""")

_dico = None


def dictionnaire():
    global _dico
    if _dico is None:
        from . import i18n
        _dico = {cle(k): v for k, v in i18n.AR.items()}
        _dico.update({cle(i18n.FR.get(k, k)): v for k, v in i18n.AR.items()})
        _dico.update(json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else {})
    return _dico


def cle(t):
    return " ".join(t.split())


def traduire_texte(t, dico=None):
    """Garde les espaces de bord ; traduit le texte normalise s'il est connu."""
    dico = dictionnaire() if dico is None else dico
    k = cle(t)
    if not k or k not in dico:
        return t
    debut = t[:len(t) - len(t.lstrip())]
    fin = t[len(t.rstrip()):]
    return debut + dico[k] + fin


def _contenant(avant):
    """Crochet ouvrant le plus proche non referme avant la position ('(', '[', '{' ou None)."""
    profondeur = 0
    for c in reversed(avant):
        if c in ")]}":
            profondeur += 1
        elif c in "([{":
            if profondeur == 0:
                return c
            profondeur -= 1
    return None


def _litteraux(expr, dico, tuples_seulement=False):
    """Libelles affiches entre guillemets dans {{ ... }} : seulement des phrases (avec espace) connues du dictionnaire,
    jamais un operande de comparaison (==, !=, in) ni un argument de fonction ou de filtre."""
    def remplacer(m):
        texte = m.group("t")
        mot_affiche = texte[:1].isupper() or any(ord(c) > 127 for c in texte)
        if cle(texte) not in dico or (" " not in texte.strip() and not mot_affiche):
            return m.group(0)
        avant = expr[:m.start()].rstrip()
        apres = expr[m.end():].lstrip()
        if re.search(r"(==|!=|\bin|\bnot)$", avant) or re.match(r"(==|!=|in\b|not\b)", apres):
            return m.group(0)
        if _argument_de_fonction(avant):
            return m.group(0)
        if tuples_seulement and _contenant(avant) != "(":
            return m.group(0)  # boucle : seuls les libelles des paires (libelle, valeur) sont traduits
        return m.group("q") + traduire_texte(texte, dico).replace(m.group("q"), "’") + m.group("q")
    return RE_LITTERAL.sub(remplacer, expr)


RE_OPTION_SANS_VALEUR = re.compile(r"<option((?:(?!value=)[^>])*)>([^<{}]+)</option>")


def _argument_de_fonction(avant):
    """Vrai si le litteral est un argument d'appel (fonction, filtre, methode), faux dans un tuple ou une liste."""
    if not avant.endswith(("(", ",")):
        return False
    profondeur = 0
    for i in range(len(avant) - 1, -1, -1):
        c = avant[i]
        if c in ")]":
            profondeur += 1
        elif c in "([":
            if profondeur == 0:
                return c == "(" and i > 0 and (avant[i - 1].isalnum() or avant[i - 1] == "_")
            profondeur -= 1
    return False


def traduire_gabarit(source, dico=None):
    dico = dictionnaire() if dico is None else dico
    # Une option sans attribut value envoie son texte : la valeur d'origine est conservee avant traduction.
    source = RE_OPTION_SANS_VALEUR.sub(
        lambda m: '<option value="%s"%s>%s</option>' % (m.group(2).strip().replace('"', "&quot;"), m.group(1), m.group(2))
        if cle(m.group(2)) in dico else m.group(0), source)
    morceaux = RE_BLOC_BRUT.split(source)
    sortie = []
    for i, m in enumerate(morceaux):
        if i % 2:  # script, style, commentaire : inchanges
            sortie.append(m)
            continue
        parties = RE_JINJA.split(m)
        for j, p in enumerate(parties):
            if j % 2:
                if p.startswith("{{"):
                    parties[j] = _litteraux(p, dico)
                elif re.match(r"\{%-?\s*for\b", p):
                    parties[j] = _litteraux(p, dico, tuples_seulement=True)
            else:
                p = RE_ATTR.sub(lambda a: a.group(1) + traduire_texte(a.group(2), dico) + a.group(3), p)
                parties[j] = re.sub(r">([^<>]+)<", lambda x: ">" + _noeud(x.group(1), dico) + "<", p)
                parties[j] = _bords(parties[j], dico)
        sortie.append("".join(parties))
    return "".join(sortie)


def _noeud(t, dico):
    return traduire_texte(t, dico) if LETTRES.search(t) else t


def _bords(p, dico):
    """Texte statique coupe par une expression Jinja : debut avant la premiere balise, fin apres la derniere."""
    tete = re.match(r"^([^<>]*)(?=<|$)", p)
    if tete and tete.group(1) and LETTRES.search(tete.group(1)) and "<" in p:
        p = traduire_texte(tete.group(1), dico) + p[tete.end(1):]
    queue = re.search(r">([^<>]*)$", p)
    if queue and queue.group(1) and LETTRES.search(queue.group(1)):
        p = p[:queue.start(1)] + traduire_texte(queue.group(1), dico)
    if "<" not in p and ">" not in p and LETTRES.search(p):
        p = traduire_texte(p, dico)
    return p


class ChargeurArabe(jinja2.FileSystemLoader):
    def get_source(self, environment, template):
        source, chemin, a_jour = super().get_source(environment, template)
        return traduire_gabarit(source), chemin, a_jour


def segments(source):
    """Textes a traduire d'un gabarit (pour constituer le dictionnaire)."""
    res = []
    for i, m in enumerate(RE_BLOC_BRUT.split(source)):
        if i % 2:
            continue
        for j, p in enumerate(RE_JINJA.split(m)):
            if j % 2:
                if p.startswith("{{"):
                    res += [mm.group("t") for mm in RE_LITTERAL.finditer(p) if " " in mm.group("t").strip()]
                continue
            res += [a.group(2) for a in RE_ATTR.finditer(p)]
            res += re.findall(r">([^<>]+)<", p)
            tete = re.match(r"^([^<>]*)(?=<)", p)
            if tete:
                res.append(tete.group(1))
            queue = re.search(r">([^<>]*)$", p)
            if queue:
                res.append(queue.group(1))
            if "<" not in p and ">" not in p:
                res.append(p)
    return [cle(s) for s in res if LETTRES.search(s or "")]


# ------------------------------------------------------------------ valeurs affichees selon la langue de la page
import contextvars
import time

LANGUE = contextvars.ContextVar("langue", default="fr")
_regles = {"t": 0, "map": {}}


def libelles_regles():
    """Libelle francais d'une regle -> libelle arabe saisi dans le referentiel des delais (cache d'une minute)."""
    if time.time() - _regles["t"] > 60:
        from . import db
        try:
            _regles["map"] = {r["libelle"]: r["libelle_ar"] for r in db.lignes(
                "SELECT libelle, libelle_ar FROM regles WHERE COALESCE(libelle_ar,'')<>''")}
        except Exception:
            _regles["map"] = {}
        _regles["t"] = time.time()
    return _regles["map"]


def valeur(v):
    """Valeur technique affichee : accents en francais, traduction en arabe si elle est connue."""
    from . import i18n
    fr = i18n.afficher(v)
    if LANGUE.get() != "ar" or not isinstance(v, str):
        return fr
    dico = dictionnaire()
    return libelles_regles().get(v) or dico.get(cle(fr)) or dico.get(cle(v)) or fr


def traduire_libelle(texte):
    """Libelle passe par t() : dictionnaire de l'interface en complement de i18n.AR."""
    return dictionnaire().get(cle(texte or ""), texte)


# Phrases produites par le code (detail des calculs, organes) : formules courantes traduites, chiffres conserves.
PHRASES_AR = [
    (re.compile(r"^Point de d[ée]part : lendemain de l'ouverture \(([^)]+)\), comme le fichier Excel\.$"),
     r"نقطة الانطلاق: اليوم الموالي لفتح العروض (\1)، كما في ملف Excel."),
    (re.compile(r"^Point de d[ée]part : (\S+) \(jour non compte\)\.$"), r"نقطة الانطلاق: \1 (لا يُحتسب اليوم الأول)."),
    (re.compile(r"^(\d+) jours calendaires apres\.$"), r"\1 يوما تقويميا بعده."),
    (re.compile(r"^(\d+) jours calendaires avant\.$"), r"\1 يوما تقويميا قبله."),
    (re.compile(r"^(\d+) jours ouvrables apres ; jours non ouvrables ignores : (\d+)(?: \(dont feries : ([^)]*)\))?\.$"),
     r"\1 يوم عمل بعده؛ أيام غير محتسبة: \2"),
    (re.compile(r"^(\d+) jours ouvrables avant ; jours non ouvrables ignores : (\d+)(?: \(dont feries : ([^)]*)\))?\.$"),
     r"\1 يوم عمل قبله؛ أيام غير محتسبة: \2"),
    (re.compile(r"^Echeance un jour non ouvrable \((\S+)\) : reportee au (\S+)\.$"), r"يوافق الأجل يوم عطلة (\1): أُجّل إلى \2."),
    (re.compile(r"^Echeance : (\S+)\.$"), r"الأجل: \1."),
    (re.compile(r"^Penalite journaliere : (.+) / (\d+) = (.+) par jour\.$"), r"الغرامة اليومية: \1 / \2 = \3 في اليوم."),
    (re.compile(r"^Retard : (\d+) jour\(s\) ; montant brut = (.+)\.$"), r"التأخير: \1 يوم؛ المبلغ الخام = \2."),
    (re.compile(r"^Penalite retenue : (.+?)( \(plafond atteint\))?\.$"), r"الغرامة المعتمدة: \1\2."),
    (re.compile(r"^Avis préalable consultatif \(art\. 163\) ; seuil (\S+) jusqu'à (.+)$"),
     r"رأي مسبق استشاري (الفصل 163)؛ سقف \1 إلى حدود \2"),
    (re.compile(r"^Avis consultatif pour l'entreprise publique \(art\. 163\) ; montant au-delà de (.+)$"),
     r"رأي استشاري بالنسبة إلى المنشأة العمومية (الفصل 163)؛ مبلغ يتجاوز \1"),
    (re.compile(r"^Point de d[ée]part : (constatation des droits|régularisation du dossier) du (\S+) \(art\. 103\)\.$"),
     lambda m: "نقطة الانطلاق: %s بتاريخ %s (الفصل 103)." % (
         "معاينة الحقوق" if m.group(1).startswith("constat") else "تسوية الملف", m.group(2))),
]


def phrase(texte):
    """Phrase generee affichee dans la langue de la page (inchangee en francais ou si la formule est inconnue)."""
    if LANGUE.get() != "ar" or not isinstance(texte, str):
        return texte
    connu = dictionnaire().get(cle(texte))
    if connu:
        return connu
    for motif, rempl in PHRASES_AR:
        if motif.search(texte):
            return motif.sub(rempl, texte)
    from . import i18n
    return i18n.epure(texte) if re.search(r"\bArt\.|D[ée]cret 2014", texte) else texte
