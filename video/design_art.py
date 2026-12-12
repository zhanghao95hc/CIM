"""Eight original mechanism panels for lesson 08; Pillow drawing only.

All numeric bars use their stated physical denominator and a common linear
scale within each comparison. No paper artwork, frame output, or file writes.
"""

from functools import lru_cache
from math import atan2, cos, sin, pi
from pathlib import Path

from PIL import ImageDraw, ImageFont

BG, PANEL = "#102137", "#162D46"
MINT, GOLD, WHITE = "#52E1C2", "#FFBF69", "#F4F7FB"
MUTED, LINE, MEMORY = "#91ABC5", "#38526D", "#42566F"


@lru_cache(maxsize=40)
def _font(size=30, bold=False):
    for directory in (Path("C:/Windows/Fonts"), Path("/mnt/c/Windows/Fonts")):
        file = directory / ("msyhbd.ttc" if bold else "msyh.ttc")
        if file.exists():
            return ImageFont.truetype(str(file), size)
    raise FileNotFoundError("Microsoft YaHei msyh.ttc/msyhbd.ttc required")


def _rgb(s):
    if isinstance(s, tuple):
        return s[:3]
    return tuple(int(s.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))


def _blend(a, b, q):
    return tuple(round(x+(y-x)*q) for x, y in zip(_rgb(a), _rgb(b)))


class _Pen:
    def __init__(self, im, step, t):
        self.d, self.step = ImageDraw.Draw(im), max(0, int(step))
        q = max(0, min(1, float(t)/.12))
        self.fade = q*q*(3-2*q)

    def c(self, first, accent=MINT):
        if self.step < first:
            return LINE
        return _blend(LINE, accent, self.fade if self.step == first else 1)

    def text(self, x, y, s, size=30, fill=WHITE, bold=False, anchor="mm"):
        self.d.text((x, y), s, font=_font(size, bold), fill=fill, anchor=anchor)

    def box(self, xy, s=None, fill=PANEL, edge=LINE, width=2, size=30,
            ink=WHITE, radius=12):
        self.d.rounded_rectangle(xy, radius, fill=fill, outline=edge, width=width)
        if s is not None:
            self.text((xy[0]+xy[2])/2, (xy[1]+xy[3])/2, s, size, ink)

    def arrow(self, points, color=MINT, width=4, head=12):
        self.d.line(points, fill=color, width=width, joint="curve")
        x, y = points[-1]
        px, py = points[-2]
        a = atan2(y-py, x-px)
        self.d.polygon([(x, y), (x-head*cos(a-pi/6), y-head*sin(a-pi/6)),
                        (x-head*cos(a+pi/6), y-head*sin(a+pi/6))], fill=color)

    def bar(self, x, y, value, maximum, width, first, color=MINT, height=39):
        self.box((x, y, x+width, y+height), fill=PANEL, edge=PANEL, radius=7)
        extent = width*value/maximum
        if self.step >= first:
            q = self.fade if self.step == first else 1
            self.box((x, y, x+max(1, extent*q), y+height), fill=self.c(first, color),
                     edge=self.c(first, color), radius=6)
        return x+extent

    def memory(self, xy, first=0, rows=5, cols=5):
        x1, y1, x2, y2 = xy
        for i in range(rows):
            for j in range(cols):
                x, y = x1+j*(x2-x1)/cols, y1+i*(y2-y1)/rows
                self.box((x, y, x+(x2-x1)/cols-6, y+(y2-y1)/rows-6),
                         fill=PANEL, edge=self.c(first), radius=3)


def _rails(p):
    p.box((42, 22, 1078, 83), "同一宏 · INT12 · 0.55 V · 输入翻转率 25%", size=30)
    p.text(183, 126, "阵列供电", 30, p.c(2))
    p.text(492, 126, "数字供电", 30, p.c(2, GOLD))
    p.d.line([(65, 154), (300, 154)], fill=p.c(2), width=6)
    p.d.line([(363, 154), (607, 154)], fill=p.c(2, GOLD), width=6)
    p.box((61, 182, 305, 431), edge=p.c(1), width=3)
    p.text(183, 218, "标准 6T 阵列", 29)
    p.memory((82, 257, 290, 414), 1, 4, 5)
    p.arrow([(307, 300), (357, 300)], p.c(1), 4)
    for i, y in enumerate((204, 350)):
        p.box((370, y, 607, y+80), f"乘加第{i+1}级", edge=p.c(3, GOLD), width=3, size=30)
    p.arrow([(488, 287), (488, 343)], p.c(3, GOLD), 4)
    p.text(337, 489, "两级流水：重叠相邻运算", 29, p.c(3))
    p.text(866, 132, "能效 / TOPS/W", 30, p.c(4, WHITE))
    for y, label, val, color in ((214, "不切换行", 32.5, MINT),
                                 (354, "每 4 拍换行", 22.9, GOLD)):
        p.text(704, y-34, label, 28, WHITE, anchor="lm")
        end = p.bar(704, y, val, 35, 284, 5, color)
        p.text(end+13, y+20, str(val), 34, p.c(5, color), True, "lm")
    if p.step >= 6:
        p.box((703, 461, 1060, 535), "能效下降 29.54%", edge=p.c(6, GOLD),
              size=31, ink=p.c(6, GOLD))
    p.text(336, 541, "阵列读出也要计入能耗", 27, MUTED)


