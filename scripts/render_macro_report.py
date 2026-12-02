"""Render the macro-only synthesis, with live TOC, embedded CJK fonts and glyph checks."""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil
import unicodedata
from urllib.parse import quote, urlparse
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                               LongTable, TableStyle, Image, KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.md"
TARGET=ROOT/"output/pdf/SRAM_DCIM_MACRO_技术总结与详细分析.pdf"
TRACKED=ROOT/"reports/macro/SRAM_DCIM_MACRO_技术总结与详细分析.pdf"
CONTENT_WIDTH=A4[0]-94-12  # The normal frame also has 6pt internal padding on both sides.
FONTS={"MacroCN":r"C:\Windows\Fonts\simsun.ttc",
       "MacroLatin":r"C:\Windows\Fonts\arial.ttf",
       "MacroSymbols":r"C:\Windows\Fonts\seguisym.ttf"}
for name,path in FONTS.items(): pdfmetrics.registerFont(TTFont(name,path,**({'subfontIndex':0} if name=='MacroCN' else {})))
WIDTHS={n:pdfmetrics.getFont(n).face.charWidths for n in FONTS}
FALLBACK={}
BASE=dict(fontName="MacroCN",wordWrap="CJK",textColor=colors.HexColor("#1c2930"),allowWidows=0,allowOrphans=0)
STYLES={
 "body":ParagraphStyle("body",fontSize=10.3,leading=16.5,spaceAfter=7,**BASE),
 "h1":ParagraphStyle("h1",fontSize=18,leading=26,spaceBefore=12,spaceAfter=12,keepWithNext=True,**BASE),
 "h2":ParagraphStyle("h2",fontSize=13.5,leading=20,spaceBefore=13,spaceAfter=8,keepWithNext=True,**BASE),
 "h3":ParagraphStyle("h3",fontSize=11,leading=17,spaceBefore=9,spaceAfter=6,keepWithNext=True,**BASE),
 "small":ParagraphStyle("small",fontSize=8.4,leading=12.3,spaceAfter=5,**BASE),
 "table":ParagraphStyle("table",fontSize=8.1,leading=12,**BASE),
}


def clean(s):
    # A decomposed combining accent cannot be positioned reliably between font spans.
    s=re.sub(r'([A-Za-z])\u0302',r'\1_hat',unicodedata.normalize('NFC',s))
    for dash in ['−','–','—','‑','‐']: s=s.replace(dash,'-')
    return s


def fallback(s):
    for c in set(s):
        if c.isspace() or c=='ᵀ' or ord(c) in WIDTHS['MacroCN']: continue
        if c not in FALLBACK:
            font=next((n for n in ['MacroLatin','MacroSymbols'] if ord(c) in WIDTHS[n]),None)
            if not font: raise ValueError(f"No embedded font has {c!r}, U+{ord(c):04X}")
            FALLBACK[c]=font


def link_target(url):
    if url.startswith(('http://','https://')): return url
    if url.startswith('#'): return None
    p=(SOURCE.parent/url.split('#',1)[0]).resolve()
    if not p.is_relative_to(ROOT): raise ValueError(f"Link outside repository: {url}")
    if not p.exists(): raise FileNotFoundError(p)
    return 'https://github.com/zhanghao95hc/CIM/blob/main/'+quote(p.relative_to(ROOT).as_posix())


def inline(s,literal=False):
    s=clean(s);fallback(s)
    codes=[]
    if not literal:
        def preserve(m):
            codes.append(m.group(1));return f'CODE_TOKEN_{len(codes)-1}_END'
        s=re.sub(r'`([^`]+)`',preserve,s)
    s=html.escape(s)
    if not literal:
        def link(m):
            label,url=m.groups();url=html.unescape(url);target=link_target(url)
            return f'<a href="{html.escape(target,quote=True)}" color="#176d6a"><u>{label}</u></a>' if target else label
        s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
        s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
        for i,c in enumerate(codes): s=s.replace(f'CODE_TOKEN_{i}_END',html.escape(c))
    for c,font in FALLBACK.items():s=s.replace(c,f'<font name="{font}">{c}</font>')
    return s.replace('ᵀ','<super>T</super>')


def para(s,style='body',literal=False):return Paragraph(inline(s,literal),STYLES[style])


