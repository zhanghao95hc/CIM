"""Draw original editable evolution figures and matching PDF/PNG previews.

All text, lines, and bars are emitted from the same drawing commands to SVG
and ReportLab PDF. No publisher artwork is copied. PNG is rendered by Poppler.
Run: .venv/Scripts/python.exe -X utf8 scripts/build_evolution_figures.py
"""

from __future__ import annotations

import hashlib
import html
import json
import math
from pathlib import Path
import shutil
import subprocess

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
SVG_OUT = ROOT / "reports/evolution/figures"
OUT = ROOT / "output/evolution/figures"
INK = "#1c2d39"
MUTED = "#526773"
RULE = "#dbe4e9"
TEAL = "#147b79"
BLUE = "#3c64a4"
AMBER = "#a56723"
PURPLE = "#79519b"
GREY = "#9aa9b3"
FONT = "EvolutionCN"
BOLD = "EvolutionCNBold"
FONT_FAMILY = "Microsoft YaHei, Noto Sans CJK SC, SimSun, sans-serif"


def register_fonts() -> None:
    regular = Path(r"C:\Windows\Fonts\msyh.ttc")
    bold = Path(r"C:\Windows\Fonts\msyhbd.ttc")
    if not regular.exists():
        regular = Path(r"C:\Windows\Fonts\simsun.ttc")
    if not bold.exists():
        bold = regular
    pdfmetrics.registerFont(TTFont(FONT, str(regular), subfontIndex=0))
    pdfmetrics.registerFont(TTFont(BOLD, str(bold), subfontIndex=0))


class Figure:
    """Minimal vector canvas with top-left coordinates and editable SVG text."""

    def __init__(self, name: str, width: int, height: int, title: str, desc: str):
        self.name, self.w, self.h = name, width, height
        self.title, self.desc = title, desc
        self.pdf = OUT / f"{name}.pdf"
        self.c = canvas.Canvas(str(self.pdf), pagesize=(width, height), invariant=1)
        self.c.setTitle(title)
        self.c.setAuthor("Original research synthesis for SRAM DCIM evolution report")
        self.c.setSubject(desc)
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{html.escape(title)}</title>',
            f'<desc id="desc">{html.escape(desc)}</desc>',
        ]
        self.text_items: list[dict] = []
        self.rect(0, 0, width, height, "#ffffff", stroke=None)

    def rect(self, x, y, w, h, fill, stroke=None, radius=0, line_width=1.4):
        self.c.setFillColor(HexColor(fill))
        self.c.setStrokeColor(HexColor(stroke or fill))
        self.c.setLineWidth(line_width)
        if radius:
            self.c.roundRect(x, self.h-y-h, w, h, radius,
                             stroke=int(stroke is not None), fill=1)
        else:
            self.c.rect(x, self.h-y-h, w, h, stroke=int(stroke is not None), fill=1)
        self.svg.append(
            f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" '
            f'rx="{radius}" fill="{fill}" stroke="{stroke or "none"}" '
            f'stroke-width="{line_width}"/>'
        )

    def line(self, x1, y1, x2, y2, color=TEAL, width=2, dashed=False, arrow=False):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(width)
        self.c.setDash([7, 6] if dashed else [])
        self.c.line(x1, self.h-y1, x2, self.h-y2)
        self.c.setDash([])
        dash = ' stroke-dasharray="7 6"' if dashed else ""
        self.svg.append(
            f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
            f'stroke="{color}" stroke-width="{width}"{dash}/>'
        )
        if arrow:
            a = math.atan2(y2-y1, x2-x1)
            for off in (-.52, .52):
                self.line(x2-11*math.cos(a+off), y2-11*math.sin(a+off),
                          x2, y2, color, width)

    def text(self, x, y, value, size=23, color=INK, bold=False, anchor="start"):
        text = str(value)
        font = BOLD if bold else FONT
        missing = [ch for ch in text if ord(ch) not in pdfmetrics.getFont(font).face.charToGlyph]
        if missing:
            raise ValueError(f"Missing glyphs in {self.name}: {missing!r}")
        tw = pdfmetrics.stringWidth(text, font, size)
        left = x - tw/2 if anchor == "middle" else (x-tw if anchor == "end" else x)
        if left < -0.1 or left+tw > self.w+.1 or y-size < -1 or y > self.h+1:
            raise ValueError(f"Text outside figure: {self.name}: {text!r}")
        self.c.setFont(font, size)
        self.c.setFillColor(HexColor(color))
        method = self.c.drawCentredString if anchor == "middle" else (
            self.c.drawRightString if anchor == "end" else self.c.drawString)
        method(x, self.h-y, text)
        self.svg.append(
            f'<text x="{x:.3f}" y="{y:.3f}" text-anchor="{anchor}" '
            f'font-family="{FONT_FAMILY}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" fill="{color}">{html.escape(text)}</text>'
        )
        self.text_items.append({"text": text, "x": x, "baseline_y": y,
                                "font_size": size, "width": tw, "font": font})

    def heading(self, title, subtitle):
        self.text(42, 52, title, 35, bold=True)
        self.text(42, 89, subtitle, 22, MUTED)

    def save(self) -> dict:
        self.c.showPage()
        self.c.save()
        svg_path = SVG_OUT / f"{self.name}.svg"
        svg_path.write_text("\n".join(self.svg + ["</svg>"]) + "\n", encoding="utf-8", newline="\n")
        subprocess.run([shutil.which("pdftoppm") or "pdftoppm", "-png", "-scale-to", "2800",
                        "-singlefile", str(self.pdf), str(OUT/self.name)],
                       check=True, capture_output=True)
        return {"name": self.name, "width": self.w, "height": self.h,
                "svg": str(svg_path.relative_to(ROOT)),
                "pdf": str(self.pdf.relative_to(ROOT)),
                "png": str((OUT/f"{self.name}.png").relative_to(ROOT)),
                "svg_sha256": hashlib.sha256(svg_path.read_bytes()).hexdigest(),
                "pdf_sha256": hashlib.sha256(self.pdf.read_bytes()).hexdigest(),
                "render_method": "same drawing commands -> SVG + PDF; Poppler -> PNG",
                "text_items": self.text_items}