def _load(p):
    p.text(554, 45, "同样装载 64 行权重，比较写入拍数", 32, WHITE, True)
    p.box((48, 126, 224, 239), "权重流", edge=p.c(0), width=3, size=34)
    p.arrow([(226, 182), (272, 182)], p.c(0), 4)
    p.text(468, 118, "写入阵列", 30, p.c(1))
    for j in range(8):
        p.box((278+j*42, 150, 313+j*42, 211), fill=PANEL, edge=p.c(1), radius=5)
    p.text(466, 246, "示意八组，每组八行", 26, MUTED)
    for y, label, cycles, first, accent in ((334, "1 行 / 拍", 64, 2, GOLD),
                                            (432, "2 行 / 拍", 32, 3, MINT)):
        p.text(131, y+18, label, 29)
        end = p.bar(263, y, cycles, 64, 358, first, accent, 37)
        p.text(end+15, y+19, f"{cycles} 拍", 30, p.c(first, accent), True, "lm")
    p.box((765, 120, 1065, 256), edge=p.c(5, GOLD), width=3)
    p.text(915, 157, "外部供给示例", 28, p.c(5, GOLD))
    p.text(915, 216, "51.2 GB/s", 35, p.c(5, GOLD), True)
    p.arrow([(915, 263), (915, 309)], p.c(5, GOLD), 4)
    p.box((765, 317, 1065, 454), edge=p.c(4), width=3)
    p.text(915, 354, "八行写入推演", 28, p.c(4))
    p.text(915, 410, "98.56 GB/s", 35, p.c(4), True)
    p.text(551, 532, "有效装载带宽 ≤ min（内部写入，外部供数）", 30, p.c(6, GOLD))


def _adder(p):
    p.text(558, 42, "分别归一化：正极性功率 = 100，性能 = 100", 29, WHITE, True)
    for i, (title, power, perf) in enumerate((("正极性", 100, 100),
                                             ("极性反转", 94, 87.7),
                                             ("仅反转和位", 86, 93.6))):
        x = 45+i*363
        p.box((x, 108, x+303, 438), edge=p.c(max(1, i+1)), width=3)
        p.text(x+151, 146, title, 31, WHITE, True)
        for bx, value, color, label in ((x+49, power, MINT, "功率"),
                                          (x+181, perf, GOLD, "性能")):
            top = 365-value*1.51
            p.box((bx, top, bx+71, 365), fill=p.c(max(1, i+1), color),
                  edge=p.c(max(1, i+1), color), radius=7)
            p.text(bx+35, top-26, f"{value:g}", 31, p.c(max(1, i+1), color), True)
            p.text(bx+35, 400, label, 28, color)
    p.box((44, 474, 1077, 555), edge=LINE)
    p.text(309, 514, "对中间方案：性能 +6.73%", 29, p.c(4))
    p.text(825, 514, "对最初方案：性能 −6.4%", 29, p.c(5, GOLD))


