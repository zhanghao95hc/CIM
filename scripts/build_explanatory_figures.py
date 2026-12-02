"""Draw original teaching schematics; these are not copied silicon diagrams."""
from pathlib import Path
import subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/figures"
OUT.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("FigureCN", r"C:\Windows\Fonts\simsun.ttc", subfontIndex=0))
W, H = 900, 380
INK, TEAL, PALE = HexColor("#20373c"), HexColor("#187b79"), HexColor("#edf5f2")


def text(c, x, y, value, size=14, color=INK, centered=False):
    c.setFillColor(color)
    c.setFont("FigureCN", size)
    (c.drawCentredString if centered else c.drawString)(x, y, value)


def box(c, x, y, width, height, lines, fill=PALE):
    c.setFillColor(fill)
    c.setStrokeColor(TEAL)
    c.roundRect(x, y, width, height, 8, stroke=1, fill=1)
    line_height = 21
    for i, line in enumerate(lines):
        text(c, x+width/2, y+height/2+(len(lines)-1)*line_height/2-i*line_height-5, line, 14, centered=True)


def arrow(c, x1, y1, x2, y2):
    c.setStrokeColor(TEAL)
    c.setLineWidth(1.8)
    c.line(x1, y1, x2, y2)
    p=c.beginPath()
    p.moveTo(x2-7, y2+4)
    p.lineTo(x2, y2)
    p.lineTo(x2-7, y2-4)
    c.drawPath(p, stroke=1)


def make(name, draw):
    path=OUT/f"{name}.pdf"
    c=canvas.Canvas(str(path), pagesize=(W,H))
    c.setFillColor(white)
    c.rect(0,0,W,H,stroke=0,fill=1)
    draw(c)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm", "-png", "-scale-to", "1800", "-singlefile", str(path), str(OUT/name)], check=True, capture_output=True)
    print(path.relative_to(ROOT))


def floating(c):
    text(c, 30, 346, "先对齐与先乘法：量化发生的位置不同", 23)
    text(c, 30, 320, "本报告原创概念图；只表达正常有限数的通用顺序，不替代具体宏的符号、舍入与异常值规则。", 13)
    text(c, 30, 263, "AF", 19)
    box(c, 80, 225, 195, 66, ["A、W分别找参考指数", "并对齐至有限保留窗口"])
    box(c, 320, 225, 195, 66, ["对齐后的尾数相乘", "输入量化误差进入乘积"])
    box(c, 560, 225, 285, 66, ["定点归约 → 指数恢复", "输出容器不能恢复已丢弃的信息"])
    arrow(c, 275,258,320,258)
    arrow(c,515,258,560,258)
    text(c, 30, 154, "MF", 19)
    box(c, 80, 116, 195, 66, ["各通道先算尾数乘积", "并形成乘积指数和"])
    box(c, 320, 116, 195, 66, ["按乘积指数参考对齐", "再截为有限乘积窗口"])
    box(c, 560, 116, 285, 66, ["有限位宽归约 → 格式封装", "仍需界定中间溢出、截断与舍入"])
    arrow(c,275,149,320,149)
    arrow(c,515,149,560,149)
    text(c, 30, 68, "在 3 nm compiler 中：11b×11b → 22b乘积 → 对齐截为16b → 17b二补码 → 23b PSUM → FP32。", 14)
    text(c, 30, 42, "路径尺寸来自11316899 Fig4–5；图为本报告重绘。SQNR接近软件基线不等于逐位IEEE浮点等价。", 13)


def reliability(c):
    text(c, 30, 346, "ETCIM：表示相容、输出纠错与存储恢复分开", 23)
    text(c, 30, 320, "本报告原创机制示意；教学算例不代表新增流片测试。具体控制与检查粒度以原文为准。", 13)
    box(c,30,215,250,75,["FACI：已知硬故障", "选择W或~W并补偿输入", "改变表示以兼容stuck-at"])
    box(c,325,215,250,75,["BW-ECC：当前MAC结果", "checksum定误差幅度", "residue定位块并补偿"])
    box(c,620,215,250,75,["PCEC：错误存储单元", "多周期激活集合缩小候选", "唯一定位后读改写"])
    arrow(c,280,252,325,252)
    arrow(c,575,252,620,252)
    text(c,40,183,"~W = -W - 1",17)
    text(c,40,157,"W=5，F=-6，x=3",14)
    text(c,40,134,"xW = -xF - x = 15",14)
    text(c,335,183,"激活bit=1，权重最低位翻转",14)
    text(c,335,157,"权重2 → 3，其他项之和=13",14)
    text(c,335,134,"15(01111) → 16(10000)",14)
    text(c,630,183,"错误：候选取交集",14)
    text(c,630,157,"正确：排除本周期有效激活行",14)
    text(c,630,134,"重复相同模式可能无法区分行",14)
    c.setStrokeColor(HexColor("#c4d5d1"))
    c.line(30,110,870,110)
    text(c,30,78,"输出已纠正 ≠ 存储已修复；整行取反不保证兼容任意多硬故障。",15)
    text(c,30,50,"多错异常仍可触发暂停与片外重载；恢复时延取决于故障模型、输入可观测性及回退机制。",14)


make("floating_alignment_teaching", floating)
make("etcim_protection_teaching", reliability)
