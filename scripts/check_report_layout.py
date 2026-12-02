"""Check the current PDF's page geometry with Poppler; visual review is separate."""
from pathlib import Path
import hashlib
import json
import subprocess
import shutil
import xml.etree.ElementTree as ET
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "output/pdf/SRAM_DCIM_2020-2026_原文深化技术报告_第四轮深化版.pdf"
TEMP = ROOT / "tmp/pdfs/round4_final_layout"
TEMP.mkdir(parents=True, exist_ok=True)
bbox = TEMP / "bbox.html"
pdftotext = shutil.which("pdftotext")
pages = []
if pdftotext:
    subprocess.run([pdftotext, "-bbox-layout", str(PDF), str(bbox)], check=True, capture_output=True)
    tree = ET.parse(bbox)
    pages = tree.findall(".//{http://www.w3.org/1999/xhtml}page")
outside = []
for index, page in enumerate(pages, 1):
    width, height = float(page.attrib["width"]), float(page.attrib["height"])
    for word in page.findall(".//{http://www.w3.org/1999/xhtml}word"):
        a = word.attrib
        if float(a["xMin"]) < -0.5 or float(a["yMin"]) < -0.5 or float(a["xMax"]) > width + 0.5 or float(a["yMax"]) > height + 0.5:
            outside.append({"page": index, "text": word.text, "bbox": a})
reader = PdfReader(PDF)
short = []
footer_only = []
for index, page in enumerate(reader.pages, 1):
    page_text = page.extract_text() or ""
    if len(page_text.strip()) < 35:
        short.append(index)
    body = "\n".join(line for line in page_text.splitlines() if not line.startswith("SRAM DCIM ") and line.strip() != str(index)).strip()
    if not body and not len(page.images):
        footer_only.append(index)
result = {"file": PDF.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(), "pages": len(reader.pages), "geometry_pages_checked": len(pages), "text_out_of_bounds": outside if pdftotext else None, "geometry_status": "checked" if pdftotext else "not_executed: this runtime provides pdftoppm/pdfinfo but not pdftotext; visual review is separate", "short_pages": short, "footer_only_pages": footer_only, "renderer": "pypdf text/blank-page checks; Poppler visual rendering recorded separately", "visual_review_record": "research/final_pdf_visual_review_round4.json"}
(ROOT / "reports/PDF版面校验.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
if outside or short or footer_only or (pdftotext and len(pages) != len(reader.pages)):
    raise SystemExit(1)
