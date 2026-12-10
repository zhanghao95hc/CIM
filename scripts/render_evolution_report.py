"""Render the chronological study with live navigation and embedded CJK fonts."""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
                               LongTable, TableStyle, Image, KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents
import render_macro_report as common

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md'
TARGET=ROOT/'output/pdf/SRAM_DCIM_技术路线演进与PPA研究.pdf'
TRACKED=SOURCE.with_suffix('.pdf')
CONTENT_WIDTH=common.CONTENT_WIDTH
common.SOURCE=SOURCE
para=common.para


def render():
    data=json.loads((ROOT/'research/evolution/evolution_evidence.json').read_text(encoding='utf-8'))
    story=[Spacer(1,48),para('SRAM 数字存算一体','h1'),para('技术路线演进与 PPA 研究','h1'),
           para('从列旁数字处理到先进节点整数、浮点与可靠性分支','h2'),Spacer(1,14),
           para('研究截止：2026-12-10。按首次披露排序，区分会议、期刊扩展与预印本。'),
           para('34个已核实演进节点，7个边界或待核实节点；126组前后数值独立复算。节点可以是同一论文中的不同机制，不代表34颗独立芯片。'),
           para('逐项解释技术机制、改善瓶颈、PPA增益及代价。每项比例保留基线、精度、电压、范围和实测/仿真属性；没有同口径数据时明确列为NR。'),
           para('包括5个研究章节、按时间的机制与PPA索引、原文来源表、3张原创可编辑路线图，以及可复算JSON/CSV台账。'),
           para('1992年是本次取得原文所能确认的早期SRAM起点，不声称绝对全球首创。不同工艺、数值精度和运算计数口径之间不拼接总体提升倍数。'),
           PageBreak(),para('目录','h1')]
    toc=TableOfContents(levelStyles=[ParagraphStyle('EvolutionTOC',fontSize=10,leading=17,spaceBefore=4,**common.BASE)],
        dotsMinLevel=0,tableStyle=TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0)]))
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
            if n==4:widths=[CONTENT_WIDTH*x for x in (.15,.25,.35,.25)]
            t=LongTable(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6eee9')),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('BOX',(0,0),(-1,-1),.35,colors.HexColor('#becdc5')),
                ('INNERGRID',(0,0),(-1,-1),.2,colors.HexColor('#d4ddd7')),
                ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
                ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            story.extend([t,Spacer(1,8)])
        table=[]

    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if line.startswith('```'):flush();code=not code;continue
        if code:
            if line.strip():story.append(para(line,'small',True))
            continue
        if re.search(r'\\[\[\]()]',line):raise ValueError(f'Unrendered LaTeX: {line}')
        if line.lstrip().startswith('|'):table.append(line);continue
        flush()
        if not line.strip():continue
        m=re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)',line.strip())
        if m:
            path=(SOURCE.parent/m[2]).resolve()
            if path.suffix=='.svg':path=ROOT/'output/evolution/figures'/f'{path.stem}.png'
            figure=Image(str(path));iw,ih=figure.imageWidth,figure.imageHeight
            figure.drawWidth=CONTENT_WIDTH;figure.drawHeight=ih*CONTENT_WIDTH/iw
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
        c.drawString(47,26,'SRAM DCIM 演进研究 | 2026-12-10 | 基线、范围与证据属性分列')
        c.drawRightString(A4[0]-47,26,str(doc.page));c.restoreState()

    class Doc(SimpleDocTemplate):
        def beforeDocument(self):self.counter=0
        def afterFlowable(self,f):
            if isinstance(f,Paragraph) and f.style.name in ('h1','h2'):
                self.counter+=1;key=f'evolution-section-{self.counter}'
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(f.getPlainText(),key,0 if f.style.name=='h1' else 1,False)
                if getattr(f,'report_chapter',False):self.notify('TOCEntry',(0,html.escape(f.getPlainText()),self.page,key))
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    Doc(str(TARGET),pagesize=A4,leftMargin=47,rightMargin=47,topMargin=43,bottomMargin=45,
        title='SRAM数字存算一体技术路线演进与PPA研究',author='CIM literature project').multiBuild(story,onFirstPage=footer,onLaterPages=footer)
    shutil.copyfile(TARGET,TRACKED)
    result=dict(pdf=TARGET.relative_to(ROOT).as_posix(),tracked_pdf=TRACKED.relative_to(ROOT).as_posix(),
        bytes=TARGET.stat().st_size,sha256=hashlib.sha256(TARGET.read_bytes()).hexdigest(),
        pages=len(PdfReader(TARGET).pages),embedded_fonts=common.FONTS,character_fallbacks=common.FALLBACK)
    (ROOT/'research/evolution/evolution_pdf_build.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('embedded_fonts','character_fallbacks')},ensure_ascii=False))


if __name__=='__main__':render()
