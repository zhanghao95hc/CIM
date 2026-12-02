"""Build a provenance-preserving catalogue from curated literature records.

Run with the bundled Python runtime (pypdf and reportlab).
This script only organizes local files; it does not use browser credentials.
"""
from __future__ import annotations
import collections
import calendar
import datetime
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)
CUTOFF = "2026-12-02"
CUTOFF_DATE = datetime.date.fromisoformat(CUTOFF)

# A PDF on disk does not prove that an agent has read it. These seven records
# have explicit review evidence from the current research work.
REVIEWED_PAPERS = {
    "9365766": "已审阅 IEEE 原文技术与测量内容并核对关键图表",
    "9731754": "已审阅 IEEE 原文技术与测量内容并核对关键图表",
    "11409250": "已审阅 IEEE 原文技术与测量内容并核对关键图表",
    "9731659": "已审阅公开原文技术与测量内容并核对关键图表",
    "10266328": "已核对原文技术与测量段落及关键图表，非逐页逐字精读",
    "10436137": "已核对原文技术与测量段落及关键图表，非逐页逐字精读",
    "10904738": "已审阅作者原文技术与测量内容并核对关键图表",
}

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def strings(v):
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x) for x in v if x]
    if isinstance(v, dict):
        return [f"{k}: {x}" for k, x in v.items() if x is not None]
    return [str(v)] if v else []

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s or "")))).strip()

def canonical_doi(value):
    return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(value or "").strip(), flags=re.I).lower()

def mdcell(value):
    """Keep one physical line per table row and preserve literal pipe characters."""
    return clean(value).replace("|", r"\|")

def mdrow(values):
    return "| " + " | ".join(mdcell(value) for value in values) + " |"

def date_parts(value):
    if isinstance(value, dict):
        value = value.get("date-parts", [None])[0]
    return list(value) if isinstance(value, (list, tuple)) and value else None

def date_latest(parts):
    if not parts:
        return None
    if len(parts) == 1:
        return datetime.date(parts[0], 12, 31)
    if len(parts) == 2:
        return datetime.date(parts[0], parts[1], calendar.monthrange(parts[0], parts[1])[1])
    return datetime.date(*parts[:3])

# Keep formal issue dates and independently confirmed first-online dates apart.
publication_metadata = {}
for filename in ("companion_crossref_metadata.json", "recent_crossref.json", "recent_jssc_crossref.json", "oneshot_crossref.json"):
    path = RESEARCH / filename
    if not path.exists():
        continue
    obj = read(path)
    rows = obj if isinstance(obj, list) else [obj] if "DOI" in obj else obj.values()
    for row in rows:
        if isinstance(row, dict) and row.get("DOI") and not row.get("error"):
            key = canonical_doi(row["DOI"])
            publication_metadata.setdefault(key, {}).update(row)

# Verified directly against the publisher's Crossref registration during this
# audit; this late-added record was absent from the saved five-item JSSC batch.
publication_metadata.setdefault("10.1109/jssc.2026.3684745", {}).update({
    "published-print": {"date-parts": [[2026, 9]]},
    "volume": "61", "issue": "9", "page": "5069-5083",
    "metadata_url": "https://api.crossref.org/works/10.1109/JSSC.2026.3684745",
})

previous_manifest_path = OUT / "原文文件校验.json"
previous_files = read(previous_manifest_path) if previous_manifest_path.exists() else []

def unique(items):
    return list(dict.fromkeys(x for x in items if x))

data = [read(RESEARCH / f) for f in (
    "early_2020_2023.json", "recent_2024_2026.json", "companions.json")]
pool = []
for source, obj in zip(("early", "recent", "companions"), data):
    for field in ("papers", "related_papers", "jssc", "supplemental", "records"):
        for rec in obj.get(field, []):
            pool.append((source, field, rec))

merged = {}
# DOI aliases allow a metadata-only record to join the matching article-number
# record without accidentally merging conference and journal versions.
doi_to_ieee = {}
for _, _, r in pool:
    doi, ieee = canonical_doi(r.get("doi")), str(r.get("ieee_id") or "")
    if doi and ieee:
        if doi in doi_to_ieee and doi_to_ieee[doi] != ieee:
            raise ValueError(f"Conflicting IEEE IDs for DOI {doi}")
        doi_to_ieee[doi] = ieee
