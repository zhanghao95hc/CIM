"""Validate specifically recorded browser downloads and archive inside the project."""
from pathlib import Path
import hashlib
import json
import shutil
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
manifest_path = ROOT / "research/round2_ieee_downloads.json"
entries = json.loads(manifest_path.read_text(encoding="utf-8"))
papers = {p["ieee_id"]: p for p in json.loads((ROOT / "reports/文献总台账.json").read_text(encoding="utf-8"))["papers"]}
for entry in entries:
    source = Path(entry["path"])
    if not source.is_absolute():
        source = ROOT / source
    raw = source.read_bytes()
    if not raw.startswith(b"%PDF-"):
        raise ValueError(f"Not a PDF: {source}")
    reader = PdfReader(source)
    if not reader.pages:
        raise ValueError(f"No PDF pages: {source}")
    paper = papers[entry["ieee_id"]]
    is_jssc = paper["venue"] == "JSSC" or "journal of solid-state circuits" in paper["venue"].lower()
    group = "01_ISSCC" if "ISSCC" in paper["venue"] else "02_JSSC" if is_jssc else "03_其他会议期刊"
    target = ROOT / "library" / group / str(paper["year"]) / paper["classification"] / f"{paper['year']}_{entry['ieee_id']}_ieee.pdf"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() != raw:
        raise ValueError(f"Refuse to overwrite different existing PDF: {target}")
    if source.resolve() != target.resolve():
        shutil.copy2(source, target)
    entry.update(path=target.relative_to(ROOT).as_posix(), bytes=len(raw), pages=len(reader.pages), sha256=hashlib.sha256(raw).hexdigest(), status="verified_pdf")
    text_path = ROOT / "research/extracted_fulltext" / f"{entry['ieee_id']}.txt"
    text_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.write_text("\n\n".join(f"--- PDF page {i+1} ---\n" + (page.extract_text() or "") for i, page in enumerate(reader.pages)), encoding="utf-8")
    print(entry["ieee_id"], entry["pages"], entry["bytes"], entry["sha256"])
manifest_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
