"""Render the curated Chinese literature review; originals stay separate."""
from pathlib import Path
import html
import json
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, LongTable, TableStyle

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUTPUT = ROOT / "output" / "pdf"
OUTPUT.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("ReviewCN", r"C:\Windows\Fonts\simsun.ttc", subfontIndex=0))
BASE = dict(fontName="ReviewCN", wordWrap="CJK", textColor=colors.HexColor("#1c2930"), allowWidows=0, allowOrphans=0)
styles={
    "body":ParagraphStyle("body",fontSize=10,leading=16,spaceAfter=7,**BASE),
    "h1":ParagraphStyle("h1",fontSize=19,leading=27,spaceBefore=14,spaceAfter=12,keepWithNext=True,**BASE),
    "h2":ParagraphStyle("h2",fontSize=14,leading=21,spaceBefore=14,spaceAfter=8,keepWithNext=True,**BASE),
    "h3":ParagraphStyle("h3",fontSize=11,leading=17,spaceBefore=10,spaceAfter=6,keepWithNext=True,**BASE),
    "small":ParagraphStyle("small",fontSize=8,leading=12,spaceAfter=5,**BASE),
    "table":ParagraphStyle("table",fontSize=8.2,leading=12,**BASE),
}

def inline(text):
    # Keep source links live, without printing long machine paths in the body.
    text=html.escape(text)
    def link(m):
        label,url=m.groups()
        if not url.startswith(("https://","http://")):
            return label
        return f'<a href="{html.escape(html.unescape(url),quote=True)}" color="#176d6a"><u>{label}</u></a>'
    text=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",link,text)
    text=re.sub(r"\*\*([^*]+)\*\*",r"<b>\1</b>",text)
    text=re.sub(r"`([^`]+)`",r"\1",text)
    return text.replace("—","-").replace("–","-")

def p(text,style="body"):
    return Paragraph(inline(text),styles[style])

story=[]
meta=json.loads((REPORTS/"文献总台账.json").read_text(encoding="utf-8"))
story += [Spacer(1,58),p("SRAM 数字存内计算","h1"),p("2020-2026 文献分类与技术综述","h1"),Spacer(1,20),p("ISSCC 主线 · JSSC 扩展版 · 关键 VLSI / CICC 补充","h2"),p("检索截止：2026-12-02"),Spacer(1,18),p(f"本轮包含 {meta['record_count']} 条去重文献记录；已取得 {meta['downloaded_papers']} 篇完整论文 PDF，其中 {meta['ieee_originals']} 篇通过已登录 IEEE 会话下载。会议与期刊不同版本分别建条，不能将记录数理解为独立芯片数量。"),p("状态说明：这是阶段性研究成果。下载通道对后续多篇 PDF 持续超时；全部原文下载与全面全文精读尚未完成。逐篇分析显式标明阅读深度、来源与未知条件。"),p("阅读顺序：技术综述 → 指标可比性与扩展映射 → 逐篇分析 → 全文下载台账。原始 PDF 单独存放在本地 library 目录。"),PageBreak()]

def append_markdown(path):
    if not path.exists():
        return
    lines=path.read_text(encoding="utf-8").splitlines()
    table=[]
    code=False
    def flush():
        nonlocal table
        if not table:return
        rows=[]
        for line in table:
            cells=[x.strip().replace(r"\|", "|") for x in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if all(re.fullmatch(r"[:\- ]+",x or "-") for x in cells):continue
            rows.append([p(c,"table") for c in cells])
        if rows:
            n=max(map(len,rows))
            for row in rows:
                row.extend([p("","table")]*(n-len(row)))
            total=A4[0]-90
            widths=[total/n]*n
            t=LongTable(rows,colWidths=widths,repeatRows=1,hAlign="LEFT")
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e6eee9")),("VALIGN",(0,0),(-1,-1),"TOP"),("BOX",(0,0),(-1,-1),0.35,colors.HexColor("#becdc5")),("INNERGRID",(0,0),(-1,-1),0.2,colors.HexColor("#d4ddd7")),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
            story.extend([t,Spacer(1,10)])
        table=[]
    for line in lines:
        if line.startswith("```"):
            flush();code=not code;continue
        if line.lstrip().startswith("|"):
            table.append(line);continue
        flush()
        if not line.strip():continue
        if line.startswith("# "):story.append(p(line[2:],"h1"))
        elif line.startswith("## "):story.append(p(line[3:],"h2"))
        elif line.startswith("### "):story.append(p(line[4:],"h3"))
        elif line.startswith("#### "):story.append(p(line[5:],"h3"))
        elif line.startswith(("- ","* ")):story.append(p("• "+line[2:]))
        elif line.startswith("> "):story.append(p(line[2:],"small"))
        elif re.fullmatch(r"[-*_]{3,}",line):story.append(Spacer(1,8))
        else:story.append(p(line,"small" if code else "body"))
    flush()

for name in ("技术综述_2020-2026.md","补充文献与指标可比性.md","逐篇文献分析.md","文献范围与排除清单.md","全文下载台账.md"):
    if (REPORTS/name).exists():
        if name=="逐篇文献分析.md":
            story.append(PageBreak())
        append_markdown(REPORTS/name)
        story.append(Spacer(1,10))

def footer(canvas,doc):
    canvas.saveState()
    canvas.setFont("ReviewCN",8)
    canvas.setFillColor(colors.HexColor("#6b7974"))
    canvas.drawString(45,27,"SRAM DCIM 文献整理 | 2026-12-02 | 全文状态见逐篇条目")
    canvas.drawRightString(A4[0]-45,27,str(doc.page))
    canvas.restoreState()

class ReviewDoc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable,Paragraph) and flowable.style.name in ("h1","h2"):
            self.outline_counter=getattr(self,"outline_counter",0)+1
            key=f"section-{self.outline_counter}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(),key,0 if flowable.style.name=="h1" else 1,False)

target=OUTPUT/"SRAM_DCIM_2020-2026_阶段性综述.pdf"
ReviewDoc(str(target),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=42,bottomMargin=46,title="SRAM DCIM 2020-2026 文献分类与技术综述",author="CIM Literature Project").build(story,onFirstPage=footer,onLaterPages=footer)
print(target)