def draw_origins() -> dict:
    f = Figure("evolution_origins", 1400, 650,
               "SRAM数字计算的前史与AI宏：按机制看演进",
               "原创概念图。阶段按机制排布，不是线性时间比例，也不声明唯一首创或论文直接继承。")
    f.heading("SRAM数字计算的前史与AI宏：按机制看演进",
              "阶段按机制排布，不按年份跨度等比例绘制；不声明唯一首创。")
    stages = [
        ("1992", "C-RAM", "6T SRAM + 列旁PE", "位串行SIMD原型"),
        ("2015 / 2016", "布尔逻辑", "可重构CAM/SRAM", "Logic-in-Memory"),
        ("2017", "缓存内计算", "Compute Caches", "位逻辑与算术"),
        ("2019", "Compute SRAM", "整数 / FP微程序", "位串行与条件执行"),
        ("2020以后", "专用AI宏", "多比特MAC", "归约、精度与驻留"),
    ]
    xs = [40, 310, 580, 850, 1120]
    for x, (year, title, line1, line2) in zip(xs, stages):
        f.rect(x, 178, 242, 220, "#eef6f5", TEAL, radius=12)
        f.rect(x, 178, 242, 9, TEAL, radius=3)
        f.text(x+121, 229, year, 30 if len(year) < 10 else 26,
               TEAL, bold=True, anchor="middle")
        f.text(x+121, 278, title, 26, bold=True, anchor="middle")
        f.text(x+121, 325, line1, 23, anchor="middle")
        f.text(x+121, 363, line2, 23, MUTED, anchor="middle")
    for x in xs[:-1]:
        f.line(x+246, 288, x+264, 288, color=TEAL, width=2.5, arrow=True)
    f.rect(40, 444, 1322, 72, "#fbf3e8", "#d6ba95", radius=10)
    f.text(60, 475, "边界支路：2018 Khwa采用模拟电压归约，不接入纯数字MAC直线。", 25, AMBER, bold=True)
    f.text(60, 503, "目标数据与输出可为数字，不代表内部累加路径也属于全数字。", 21, AMBER)
    f.line(44, 556, 102, 556, arrow=True, width=2.3)
    f.text(118, 563, "箭头表示本报告的时间/机制关联，不表示逐篇直接继承。", 23, MUTED)
    f.text(42, 600, "至少1992年已有可核6T SRAM C-RAM原型；2020不是广义数字SRAM算术的起点。", 23)
    f.text(42, 633, "证据层级：2015/16以摘要及官方会议程序为限；其余节点的原稿与定位见正文。", 21, MUTED)
    return f.save()