def _encode(p):
    p.text(557, 39, "相邻路线：多位锁存器，不是 6T 阵列", 31, GOLD, True)
    p.text(154, 112, "激活侧编码", 29, MUTED)
    for xy, label, first, accent in (
        ((66, 149, 272, 222), "激活输入", 0, MINT),
        ((389, 149, 612, 222), "每次重复编码", 0, GOLD),
        ((768, 149, 1055, 222), "选择部分积", 0, MINT)):
        p.box(xy, label, edge=p.c(first, accent), width=3, size=30)
    p.arrow([(278, 185), (380, 185)], p.c(0, GOLD), 4)
    p.arrow([(618, 185), (760, 185)], p.c(0, GOLD), 4)
    p.text(181, 298, "提前到权重写入", 29, p.c(2))
    blocks = ((51, 244, "8 位权重"), (320, 532, "写入时编码"),
              (608, 811, "12 位锁存"), (881, 1071, "后续复用"))
    for i, (x1, x2, label) in enumerate(blocks):
        p.box((x1, 345, x2, 423), label, edge=p.c(2 if i < 3 else 3), width=3, size=29)
        if i < 3:
            p.arrow([(x2+5, 384), (blocks[i+1][0]-8, 384)], p.c(2), 3)
    p.text(987, 282, "新激活", 28, p.c(3))
    p.arrow([(985, 306), (985, 336)], p.c(3), 3)
    p.text(710, 458, "多存 4 bit", 28, p.c(2, GOLD))
    p.box((53, 498, 449, 561), "计算功率 −28%", edge=p.c(4), size=31, ink=p.c(4))
    p.box((493, 498, 775, 561), "面积 +7%", edge=p.c(5, GOLD), size=31, ink=p.c(5, GOLD))
    p.text(946, 530, "复用摊销成本", 28, p.c(5))


def _dual(p):
    p.text(555, 37, "同条件：0.5 V · INT8 · 64 × 8 · 18 行", 30, WHITE, True)
    p.box((47, 224, 249, 389), edge=p.c(0), width=3)
    p.text(148, 266, "权重阵列", 31)
    p.memory((70, 305, 230, 373), 0, 2, 4)
    p.arrow([(251, 307), (306, 307)], p.c(0), 4)
    p.d.ellipse((299, 299, 315, 315), fill=p.c(0))
    p.arrow([(307, 307), (345, 307), (345, 216), (398, 216)], p.c(0), 4)
    p.arrow([(307, 307), (345, 307), (345, 391), (398, 391)], p.c(0), 4)
    p.text(164, 439, "共享一次读出", 28, p.c(0))
    for y, name in ((176, "乘加甲"), (351, "乘加乙")):
        p.box((405, y, 609, y+80), name, edge=p.c(0), width=3, size=32)
    p.box((54, 107, 250, 164), "独立输入甲", edge=p.c(1, GOLD), size=28)
    p.arrow([(254, 135), (506, 135), (506, 169)], p.c(1, GOLD), 3)
    p.box((54, 484, 250, 541), "独立输入乙", edge=p.c(1, GOLD), size=28)
    p.arrow([(254, 513), (507, 513), (507, 437)], p.c(1, GOLD), 3)
    p.text(877, 98, "能效 / TOPS/W", 29, MUTED)
    groups = ((143, "仅读乘加通路", (95.6, 88.8), 3),
              (344, "每拍换权重", (46.3, 47.3), 4))
    for y, title, values, first in groups:
        p.text(872, y, title, 29, WHITE, True)
        for j, value in enumerate(values):
            yy = y+38+j*58
            p.text(715, yy+18, "单路" if j == 0 else "双路", 27, MUTED)
            end = p.bar(762, yy, value, 100, 233, first, GOLD if j == 0 else MINT, 35)
            p.text(end+9, yy+18, f"{value:g}", 28,
                   p.c(first, GOLD if j == 0 else MINT), True, "lm")
    p.text(864, 548, "同形状计算密度 +21.86%", 28, p.c(5))


def _area(p):
    p.text(558, 41, "后布局面积 / μm² · 两方案使用同一比例尺", 30, WHITE, True)
    p.box((267, 91, 292, 116), fill=MEMORY, edge=MEMORY, radius=4)
    p.text(312, 104, "固定存储区", 27, MUTED, anchor="lm")
    p.box((639, 91, 664, 116), fill=MINT, edge=MINT, radius=4)
    p.text(684, 104, "计算逻辑", 27, MINT, anchor="lm")
    x, scale = 234, 750/54910
    memw = 48642*scale
    for y, title, logic, first in ((180, "精确基线", 6268, 1), (325, "近似方案", 1945, 2)):
        p.text(124, y+32, title, 30)
        p.box((x, y, x+750, y+63), edge=LINE, fill=BG, radius=6)
        p.d.rectangle((x, y, x+memw, y+63), fill=MEMORY)
        p.text(x+memw/2, y+31, "存储 48642", 31, WHITE)
        p.d.rectangle((x+memw, y, x+memw+logic*scale, y+63), fill=p.c(first))
        p.text(1073, y-25, f"总 {48642+logic}", 28, p.c(first, WHITE), anchor="rm")
        # The small logic segment is deliberately not enlarged to fit its text.
        mid = x+memw+logic*scale/2
        if logic == 6268:
            p.text(mid, y+31, str(logic), 27, BG, True)
        else:
            p.d.line([(mid, y+66), (mid, y+83)], fill=p.c(first), width=2)
            p.text(mid, y+109, f"逻辑 {logic}", 27, p.c(first))
    p.text(297, 478, "逻辑局部 −68.97%", 29, p.c(2))
    p.text(842, 478, "整块面积 −7.87%", 34, p.c(4, GOLD), True)
    p.text(552, 540, "关键路径仍在存储访问：5.24 ns", 31, p.c(5, WHITE))


