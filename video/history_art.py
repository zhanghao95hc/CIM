"""Original teaching diagrams for lesson 02 (Pillow, no frame/file output).

draw(image, shot_index, narration_index, sentence_progress) paints into the
1120 x 580 RGB image supplied by the course renderer. Geometry illustrates
mechanisms; it is neither a reproduction of a paper figure nor a circuit model.
"""

from functools import lru_cache
from math import atan2, cos, sin, pi
from pathlib import Path

from PIL import ImageDraw, ImageFont


BG = "#102137"
PANEL = "#162D46"
MINT = "#52E1C2"
GOLD = "#FFBF69"
WHITE = "#F4F7FB"
MUTED = "#91ABC5"
LINE = "#38526D"


@lru_cache(maxsize=40)
def _font(size=30, bold=False):
    filename = "msyhbd.ttc" if bold else "msyh.ttc"
    for root in (Path("C:/Windows/Fonts"), Path("/mnt/c/Windows/Fonts")):
        path = root / filename
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError("The course requires Microsoft YaHei: " + filename)


def _rgb(value):
    if isinstance(value, tuple):
        return value[:3]
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, amount):
    amount = max(0.0, min(1.0, amount))
    return tuple(round(x + (y - x) * amount) for x, y in zip(_rgb(a), _rgb(b)))


class _Pen:
    def __init__(self, im, step, t):
        self.d = ImageDraw.Draw(im)
        self.step = max(0, int(step))
        # Finish each highlight in the first 12% of its sentence, then hold.
        q = max(0.0, min(1.0, float(t) / .12))
        self.fade = q * q * (3 - 2 * q)

    def color(self, first_step, accent=MINT):
        if self.step < first_step:
            return _rgb(LINE)
        return _mix(LINE, accent, self.fade if self.step == first_step else 1)

    def text(self, x, y, text, size=30, fill=WHITE, bold=False, anchor="mm"):
        self.d.text((x, y), text, font=_font(size, bold), fill=fill, anchor=anchor)

    def box(self, xy, text=None, fill=PANEL, stroke=LINE, width=2, size=30,
            text_fill=WHITE, radius=13):
        self.d.rounded_rectangle(xy, radius, fill=fill, outline=stroke, width=width)
        if text is not None:
            self.text((xy[0] + xy[2]) / 2, (xy[1] + xy[3]) / 2,
                      text, size, text_fill)

    def arrow(self, points, color=MINT, width=4, head=12):
        self.d.line(points, fill=color, width=width, joint="curve")
        x, y = points[-1]
        prev = points[-2]
        angle = atan2(y - prev[1], x - prev[0])
        a = (x - head * cos(angle - pi / 6), y - head * sin(angle - pi / 6))
        b = (x - head * cos(angle + pi / 6), y - head * sin(angle + pi / 6))
        self.d.polygon([(x, y), a, b], fill=color)

    def dash(self, start, end, color=LINE, width=3, gap=9):
        x1, y1 = start
        x2, y2 = end
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
        if not length:
            return
        count = int(length / gap)
        for i in range(0, count, 2):
            u, v = i * gap / length, min((i + 1) * gap / length, 1)
            self.d.line([(x1 + (x2-x1)*u, y1 + (y2-y1)*u),
                         (x1 + (x2-x1)*v, y1 + (y2-y1)*v)], fill=color, width=width)


def _array_pe(p):
    p.box((60, 26, 1060, 87), fill=PANEL)
    p.text(184, 56, "统一指令", 34, p.color(2), True)
    p.text(690, 56, "读出  →  计算  →  写回", 32)
    for j in range(6):
        x = 72 + j * 83
        p.text(x + 36, 119, f"列{j+1}", 28, MUTED)
        for i in range(4):
            y = 151 + i * 46
            active = i == 2 and p.step >= 1
            edge = p.color(1) if active else LINE
            p.box((x, y, x+72, y+40), str((i + j * 3) % 2),
                  stroke=edge, width=3 if active else 2, size=28,
                  text_fill=WHITE if active else MUTED, radius=6)
        p.arrow([(x+36, 332), (x+36, 384)], p.color(1), 3)
        p.box((x, 391, x+72, 452), "算", stroke=p.color(1), width=3, size=32)
        if p.step >= 2:
            p.arrow([(x+36, 87), (x+36, 100)], p.color(2), 3, 8)
    p.text(312, 492, "每列旁放一个小计算单元", 32, p.color(1))
    p.text(312, 537, "结构示意：只画六列", 26, MUTED)
    phases = [(142, "读出一位"), (252, "布尔计算"), (362, "写回结果")]
    for i, (y, label) in enumerate(phases):
        p.box((664, y, 1048, y+72), label, stroke=p.color(3), width=3,
              size=34, text_fill=p.color(3, WHITE))
        if i < 2:
            p.arrow([(856, y+77), (856, y+103)], p.color(3), 3)
    if p.step >= 4:
        p.box((665, 477, 1048, 547), "读算写：114 ns", stroke=p.color(4, GOLD),
              size=34, text_fill=p.color(4, GOLD))


