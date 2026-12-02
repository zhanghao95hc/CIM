"""Recover explicitly public floating-point primary sources, without browser credentials."""
from pathlib import Path
from urllib.request import urlopen, Request
from datetime import date
import hashlib
import json
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://mn.cs.tsinghua.edu.cn/xinwang/PDF/papers/2025_A%2028-nm%2017.83-62.84%20TFLOPSW%20Broadcast-Alignment%20Floating-Point%20CIM%20Macro%20with%20Non-2s-Complement%20MAC%20for%20CNNs%20and%20Transformers.pdf"
SOURCES = [
    ("10904738", "author", "library/01_ISSCC/2025/02_浮点与新数值格式/2025_10904738_author.pdf", SOURCE),
    ("OCP_MX_1.0", "official_standard", "library/00_Standards/OCP_Microscaling_Formats_v1.0_2023.pdf", "https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf/"),
    ("POSIT_2022", "official_standard", "library/00_Standards/Posit_Standard_2022.pdf", "https://posithub.org/docs/posit_standard-2.pdf"),
]

def main():
    outputs, standards = [], []
    extracted = ROOT / "research/extracted_fulltext"
    extracted.mkdir(parents=True, exist_ok=True)
    for ident, version, rel, url in SOURCES:
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            if not target.exists():
                payload = urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
                if not payload.startswith(b"%PDF-"):
                    raise ValueError("Non-PDF response")
                target.write_bytes(payload)
            payload = target.read_bytes()
            if not payload.startswith(b"%PDF-"):
                raise ValueError("Non-PDF local file")
            reader = PdfReader(target)
            item = dict(ieee_id=ident, version=version, path=rel, bytes=len(payload), pages=len(reader.pages), sha256=hashlib.sha256(payload).hexdigest(), source_url=url, downloaded_date="2026-12-02", status="verified_pdf", acquisition="public_author_or_official_source_no_browser_session")
            (extracted / (ident + "_" + version + ".txt")).write_text("\n\n".join(f"=== PDF page {i+1} ===\n" + (p.extract_text() or "") for i, p in enumerate(reader.pages)), encoding="utf-8")
            print(ident, len(payload), len(reader.pages), item["sha256"])
        except Exception as exc:
            item = dict(ieee_id=ident, source_url=url, status="not_downloaded", issue=f"{type(exc).__name__}: {exc}")
            print(ident, item["issue"])
        (standards if version == "official_standard" else outputs).append(item)
    (ROOT / "research/floating_downloads.json").write_text(json.dumps(outputs, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "research/numeric_standards_downloads.json").write_text(json.dumps(standards, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