for source, field, r in pool:
    doi = canonical_doi(r.get("doi"))
    ieee = str(r.get("ieee_id") or doi_to_ieee.get(doi) or "")
    identifier = ieee or doi or str(r.get("id") or r.get("key"))
    if identifier not in merged:
        merged[identifier] = dict(
            ieee_id=ieee, doi=doi,
            title=clean(r.get("title")), year=r.get("year"), venue=r.get("venue", ""),
            paper_no=r.get("paper_no") or r.get("session", ""),
            original_id=r.get("id") or r.get("key", identifier),
            categories=[], scopes=[], authors=[], institutions=[], sources=[], metrics=[],
            architectures=[], analyses=[], caveats=[], relations=[], reading_notes=[],
            provenance=[], files=[], publication_evidence=[],
        )
    p = merged[identifier]
    if p["doi"] and doi and p["doi"] != doi:
        raise ValueError(f"Conflicting DOIs for IEEE article {identifier}")
    p["doi"] = p["doi"] or doi
    p["paper_no"] = p["paper_no"] or r.get("paper_no") or r.get("session", "")
    p["categories"] += strings(r.get("category"))
    p["scopes"] += strings(r.get("scope_status") or r.get("scope") or r.get("priority"))
    p["authors"] += strings(r.get("authors"))
    p["institutions"] += strings(r.get("affiliations") or r.get("institutions"))
    for k in ("source_urls", "sources", "primary_sources"):
        p["sources"] += strings(r.get(k))
    p["sources"] += strings(r.get("url"))
    for k in ("headline_metrics", "metrics", "reported_metrics"):
        p["metrics"] += strings(r.get(k))
    if r.get("precision"):
        p["metrics"] += ["精度: " + str(r["precision"])]
    if r.get("process_nm") is not None:
        p["metrics"] += [f"工艺: {r['process_nm']} nm"]
    if r.get("capacity_kbit") is not None:
        p["metrics"] += [f"容量: {r['capacity_kbit']} Kbit"]
    p["architectures"] += strings(r.get("architecture"))
    p["analyses"] += strings(r.get("analysis")) + strings(r.get("note"))
    for k in ("caveats", "measurement_caveats", "unknowns"):
        p["caveats"] += strings(r.get(k))
    for k in ("relation", "conference_journal_relation", "jssc_doi"):
        p["relations"] += strings(r.get(k))
    for k in ("reading", "reading_status", "evidence", "metadata_source"):
        p["reading_notes"] += strings(r.get(k))
    for key in ("formal_publication_date_parts", "first_online_date_parts", "first_online_date_source", "available_before_cutoff_evidence", "year_basis", "published_by_2026_12_02"):
        if r.get(key) is not None:
            p[key] = r[key]
    if r.get("published_by_2026_12_02"):
        p["publication_evidence"].append("Curated publication-date audit confirms availability by 2026-12-02")
    p["provenance"].append({"source":source, "collection":field, "record":r})

papers = sorted(merged.values(), key=lambda x:(x.get("year") or 0, "ISSCC" not in x["venue"], x["venue"], x["paper_no"], x["ieee_id"]))

def classify(p):
    text = " ".join([p["title"]] + p["categories"]).lower()
    # A substring test for "ising" also matches "denoising" in MAC diffusion
    # accelerators. Match the scientific term rather than its letter sequence.
    if re.search(r"(^|[^a-z])ising([^a-z]|$)", text) or any(x in text for x in ("pathfind", "path-search", "non_mac", "non-mac", "cim-spin", "vip-sat")):
        return "07_非MAC与边界应用"
    if any(x in text for x in ("compiler", "synthesiz", "custom_latch", "industrial_")):
        return "06_先进工艺与可综合设计"
    if any(x in text for x in ("ecc", "reliability", "error-tolerant", "asil")):
        return "05_可靠性与容错"
    if any(x in text for x in ("output-stationary", "systolic", "dataflow", "partial sum", "product-cache", "pro-cache")):
        return "04_数据流与存储复用"
    if any(x in text for x in ("system", "processor", "accelerator", "tensorcim", "imcu", "beyond-nn", "asr", "vecim", "neural engine", "系统评估")):
        return "03_系统与应用加速"
    if any(x in text for x in ("floating", "float", "bf16", "posit", "mxfp", "fp_", "fp8")):
        return "02_浮点与新数值格式"
    if any(x in text for x in ("approx", "multiply-less", "dimca", "multiplier-less")):
        return "01B_近似数字计算"
    if any(x in text for x in ("transformer", "llm-cim", "mlperf", "workloads")):
        return "03_系统与应用加速"
    return "01A_精确整数计算"