def _cache_logic(p):
    for j, label in enumerate(("与", "异或", "比较", "复制")):
        x = 61 + j * 151
        p.box((x, 30, x+126, 93), label, stroke=p.color(1), size=32)
    p.text(862, 63, "程序发出指令", 32, p.color(1))
    p.text(367, 126, "同一列：处理相同位", 30, p.color(2, GOLD))
    rows = [(169, "数甲", "1010"), (260, "数乙", "1100"), (418, "按位与", "1000")]
    for j in range(4):
        x = 198 + j * 94
        p.d.line([(x+39, 160), (x+39, 418)], fill=p.color(2), width=4)
        p.box((x+7, 349, x+71, 397), "与", stroke=p.color(1), size=28, radius=10)
    for y, label, bits in rows:
        p.text(114, y+30, label, 30, WHITE)
        for j, bit in enumerate(bits):
            x = 198 + j * 94
            selected = p.step >= 2
            p.box((x, y, x+78, y+61), bit, size=34,
                  stroke=p.color(2) if selected else LINE,
                  text_fill=WHITE if p.step >= 1 else MUTED)
    p.arrow([(603, 275), (712, 275)], p.color(1), 4)
    p.box((728, 162, 1058, 382), stroke=p.color(1), width=3)
    p.text(893, 208, "缓存控制器", 36, WHITE, True)
    p.text(893, 269, "逻辑  /  比较  /  复制", 28, p.color(1))
    p.text(893, 333, "先满足数据位置条件", 28, p.color(2, GOLD))
    if p.step >= 4:
        p.text(895, 450, "应用建模 1.9×", 36, p.color(4, GOLD), True)
    p.text(895, 520, "不是整数乘加宏硅测", 27, p.color(5, MUTED))


def _analog_threshold(p):
    p.text(558, 46, "定性示意：位线电压承载求和", 32, WHITE, True)
    p.text(194, 116, "输入 × 权重", 30, MUTED)
    p.text(601, 116, "位线电压", 30, p.color(1))
    for i, (a, w) in enumerate(((1, "+1"), (1, "−1"), (0, "+1"))):
        y = 163 + i * 99
        accent = MINT if i == 0 else GOLD if i == 1 else LINE
        p.box((55, y, 127, y+62), str(a), stroke=p.color(1, accent), size=32)
        p.text(156, y+31, "×", 30, MUTED)
        p.box((190, y, 293, y+62), w, stroke=p.color(1, accent), size=32)
        p.arrow([(299, y+31), (411, y+31)], p.color(1, accent), 3)
    p.d.line([(422, 177), (422, 425)], fill=p.color(1), width=6)
    p.d.ellipse((412, 291, 432, 311), fill=p.color(1))
    p.arrow([(433, 301), (512, 301)], p.color(1), 4)
    # This is a qualitative level gauge, not a linear circuit transfer curve.
    p.box((531, 168, 676, 436), fill=PANEL, radius=9)
    level = 301 - (67 * (p.fade if p.step == 1 else 1) if p.step >= 1 else 0)
    p.d.rectangle((541, level, 666, 426), fill=_mix(BG, MINT, .27 if p.step >= 1 else .06))
    p.d.line([(541, level), (666, level)], fill=p.color(1), width=5)
    p.dash((522, 319), (772, 319), p.color(2, GOLD), 3)
    p.text(704, 365, "参考电压", 28, p.color(2, GOLD))
    p.arrow([(677, 234), (789, 234), (789, 272), (818, 272)], p.color(2), 3)
    p.arrow([(775, 319), (775, 352), (818, 352)], p.color(2, GOLD), 3)
    p.d.polygon([(820, 219), (820, 406), (921, 312)], fill=PANEL,
                outline=p.color(2), width=4)
    p.text(839, 268, "+", 30, MINT)
    p.text(839, 354, "−", 30, GOLD)
    p.arrow([(922, 312), (959, 312)], p.color(2), 3)
    p.box((965, 272, 1080, 352), "0 / 1", stroke=p.color(2), size=32)
    p.text(870, 446, "阈值比较", 30, p.color(2))
    if p.step == 3:
        p.text(298, 497, "量杯水位类比", 32, p.color(3, GOLD))
    elif p.step >= 4:
        p.text(298, 497, "并非数字加法树", 32, p.color(4, GOLD))
    else:
        p.text(298, 497, "电压归约 → 感测", 30, MUTED)
    if p.step >= 5:
        p.text(833, 510, "2.3 ns · 1 V", 34, p.color(5, GOLD), True)
        p.text(833, 553, "仅末层胜者检测", 26, MUTED)