BRANCHES = [
    {"lane": "精确整数", "sub": "与存储端口", "color": TEAL, "fill": "#eaf5f2",
     "nodes": [(2021, "9365766", ["6T + NOR", "数字加法树"]),
               (2022, "9731754", ["1R1W 12T", "读算端口分离"]),
               (2023, "10268725", ["D6CIM", "静态HCA"])]},
    {"lane": "复用与状态", "sub": "驻留与调度", "color": BLUE, "fill": "#edf2fa",
     "nodes": [(2024, "10684274", ["S2D", "列间DDP"]),
               (2025, "11456066", ["OS-CIM", "驻留 + DLS"]),
               (2026, "11409250", ["SNN / CNN", "时间步复用"])]},
    {"lane": "数值格式", "sub": "与近似计算", "color": PURPLE, "fill": "#f3eef8",
     "nodes": [(2023, "10477933", ["DB6T / FCU", "低位近似"]),
               (2024, "10873364", ["PD-CIM", "regime优化"]),
               (2026, "11409034", ["MX / FP8", "尺度与位宽"])]},
    {"lane": "低压可靠性", "sub": "与编译", "color": AMBER, "fill": "#fbf2e7",
     "nodes": [(2024, "11007640", ["ETCIM", "修复与校验"]),
               (2025, "11316899", ["3nm编译器", "装载与时序"]),
               (2026, "11641834", ["TCL", "相位与使能"]),
               (2026, "11577204", ["2nm多MAC", "共享权重"])]},
]


def check_branch_years() -> list[dict]:
    by_id = {}
    for name in ("integer_2020_2023_milestones.json", "recent_milestones.json"):
        data = json.loads((ROOT/"research/evolution"/name).read_text(encoding="utf-8"))
        for n in data["milestones"]:
            by_id[n["ieee_id"]] = n
    result = []
    for lane in BRANCHES:
        for year, ieee_id, lines in lane["nodes"]:
            actual = by_id[ieee_id]["year"]
            if actual != year:
                raise ValueError(f"First-disclosure year mismatch {ieee_id}: {year} vs {actual}")
            result.append({"year": year, "ieee_id": ieee_id,
                           "label": "/".join(lines), "source_year": actual})
    # The single numeric-format label intentionally represents two parallel 2026 works.
    assert by_id["11577503"]["year"] == 2026
    result.append({"year": 2026, "ieee_id": "11577503",
                   "label": "MX / FP8 card: FP8 hierarchical alignment"})
    return result


def draw_branches() -> dict:
    f = Figure("evolution_branches", 1400, 850,
               "2020–2026：四条问题分支并行演化",
               "原创选点示意。年份为首次公开年，不表示6T/8T/12T必然替代，虚线不是逐篇直接继承。")
    f.heading("2020–2026：四条问题分支并行演化",
              "年份按首次公开证据定位；会议/期刊扩展不重复画成一次新发明。")
    f.text(42, 124, "虚线仅指示同类问题随时间延伸；各点不是逐篇直接继承，也不是6T/8T/12T替代链。", 21, MUTED)
    left, col = 246, 160
    for j, year in enumerate(range(2020, 2027)):
        x = left + col*j + col/2
        f.text(x, 177, year, 25, bold=True, anchor="middle")
        f.line(x, 196, x, 802, color=RULE, width=1)
    tops = [212, 350, 488, 626]
    heights = [130, 130, 130, 184]
    for lane_i, (lane, top, height) in enumerate(zip(BRANCHES, tops, heights)):
        center = top + height/2
        color = lane["color"]
        f.rect(30, top, 1340, height, lane["fill"], radius=10)
        # Redraw column guides over the pale lane panel.
        for j in range(7):
            x = left + col*j + col/2
            f.line(x, top+5, x, top+height-5, color="#d6e2e7", width=.8)
        f.rect(30, top, 184, height, "#ffffff", color, radius=10)
        f.text(122, center-6, lane["lane"], 24, color, bold=True, anchor="middle")
        f.text(122, center+30, lane["sub"], 23, color, anchor="middle")
        f.line(229, center, 1360, center, color, 2, dashed=True, arrow=True)
        late_idx = 0
        for year, ieee_id, lines in lane["nodes"]:
            x = left + col*(year-2020) + col/2
            if lane_i == 3 and year == 2026:
                card_y, card_h = (638 if late_idx == 0 else 730), 68
                late_idx += 1
            else:
                card_y, card_h = center-40, 80
            f.rect(x-75, card_y, 150, card_h, "#ffffff", color, radius=8, line_width=1.7)
            for value, font, size in ((lines[0], BOLD, 22), (lines[1], FONT, 21.5)):
                if pdfmetrics.stringWidth(value, font, size) > 136:
                    raise ValueError(f"Branch label too wide for its card: {value}")
            f.text(x, card_y+29, lines[0], 22, color, bold=True, anchor="middle")
            f.text(x, card_y+57, lines[1], 21.5, anchor="middle")
    f.text(42, 839, "图示13个短标签，MX/FP8含两个并行工作；只选机制节点，不代表全部论文或独立样片数量。", 21, MUTED)
    return f.save()


