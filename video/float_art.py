"""Editable Pillow teaching art for lesson chapters 6 and 7.

The caller owns the outer title, takeaway, source, visual list and subtitles.
draw() mutates only its supplied 1120 x 580 image. Diagrams are original
explanations; illustrative bit patterns are not presented as new experiments.
"""

from functools import lru_cache
from pathlib import Path
import math

from PIL import ImageDraw, ImageFont

BG = "#102137"
PANEL = "#152D46"
MINT = "#52E1C2"
GOLD = "#FFBF69"
WHITE = "#F4F7FB"
MUTED = "#91ABC5"
LINE = "#38526D"
RED = "#FF8D91"
REGULAR = Path(r"C:\Windows\Fonts\msyh.ttc")
BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")


@lru_cache(maxsize=32)
def font(size=30, bold=False):
    return ImageFont.truetype(str(BOLD if bold else REGULAR), size)


def mix(a, b, q):
    q = max(0.0, min(1.0, q))
    aa = tuple(int(a[j:j+2], 16) for j in (1, 3, 5))
    bb = tuple(int(b[j:j+2], 16) for j in (1, 3, 5))
    return tuple(round(x+(y-x)*q) for x, y in zip(aa, bb))


class Art:
    def __init__(self, im, step, t):
        self.im = im
        self.d = ImageDraw.Draw(im)
        self.step = step
        self.t = max(0.0, min(1.0, t))
        self.d.rectangle((0, 0, im.width, im.height), fill=BG)

    def col(self, stage, accent=MINT):
        if self.step < stage:
            return LINE
        if self.step == stage:
            return mix(LINE, accent, self.t/.12)
        return accent

    def txt(self, x, y, text, size=30, color=WHITE, bold=False, center=False):
        f = font(size, bold)
        if center:
            box = self.d.textbbox((0, 0), str(text), font=f)
            x -= (box[2]-box[0])/2
        self.d.text((x, y), str(text), font=f, fill=color)

    def box(self, x, y, w, h, lines, stage=0, accent=MINT, size=29, fill=PANEL):
        color = self.col(stage, accent)
        self.d.rounded_rectangle((x, y, x+w, y+h), radius=12,
                                 fill=fill, outline=color, width=3)
        if isinstance(lines, str):
            lines = [lines]
        line_h = size+9
        start = y+(h-len(lines)*line_h)/2-2
        for j, value in enumerate(lines):
            self.txt(x+w/2, start+j*line_h, value, size,
                     WHITE if self.step >= stage else MUTED, center=True)

    def arrow(self, x1, y1, x2, y2, stage=0, accent=MINT, width=4, dashed=False):
        color = self.col(stage, accent)
        if dashed:
            length = math.hypot(x2-x1, y2-y1)
            if length:
                for q in range(0, int(length), 18):
                    a, b = q/length, min(q+10, length)/length
                    self.d.line((x1+(x2-x1)*a, y1+(y2-y1)*a,
                                 x1+(x2-x1)*b, y1+(y2-y1)*b), fill=color, width=width)
        else:
            self.d.line((x1, y1, x2, y2), fill=color, width=width)
        ang = math.atan2(y2-y1, x2-x1)
        p = [(x2, y2)]
        for sign in (-1, 1):
            p.append((x2-13*math.cos(ang+sign*.5), y2-13*math.sin(ang+sign*.5)))
        self.d.polygon(p, fill=color)

    def bits(self, x, y, values, cell=73, stage=0, accent=MINT, marks=None):
        for j, val in enumerate(values):
            c = self.col(stage, accent)
            if marks and j in marks:
                c = self.col(stage, GOLD)
            xx = x+j*(cell+9)
            self.d.rounded_rectangle((xx, y, xx+cell, y+58), radius=7,
                                     fill=PANEL, outline=c, width=3)
            self.txt(xx+cell/2, y+9, val, 31,
                     WHITE if self.step >= stage else MUTED, bold=True, center=True)

    def rule(self, y):
        self.d.line((35, y, 1085, y), fill=LINE, width=2)

    def bar(self, x, y, w, value, max_value, label, stage=0, accent=MINT, h=23):
        self.d.rounded_rectangle((x, y, x+w, y+h), radius=5, fill=LINE)
        span = w*value/max_value
        if span > 0:
            self.d.rounded_rectangle((x, y, x+span, y+h), radius=5,
                                     fill=self.col(stage, accent))
        self.txt(x+w+16, y-9, label, 28,
                 accent if self.step >= stage else MUTED, bold=True)