def _transpose(p):
    p.text(560, 43, "数据留在原处，切换访问方向", 32, WHITE, True)
    ox, oy, cw, ch = 106, 170, 82, 63
    labels = ("甲0", "甲1", "甲2", "乙0", "乙1", "乙2")
    p.text(348, 98, "普通访问：选一行", 29, p.color(1, GOLD))
    for j, label in enumerate(labels):
        p.text(ox+j*cw+36, 139, label, 28, MUTED)
    for i in range(4):
        p.text(52, oy+i*ch+27, f"行{i+1}", 26, MUTED)
        for j in range(6):
            x, y = ox+j*cw, oy+i*ch
            p.box((x, y, x+72, y+54), str((i+j+i*j) % 2), size=29,
                  radius=6, text_fill=MUTED)
    if p.step >= 1:
        p.d.rounded_rectangle((ox-6, oy-6, ox+5*cw+78, oy+60), 9,
                              outline=p.color(1, GOLD), width=4)
    if p.step >= 2:
        for j in (1, 4):
            x = ox + j*cw
            p.d.rounded_rectangle((x-3, oy-8, x+75, oy+3*ch+61), 8,
                                  outline=p.color(2), width=4)
            p.arrow([(x+36, 123), (x+36, 161)], p.color(2), 3)
        p.text(350, 479, "计算访问：选甲乙的同一位", 29, p.color(2))
    else:
        p.text(350, 479, "横向读写 · 原位保存", 29, MUTED)
    p.dash((646, 118), (646, 526), LINE, 2)
    p.arrow([(601, 322), (703, 322)], p.color(3), 4)
    p.box((716, 277, 1036, 353), "本位和逻辑", stroke=p.color(3), width=3, size=32)
    p.box((716, 404, 1036, 477), "进位锁存", stroke=p.color(3, GOLD), width=3, size=32)
    p.arrow([(794, 356), (794, 397)], p.color(3, GOLD), 3)
    p.arrow([(1043, 441), (1070, 441), (1070, 315), (1043, 315)], p.color(3, GOLD), 3)
    p.text(943, 379, "留给下一拍", 26, p.color(3, GOLD))
    p.box((697, 152, 1055, 216), "条件写回：选中才更新", stroke=p.color(4), size=28)
    if p.step >= 4:
        p.arrow([(697, 183), (673, 183), (673, 385), (604, 385)], p.color(4), 3)
    p.text(350, 539, "阵列内：取位、布尔计算", 28, p.color(5, MINT))
    p.text(869, 539, "阵列旁：进位、写回", 28, p.color(5, GOLD))


