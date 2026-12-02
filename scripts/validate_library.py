"""Check record uniqueness, local files, links and the rendered report."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from pypdf import PdfReader
import hashlib
import json
import re
import subprocess
import argparse

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--report-pdf",type=Path,default=Path("output/pdf/SRAM_DCIM_2020-2026_原文深化技术报告_第四轮深化版.pdf"),help="Report PDF to validate, absolute or relative to the project root.")
parser.add_argument("--skip-report",action="store_true",help="Validate catalogue/files before the new report is rendered; records this omission explicitly.")
args=parser.parse_args()
pdf=args.report_pdf if args.report_pdf.is_absolute() else ROOT/args.report_pdf
data=json.loads((OUT/"文献总台账.json").read_text(encoding="utf-8"))
papers=data["papers"]
issues=[]
if len(papers)!=73 or data.get("record_count")!=73:issues.append("main catalogue must retain 73 records")
if data.get("literature_cutoff")!="2026-12-02":issues.append("literature cutoff changed")
if data.get("status_updated")!="2026-12-03":issues.append("download/reading status date mismatch")

for key in ("ieee_id","doi"):
    vals=[p[key] for p in papers if p.get(key)]
    if len(vals)!=len(set(vals)):issues.append("duplicate "+key)
    if len(vals)!=len(papers):issues.append("missing "+key)
files=[f for p in papers for f in p["files"]]
for f in files:
    path=(ROOT/f["path"]).resolve()
    if not path.is_relative_to(ROOT.resolve()):issues.append("outside project: "+str(path));continue
    if not path.exists():issues.append("missing file: "+str(path));continue
    raw=path.read_bytes()
    if not raw.startswith(b"%PDF-"):issues.append("not PDF: "+str(path))
    if len(raw)!=f["bytes"] or hashlib.sha256(raw).hexdigest()!=f["sha256"]:issues.append("hash/size mismatch: "+str(path))
    if len(PdfReader(path).pages)!=f["pages"]:issues.append("page count mismatch: "+str(path))
if len({f["sha256"] for f in files})!=len(files):issues.append("duplicate full-text PDF")

class Catalog(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.cards=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="a" and a.get("href"):self.links.append(a["href"])
        if tag=="article":self.cards.append(a)
c=Catalog();c.feed((OUT/"分类目录.html").read_text(encoding="utf-8"))
if len(c.cards)!=len(papers):issues.append("catalogue card count mismatch")
for url in c.links:
    if urlsplit(url).scheme or url.startswith("#"):continue
    dest=(OUT/unquote(urlsplit(url).path)).resolve()
    if not dest.exists():issues.append("broken local link: "+url)

# Inspect local Markdown links and images in the user-facing reading entries.
# Network URLs and same-document anchors are intentionally outside this check.
markdown_local_links=markdown_images=markdown_report_links_skipped=0
markdown_paths=[ROOT/"README.md"]+sorted(OUT.glob("*.md"))
inline_link=re.compile(r'(!?)\[[^\]]*\]\(\s*(<[^>]+>|[^\s)<>]+)(?:\s+["\'][^)]*["\'])?\s*\)')
for document in markdown_paths:
    if not document.exists():issues.append("missing reading entry: "+str(document));continue
    markdown_text=document.read_text(encoding="utf-8-sig")
    markdown_text=re.sub(r'(?ms)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ \t]{0,3}\1[ \t]*$', '', markdown_text)
    markdown_text=re.sub(r'(`+).*?\1', '', markdown_text, flags=re.S)
    for match in inline_link.finditer(markdown_text):
        url=match.group(2).removeprefix("<").removesuffix(">")
        if urlsplit(url).scheme or url.startswith("#"):continue
        local_path=unquote(urlsplit(url).path)
        if not local_path:continue
        dest=(document.parent/local_path).resolve()
        if args.skip_report and dest==pdf.resolve():
            markdown_report_links_skipped+=1
            continue
        markdown_local_links+=1
        markdown_images+=bool(match.group(1))
        if not dest.exists():issues.append("broken Markdown "+("image" if match.group(1) else "link")+": "+str(document.relative_to(ROOT))+" -> "+url)

report_pages=None
if not args.skip_report:
    if not pdf.is_file():issues.append("missing report PDF: "+str(pdf))
    else:
        r=PdfReader(pdf)
        report_pages=len(r.pages)
        page_lengths=[len(p.extract_text() or "") for p in r.pages]
        if not page_lengths or min(page_lengths)<35:issues.append("possibly blank report page")
        if not r.pages or "SRAM" not in (r.pages[0].extract_text() or ""):issues.append("missing report cover")
if sum(bool(p["files"]) for p in papers)!=data["downloaded_papers"]:issues.append("download count mismatch")
if sum(p.get("current_fulltext_reviewed",False) for p in papers)!=data.get("current_fulltext_reviewed",0):issues.append("reading count mismatch")
for summary_key, paper_key in (("html_fulltexts_read", "html_fulltext_read"), ("pdf_fulltexts_read", "pdf_fulltext_read")):
    if sum(bool(p.get(paper_key)) for p in papers)!=data.get(summary_key,0):issues.append(summary_key+" count mismatch")
if sum(bool(p.get("pdf_fulltext_read")) and bool(p.get("html_fulltext_read")) for p in papers)!=data.get("pdf_and_html_fulltexts_read",0):issues.append("PDF/HTML overlap count mismatch")
for paper in papers:
    if paper["files"] and (paper.get("download_attempt_note") or paper.get("historical_review_notice")):
        issues.append("stale failure masks a verified PDF: "+paper["ieee_id"])
    if paper.get("current_fulltext_reviewed") and not paper.get("current_reading_evidence"):
        issues.append("missing reading evidence: "+paper["ieee_id"])
    for note in paper.get("current_reading_evidence",[]):
        evidence_path=ROOT/note["record_file"]
        if not evidence_path.exists():issues.append("missing reading record: "+note["record_file"])
        if note.get("full_text_read") is not True and note.get("reviewed") is not True:issues.append("metadata misclassified as read: "+paper["ieee_id"])
    if paper.get("pdf_fulltext_read"):
        reviewed_hashes=[]
        for note in paper.get("current_reading_evidence",[]):
            reviewed_path=note.get("local_pdf") or note.get("path") or note.get("pdf_path") or note.get("local_pdf_path")
            if reviewed_path and str(reviewed_path).lower().endswith(".pdf") and (ROOT/reviewed_path).is_file():
                reviewed_hashes.append(hashlib.sha256((ROOT/reviewed_path).read_bytes()).hexdigest())
        if not set(reviewed_hashes).intersection(f["sha256"] for f in paper["files"]):issues.append("missing reviewed PDF provenance: "+paper["ieee_id"])

def acquisition_history_for(file):
    history=list(file.get("acquisition_history",[]))
    primary=file.get("acquisition_record")
    if primary and not any(row.get("record_file")==primary for row in history):
        history.append({"record_file":primary,"source_type":file.get("source_type"),"acquisition":file.get("acquisition")})
    return history

round3_record="research/round3_recovered_browser_downloads.json"
round3_files=[f for f in files if any(row.get("record_file")==round3_record for row in acquisition_history_for(f))]
round3_counts={
    "round3_newly_archived_pdf_papers":len({f["ieee_id"] for f in round3_files}),
    "round3_recovered_delayed_pdf_papers":len({f["ieee_id"] for f in round3_files if any(row.get("record_file")==round3_record and row.get("source_type")=="recovered_local_ieee_browser_download" for row in acquisition_history_for(f))}),
    "round3_confirmed_successful_pdf_downloads":len({f["ieee_id"] for f in round3_files if any(row.get("record_file")==round3_record and row.get("source_type")=="confirmed_current_ieee_browser_download" for row in acquisition_history_for(f))}),
}
for key,value in round3_counts.items():
    if data.get(key,0)!=value:issues.append(key+" count mismatch")
if round3_counts["round3_newly_archived_pdf_papers"]!=round3_counts["round3_recovered_delayed_pdf_papers"]+round3_counts["round3_confirmed_successful_pdf_downloads"]:issues.append("unclassified third-round acquisition source")
round3_path=ROOT/"research/round3_recovered_browser_downloads.json"
if round3_path.exists():
    for acquisition in json.loads(round3_path.read_text(encoding="utf-8")):
        if acquisition.get("status")!="verified_pdf":continue
        archived=next((f for f in round3_files if f["ieee_id"]==str(acquisition["ieee_id"]) and f["sha256"]==acquisition["sha256"]),None)
        if not archived:issues.append("missing third-round acquisition provenance: "+str(acquisition["ieee_id"]));continue
        matching_history=[row for row in acquisition_history_for(archived) if row.get("record_file")==round3_record]
        if not any(row.get("source_type")==acquisition.get("source_type") and row.get("acquisition")==acquisition.get("acquisition") for row in matching_history):issues.append("third-round acquisition type mismatch: "+archived["ieee_id"])

# Fourth-round attribution comes from manifest names, never file mtime. Several
# agents may record the same PDF, so validate every provenance edge but count its
# hash once. Version labels retain public-repository versus IEEE-session origin.
round4_files={f["sha256"]:f for f in files if any(Path(row.get("record_file","")).name.startswith("round4_") for row in acquisition_history_for(f))}
round4_ieee=[f for f in round4_files.values() if f["version"]=="ieee"]
round4_public=[f for f in round4_files.values() if f["version"]!="ieee"]
round4_unread=[f for f in round4_files.values() if not f.get("reviewed_in_current_work")]
round4_counts={
    "round4_newly_archived_pdf_papers":len({f["ieee_id"] for f in round4_files.values()}),
    "round4_ieee_original_papers":len({f["ieee_id"] for f in round4_ieee}),
    "round4_public_source_papers":len({f["ieee_id"] for f in round4_public}),
    "round4_archived_pdf_files":len(round4_files),
    "round4_archived_pdf_pages":sum(f["pages"] for f in round4_files.values()),
    "round4_ieee_pdf_pages":sum(f["pages"] for f in round4_ieee),
    "round4_public_source_pdf_pages":sum(f["pages"] for f in round4_public),
    "round4_fulltexts_reviewed":sum(bool(p.get("round4_fulltext_reviewed")) for p in papers),
    "round4_pdf_fulltexts_read":sum(bool(p.get("round4_pdf_fulltext_read")) for p in papers),
    "round4_downloaded_papers_awaiting_pdf_review":len({f["ieee_id"] for f in round4_unread}),
    "round4_archived_pdf_files_awaiting_review":len(round4_unread),
}
for key,value in round4_counts.items():
    if data.get(key)!=value:issues.append(key+" count mismatch")
request_log_path=ROOT/"research/round4_browser_request_log.json"
request_log=json.loads(request_log_path.read_text(encoding="utf-8-sig")) if request_log_path.exists() else {}
ieee_ids={f["ieee_id"] for f in round4_ieee}
confirmed=set(map(str,request_log.get("confirmed_download_ids",[])))
unconfirmed=set(map(str,request_log.get("unconfirmed_download_ids_to_check_locally",[])))
request_counts={"round4_ieee_confirmed_request_papers":len(ieee_ids&confirmed),"round4_ieee_recovered_after_timeout_papers":len(ieee_ids&unconfirmed)}
for key,value in request_counts.items():
    if data.get(key)!=value:issues.append(key+" count mismatch")
if confirmed&unconfirmed:issues.append("IEEE requests classified as both confirmed and unconfirmed")
if data.get("round4_ieee_request_outcome_unclassified")!=sorted(ieee_ids-confirmed-unconfirmed):issues.append("unclassified IEEE request summary mismatch")
missing_ids=[p["ieee_id"] for p in papers if not p["files"]]
if data.get("missing_pdf_ids")!=missing_ids:issues.append("missing PDF summary mismatch")
for observation in request_log.get("unavailable",[]):
    paper=next((p for p in papers if p["ieee_id"]==str(observation.get("ieee_id"))),None)
    if not paper:issues.append("current PDF access observation outside catalogue");continue
    saved=paper.get("current_pdf_access_observation",{})
    if saved.get("record_file")!="research/round4_browser_request_log.json" or saved.get("visible_evidence")!=observation.get("visible_evidence") or saved.get("observed_date")!=request_log.get("observed_date"):issues.append("missing dated current-session PDF access evidence: "+paper["ieee_id"])
    if not paper["files"] and observation.get("status")=="current_signed_in_member_session_no_pdf_access" and "已登录IEEE会话" not in paper["download_status"]:issues.append("current session denial hidden by historical search status: "+paper["ieee_id"])
if data.get("pdf_downloads_awaiting_review")!=sum(bool(p["files"]) and not p.get("pdf_fulltext_read",False) for p in papers):issues.append("pending PDF review count mismatch")
for manifest_path in sorted((ROOT/"research").glob("round4_*downloads.json")):
    obj=json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    rows=obj if isinstance(obj,list) else obj.get("downloads",obj.get("papers",[]))
    for acquisition in rows:
        if acquisition.get("status") not in ("downloaded","verified_pdf"):continue
        record=manifest_path.relative_to(ROOT).as_posix()
        archived=next((f for f in round4_files.values() if f["ieee_id"]==str(acquisition.get("ieee_id")) and f["sha256"]==acquisition.get("sha256")),None)
        if not archived:issues.append("missing fourth-round acquisition: "+record+" / "+str(acquisition.get("ieee_id")));continue
        if not any(row.get("record_file")==record and row.get("sha256")==acquisition.get("sha256") for row in acquisition_history_for(archived)):issues.append("missing fourth-round acquisition history: "+record+" / "+archived["ieee_id"])
        if any(acquisition.get(key)!=archived[key] for key in ("bytes","pages")):issues.append("fourth-round acquisition size/page mismatch: "+archived["ieee_id"])
for paper in papers:
    evidence=paper.get("current_reading_evidence",[])
    round4_evidence=[note for note in evidence if Path(note["record_file"]).name.startswith("round4_")]
    if bool(round4_evidence)!=bool(paper.get("round4_fulltext_reviewed")):issues.append("fourth-round reading evidence mismatch: "+paper["ieee_id"])
    reviewed_hashes=set()
    for note in evidence:
        local=note.get("local_pdf") or note.get("path") or note.get("pdf_path") or note.get("local_pdf_path")
        if local and str(local).lower().endswith(".pdf") and (ROOT/local).is_file():reviewed_hashes.add(hashlib.sha256((ROOT/local).read_bytes()).hexdigest())
    for file in paper["files"]:
        if bool(file.get("reviewed_in_current_work"))!=(file["sha256"] in reviewed_hashes):issues.append("PDF version reading status mismatch: "+file["path"])
expected_chapters=[p.name for p in sorted(OUT.glob("第四轮*.md"))]
if data.get("round4_report_chapters")!=expected_chapters:issues.append("fourth-round chapter index stale")
for chapter in expected_chapters:
    if chapter not in (OUT/"分类目录.html").read_text(encoding="utf-8") or chapter not in (OUT/"全文下载台账.md").read_text(encoding="utf-8"):issues.append("missing fourth-round chapter navigation: "+chapter)

methods_path=OUT/"方法补充台账.json"
methods=json.loads(methods_path.read_text(encoding="utf-8")) if methods_path.exists() else {"papers":[]}
method_papers=methods["papers"]
if len(method_papers)!=3:issues.append("methods supplement must retain 3 records")
if methods.get("record_count",0)!=len(method_papers):issues.append("methods record count mismatch")
if sum(bool(p.get("files")) for p in method_papers)!=methods.get("downloaded_papers",0):issues.append("methods download count mismatch")
if sum(bool(p.get("current_fulltext_reviewed")) for p in method_papers)!=methods.get("current_fulltext_reviewed",0):issues.append("methods reading count mismatch")
if data.get("methods_supplementary_records",0)!=len(method_papers):issues.append("methods/main summary count mismatch")
if data.get("methods_supplementary_fulltexts_reviewed",0)!=methods.get("current_fulltext_reviewed",0):issues.append("methods/main reading summary count mismatch")
if {p.get("doi") for p in method_papers if p.get("doi")}.intersection(p["doi"] for p in papers):issues.append("methods supplement included in main catalogue")
if {str(p["ieee_id"]) for p in method_papers if p.get("ieee_id")}.intersection(p["ieee_id"] for p in papers):issues.append("methods IEEE ID included in main catalogue")
method_files=[f for p in method_papers for f in p.get("files",[])]
for f in method_files:
    path=(ROOT/f["path"]).resolve()
    if not path.is_relative_to(ROOT.resolve()):issues.append("methods PDF outside project: "+str(path));continue
    if not path.is_file():issues.append("missing methods PDF: "+str(path));continue
    raw=path.read_bytes()
    if not raw.startswith(b"%PDF-") or len(raw)!=f["bytes"] or hashlib.sha256(raw).hexdigest()!=f["sha256"] or len(PdfReader(path).pages)!=f["pages"]:issues.append("methods PDF validation failed: "+str(path))
extracted=list((ROOT/"research/extracted_fulltext").glob("*.txt"))
ignored_targets=[f["path"] for f in files+method_files]+[p.relative_to(ROOT).as_posix() for p in extracted]
for name in ignored_targets:
    check=subprocess.run(["git","check-ignore","--quiet",name],cwd=ROOT,capture_output=True)
    if check.returncode:issues.append("raw full text not ignored by Git: "+name)
result=dict(record_count=len(papers),downloaded_papers=sum(bool(p["files"]) for p in papers),ieee_originals=data.get("ieee_originals",0),current_fulltext_reviewed=data.get("current_fulltext_reviewed",0),html_fulltexts_read=data.get("html_fulltexts_read",0),pdf_fulltexts_read=data.get("pdf_fulltexts_read",0),pdf_and_html_fulltexts_read=data.get("pdf_and_html_fulltexts_read",0),methods_supplementary_records=len(method_papers),methods_supplementary_fulltexts_reviewed=methods.get("current_fulltext_reviewed",0),pdf_files=len(files),report_pdf=None if args.skip_report else str(pdf),report_validation_skipped=args.skip_report,report_pages=report_pages,local_links_checked=sum(not urlsplit(u).scheme for u in c.links),markdown_local_links_checked=markdown_local_links,markdown_images_checked=markdown_images,markdown_report_links_skipped=markdown_report_links_skipped,checks="DOI/IEEE deduplication; PDF signature, SHA256, byte size and page count; third-round delayed recovery versus confirmed download provenance; catalogue cards and local targets; README/report Markdown links and images; explicit reading evidence, PDF/HTML history and overlap; stale failure status; independent methods ledger; report text and blank-page scan unless explicitly skipped; Git exclusions",browser_verification="IEEE登录HTML正文已实际阅读；本地目录交互与最终PDF视觉核验另见本轮版面检查记录。",issues=issues,**round3_counts)
result.update(literature_cutoff=data.get("literature_cutoff"),status_updated=data.get("status_updated"),**round4_counts)
result.update(**request_counts,missing_pdf_ids=missing_ids,current_signed_in_no_pdf_access_ids=data.get("current_signed_in_no_pdf_access_ids",[]))
result["checks"] += "; fourth-round manifest/SHA deduplication, per-version PDF reading evidence, retained acquisition history and chapter navigation; independent literature cutoff and status-update dates"
(OUT/"校验结果.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
if issues:raise SystemExit(1)