def _align(a):
    a.txt(40, 24, "共同位权", 29, MUTED)
    for j, power in enumerate(("2^0", "2^-1", "2^-2", "2^-3")):
        a.txt(366+j*111, 27, power, 29, MUTED, center=True)
    a.txt(45, 116, "较大数", 31, a.col(1))
    a.bits(320, 100, "1100", cell=102, stage=1)
    a.txt(830, 109, "1.5", 40, a.col(1), bold=True)
    a.txt(45, 242, "较小数", 31, a.col(2, GOLD))
    if a.step < 3:
        a.box(320, 225, 435, 76, ["1.1(二进制) × 2^-2"], stage=2, accent=GOLD, size=31)
    else:
        a.bits(320, 225, "0011", cell=102, stage=3, accent=GOLD)
    a.txt(830, 234, "0.375", 40, a.col(3, GOLD), bold=True)
    a.arrow(540, 315, 540, 367, 3)
    a.txt(45, 393, "准确和", 31, a.col(4))
    a.bits(320, 380, "1111", cell=102, stage=4)
    a.txt(830, 389, "1.875", 40, a.col(4), bold=True)
    a.rule(477)
    a.txt(560, 509, "完整保留位数的教学算例", 31, MUTED, center=True)


def _truncate(a):
    a.txt(45, 29, "对齐后的小数", 31, MUTED)
    a.bits(300, 90, "0011", cell=103, stage=1)
    a.txt(815, 100, "= 0.375", 37, a.col(1), bold=True)
    a.d.rounded_rectangle((290, 80, 638, 157), radius=12,
                         outline=a.col(2), width=4)
    a.txt(465, 170, "保留小数两位", 28, a.col(2), center=True)
    xx = 300+3*112
    a.d.line((xx+10, 96, xx+94, 141), fill=a.col(2, GOLD), width=5)
    a.d.line((xx+10, 141, xx+94, 96), fill=a.col(2, GOLD), width=5)
    a.arrow(xx+50, 161, xx+50, 229, 2, GOLD)
    a.box(654, 240, 380, 72, ["丢掉 2^-3 = 0.125"], 2, GOLD, size=31)
    a.txt(60, 270, "二进制 0.011 → 0.01", 33, a.col(2), bold=True)
    a.rule(345)
    a.box(50, 380, 490, 92, ["1.5 + 0.375 = 1.875"], 0, size=34)
    a.box(580, 380, 490, 92, ["1.5 + 0.25 = 1.75"], 3, GOLD, size=34)
    a.txt(560, 509, "这里只截断，不做舍入", 31, a.col(0), center=True)


def _db6t(a):
    a.txt(60, 28, "相邻单元与两路字线", 30, MUTED)
    for x in (70, 260):
        a.box(x, 160, 145, 138, ["6T", "存储单元"], 1, size=29)
    a.arrow(35, 177, 415, 177, 1)
    a.arrow(35, 280, 415, 280, 1, GOLD)
    a.txt(53, 115, "字线A", 27, a.col(1))
    a.txt(53, 312, "字线B", 27, a.col(1, GOLD))
    a.box(495, 90, 225, 94, ["高2位", "精确逻辑"], 2, size=31)
    a.box(495, 255, 225, 94, ["低6位", "近似逻辑"], 2, GOLD, size=31)
    a.arrow(420, 180, 482, 138, 2)
    a.arrow(420, 280, 482, 303, 2, GOLD)
    a.box(823, 164, 240, 118, ["并读与计算", "收益共同产生"], 1, size=29)
    a.arrow(725, 138, 817, 199, 2)
    a.arrow(725, 303, 817, 245, 2, GOLD)
    a.rule(385)
    a.txt(560, 408, "低位教学例：3 × 3，精确9，近似7", 35, a.col(3, GOLD), bold=True, center=True)
    a.box(60, 480, 478, 67, ["局部面积 -32.43%"], 4, size=31)
    a.box(580, 480, 478, 67, ["局部功率 -28.57%"], 4, GOLD, size=31)