def _accuracy(p):
    p.text(533, 38, "同一任务、同一数据集、同一功率口径", 31, WHITE, True)
    p.text(475, 100, "功率 / mW", 30, MUTED)
    p.text(943, 91, "准确率损失", 26, MUTED)
    p.text(943, 127, "百分点 · 表格精度", 26, MUTED)
    rows = (("精确基线", 2.320, "0.00", 0, GOLD),
            ("AC4-4", .642, "0.00", 1, MINT),
            ("ACL5", .416, "1.46", 4, GOLD))
    for i, (name, value, loss, first, accent) in enumerate(rows):
        y = 160+i*118
        p.text(140, y+24, name, 32, WHITE, True)
        end = p.bar(264, y, value, 2.5, 452, first, accent, 48)
        p.text(end+14, y+24, f"{value:.3f}", 31, p.c(first, accent), True, "lm")
        p.box((866, y-5, 1049, y+54), loss, edge=p.c(max(first, 2), accent),
              size=34, ink=p.c(max(first, 2), accent))
    if p.step >= 6:
        p.box((109, 512, 1066, 566), "允许损失 ≤ 0.50 个百分点：保留 AC4-4",
              edge=p.c(6), size=30, ink=p.c(6))
    else:
        p.text(554, 539, "表格准确率同值 ≠ 每次运算没有误差", 29, p.c(3, GOLD))


def _recap(p):
    p.box((337, 24, 784, 92), "真实工作负载", edge=p.c(0), size=35)
    p.arrow([(560, 95), (560, 119)], p.c(1), 3)
    labels = ((49, 356, "精度与误差预算"), (407, 714, "有效列数"),
              (765, 1072, "权重更新频率"))
    for x1, x2, label in labels:
        p.box((x1, 128, x2, 186), label, edge=p.c(1), size=28)
    p.arrow([(355, 187), (355, 207)], p.c(2), 3)
    p.arrow([(766, 187), (766, 207)], p.c(3, GOLD), 3)
    p.box((50, 218, 535, 325), edge=p.c(2), width=3)
    p.text(293, 253, "阵列忙：检查最长路径", 30, p.c(2))
    p.text(293, 296, "读出 / 布线 / 进位", 28, MUTED)
    p.box((583, 218, 1070, 325), edge=p.c(3, GOLD), width=3)
    p.text(826, 253, "列空闲：先检查映射", 30, p.c(3, GOLD))
    p.text(826, 296, "别只给加法器提速", 28, MUTED)
    p.box((50, 359, 1071, 437), "换权重慢：片外供数 + 内部写口",
          edge=p.c(4), width=3, size=32, ink=p.c(4))
    p.arrow([(560, 440), (560, 468)], p.c(5), 3)
    p.box((63, 486, 394, 556), "只改一个因素", edge=p.c(5, GOLD), size=32)
    p.arrow([(401, 521), (457, 521)], p.c(5, GOLD), 4)
    p.box((469, 478, 1071, 565), edge=p.c(5), width=3)
    p.text(770, 506, "同一基线复测", 31, p.c(5))
    p.text(770, 545, "面积 / 功率 / 时间 / 准确率", 28, MUTED)


_SCENES = (_rails, _load, _adder, _encode, _dual, _area, _accuracy, _recap)


def draw(im, idx, step, t):
    """Paint a lesson-08 panel in place; independent of previous draw calls."""
    if im.size != (1120, 580):
        raise ValueError("design_art.draw expects a 1120 x 580 image")
    idx = int(idx)
    if not 0 <= idx < 8:
        raise ValueError("design shot index must be 0..7")
    ImageDraw.Draw(im).rectangle((0, 0, 1119, 579), fill=BG)
    _SCENES[idx](_Pen(im, step, t))