def _bit_serial(p):
    p.text(553, 44, "教学例子：13 + 7 = 20", 34, WHITE, True)
    ox, cw = 144, 67
    bit_index = 7 if p.step < 2 else 6
    bits = (("甲 13", "00001101"), ("乙 7", "00000111"), ("和 20", "00010100"))
    p.text(78, 108, "进位", 26, MUTED)
    for j, digit in enumerate("00011110"):
        p.text(ox+j*cw+28, 108, digit, 28,
               p.color(2, GOLD) if j == bit_index else MUTED)
    for i, (label, value) in enumerate(bits):
        y = 151 + i * 78
        p.text(77, y+29, label, 29, WHITE)
        for j, digit in enumerate(value):
            x = ox + j*cw
            hot = j == bit_index and p.step >= 1
            p.box((x, y, x+57, y+58), digit, stroke=p.color(1) if hot else LINE,
                  width=4 if hot else 2, size=34, radius=7,
                  text_fill=WHITE if hot or p.step >= 3 else MUTED)
    p.d.line([(136, 296), (676, 296)], fill=LINE, width=2)
    p.arrow([(665, 378), (163, 378)], p.color(1, GOLD), 3)
    p.text(407, 409, "低位开始，逐位向左", 28, p.color(1, GOLD))
    if p.step >= 2:
        x = ox + bit_index*cw + 28
        p.arrow([(x, 141), (x, 128), (x-cw, 128), (x-cw, 141)], p.color(2, GOLD), 3, 8)
    p.box((746, 140, 1061, 350), stroke=p.color(1), width=3)
    p.text(903, 183, "本拍只算一位", 30, p.color(1), True)
    p.text(903, 242, "1 + 1 + 0 = 2" if p.step < 2 else "0 + 1 + 1 = 2", 29)
    p.text(903, 306, "写 0 · 向左进 1", 29, GOLD)
    p.text(903, 394, "8 位：8 拍", 32, p.color(1))
    p.text(903, 438, "32 位：32 拍", 32, p.color(3, GOLD))
    for r in range(3):
        y = 466 + r*25
        for c in range(16):
            x = 78 + c*31
            p.d.rounded_rectangle((x, y, x+23, y+15), 3,
                                  fill=p.color(4) if r != 1 else p.color(4, GOLD))
    p.text(807, 514, "… 2048 行并行", 34, p.color(4), True)
    p.text(317, 552, "每行独立处理一组数", 26, MUTED)


def _float_cycles(p):
    p.text(558, 43, "32 位浮点 · 原文指令周期", 34, WHITE, True)
    p.text(558, 98, "多步整数操作 + 条件执行", 29, p.color(0))
    bx, by, scale = 278, 165, 650 / 5000
    data = (("浮点加减", 4978, 1, MINT), ("浮点乘法", 679, 2, GOLD),
            ("浮点除法", 697, 2, GOLD))
    for i, (label, cycles, first, accent) in enumerate(data):
        y = by + i*108
        p.text(150, y+27, label, 32, WHITE)
        p.d.rounded_rectangle((bx, y, bx+650, y+54), 9, fill=PANEL)
        length = cycles*scale
        if p.step >= first:
            amount = p.fade if p.step == first else 1
            p.d.rounded_rectangle((bx, y, bx+max(12, length*amount), y+54), 8,
                                  fill=p.color(first, accent))
        p.text(bx+length+17, y+27, str(cycles), 32,
               p.color(first, accent) if p.step >= first else MUTED,
               bold=True, anchor="lm")
    p.d.line([(bx, 451), (bx+650, 451)], fill=LINE, width=2)
    for val in (0, 2500, 5000):
        x = bx+val*scale
        p.d.line([(x, 450), (x, 458)], fill=LINE, width=2)
        p.text(x, 482, str(val), 26, MUTED)
    p.text(148, 481, "周期（拍）", 27, MUTED)
    if p.step >= 3:
        p.box((249, 522, 980, 569), "同为 32 位，也要分开比较算子",
              stroke=p.color(3, GOLD), size=28, text_fill=p.color(3, GOLD), radius=10)


_SCENES = (_array_pe, _cache_logic, _analog_threshold, _transpose, _bit_serial, _float_cycles)


def draw(im, idx, step, t):
    """Paint one history teaching diagram; no saves, renders, or global state."""
    if im.size != (1120, 580):
        raise ValueError("history_art.draw expects a 1120 x 580 teaching panel")
    idx = int(idx)
    if not 0 <= idx < len(_SCENES):
        raise ValueError("history shot index must be 0..5")
    ImageDraw.Draw(im).rectangle((0, 0, 1119, 579), fill=BG)
    _SCENES[idx](_Pen(im, step, t))
