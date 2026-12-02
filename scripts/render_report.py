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
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, LongTable, TableStyle, Image
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUTPUT = ROOT / "output" / "pdf"
OUTPUT.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("ReviewCN", r"C:\Windows\Fonts\simsun.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("ReviewLatin", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("ReviewSymbols", r"C:\Windows\Fonts\seguisym.ttf"))
FALLBACK_FONTS = {"ŷ": "ReviewLatin", "⊗": "ReviewSymbols", "∂": "ReviewSymbols", "↔": "ReviewSymbols"}
for glyph, font_name in FALLBACK_FONTS.items():
    if ord(glyph) not in pdfmetrics.getFont(font_name).face.charWidths:
        raise ValueError(f"Declared fallback font lacks {glyph}")
SUPPORTED_TEXT_GLYPHS = set(pdfmetrics.getFont("ReviewCN").face.charWidths) | {ord(c) for c in FALLBACK_FONTS} | {ord("ᵀ")}
BASE = dict(fontName="ReviewCN", wordWrap="CJK", textColor=colors.HexColor("#1c2930"), allowWidows=0, allowOrphans=0)
styles={
    "body":ParagraphStyle("body",fontSize=10,leading=16,spaceAfter=7,**BASE),
    "h1":ParagraphStyle("h1",fontSize=19,leading=27,spaceBefore=14,spaceAfter=12,keepWithNext=True,**BASE),
    "h2":ParagraphStyle("h2",fontSize=14,leading=21,spaceBefore=14,spaceAfter=8,keepWithNext=True,**BASE),
    "h3":ParagraphStyle("h3",fontSize=11,leading=17,spaceBefore=10,spaceAfter=6,keepWithNext=True,**BASE),
    "small":ParagraphStyle("small",fontSize=8,leading=12,spaceAfter=5,**BASE),
    "table":ParagraphStyle("table",fontSize=8.2,leading=12,**BASE),
}

def inline(text, literal=False):
    # Keep source links live, without printing long machine paths in the body.
    # SimSun lacks U+2212, U+0177 and U+2297. Never silently drop signs.
    for dash in ("−", "—", "–", "‑", "‐"):
        text = text.replace(dash, "-")
    missing = {char for char in text if not char.isspace() and ord(char) not in SUPPORTED_TEXT_GLYPHS}
    if missing:
        raise ValueError(f"Missing font glyphs: {sorted(missing)}")
    if literal:
        text = html.escape(text)
        for glyph, font_name in FALLBACK_FONTS.items():
            text = text.replace(glyph, f'<font name="{font_name}">{glyph}</font>')
        return text.replace("ᵀ", "<super>T</super>")
    code_spans=[]
    def preserve_code(match):
        code_spans.append(match.group(1))
        return f"INLINE_CODE_SPAN_{len(code_spans)-1}_TOKEN"
    text=re.sub(r"`([^`]+)`",preserve_code,text)
    text=html.escape(text)
    def link(m):
        label,url=m.groups()
        if not url.startswith(("https://","http://")):
            return label
        return f'<a href="{html.escape(html.unescape(url),quote=True)}" color="#176d6a"><u>{label}</u></a>'
    text=re.sub(r"\[([^\]]+)\]\(([^)]+)\)",link,text)
    text=re.sub(r"\*\*([^*]+)\*\*",r"<b>\1</b>",text)
    for index, code_text in enumerate(code_spans):
        text=text.replace(f"INLINE_CODE_SPAN_{index}_TOKEN",html.escape(code_text))
    for glyph, font_name in FALLBACK_FONTS.items():
        text = text.replace(glyph, f'<font name="{font_name}">{glyph}</font>')
    text = text.replace("ᵀ", "<super>T</super>")
    return text.replace("—","-").replace("–","-")

def p(text,style="body",literal=False):
    return Paragraph(inline(text,literal=literal),styles[style])

story=[]
meta=json.loads((REPORTS/"文献总台账.json").read_text(encoding="utf-8"))
pending_reviews=meta["round4_downloaded_papers_awaiting_pdf_review"]
reading_completion=(f"另有{pending_reviews}篇新取得的PDF版本仍待精读，台账逐项标明，不由文件存在推断阅读完成。" if pending_reviews else "已取得的PDF均有技术、测量与关键图表阅读记录；未取得的文献保留其原有证据等级。")
toc = TableOfContents(
    levelStyles=[ParagraphStyle("ChapterTOC", fontSize=9.5, leading=14, spaceBefore=1, **BASE)],
    dotsMinLevel=0,
    tableStyle=TableStyle([("LEFTPADDING",(0,0),(-1,-1),0), ("RIGHTPADDING",(0,0),(-1,-1),0), ("TOPPADDING",(0,0),(-1,-1),1), ("BOTTOMPADDING",(0,0),(-1,-1),1)]),
)
story += [
    Spacer(1,58), p("SRAM 数字存内计算","h1"),
    p("2020-2026 原文深化技术报告","h1"),
    p("第四轮深化版","h2"), Spacer(1,12),
    p("计算原理 · 数值数据通路 · 电路时序 · 系统映射","h2"),
    p("文献检索截止：2026-12-02；本版报告更新：2026-12-03"), Spacer(1,18),
    p(f"主目录 {meta['record_count']} 条记录；本地校验论文PDF {meta['downloaded_papers']} 篇（IEEE正式原版 {meta.get('ieee_originals',0)} 篇）。累计阅读 {meta.get('current_fulltext_reviewed',0)} 篇原文：PDF精读 {meta.get('pdf_fulltexts_read',0)} 篇，IEEE HTML全文 {meta.get('html_fulltexts_read',0)} 篇，两者交集 {meta.get('pdf_and_html_fulltexts_read',0)} 篇。另列 {meta.get('methods_supplementary_records',0)} 篇方法作者稿，不混入主库或独立芯片数量。"),
    p(f"第四轮新增归档{meta['round4_newly_archived_pdf_papers']}篇、{meta['round4_archived_pdf_pages']}页，其中IEEE会话原版{meta['round4_ieee_original_papers']}篇、公开机构原文{meta['round4_public_source_papers']}篇；本轮正式PDF阅读{meta['round4_pdf_fulltexts_read']}篇。OA-CIM、D2CIM、MTDiff、Denim、训练/转置、POSIT、输出驻留与可编程系统均补入原文分析。" + reading_completion),
    p("阅读顺序：技术总览与原理 → 体系结构与算子比较 → 整数/数据复用/先进工艺 → 浮点数值与训练 → 可靠性与稀疏调度 → Transformer/解码/扩散 → 张量与多芯片 → 自动化及系统模型 → 逐篇分析与全文状态。原文实测、仿真、教学推导和工程复现建议分别标注；宏、芯片、系统与片外访存的分母分别保留。全文缺口仍见末尾台账。原文保存在library，Git不收录原始全文。"),
    PageBreak(),
    p("目录","h1"),
    p("点击章节名或页码跳转；PDF书签另列各节与逐篇条目。", "small"),
    toc,
    PageBreak(),
]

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
        if code:
            if line.strip():
                story.append(p(line,"small",literal=True))
            continue
        if re.search(r"\\[\[\]()]", line):
            raise ValueError(f"Unrendered LaTeX math delimiter in {path.name}: {line}")
        if line.lstrip().startswith("|"):
            table.append(line);continue
        flush()
        if not line.strip():continue
        image_match = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
        if image_match:
            image_path = (path.parent / image_match.group(2)).resolve()
            if not image_path.is_file():
                raise FileNotFoundError(image_path)
            figure = Image(str(image_path))
            figure_width = A4[0]-90
            figure.drawHeight = figure.imageHeight * figure_width / figure.imageWidth
            figure.drawWidth = figure_width
            figure.keepWithNext = True
            figure_gap = Spacer(1,8)
            figure_gap.keepWithNext = True
            story.extend([figure, figure_gap])
            continue
        if line.startswith("# "):
            chapter_heading=p(line[2:],"h1")
            chapter_heading.report_chapter=True
            story.append(chapter_heading)
        elif line.startswith("## "):story.append(p(line[3:],"h2"))
        elif line.startswith("### "):story.append(p(line[4:],"h3"))
        elif line.startswith("#### "):story.append(p(line[5:],"h3"))
        elif line.startswith(("- ","* ")):story.append(p("• "+line[2:]))
        elif line.startswith("> "):story.append(p(line[2:],"small"))
        elif re.fullmatch(r"[-*_]{3,}",line):story.append(Spacer(1,8))
        else:story.append(p(line,"small" if code else "body"))
    flush()

CHAPTERS = (
    "技术综述_2020-2026.md", "技术原理与评估方法.md", "计算通路与保护机制图解.md",
    "第四轮体系结构对比与复现模型.md",
    "可重构整数宏与动态逻辑机制分析.md", "权重表示与复用数据流机制分析.md",
    "第四轮早期宏与非MAC应用原版分析.md",
    "第四轮先进工艺与结果级保护分析.md",
    "第四轮微缩格式与先进工艺原版复核.md",
    "浮点数值路径深度分析.md", "异常值与近似浮点宏机制分析.md",
    "第四轮浮点训练与近似计算分析.md", "第四轮转置训练与POSIT数值路径分析.md",
    "第四轮浮点会议原版与乘法近似复核.md",
    "原文复核与关键技术详解.md", "可靠性与稀疏调度深度分析.md", "第三轮原版复核与机制补充.md",
    "第四轮输出驻留与可编程数据流分析.md", "第四轮共享指数与位级压缩分析.md",
    "Transformer预填充与解码机制分析.md", "D2CIM解码路径与缩放机制分析.md",
    "第四轮扩散模型与动态带宽分析.md",
    "张量映射与多芯片系统分析.md", "近似电路与自动化设计的证据边界.md", "系统级仿真与数据搬移模型分析.md",
    "第四轮可编程系统与数据搬移分析.md",
    "补充文献与指标可比性.md", "逐篇文献分析.md", "文献范围与排除清单.md", "全文下载台账.md", "方法补充台账.md",
)
if set(name for name in CHAPTERS if name.startswith("第四轮")) != set(meta["round4_report_chapters"]):
    raise ValueError("Fourth-round chapter list differs from the catalogue; rebuild the catalogue after all chapters are saved.")
for index, name in enumerate(CHAPTERS):
    if not (REPORTS/name).is_file():
        raise FileNotFoundError(REPORTS/name)
    if index and name not in ("文献范围与排除清单.md", "全文下载台账.md"):
        story.append(PageBreak())
    elif index:
        story.append(Spacer(1,10))
    append_markdown(REPORTS/name)

def footer(canvas,doc):
    canvas.saveState()
    canvas.setFont("ReviewCN",8)
    canvas.setFillColor(colors.HexColor("#6b7974"))
    canvas.drawString(45,27,"SRAM DCIM 第四轮深化版 | 2026-12-03 | 全文状态见逐篇条目")
    canvas.drawRightString(A4[0]-45,27,str(doc.page))
    canvas.restoreState()

class ReviewDoc(SimpleDocTemplate):
    def beforeDocument(self):
        self.outline_counter=0

    def afterFlowable(self, flowable):
        if isinstance(flowable,Paragraph) and flowable.style.name in ("h1","h2"):
            self.outline_counter=getattr(self,"outline_counter",0)+1
            key=f"section-{self.outline_counter}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(),key,0 if flowable.style.name=="h1" else 1,False)
            if getattr(flowable,"report_chapter",False):
                self.notify("TOCEntry",(0,html.escape(flowable.getPlainText()),self.page,key))

target=OUTPUT/"SRAM_DCIM_2020-2026_原文深化技术报告_第四轮深化版.pdf"
ReviewDoc(str(target),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=42,bottomMargin=46,title="SRAM DCIM 2020-2026 原文深化技术报告·第四轮",author="CIM Literature Project").multiBuild(story,onFirstPage=footer,onLaterPages=footer)
print(target)
