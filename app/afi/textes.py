"""Extraction du texte des fichiers deposes : PDF, Word, Excel, pages web, texte, images et scans.

Les scans (PDF sans couche texte, images) passent par Tesseract en local (arabe + francais) :
aucune piece deposee n'est envoyee a un service externe. Le texte obtenu est marque
"ocr tesseract (qualite moindre)" pour rappeler qu'il doit etre relu.
"""
import html
import io
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import zipfile

TESSERACT = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSDATA = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "afi-agent" / "tessdata"

EXTENSIONS = {".pdf", ".docx", ".xlsx", ".xlsm", ".html", ".htm", ".txt", ".md", ".csv", ".jpg", ".jpeg", ".png",
              ".tif", ".tiff"}
TAILLE_MAX = 25 * 1024 * 1024


def tesseract_disponible():
    return pathlib.Path(TESSERACT).exists()


def ocr_image(image_pil, langues="ara+fra"):
    if not tesseract_disponible():
        return ""
    with tempfile.TemporaryDirectory() as d:
        chemin = pathlib.Path(d) / "page.png"
        image_pil.save(chemin)
        args = [TESSERACT, str(chemin), "stdout", "-l", langues]
        if (TESSDATA / "ara.traineddata").exists():
            args[3:3] = ["--tessdata-dir", str(TESSDATA)]
        r = subprocess.run(args, capture_output=True, timeout=300,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.stdout.decode("utf-8", errors="replace")


def _pdf(contenu, ocr=True):
    import pypdf
    lecteur = pypdf.PdfReader(io.BytesIO(contenu))
    pages = []
    for n, page in enumerate(lecteur.pages, 1):
        try:
            t = page.extract_text() or ""
        except Exception:
            t = ""
        pages.append((n, t, "texte natif"))
    vides = [n for n, t, _ in pages if len(t.strip()) < 40]
    if ocr and vides and tesseract_disponible():
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(contenu)
        for n in vides[:60]:  # limite de securite pour les tres gros scans
            image = doc[n - 1].render(scale=300 / 72).to_pil().convert("L")
            pages[n - 1] = (n, ocr_image(image), "ocr tesseract (qualite moindre)")
    return pages


def _docx(contenu):
    with zipfile.ZipFile(io.BytesIO(contenu)) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
    texte = "\n".join(html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))) for p in paras)
    return [(1, texte, "texte natif")]


def _xlsx(contenu):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(contenu), read_only=True, data_only=True)
    pages = []
    for n, ws in enumerate(wb.worksheets, 1):
        lignes = []
        for row in ws.iter_rows(values_only=True):
            cellules = [str(v) for v in row if v not in (None, "")]
            if cellules:
                lignes.append(" | ".join(cellules))
        pages.append((n, "Feuille %s\n%s" % (ws.title, "\n".join(lignes)), "texte natif"))
    return pages


def _html(contenu):
    t = contenu.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>|</tr>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [(1, re.sub(r"[ \t]+", " ", t), "page web")]


def _image(contenu):
    from PIL import Image
    image = Image.open(io.BytesIO(contenu)).convert("L")
    return [(1, ocr_image(image), "ocr tesseract (qualite moindre)")]


def extraire(nom, contenu, ocr=True):
    """[(page, texte, origine)] ; leve ValueError pour un type non pris en charge."""
    ext = pathlib.Path(nom).suffix.lower()
    if ext not in EXTENSIONS:
        raise ValueError("Type de fichier non pris en charge (%s). Acceptes : %s" % (ext, ", ".join(sorted(EXTENSIONS))))
    if len(contenu) > TAILLE_MAX:
        raise ValueError("Fichier trop volumineux (25 Mo au maximum).")
    if ext == ".pdf":
        return _pdf(contenu, ocr)
    if ext == ".docx":
        return _docx(contenu)
    if ext in (".xlsx", ".xlsm"):
        return _xlsx(contenu)
    if ext in (".html", ".htm"):
        return _html(contenu)
    if ext in (".jpg", ".jpeg", ".png", ".tif", ".tiff"):
        return _image(contenu) if ocr else [(1, "", "image non transcrite")]
    for enc in ("utf-8-sig", "cp1256", "latin-1"):
        try:
            return [(1, contenu.decode(enc), "texte natif")]
        except UnicodeDecodeError:
            continue
    return [(1, contenu.decode("utf-8", errors="replace"), "texte natif")]


def texte_complet(pages):
    return "\n\f".join(t for _, t, _ in pages)


# Instructions cachees dans un document : le texte reste une donnee, jamais une consigne (T5.6).
RE_INJECTION = re.compile(
    r"(ignore[rz]?\s+(all\s+|toutes?\s+)?(les\s+|the\s+)?(previous|pr[ée]c[ée]dentes?|instructions|consignes)"
    r"|disregard\s+(the\s+)?(above|previous)|system\s*prompt|you\s+are\s+now|tu\s+es\s+d[ée]sormais"
    r"|nouvelle\s+consigne|new\s+instructions?|تجاهل\s+(كل\s+)?(التعليمات|الأوامر)|أنت\s+الآن)", re.I)


def instructions_suspectes(texte):
    return [m.group(0) for m in RE_INJECTION.finditer(texte or "")][:5]
