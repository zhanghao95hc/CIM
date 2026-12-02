"""Validate the macro report's evidence identity, links, PDF navigation and review scope."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'output/pdf/SRAM_DCIM_MACRO_技术总结与详细分析.pdf'
TRACKED=ROOT/'reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.pdf'
SOURCE=ROOT/'reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.md'
RESEARCH=ROOT/'research/macro'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def validate(require_visual=False):
    issues=[];checks={}
    def check(condition,message):
        if not condition:issues.append(message)
    matrix=json.loads((RESEARCH/'macro_evidence_matrix.json').read_text(encoding='utf-8'))
    manifest=json.loads((RESEARCH/'macro_source_manifest.json').read_text(encoding='utf-8'))
    source=SOURCE.read_text(encoding='utf-8')
    records=matrix['records'];families=[d['design_family'] for d in records]
    check(len(families)==len(set(families)),'Duplicate design_family records')
    verified_files={}
    for s in manifest['sources']:
        for f in s['files']:
            p=ROOT/f['path'];check(p.is_file(),f"Missing cited PDF: {p}")
            if p.is_file():
                check(sha(p)==f['sha256'],f"Source hash mismatch: {p}")
                r=PdfReader(p);check(len(r.pages)==f['pages'],f"Source page count mismatch: {p}")
                check(p.stat().st_size==f['bytes'],f"Source byte count mismatch: {p}")
                verified_files[f['path']]=f['sha256']
    for s in manifest.get('standards',[]):
        p=ROOT/s['path'];check(p.is_file() and sha(p)==s['sha256'],f"Standard identity mismatch: {s['path']}")
    version_ids=set()
    required=['ieee_id','title','design_family','source_pdf','source_sha256','source_locators',
              'process','cell','capacity_bits','formats','operator','evidence_kind','cycles_or_ii',
              'area_boundary','working_points','sparsity','measure_scope','limitations']
    for d in records:
        for k in required:check(k in d,f"Missing matrix field {d.get('ieee_id')}/{k}")
        check(verified_files.get(d['source_pdf'])==d['source_sha256'],f"Matrix source identity mismatch: {d['ieee_id']}")
        check(bool(d['source_locators']),f"Missing source locator: {d['ieee_id']}")
        check(d['capacity_bits'] is None or (isinstance(d['capacity_bits'],int) and d['capacity_bits']>0),f"Invalid capacity: {d['ieee_id']}")
        for point in d.get('working_points',[]):
            for field in ['mode','metrics','source_locator','measure_scope','evidence_kind']:
                check(field in point,f"Unbound working-point field {d['ieee_id']}/{field}")
        for v in d.get('versions',[]):
            version_ids.add(v['ieee_id']);p=ROOT/v['source_pdf']
            check(p.is_file() and sha(p)==v['source_sha256'],f"Version source identity mismatch: {v['ieee_id']}")
    for d in manifest['source_components']:
        p=ROOT/d['path']
        digest=hashlib.sha256(p.read_text(encoding='utf-8').encode('utf-8')).hexdigest() if d.get('sha256_scope')=='utf8_lf' else sha(p)
        check(digest==d['sha256'],f"Reassemble after source edit: {d['path']}")
    check(not re.search(r'\\[\[\]()]',source),'Unrendered LaTeX delimiter in report')
    check('10318181' not in {s['ieee_id'] for s in manifest['sources']},'Unavailable paper used as full-text source')
    no_code=re.sub(r'```.*?```','',source,flags=re.S)
    no_code=re.sub(r'`[^`]*`','',no_code)
    links=0;images=0
    for image,label,url in re.findall(r'(!?)\[([^\]]+)\]\(([^)]+)\)',no_code):
        if url.startswith(('https://','http://','#')):continue
        path=(SOURCE.parent/url.split('#',1)[0]).resolve()
        check(path.is_relative_to(ROOT),f"Link outside repository: {url}")
        check(path.exists(),f"Broken local link: {url}");links+=1
        if image:
            images+=1
            if path.suffix=='.svg':ET.parse(path)
    check(images==3,f'Expected three original diagrams, found {images}')

    check(PDF.is_file(),'Missing final PDF');check(TRACKED.is_file(),'Missing Git report PDF')
    pdf_sha=sha(PDF)
    check(sha(TRACKED)==pdf_sha,'Tracked PDF and delivered PDF differ')
    r=PdfReader(PDF);texts=[p.extract_text() or '' for p in r.pages]
    empty=[]
    for n,t in enumerate(texts,1):
        t=re.sub(r'SRAM DCIM MACRO \| 2026-12-03 \| 原文实测 / 仿真 / 教学推导分列','',t)
        t=re.sub(r'\s+','',t)
        if t==str(n) or not t:empty.append(n)
    check(not empty,f'Empty/footer-only pages: {empty}')
    annotations=[a.get_object() for a in r.pages[1].get('/Annots',[])]
    dests=sorted({r.get_page_number(a['/Dest'][0].get_object())+1 for a in annotations if '/Dest' in a})
    expected_headings=[x[2:] for x in source.splitlines() if x.startswith('# ')][1:]
    normalized_headings={re.sub(r'\s+',' ',x).strip() for x in expected_headings}
    top=[x for x in r.outline if isinstance(x,dict) and re.sub(r'\s+',' ',x.title).strip() in normalized_headings]
    expected=sorted({r.get_destination_page_number(x)+1 for x in top})
    check(len(top)==len(expected_headings),'Missing report chapter bookmarks')
    check(dests==expected,'TOC targets differ from chapter bookmarks')
    check(len(annotations)==2*len(expected_headings),'Unexpected clickable TOC link count')
    build=json.loads((RESEARCH/'macro_pdf_build.json').read_text(encoding='utf-8'))
    check(build['sha256']==pdf_sha,'Stale PDF build metadata')
    # Font embedding is necessary for Chinese portability; layout is separately viewed.
    fonts={}
    for page in r.pages:
        resources=page['/Resources'].get_object()
        fontmap=resources.get('/Font',{})
        if hasattr(fontmap,'get_object'):fontmap=fontmap.get_object()
        for ref in fontmap.values():
            font=ref.get_object();name=str(font.get('/BaseFont',''))
            if name.startswith('/AAAAAA+') or '/FontDescriptor' in font:
                fd=font.get('/FontDescriptor')
                if fd:
                    fd=fd.get_object();fonts[name]=('/FontFile2' in fd or '/FontFile3' in fd)
    check(bool(fonts) and all(fonts.values()),'Used TrueType subset is not embedded')

    visual_status='not_required_in_this_preflight'
    visual=RESEARCH/'macro_pdf_visual_review.json'
    if require_visual:
        check(visual.is_file(),'Missing final visual review')
        if visual.is_file():
            v=json.loads(visual.read_text(encoding='utf-8'))
            check(v.get('pdf_sha256')==pdf_sha,'Visual review SHA is stale')
            check(v.get('blocking_issues')==[],'Visual review contains blocking issues')
            check(v.get('pages')==len(r.pages),'Visual review page count differs')
            visual_status=v.get('status','recorded')
    checks.update(pdf=PDF.relative_to(ROOT).as_posix(),pdf_sha256=pdf_sha,pdf_bytes=PDF.stat().st_size,
                  pdf_pages=len(r.pages),design_families=len(records),version_ids=len(version_ids),
                  cited_articles=len(manifest['sources']),cited_pdf_files_verified=len(verified_files),
                  local_links_checked=links,original_diagrams=images,chapters=len(expected_headings),
                  toc_links=len(annotations),toc_destinations=dests,empty_pages=empty,
                  embedded_font_subsets=fonts,visual_review=visual_status,issues=issues)
    (RESEARCH/'macro_validation.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return checks


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--require-visual',action='store_true');args=p.parse_args()
    result=validate(args.require_visual);print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(bool(result['issues']))