def draw_ppa_scope() -> dict:
    f = Figure("evolution_ppa_scope", 1400, 850,
               "同一近似优化：局部与整体的收益不同",
               "OpenACM 64×32，Exact对AC4-4。四项分别归一到自己的Exact基线；后布局而非硅测，近似质量限给定任务。")
    f.heading("同一近似优化：局部与整体的收益不同",
              "64×32 OpenACM：SRAM固定48642 µm²；每一组条形分别以自身Exact基线为100%。")
    f.rect(340, 117, 28, 20, GREY)
    f.text(379, 136, "Exact", 24, MUTED, bold=True)
    f.rect(540, 117, 28, 20, TEAL)
    f.text(579, 136, "AC4-4", 24, TEAL, bold=True)
    f.text(1020, 136, "原始值 / 相对变化", 23, MUTED)
    bar_x, bar_w, bar_h = 340, 670, 25
    items = [
        ("局部逻辑面积", "µm²", 6268, 1945, "6268", "1945"),
        ("整块P&R面积", "µm²", 54910, 50587, "54910", "50587"),
        ("功率", "mW", 2.32, .642, "2.32", "0.642"),
        ("关键路径延迟", "ns", 5.24, 5.24, "5.24", "5.24"),
    ]
    for k, (label, unit, before, after, raw_b, raw_a) in enumerate(items):
        y = 175 + k*125
        f.text(44, y+28, label, 25, bold=True)
        f.text(44, y+65, unit, 24, MUTED)
        f.rect(bar_x, y+4, bar_w, bar_h, "#edf0f3")
        f.rect(bar_x, y+47, bar_w, bar_h, "#edf0f3")
        f.rect(bar_x, y+4, bar_w, bar_h, GREY)
        f.rect(bar_x, y+47, bar_w*after/before, bar_h, TEAL)
        f.text(1034, y+27, raw_b, 25, MUTED)
        change = (after/before-1)*100
        result = "不变 (0%)" if not change else f"{change:+.2f}%"
        f.text(1034, y+71, f"{raw_a}  ({result})" if change else f"{raw_a}  不变 (0%)",
               25, TEAL, bold=True)
        if k < 3:
            f.line(40, y+100, 1360, y+100, color=RULE, width=1)
    f.rect(40, 700, 1320, 106, "#f0f5f7", radius=10)
    f.text(60, 730, "条件：FreePDK45 / OpenROAD后布局；100MHz，0.5pF负载；SRAM access主导时序。", 23)
    f.text(60, 762, "近似质量：ResNet18 / CIFAR10，Top1 87.15%到87.15%（表精度）；Top5 99.61%到99.60%。", 22)
    f.text(60, 792, "非硅测；没有已证速度提升；准确度结论限该任务，不承诺IEEE754全域等价。", 22, MUTED)
    f.text(42, 837, "来源：arXiv2606.08430v1，PDF p5 TableII、p6 TableIV；变化率=(新值/基线-1)×100%。", 21, MUTED)
    return f.save()


def main() -> None:
    if not shutil.which("pdftoppm"):
        raise RuntimeError("Poppler pdftoppm is required to render the matching PDF previews")
    SVG_OUT.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    register_fonts()
    branch_checks = check_branch_years()
    records = [draw_origins(), draw_branches(), draw_ppa_scope()]
    inputs = ["research/evolution/early_origins_evidence.json",
              "research/evolution/integer_2020_2023_milestones.json",
              "research/evolution/recent_milestones.json"]
    manifest = {"title": "Original editable SRAM DCIM evolution figures",
                "as_of": "2026-12-10", "figures": records,
                "branch_year_checks": branch_checks,
                "source_json_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in inputs},
                "rendered_vs_viewed_policy": "This build manifest records generation only; actual visual review is separate.",
                "publisher_artwork_embedded": False}
    (OUT/"evolution_figures_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"generated": [r["name"] for r in records],
                      "editable_svg_directory": str(SVG_OUT),
                      "preview_directory": str(OUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
