"""Map two newly read public papers into a small, provenance-backed supplement."""
from pathlib import Path
import html
import json
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
research = ROOT / "research"
metadata_path = research / "integer_additional_crossref.json"
if metadata_path.exists():
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
else:
    # Raw metadata responses are intentionally ignored by Git. A fresh clone
    # can reproduce this optional curation step from the publisher's deposits.
    metadata = []
    for doi in ("10.1109/ESSCIRC59616.2023.10268725", "10.23919/DATE64628.2025.10993192"):
        request = urllib.request.Request("https://api.crossref.org/works/" + doi, headers={"User-Agent": "CIM-Literature-Research/1.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            metadata.append(json.load(response)["message"])
notes = json.loads((research / "integer_reading_notes.json").read_text(encoding="utf-8"))["papers"]
downloads = json.loads((research / "recovery_downloads.json").read_text(encoding="utf-8"))
records = []
for identifier, venue, year, category in (("10268725", "ESSCIRC", 2023, "exact_integer_macro"), ("10993192", "DATE", 2025, "synthesizable_digital_cim_methodology")):
    meta = next(m for m in metadata if m["DOI"].lower().endswith(identifier))
    note = next(n for n in notes if str(n.get("ieee_id")) == identifier)
    download = next(d for d in downloads if str(d.get("ieee_id")) == identifier and d.get("status") == "downloaded")
    records.append({
        "id": f"{venue}{year}_{identifier}", "ieee_id": identifier,
        "doi": meta["DOI"], "title": html.unescape(re.sub(r"<[^>]+>", "", meta["title"][0])),
        "venue": venue, "year": year, "category": category,
        "scope_status": "supplemental_method_reference_added_after_original_71_records",
        "authors": ", ".join(" ".join(filter(None, (a.get("given"), a.get("family")))) for a in meta.get("author", [])),
        "source_urls": [download["source_url"], "https://api.crossref.org/works/" + meta["DOI"], "https://ieeexplore.ieee.org/document/" + identifier + "/"],
        "note": "本次公开全文阅读后新增的补充方法参考，不改变ISSCC主线口径。" + ("作者稿为建模与版图生成评估，不是流片实测。" if venue == "DATE" else "包含6T SRAM数字CIM硅测量。"),
        "formal_publication_date_parts": meta.get("published-print", meta.get("published", {})).get("date-parts", [[year]])[0],
        "published_by_2026_12_02": True,
    })
(research / "fulltext_supplements.json").write_text(json.dumps({"as_of": "2026-12-02", "papers": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Prepared {len(records)} full-text supplements")