for p in papers:
    for field in ("categories", "scopes", "authors", "institutions", "sources", "metrics", "architectures", "analyses", "caveats", "relations", "reading_notes"):
        p[field] = unique(p[field])
    p["classification"] = classify(p)
    p["publisher_url"] = f"https://ieeexplore.ieee.org/document/{p['ieee_id']}/" if p["ieee_id"] else "https://doi.org/" + p["doi"]
    p["sources"] = unique([p["publisher_url"]] + p["sources"])
    p["download_status"] = "尚未取得全文"
    p["reading_level"] = "元数据或官方材料评析，待全文核对"
    meta = publication_metadata.get(canonical_doi(p["doi"]), {})
    formal = p.get("formal_publication_date_parts") or date_parts(meta.get("published-print")) or date_parts(meta.get("published"))
    online = p.get("first_online_date_parts") or date_parts(meta.get("published-online"))
    if formal:
        p["formal_publication_date_parts"] = formal
        p["publication_evidence"].append("Publisher-deposited Crossref formal publication date: " + "-".join(map(str, formal)))
        if meta.get("metadata_url"):
            p["publication_evidence"].append(meta["metadata_url"])
    if online:
        p["first_online_date_parts"] = online
    # Crossref "created" is DOI registration time, not proof of online publication.
    if meta.get("created"):
        p["doi_registration_date_parts"] = date_parts(meta["created"])
    for key in ("volume", "issue", "page"):
        if meta.get(key):
            p["pages" if key == "page" else key] = meta[key]
    formal_end, online_end = date_latest(formal), date_latest(online)
    if formal_end and formal_end <= CUTOFF_DATE:
        p["year"] = formal[0]
        p["year_basis"] = "formal_volume_issue_or_conference_year"
        p["published_by_2026_12_02"] = True
    elif online_end and online_end <= CUTOFF_DATE:
        p["year"] = online[0]
        p["year_basis"] = "early_access_year; formal publication date retained separately"
        p["published_by_2026_12_02"] = True
    elif formal_end and formal_end > CUTOFF_DATE and not p.get("published_by_2026_12_02"):
        raise ValueError(f"Publication is after the cutoff without confirmed early access: {p['ieee_id']}")
    p["publication_evidence"] = unique(p["publication_evidence"])

by_id = {p["ieee_id"]:p for p in papers}
known_files = [
    ("9365766", "library/16.4_An_89TOPS_W_and_16.3TOPS_mm2_All-Digital_SRAM-Based_Full-Precision_Compute-In_Memory_Macro_in_22nm_for_Machine-Learning_Edge_Applications.pdf", "ieee", "https://ieeexplore.ieee.org/document/9365766/"),
    ("9731754", "library/A_5-nm_254-TOPS_W_221-TOPS_mm2_Fully-Digital_Computing-in-Memory_Macro_Supporting_Wide-Range_Dynamic-Voltage-Frequency_Scaling_and_Simultaneous_MAC_and_Write_Operations.pdf", "ieee", "https://ieeexplore.ieee.org/document/9731754/"),
    ("11409250", "library/A_16nm_1Mb_1-to-8b-Configurable_444.21TOPS_W_Fully_Digital_SRAM_Compute-in-Memory_Macro_for_Hybrid_SNN-CNN_Edge_Computing.pdf", "ieee", "https://ieeexplore.ieee.org/document/11409250/"),
    ("9731659", "research/primary_early/isscc2022_DIMC_author.pdf", "author", "https://par.nsf.gov/servlets/purl/10342205"),
    ("10266328", "research/primary_companions/JSSC2024_10266328_DIMCA.pdf", "repository", "https://par.nsf.gov/servlets/purl/10526027"),
    ("10436137", "research/primary_companions/JSSC2024_10436137_iMCU.pdf", "repository", "https://par.nsf.gov/servlets/purl/10526028"),
    ("10904738", "research/primary_recent/ISSCC2025_14_3_author.pdf", "author", "https://mn.cs.tsinghua.edu.cn/xinwang/PDF/papers/2025_A%2028-nm%2017.83-62.84%20TFLOPSW%20Broadcast-Alignment%20Floating-Point%20CIM%20Macro%20with%20Non-2s-Complement%20MAC%20for%20CNNs%20and%20Transformers.pdf"),
]
for p in papers:
    for prov in p["provenance"]:
        r = prov["record"]
        local = r.get("local_pdf") or r.get("primary_path")
        if local and "presentation" not in str(r.get("primary_kind", "")).lower() and "talk" not in str(local).lower():
            source_url = r.get("download_url") or r.get("primary_url")
            if not source_url:
                source_url = next((u for u in p["sources"] if ".pdf" in u.lower() and "ieeexplore.ieee.org" not in u.lower()), "")
            version = "repository" if r.get("download_status") == "downloaded_public_repository" else "author"
            known_files.append((p["ieee_id"], local, version, source_url))