def _star(a):
    a.box(45, 65, 265, 104, ["乘积需移5位", "位权教学示意"], 0, size=29)
    a.box(417, 65, 277, 104, ["输入移3位", "权重移2位"], 0, size=31)
    a.box(803, 65, 270, 104, ["少保留部分积", "同时量化误差"], 0, GOLD, size=29)
    a.arrow(315, 117, 405, 117, 0)
    a.arrow(700, 117, 791, 117, 0, GOLD)
    a.rule(214)
    a.txt(60, 245, "同一算术硬件评估", 30, MUTED)
    a.bar(60, 313, 343, 2184, 2184, "2184", 1)
    a.bar(60, 368, 343, 1647, 2184, "1647", 1, GOLD)
    a.txt(60, 424, "面积：平方微米", 27, MUTED)
    a.txt(60, 485, "均方根误差 0.06% → 1.32%", 29, a.col(2, GOLD))
    a.txt(650, 245, "另一组门控模拟", 30, MUTED)
    for j, text in enumerate(("字线", "时钟", "数据")):
        a.box(650+j*137, 302, 115, 64, [text], 3+j//2, size=28)
        if j < 2:
            a.arrow(768+j*137, 334, 782+j*137, 334, 3)
    a.txt(654, 398, "0.9V / 两类数据各50%零", 27, a.col(3))
    a.txt(654, 452, "1.26 → 0.618 mW", 33, a.col(4), bold=True)
    a.txt(654, 506, "各有基线，不相加", 30, a.col(5, GOLD))


def _posit_exact(a):
    for j, label in enumerate(("译码", "相加", "再编码")):
        a.box(90+j*330, 35, 225, 64, [label], 0, accent=LINE, size=29)
        if j < 2:
            a.arrow(320+j*330, 67, 410+j*330, 67, 0, LINE)
    for j, label in enumerate(("连续字段", "移位", "或逻辑")):
        a.box(90+j*330, 153, 225, 73, [label], 1, size=31)
        if j < 2:
            a.arrow(320+j*330, 190, 410+j*330, 190, 1)
    a.txt(560, 250, "局部面积 -67.8%    局部功率 -79.6%", 31,
          a.col(2), bold=True, center=True)
    a.rule(308)
    a.box(45, 345, 494, 145, ["无重叠：0100 与 0010", "4 + 2 = 4 | 2 = 6"], 3, size=30)
    a.box(581, 345, 494, 145, ["有重叠：0100 与 0100", "4 | 4 = 4，4 + 4 = 8"], 3, GOLD, size=29)
    a.txt(560, 522, "先对齐位权，再判断是否存在双一", 31, a.col(5, GOLD), center=True)


def _posit_approx(a):
    a.txt(85, 35, "共同周期策略", 31, MUTED)
    a.txt(337, 35, "相对速度", 31, MINT)
    a.txt(735, 35, "算术误差（%）", 31, GOLD)
    labels = ("向上取整", "向下取整", "取最小值")
    speeds, errors = (1, 1.89, 2.31), (.13, 3.24, 6.85)
    for j, label in enumerate(labels):
        yy = 145+j*127
        stage = (2, 3, 4)[j]
        a.txt(45, yy-4, label, 30, a.col(stage), bold=True)
        a.bar(270, yy+3, 245, speeds[j], 2.31, f"{speeds[j]:g}×", stage)
        a.bar(675, yy+3, 235, errors[j], 6.85, f"{errors[j]:g}%", stage, GOLD)
        if j < 2:
            a.rule(yy+74)
    a.txt(560, 531, "同一网络，保留同一误差定义", 32, a.col(5), center=True)


def _oa(a):
    a.txt(60, 28, "四个权重槽的示意", 30, MUTED)
    for j, label in enumerate(("异常值", "其他值", "其他值", "其他值")):
        a.box(60+j*258, 90, 226, 71, [label], 0, GOLD if j == 0 else MINT, size=29)
    a.arrow(560, 173, 560, 211, 2)
    a.box(60, 225, 1000, 74, ["一个16位浮点异常值，使用四个4位槽"], 1, GOLD, size=32)
    for j, label in enumerate(("保留", "置零", "置零", "置零")):
        a.txt(173+j*258, 316, label, 30, a.col(2, GOLD if j else MINT), center=True)
    a.rule(373)
    stages = (("查表乘加", "2.25×"), ("共享指数", "3.08×"), ("读出门控", "3.85×"))
    for j, (label, value) in enumerate(stages):
        a.box(80+j*350, 412, 260, 95, [label, value], 4, size=30)
        if j < 2:
            a.arrow(347+j*350, 459, 420+j*350, 459, 4)
    a.txt(560, 534, "同一混合精度基线的累计值，不连乘", 29, a.col(5, GOLD), center=True)


def _mx(a):
    a.box(415, 25, 290, 65, ["共享尺度"], 0, size=33)
    for j, keep in enumerate((12, 9, 11, 8)):
        x = 55+j*270
        a.arrow(560, 96, x+100, 154, 0)
        a.box(x, 163, 200, 115, [f"数据组{j+1}", "窗口示意"], 1, size=27)
        for k in range(14):
            a.d.rectangle((x+13+k*12, 251, x+23+k*12, 267),
                          fill=a.col(1) if k < keep else LINE)
    a.rule(320)
    for j, label in enumerate(("按层分配", "按组调整", "保留窗口")):
        a.box(70+j*360, 353, 260, 72, [label], 1, size=31)
        if j < 2:
            a.arrow(336+j*360, 389, 420+j*360, 389, 1)
    a.txt(60, 474, "平均 19 → 13.43位", 33, a.col(2), bold=True)
    a.txt(650, 474, "模拟吞吐 1.43×", 33, a.col(3, GOLD), bold=True)
    a.txt(560, 532, "位宽缩短比例，不等于整宏节能比例", 29, a.col(4), center=True)


def _fp8(a):
    a.box(35, 42, 300, 108, ["较大：最大指数", "普通：最大指数-2"], 1, size=28)
    a.txt(40, 183, "输入、权重分别分组", 27, MUTED)
    a.txt(760, 30, "两操作数的位权恢复", 30, MUTED, center=True)
    labels = (("两者都大", "<< 4"), ("仅输入大", "<< 2"),
              ("仅权重大", "<< 2"), ("两者普通", "<< 0"))
    for j, lines in enumerate(labels):
        a.box(455+(j % 2)*290, 94+(j//2)*132, 255, 108, lines, 2, size=30)
    a.arrow(345, 105, 438, 147, 1)
    a.arrow(345, 133, 438, 280, 1, GOLD)
    a.rule(391)
    a.txt(55, 422, "串行对齐配合串行乘加", 28, MUTED)
    a.txt(55, 468, "5周期 → 4周期", 36, a.col(3), bold=True)
    a.txt(55, 524, "局部能量约 -34.1%", 29, a.col(4))
    a.txt(673, 421, "词错率（越低越好）", 29, MUTED)
    a.txt(673, 468, "后对齐 4.55%", 31, a.col(6))
    a.txt(673, 515, "分层对齐 4.79%", 31, a.col(5, GOLD))


def _faci(a):
    a.txt(45, 25, "八位有符号数教学例", 29, MUTED)
    rows = (("权重五", "00000101", "5", 1),
            ("按位取反", "11111010", "-6", 2),
            ("加一补偿", "11111011", "-5", 3))
    for j, (label, values, value, stage) in enumerate(rows):
        yy = 100+j*135
        a.txt(35, yy+13, label, 29, a.col(stage))
        a.bits(220, yy, values, cell=53, stage=stage, accent=GOLD if j == 1 else MINT)
        a.txt(755, yy+6, value, 39, a.col(stage, GOLD if j == 1 else MINT), bold=True)
        if j < 2:
            a.arrow(465, yy+70, 465, yy+117, stage+1)
    a.box(875, 100, 210, 115, ["输入", "3 → -3"], 3, GOLD, size=31)
    a.box(865, 315, 230, 129, ["(-3)×(-5)", "= 15"], 3, size=33)
    a.arrow(980, 226, 980, 298, 3)
    a.rule(487)
    a.txt(560, 516, "真实实现：按选中输入位累积补偿", 31, a.col(4, GOLD), center=True)


def _pcec(a):
    a.txt(45, 22, "一个存储位  →  多个结果位", 31, a.col(1, GOLD))
    a.txt(785, 27, "候选集合教学示意", 27, MUTED)
    sets = (list(range(8)), [1, 3, 5, 7], [3, 7], [3])
    stages = (2, 3, 3, 3)
    for j, candidates in enumerate(sets):
        yy = 105+j*90
        a.txt(35, yy+13, ("初始集合", "输入集合一", "输入集合二", "输入集合三")[j], 27, MUTED)
        for q in range(8):
            x = 245+q*99
            c = a.col(stages[j]) if q in candidates else LINE
            a.d.rounded_rectangle((x, yy, x+78, yy+58), radius=8, fill=PANEL, outline=c, width=3)
            a.txt(x+39, yy+10, q, 30, WHITE if q in candidates and a.step >= stages[j] else LINE,
                  center=True, bold=True)
        if j < 3:
            a.arrow(625, yy+62, 625, yy+85, stages[j+1])
    a.rule(459)
    a.txt(45, 486, "16行并行 / 给定注错率", 29, a.col(5))
    a.txt(45, 531, "相对逐行回读，总延迟 -38.62%", 29, a.col(4), bold=True)
    a.box(723, 485, 355, 73, ["无法区分：暂停、回读、重载"], 6, GOLD, size=26)


def _unified(a):
    a.box(35, 45, 505, 304, [], 2, GOLD)
    a.txt(287, 67, "分离保护基线", 32, a.col(2, GOLD), bold=True, center=True)
    a.box(62, 161, 190, 95, ["存储", "纠错码"], 2, GOLD, size=29)
    for j in range(3):
        a.box(287, 121+j*67, 220, 55, [f"计算副本{j+1}"], 2, GOLD, size=27)
    a.box(584, 45, 500, 304, [], 0)
    a.txt(834, 67, "统一结果保护", 32, a.col(0), bold=True, center=True)
    for j, label in enumerate(("数据 + 余数码", "乘加与结果校验", "有限范围查表纠正")):
        a.box(630, 119+j*72, 408, 55, [label], 1, size=28)
        if j < 2:
            a.arrow(834, 179+j*72, 834, 187+j*72, 1)
    a.txt(45, 381, "保护逻辑面积", 29, MUTED)
    a.bar(45, 430, 342, .5156, 1, "-48.44%", 3)
    a.txt(610, 381, "保护逻辑功率", 29, MUTED)
    a.bar(610, 430, 285, .3991, 1, "-60.09%", 3, GOLD)
    if a.step == 4:
        a.txt(560, 513, "相对无保护逻辑：仍增加面积和功耗", 31, a.col(4, GOLD), center=True)
    elif a.step >= 6:
        a.txt(560, 513, "注错指标 ≠ 整机安全认证", 32, a.col(6, GOLD), center=True)
    else:
        a.txt(560, 513, "注错评估：平均静默错误率 0.50%", 31, a.col(5, GOLD), center=True)


def _tcl(a):
    a.txt(56, 18, "64个部分积", 30, MUTED)
    a.txt(455, 18, "按位权分15列", 30, MUTED)
    for row in range(8):
        for col in range(8):
            x, y = 65+col*35, 90+row*35
            c = a.col(1, GOLD if row+col < 4 else MINT)
            a.d.rounded_rectangle((x, y, x+25, y+25), radius=4, fill=c)
    for j in range(15):
        yy = 78+j*19
        c = a.col(1, GOLD if j < 4 else MINT)
        a.d.line((450, yy, 770, yy), fill=c, width=3)
        a.d.ellipse((465+((j*47) % 220), yy-5, 475+((j*47) % 220), yy+5), fill=c)
    a.arrow(350, 217, 430, 217, 1)
    a.box(825, 84, 245, 105, ["数字边沿", "计数与重建"], 0, size=30)
    a.box(825, 229, 245, 105, ["稳定后放行", "两级加法使能"], 2, size=29)
    a.arrow(949, 195, 949, 220, 2)
    a.rule(377)
    for j in range(10):
        xx = 55+j*101
        c = a.col(2, GOLD if j in (8, 9) else MINT)
        a.d.rounded_rectangle((xx, 407, xx+86, 465), radius=7, fill=PANEL, outline=c, width=3)
        a.txt(xx+43, 417, j, 29, c, center=True)
    a.txt(560, 472, "一个乘加周期中的十个相位", 27, MUTED, center=True)
    if a.step >= 5:
        a.txt(560, 527, "最坏传播 < 相位间隔", 37, a.col(5, GOLD), bold=True, center=True)
    elif a.step == 4:
        a.txt(560, 527, "能量/次约 -29.6%    面积效率 -6%", 32, a.col(4, GOLD), center=True)
    else:
        a.txt(560, 527, "后布局模拟：使能后能效 1.42×", 32, a.col(3), center=True)


FLOAT = (_align, _truncate, _db6t, _star, _posit_exact, _posit_approx, _oa, _mx, _fp8)
PROTECT = (_faci, _pcec, _unified, _tcl)


def draw(im, ch, idx, step, t):
    """Paint one chapter 6/7 shot at a narration-step progress in [0, 1]."""
    if im.size != (1120, 580):
        raise ValueError("float_art.draw expects a 1120 x 580 panel")
    if ch not in (6, 7):
        return
    scenes = FLOAT if ch == 6 else PROTECT
    if not 0 <= idx < len(scenes):
        raise IndexError(f"Unknown lesson shot: chapter {ch}, index {idx}")
    scenes[idx](Art(im, int(step), float(t)))
