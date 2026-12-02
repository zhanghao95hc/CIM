"""Check record uniqueness, local files, links and the rendered report."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from pypdf import PdfReader
import hashlib
import json
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"
data=json.loads((OUT/"文献总台账.json").read_text(encoding="utf-8"))
papers=data["papers"]
issues=[]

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

pdf=next((ROOT/"output/pdf").glob("*.pdf"))
r=PdfReader(pdf)
page_lengths=[len(p.extract_text() or "") for p in r.pages]
if min(page_lengths)<35:issues.append("possibly blank report page")
if "SRAM" not in (r.pages[0].extract_text() or ""):issues.append("missing report cover")
extracted=list((ROOT/"research/extracted_fulltext").glob("*.txt"))
ignored_targets=[f["path"] for f in files]+[p.relative_to(ROOT).as_posix() for p in extracted]
for name in ignored_targets:
    check=subprocess.run(["git","check-ignore","--quiet",name],cwd=ROOT,capture_output=True)
    if check.returncode:issues.append("raw full text not ignored by Git: "+name)
result=dict(record_count=len(papers),downloaded_papers=sum(bool(p["files"]) for p in papers),pdf_files=len(files),report_pages=len(r.pages),local_links_checked=sum(not urlsplit(u).scheme for u in c.links),checks="DOI/IEEE deduplication; PDF signature, SHA256, byte size and page count; catalogue cards and local targets; report text and blank-page scan; Git exclusions",browser_verification="未完成浏览器渲染与交互验证；浏览器调用未能执行。",issues=issues)
(OUT/"校验结果.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=False,indent=2))
if issues:raise SystemExit(1)