def render():
    matrix=json.loads((ROOT/'research/macro/macro_evidence_matrix.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'research/macro/macro_source_manifest.json').read_text(encoding='utf-8'))
    story=[Spacer(1,55),para('SRAM DCIM MACRO','h1'),para('技术总结与详细分析','h1'),
           para('位单元 · 整数乘加 · 浮点精度 · 复用映射 · 时序可靠性','h2'),Spacer(1,12),
           para('专题编写：2026-12-03；文献集合沿用2026-12-02检索范围。'),
           para(f"以现有72篇已取得原文为基础，本专题引用{manifest['cited_article_records']}条文章记录，证据表选择{len(matrix['records'])}条代表家族记录；不把会议/期刊版本等同于独立芯片数量。"),
           para('分析边界是SRAM数字计算宏及其必要外围。系统指标用于识别边界，不代替宏级性能。原文实测、仿真、原值复算和自设教学模型分别标明。'),
           para('包含6个技术章节、代表宏证据摘要、工作点条件与原文索引；3张原创机制图、9组可复算教学模型。'),
           para('Markdown、来源清单、证据JSON/CSV及生成脚本随项目保存；本文为文献综合，不声称原芯片RTL、PDK或样片复现。'),
           PageBreak(),para('目录','h1')]
    toc=TableOfContents(levelStyles=[ParagraphStyle('MacroTOC',fontSize=10,leading=17,spaceBefore=3,**BASE)],dotsMinLevel=0,
                        tableStyle=TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0)]))
    story += [toc,PageBreak()]
    table=[];code=False;first=True

    def flush():
        nonlocal table
        if not table:return
        rows=[]
        for line in table:
            cells=[x.strip().replace(r'\|','|') for x in re.split(r'(?<!\\)\|',line.strip().strip('|'))]
            if all(re.fullmatch(r'[:\- ]+',x or '-') for x in cells):continue
            rows.append([para(x,'table') for x in cells])
        if rows:
            n=max(map(len,rows))
            for row in rows:row.extend([para('','table')]*(n-len(row)))
            widths=[CONTENT_WIDTH/n]*n
            if n==2:widths=[CONTENT_WIDTH*.29,CONTENT_WIDTH*.71]
            t=LongTable(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6eee9')),
                                  ('VALIGN',(0,0),(-1,-1),'TOP'),('BOX',(0,0),(-1,-1),.35,colors.HexColor('#becdc5')),
                                  ('INNERGRID',(0,0),(-1,-1),.2,colors.HexColor('#d4ddd7')),
                                  ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
                                  ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            story.extend([t,Spacer(1,8)])
        table=[]

    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if line.startswith('```'):
            flush();code=not code;continue
        if code:
            if line.strip():story.append(para(line,'small',True))
            continue
        if re.search(r'\\[\[\]()]',line):raise ValueError(f'Unrendered LaTeX math: {line}')
        if line.lstrip().startswith('|'):
            table.append(line);continue
        flush()
        if not line.strip():continue
        m=re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)',line.strip())
        if m:
            path=(SOURCE.parent/m[2]).resolve()
            if path.suffix=='.svg':path=ROOT/'output/macro/figures'/f'{path.stem}.png'
            figure=Image(str(path))
            image_width,image_height=figure.imageWidth,figure.imageHeight
            figure.drawWidth=CONTENT_WIDTH;figure.drawHeight=image_height*CONTENT_WIDTH/image_width
            story.append(KeepTogether([figure,Spacer(1,5),para(m[1],'small')]))
            continue
        if line.startswith('# '):
            if first:first=False;continue
            if not isinstance(story[-1],PageBreak):story.append(PageBreak())
            p=para(line[2:],'h1');p.report_chapter=True;story.append(p)
        elif line.startswith('## '):story.append(para(line[3:],'h2'))
        elif line.startswith('### '):story.append(para(line[4:],'h3'))
        elif line.startswith('#### '):story.append(para(line[5:],'h3'))
        elif line.startswith(('- ','* ')):story.append(para('• '+line[2:]))
        elif line.startswith('> '):story.append(para(line[2:],'small'))
        elif re.fullmatch(r'[-*_]{3,}',line):story.append(Spacer(1,8))
        else:story.append(para(line))
    flush()
    if code:raise ValueError('Unclosed fenced code')

    def footer(c,doc):
        c.saveState();c.setFont('MacroCN',8);c.setFillColor(colors.HexColor('#657a7c'))
        c.drawString(47,26,'SRAM DCIM MACRO | 2026-12-03 | 原文实测 / 仿真 / 教学推导分列')
        c.drawRightString(A4[0]-47,26,str(doc.page));c.restoreState()

    class Doc(SimpleDocTemplate):
        def beforeDocument(self):self.counter=0
        def afterFlowable(self,f):
            if isinstance(f,Paragraph) and f.style.name in ('h1','h2'):
                self.counter+=1;key=f'macro-section-{self.counter}'
                self.canv.bookmarkPage(key);self.canv.addOutlineEntry(f.getPlainText(),key,0 if f.style.name=='h1' else 1,False)
                if getattr(f,'report_chapter',False):self.notify('TOCEntry',(0,html.escape(f.getPlainText()),self.page,key))
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    Doc(str(TARGET),pagesize=A4,leftMargin=47,rightMargin=47,topMargin=43,bottomMargin=45,
        title='SRAM DCIM MACRO 技术总结与详细分析',author='CIM literature project').multiBuild(story,onFirstPage=footer,onLaterPages=footer)
    shutil.copyfile(TARGET,TRACKED)
    result=dict(pdf=TARGET.relative_to(ROOT).as_posix(),tracked_pdf=TRACKED.relative_to(ROOT).as_posix(),
                bytes=TARGET.stat().st_size,sha256=hashlib.sha256(TARGET.read_bytes()).hexdigest(),
                embedded_fonts=FONTS,character_fallbacks=FALLBACK)
    (ROOT/'research/macro/macro_pdf_build.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('embedded_fonts','character_fallbacks')},ensure_ascii=False))


if __name__=='__main__':render()