file_manifest = []
seen_hashes = {}
for identifier, source_file, version, url in known_files:
    if identifier not in by_id:
        continue
    p = by_id[identifier]
    source = Path(source_file)
    if not source.is_absolute():
        source = ROOT / source
    stem = f"{p['year']}_{p['ieee_id']}_{version}.pdf"
    # Solid-State Circuits Letters is a separate journal from JSSC.
    is_jssc = p["venue"] == "JSSC" or "journal of solid-state circuits" in p["venue"].lower()
    group = "01_ISSCC" if "ISSCC" in p["venue"] else "02_JSSC" if is_jssc else "03_其他会议期刊"
    destination = ROOT / "library" / group / str(p["year"]) / p["classification"] / stem
    if not source.exists() and destination.exists():
        source = destination
    if not source.exists():
        previous = next((f for f in previous_files if f["ieee_id"] == identifier and f["version"] == version and (ROOT / f["path"]).exists()), None)
        if previous:
            source = ROOT / previous["path"]
    if not source.exists():
        # Recover our classified originals even when the previous manifest was
        # removed. Restrict the search to this article's generated PDF names.
        matches = sorted((ROOT / "library").rglob(f"{p['year']}_{identifier}_*.pdf"))
        source = next((candidate for candidate in matches if candidate.name.endswith(f"_{version}.pdf")), source)
    if not source.exists():
        continue
    raw = source.read_bytes()
    if not raw.startswith(b"%PDF-"):
        raise ValueError(f"Not a PDF: {source}")
    sha = hashlib.sha256(raw).hexdigest()
    if sha in seen_hashes:
        if seen_hashes[sha] != identifier:
            raise ValueError(f"Same PDF attributed to different articles: {identifier} and {seen_hashes[sha]}")
        continue
    seen_hashes[sha] = identifier
    reader = PdfReader(source)
    if not len(reader.pages):
        raise ValueError(f"Empty PDF: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source != destination:
        shutil.copy2(source, destination)
    entry = dict(ieee_id=identifier, version=version, path=destination.relative_to(ROOT).as_posix(), bytes=len(raw), pages=len(reader.pages), sha256=sha, source_url=url or p["publisher_url"], downloaded_date=CUTOFF)
    p["files"].append(entry)
    file_manifest.append(entry)
    p["download_status"] = "已下载 IEEE 正式原版" if any(f["version"] == "ieee" for f in p["files"]) else "已下载作者或机构公开全文"
    # Reading is a separate assertion from the existence of a downloaded file.
    p["reading_level"] = REVIEWED_PAPERS.get(identifier, "已取得完整 PDF；尚待原文阅读与图表核对")
    extract = ROOT / "research" / "extracted_fulltext" / f"{identifier}.txt"
    extract.parent.mkdir(parents=True, exist_ok=True)
    extract.write_text("\n\n".join(f"--- PDF page {i+1} ---\n"+(page.extract_text() or "") for i,page in enumerate(reader.pages)),encoding="utf-8")

# Move only our known root-level library originals into their classified locations.
# Resolve both paths before the move; never walk or move a parent directory.
for identifier, source_file, version, url in known_files:
    source = ROOT / source_file
    if source.exists() and source.parent == ROOT / "library":
        target_entry = next((x for x in file_manifest if x["ieee_id"]==identifier),None)
        if target_entry:
            target = (ROOT / target_entry["path"]).resolve()
            assert target.is_relative_to((ROOT / "library").resolve())
            if source.read_bytes() == target.read_bytes():
                source.unlink()

# Remove only superseded copies generated by this catalogue itself. This makes a
# corrected classification idempotent without deleting unknown library files.
for old in previous_files:
    current = next((f for f in file_manifest if f["ieee_id"] == old["ieee_id"] and f["version"] == old["version"] and f["sha256"] == old["sha256"]), None)
    if not current or current["path"] == old["path"]:
        continue
    old_path, new_path = (ROOT / old["path"]).resolve(), (ROOT / current["path"]).resolve()
    library_root = (ROOT / "library").resolve()
    assert old_path.is_relative_to(library_root) and new_path.is_relative_to(library_root)
    if old_path.is_file() and new_path.is_file() and old_path.read_bytes() == new_path.read_bytes():
        old_path.unlink()

# Link explicit conference/journal relations while retaining both publications.
article_by_doi = {canonical_doi(p["doi"]): p for p in papers}
article_by_original_id = {str(prov["record"].get("id") or prov["record"].get("key")): p for p in papers for prov in p["provenance"]}
for p in papers:
    related = []
    for relation in p["relations"]:
        target = article_by_original_id.get(relation.strip())
        if target and target is not p:
            related.append(target["ieee_id"])
        for doi in re.findall(r"10\.\d{4,9}/[A-Za-z0-9./_-]+", relation):
            target = article_by_doi.get(canonical_doi(doi).rstrip("."))
            if target and target is not p:
                related.append(target["ieee_id"])
        for ieee in re.findall(r"(?<!\d)(\d{7,8})(?!\d)", relation):
            if ieee in by_id and ieee != p["ieee_id"]:
                related.append(ieee)
    p["related_publication_ids"] = unique(related)
for p in papers:
    for ieee in list(p["related_publication_ids"]):
        by_id[ieee]["related_publication_ids"] = unique(by_id[ieee]["related_publication_ids"] + [p["ieee_id"]])

exclusions = []
for obj in data:
    for key in ("exclusions_or_boundaries", "excluded_or_boundary", "important_exclusions"):
        for r in obj.get(key, []):
            exclusions.append(r if isinstance(r,dict) else {"id":"", "reason":str(r)})

attempts = {
    "9731545":"IEEE iframe 原文下载多次超时；正文页面可访问。",
    "10067555":"IEEE iframe 原文下载超时。",
    "9373949":"IEEE iframe 原文下载超时。",
    "10454556":"IEEE iframe 原文下载超时。",
    "10454567":"IEEE iframe 原文下载多次超时；已阅读 IEEE HTML 正文，尚缺原始 PDF。",
}
for p in papers:
    if p["ieee_id"] in attempts:
        p["download_attempt_note"] = attempts[p["ieee_id"]]
    if p["ieee_id"] == "10454567" and not p["files"]:
        p["reading_level"] = "已阅读 IEEE HTML 正文和作者讲稿，PDF 未取得"
        p["caveats"] += ["IEEE HTML 正文确认：83.23TFLOPS/W 为 POSIT(8,1)，0.55V/78MHz；芯片1.41mm²。BRPU/CPCS/CASU局部收益依论文基线，不能当完整系统加速倍数。"]

manifest = dict(as_of=CUTOFF, scope="2020—2026 ISSCC SRAM DCIM 主线与精选 JSSC/VLSI/CICC 补充；主集含明示的工业锁存器数字 CIM、系统及非MAC邻近分组。", completeness="阶段性检索成果；尚未取得全部原文，不宣称穷尽。", record_count=len(papers), downloaded_papers=sum(bool(p["files"]) for p in papers), ieee_originals=sum(any(f["version"]=="ieee" for f in p["files"]) for p in papers), papers=papers, exclusions=exclusions)
(OUT / "文献总台账.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
(OUT / "原文文件校验.json").write_text(json.dumps(file_manifest,ensure_ascii=False,indent=2),encoding="utf-8")

def mdlist(vals):
    return "\n".join("- " + v.replace("\n", " ") for v in vals) or "- 尚待全文核实。"

lines = ["# 逐篇文献分析",f"\n截止 {CUTOFF}。共 {len(papers)} 条去重记录，{manifest['downloaded_papers']} 篇有本地论文全文。总记录包含会议/期刊不同版本、系统、非MAC及存储域待确认候选，不能理解为 {len(papers)} 篇严格 SRAM DCIM 或独立流片；会议/期刊关系见各条。", "\n本文件由可追溯的整理记录生成。已取得原文与仅根据摘要/官方材料的评析明确分开，未知测量条件不补猜。"]
for n,p in enumerate(papers,1):
    lines += [f"\n## {n:02d}. {p['year']} · {p['venue']} {p['paper_no']} · {p['title']}", f"\n- 分类：{p['classification']}", f"- DOI：[{p['doi']}](https://doi.org/{p['doi']})",f"- IEEE：[出版记录]({p['publisher_url']})",f"- 全文状态：{p['download_status']}",f"- 阅读深度：{p['reading_level']}"]
    for f in p["files"]:
        lines += [f"- 本地全文：[{f['version']}，{f['pages']}页](../{f['path']})"]
    if p.get("formal_publication_date_parts"):
        lines += ["- 正式出版日期：" + "-".join(map(str, p["formal_publication_date_parts"])) + "；年份按正式卷期或会议记录。"]
    if p.get("first_online_date_parts"):
        lines += ["- 已确认首次在线日期：" + "-".join(map(str, p["first_online_date_parts"]))]
    if p.get("related_publication_ids"):
        lines += ["- 相关版本 IEEE ID：" + "、".join(p["related_publication_ids"])]
    if p["authors"]:
        lines += ["- 作者：" + "; ".join(p["authors"])]
    if p["institutions"]:
        lines += ["- 机构：" + "; ".join(p["institutions"])]
    for title,key in (("架构与数据通路","architectures"),("指标与工作条件","metrics"),("技术分析与适用范围","analyses"),("限制与待核实项","caveats"),("版本关系","relations")):
        if p[key]:
            lines += [f"\n### {title}\n",mdlist(p[key])]
    lines += ["\n### 来源\n",mdlist([f"[来源 {i+1}]({u})" for i,u in enumerate(p["sources"])])]
(OUT / "逐篇文献分析.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

dl = ["# 全文下载台账",f"\n截止 {CUTOFF}，{len(papers)} 条文献记录中，{manifest['downloaded_papers']} 篇已取得完整论文 PDF，其中 {manifest['ieee_originals']} 篇为登录 IEEE 会话取得的正式原版。其余成功项为作者/机构公开全文。", "\n讲稿、press kit、议程不计入论文全文数。下载成功以文件头、可解析页数、字节数及 SHA-256 校验为准。", "\n## 已下载\n", "| 年份/IEEE ID | 版本 | 页数 | 本地文件 |", "| --- | --- | --- | --- |"]
for f in file_manifest:
    p=by_id[f["ieee_id"]]
    dl += [mdrow((f"{p['year']} / {f['ieee_id']}", f['version'], f['pages'], f"[PDF](../{f['path']})"))]
dl += ["\n## 待下载\n", "IEEE 下载接口在取得前三篇后对多篇持续超时；用户反馈未看到多文件下载提示。未测试的记录标为待取得，不能把它们全部解释成权限不足或下载失败。\n", "| 年份/会场 | 论文 | 状态/实测问题 |", "| --- | --- | --- |"]
for p in papers:
    if not p["files"]:
        dl += [mdrow((f"{p['year']} / {p['venue']} {p['paper_no']}", f"[{p['title']}]({p['publisher_url']})", p.get('download_attempt_note','待取得全文；尚无成功的 PDF 文件。')))]
(OUT / "全文下载台账.md").write_text("\n".join(dl)+"\n",encoding="utf-8")

bib=[]
for p in papers:
    key="IEEE"+p["ieee_id"] if p["ieee_id"] else re.sub(r"[^a-zA-Z0-9]","",p["doi"])
    esc=lambda s:str(s).replace("&",r"\&").replace("%",r"\%").replace("_",r"\_")
    bib += [f"@{'article' if 'JSSC' in p['venue'] or 'Journal' in p['venue'] else 'inproceedings'}{{{key},",f"  title = {{{esc(p['title'])}}},",f"  year = {{{p['year']}}},",f"  {'journal' if 'Journal' in p['venue'] or p['venue']=='JSSC' else 'booktitle'} = {{{esc(p['venue'])}}},",f"  doi = {{{p['doi']}}},",f"  url = {{{p['publisher_url']}}},",f"  note = {{{esc('See catalogue for conference/journal relation and verification status')}}}","}\n"]
(OUT / "references.bib").write_text("\n".join(bib),encoding="utf-8")

scope = ["# 文献范围与排除清单",f"\n检索窗口：2020—2026；截止 {CUTOFF}。用户选择：以 ISSCC SRAM DCIM 为主，补齐对应 JSSC 扩展版和关键 VLSI/CICC 论文。", "\n已查：IEEE出版记录、DOI登记元数据、ISSCC各年度官方议程/press kit、作者或机构出版目录；除 memory/CIM session，还查 Transformer、ML、数字处理器会场。补充文献为精选，不代表所有期刊/会议文章。", "\n主目录包含严格 SRAM DCIM、需要单列的逻辑存储单元式工业DCIM、系统及非MAC邻近文献；各条 scope 与 category 均保留在JSON，不应把总数理解为严格6T SRAM精确MAC论文数。", "\n2020 年已检索；本轮尚未确认严格主集的纯数字SRAM神经网络MAC论文。CIM-Spin列邻近应用；不能据此断言该年不存在相关成果。", "\n## 年度记录\n", "| 年份 | ISSCC记录 | 补充记录 | 有全文 |", "| --- | --- | --- | --- |"]
for y in range(2020,2027):
    ys=[p for p in papers if p["year"]==y]
    iss=sum("ISSCC" in p["venue"] for p in ys)
    scope += [f"| {y} | {iss} | {len(ys)-iss} | {sum(bool(p['files']) for p in ys)} |"]
scope += ["\n## 排除或边界候选\n"]
for e in exclusions:
    scope += [f"- **{e.get('id') or e.get('title') or e.get('key','边界')}**：{e.get('reason') or e.get('note') or json.dumps(e,ensure_ascii=False)}"]
(OUT / "文献范围与排除清单.md").write_text("\n".join(scope)+"\n",encoding="utf-8")

def hlist(vals):
    return "<ul>"+"".join("<li>"+html.escape(v)+"</li>" for v in vals)+"</ul>"
cards=[]
for i,p in enumerate(papers,1):
    pdfs=" ".join(f'<a href="../{quote(f["path"])}">{html.escape(f["version"])} PDF · {f["pages"]}页</a>' for f in p["files"])
    cards += [f'<article data-year="{p["year"]}" data-category="{p["classification"]}" data-full="{int(bool(p["files"]))}"><div class="eyebrow">{p["year"]} · {html.escape(p["venue"])} {html.escape(p["paper_no"])} · {html.escape(p["classification"])}</div><h2>{html.escape(p["title"])}</h2><p class="state">{p["download_status"]} · {p["reading_level"]}</p><p class="links"><a href="{p["publisher_url"]}">IEEE原记录 ↗</a> <a href="https://doi.org/{p["doi"]}">DOI ↗</a> {pdfs}</p><details><summary>查看架构、指标与分析</summary>'+"".join(f'<h3>{title}</h3>{hlist(p[key])}' for title,key in (("架构","architectures"),("指标与条件","metrics"),("分析","analyses"),("限制与未知","caveats"),("版本关系","relations")) if p[key])+"</details></article>"]
options="".join(f'<option>{c}</option>' for c in sorted(set(p["classification"] for p in papers)))
html_doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SRAM DCIM 文献目录</title><style>
*{box-sizing:border-box}body{margin:0;color:#17252e;background:#f5f4ef;font:16px/1.65 "Microsoft YaHei",sans-serif}header,main{max-width:1160px;margin:auto;padding:32px}header{padding-top:58px}h1{font-size:36px;letter-spacing:-1px;margin:8px 0 16px}h2{font:600 19px/1.5 Georgia,"Microsoft YaHei",serif;margin:10px 0}h3{font-size:15px;margin-top:24px}.kicker{color:#426a63;letter-spacing:3px;font-size:12px}.lede{max-width:880px;color:#52616a}.stats{display:flex;gap:30px;margin:28px 0}.stats b{font:36px Georgia;display:block;color:#285f55}.stats span{font-size:13px}.toolbar{display:flex;flex-wrap:wrap;gap:10px;position:sticky;top:0;z-index:2;background:#f5f4eff2;padding:16px 0;border-block:1px solid #d7dcd6}input,select{font:14px "Microsoft YaHei";padding:11px;border:1px solid #bdc9c5;border-radius:3px;background:white}input{flex:1;min-width:220px}article{background:white;border-bottom:2px solid #d7e1dc;padding:26px 30px;margin:20px 0}.eyebrow{font-size:12px;color:#53766b}.state{font-size:13px;color:#675e48}.links{display:flex;flex-wrap:wrap;gap:20px}a{color:#176d6a;text-underline-offset:4px}summary{cursor:pointer;color:#245b52}details{border-top:1px solid #e1e6e2;padding-top:12px}li{margin:9px 0}footer{margin:45px 0;color:#56665c;font-size:13px}[hidden]{display:none!important}@media(max-width:640px){header,main{padding:22px}h1{font-size:28px}.stats{gap:18px}.stats b{font-size:28px}article{padding:20px}}
</style><header><div class="kicker">RESEARCH LIBRARY / 2020—2026</div><h1>SRAM 数字存内计算文献目录</h1><p class="lede">ISSCC 为主线，补齐 JSSC 扩展版与关键 VLSI / CICC 论文。保留数值格式、数据活动率、供电与测量边界。当前为阶段性整理；检索记录与已取得全文分别计数。</p>'''
html_doc+=f'<div class="stats"><span><b>{len(papers)}</b>去重文献记录</span><span><b>{manifest["downloaded_papers"]}</b>本地完整论文</span><span><b>{manifest["ieee_originals"]}</b>IEEE 正式原版</span><span><b>{CUTOFF}</b>检索截止</span></div><p><a href="逐篇文献分析.md">逐篇分析</a> · <a href="全文下载台账.md">下载台账</a> · <a href="技术综述_2020-2026.md">技术综述</a> · <a href="references.bib">BibTeX</a></p></header><main><div class="toolbar"><input id="q" placeholder="搜索题名、指标、架构或版本关系" aria-label="检索文献"><select id="year" aria-label="年份"><option value="">全部年份</option>'+''.join(f'<option>{y}</option>' for y in range(2020,2027))+'</select><select id="cat" aria-label="分类"><option value="">全部分类</option>'+options+'</select><select id="full" aria-label="全文状态"><option value="">全部状态</option><option value="1">有本地全文</option><option value="0">待下载</option></select></div><p id="count"></p>'+''.join(cards)+'''<footer>原始 PDF 及提取全文保存在本地，Git 保存整理记录、来源与分析。总记录数包括会议与期刊不同版本，不等于独立芯片数；锁存器式、非MAC及待核边界需按scope字段另筛。</footer></main><script>const q=document.querySelector('#q'),year=document.querySelector('#year'),cat=document.querySelector('#cat'),full=document.querySelector('#full'),cards=[...document.querySelectorAll('article')];function filter(){let n=0;for(const c of cards){const yes=(!q.value||c.textContent.toLowerCase().includes(q.value.toLowerCase()))&&(!year.value||c.dataset.year===year.value)&&(!cat.value||c.dataset.category===cat.value)&&(!full.value||c.dataset.full===full.value);c.hidden=!yes;if(yes)n++;}document.querySelector('#count').textContent='显示 '+n+' / '+cards.length+' 条';}[q,year,cat,full].forEach(e=>e.addEventListener('input',filter));filter();</script></html>'''
(OUT / "分类目录.html").write_text(html_doc,encoding="utf-8")
print(json.dumps({k:v for k,v in manifest.items() if k not in ("papers","exclusions")},ensure_ascii=False,indent=2))
