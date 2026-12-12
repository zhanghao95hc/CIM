"""Original, step-highlighted teaching diagrams for lessons 03 and 04.

draw(im, ch, idx, step, t) paints only the supplied 1120x580 RGB panel.
Small arithmetic examples are explanatory models, not paper measurements.
All quantitative comparisons retain the boundary stated in the lesson JSON.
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


@lru_cache(maxsize=32)
def _font(size=30, bold=False):
    name = "msyhbd.ttc" if bold else "msyh.ttc"
    for base in (Path("C:/Windows/Fonts"), Path("/mnt/c/Windows/Fonts")):
        if (base / name).is_file():
            return ImageFont.truetype(str(base / name), size)
    raise FileNotFoundError("Microsoft YaHei is required: " + name)


def _rgb(value):
    if isinstance(value, tuple):
        return value[:3]
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def _mix(a, b, fraction):
    return tuple(round(x+(y-x)*fraction) for x, y in zip(_rgb(a), _rgb(b)))


class _Pen:
    def __init__(self, im, step, t):
        self.d = ImageDraw.Draw(im)
        self.d.rectangle((0, 0, im.width, im.height), fill=BG)
        self.step = max(0, int(step))
        u = max(0., min(1., float(t)/.12))
        self.fade = u*u*(3-2*u)

    def color(self, first, accent=MINT):
        if self.step < first:
            return _rgb(LINE)
        return _mix(LINE, accent, self.fade if self.step == first else 1.)

    def text(self, x, y, text, size=30, color=WHITE, bold=False, anchor="mm"):
        self.d.text((x, y), str(text), font=_font(size, bold), fill=color, anchor=anchor)

    def box(self, xy, text=None, sub=None, active=False, accent=MINT,
            size=30, fill=PANEL):
        self.d.rounded_rectangle(xy, 13, fill=fill,
                                 outline=accent if active else LINE,
                                 width=3 if active else 2)
        if text is not None:
            cx, cy = (xy[0]+xy[2])/2, (xy[1]+xy[3])/2
            self.text(cx, cy-(17 if sub else 0), text, size, WHITE, True)
            if sub:
                self.text(cx, cy+25, sub, 26, MUTED)

    def arrow(self, points, color=MINT, width=4, head=13):
        self.d.line(points, fill=color, width=width, joint="curve")
        x, y = points[-1]
        px, py = points[-2]
        a = atan2(y-py, x-px)
        self.d.polygon([(x, y),
            (x-head*cos(a-pi/6), y-head*sin(a-pi/6)),
            (x-head*cos(a+pi/6), y-head*sin(a+pi/6))], fill=color)

    def wire(self, points, color=LINE, width=3):
        self.d.line(points, fill=color, width=width, joint="curve")

    def dot(self, x, y, color=MINT, radius=6):
        self.d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)

    def bits(self, x, y, bits, selected=(), width=52, height=56):
        for i, bit in enumerate(bits):
            hot = i in selected
            self.box((x+i*width, y, x+(i+1)*width-6, y+height), str(bit),
                     active=hot, accent=GOLD, size=32)

    def badge(self, xy, text, color=MINT, size=28):
        self.d.rounded_rectangle(xy, 13, fill=PANEL, outline=color, width=2)
        self.text((xy[0]+xy[2])/2, (xy[1]+xy[3])/2, text, size, color, True)


def _clock(p, x, y, width, cycles, color, phase=0):
    pts = [(x, y+22)]
    tick = width/cycles
    for n in range(cycles):
        xx = x+n*tick
        pts += [(xx+tick*.12, y+22), (xx+tick*.12, y-22),
                (xx+tick*.55, y-22), (xx+tick*.55, y+22),
                (xx+tick, y+22)]
    p.wire(pts, color, 4)


def _colonnade(p):
    p.text(300, 42, "两项点积的列内计算示意", 32, MUTED)
    for i, (inp, weight, product) in enumerate(((-1, -3, 3), (1, 6, 6))):
        y = 118+i*155
        p.box((35, y, 180, y+86), f"输入 {inp:+d}", active=p.step>=1)
        p.arrow([(180, y+43), (240, y+43)], p.color(1))
        p.box((240, y-12, 455, y+98), f"存储 {weight:+d}", "同或门＋全加器",
              active=p.step>=0)
        p.arrow([(455, y+43), (510, y+43)], p.color(1))
        p.box((510, y, 640, y+86), f"{product:+d}", active=p.step>=1, accent=GOLD)
    p.wire([(640, 161), (680, 161), (680, 310)], p.color(1))
    p.wire([(640, 316), (680, 316), (680, 310)], p.color(1))
    p.box((620, 391, 750, 465), "和＝9", active=p.step>=1)
    p.arrow([(680, 316), (680, 391)], p.color(1))
    p.d.line((777, 60, 777, 490), fill=LINE, width=2)
    p.text(947, 76, "相同物理阵列", 30, MUTED)
    for row, (label, count) in enumerate((("一位权重", 16), ("十六位权重", 5))):
        yy = 159+row*155
        p.text(945, yy-43, label, 28, WHITE)
        for k in range(count):
            xx = 817+k*15
            p.d.rectangle((xx, yy, xx+10, yy+45), fill=p.color(3))
        p.text(944, yy+78, f"{count} 路输出", 32, p.color(3), True)
    for k in range(5):
        xx = 72+k*98
        p.box((xx, 449, xx+70, 502), "位", active=p.step>=2, size=27)
        if k<4:
            p.arrow([(xx+70, 475), (xx+98, 475)], p.color(2), 3, 9)
        if k in (1, 3):
            p.d.rectangle((xx+76, 453, xx+85, 497), fill=p.color(4, GOLD))
    p.text(338, 539, "按位计算；寄存器缩短组合链，也增加负载", 26, p.color(4, GOLD))


def _spin(p):
    p.text(151, 45, "原读改写路径", 30, MUTED)
    for j, label in enumerate(("读自旋", "读系数", "局部运算", "写回状态")):
        y = 89+j*92
        p.box((44, y, 257, y+65), label, active=p.step==0, accent=GOLD)
        if j<3:
            p.arrow([(151, y+65), (151, y+92)], p.color(0, GOLD), 3)
    center = (561, 245)
    for i in range(8):
        angle = -pi/2+i*pi/4
        x, y = center[0]+132*cos(angle), center[1]+132*sin(angle)
        p.arrow([(x, y), (center[0]+36*cos(angle), center[1]+36*sin(angle))], p.color(2), 3)
        p.d.ellipse((x-29,y-29,x+29,y+29), fill=PANEL, outline=p.color(1), width=3)
        p.text(x,y,"＋" if i%3 else "−",32,p.color(1),True)
    p.d.ellipse((521,205,601,285),fill=PANEL,outline=p.color(3,GOLD),width=4)
    p.text(561,245,"新",34,p.color(3,GOLD),True)
    p.text(562,62,"邻居状态就近广播",30,p.color(2))
    p.box((787,111,1070,220),"固定系数","保留在阵列",active=p.step>=1)
    p.arrow([(787,166),(722,166),(722,187),(601,228)],p.color(2),3)
    p.box((787,288,1070,397),"自旋寄存器","运算后直接更新",active=p.step>=3,accent=GOLD)
    p.arrow([(720,245),(759,245),(759,342),(787,342)],p.color(3,GOLD))
    p.text(318,430,"路径功耗",28,MUTED)
    for j,(label,value,color) in enumerate((("原路径",100,GOLD),("融合更新",9.1,MINT))):
        y=464+j*48
        p.text(115,y+14,label,27,WHITE)
        p.d.rounded_rectangle((246,y,246+value*4.25,y+28),8,fill=p.color(4,color))
        p.text(711,y+14,f"{value:g}",29,p.color(4,color),True)
    p.text(922,488,"归一化：旧路径＝100",26,MUTED)
    p.text(922,536,"1.1伏 · 100兆赫兹",27,p.color(5,GOLD))


def _tree(p):
    p.text(352,46,"四路归约教学例：输入 3、1、2、0",30,MUTED)
    p.text(352,87,"权重 2、3、1、4；当前看输入最低位",27,MUTED)
    values=(2,3,0,0)
    for j,v in enumerate(values):
        x=53+j*160
        p.box((x,130,x+112,202),str(v),active=p.step>=0,accent=GOLD,size=36)
    for j,v in enumerate((5,0)):
        x=130+j*320
        for leaf in (53+j*320+56,53+j*320+216):
            p.wire([(leaf,202),(leaf,234),(x+58,234),(x+58,266)],p.color(0))
        p.box((x,266,x+116,339),f"＋ {v}",active=p.step>=0)
    for x in (188,508):
        p.wire([(x,339),(x,366),(348,366),(348,389)],p.color(0))
    p.box((282,389,414,462),"和＝5",active=p.step>=0)
    p.box((747,109,1080,394),active=p.step>=2)
    p.text(913,143,"逐位移位累加",31,WHITE,True)
    for k,(bits,q,total) in enumerate(((3,0,0),(2,0,0),(1,3,3),(0,5,11))):
        yy=201+k*49
        color=p.color(2) if k==3 else MUTED
        p.text(906,yy,f"位{bits}：{q}　→　累加 {total}",27,color)
    p.arrow([(414,425),(706,425),(706,350),(747,350)],p.color(2))
    p.text(913,443,"实际宏：256路 → 64输出",27,p.color(1,GOLD))
    for j,label in enumerate(("28管全加器","14管全加器")):
        p.box((49+j*290,493,307+j*290,553),label,active=p.step>=3,accent=GOLD,size=28)
    p.badge((713,491,1082,554),"仿真能效 1 → 1.30",p.color(4),29)


def _booth(p):
    p.text(240,45,"教学算例：−7 × 3",36,WHITE,True)
    p.text(776,45,"四位补码 1001，末尾补0",29,MUTED)
    p.bits(627,81,"10010",(0,1,2) if p.step>=1 else (),width=77)
    groups=(("低组 010","＋1 × 权重","＋3",0),("高组 100","−2 × 权重","−6",2))
    for j,(group,op,value,shift) in enumerate(groups):
        y=193+j*146
        p.box((46,y,253,y+88),group,active=p.step>=1,accent=GOLD)
        p.arrow([(253,y+44),(312,y+44)],p.color(1,GOLD))
        p.box((312,y,575,y+88),op,active=p.step>=2)
        p.arrow([(575,y+44),(630,y+44)],p.color(2))
        p.box((630,y,797,y+88),value,sub="左移两位" if shift else "无需移位",active=p.step>=2)
    p.box((852,199,1084,429),active=p.step>=4,accent=GOLD)
    p.text(969,236,"负数补偿",31,p.color(4,GOLD),True)
    p.text(969,295,"取反后补 1",28,p.color(4,GOLD))
    p.text(969,351,"取反移位补 2",28,p.color(4,GOLD))
    p.wire([(714,427),(714,458),(460,458)],p.color(3))
    p.wire([(714,281),(822,281),(822,458),(714,458)],p.color(3))
    p.badge((174,479,815,551),"3 ＋ (−6) × 4 ＝ −21",p.color(3),36)


def _booth_gain(p):
    for j,text in enumerate(("28纳米","1伏","220兆赫兹")):
        p.badge((55+j*350,30,365+j*350,92),text,p.color(1),30)
    p.text(217,147,"有符号八位的处理轮次",30,MUTED)
    for j,(label,n,color) in enumerate((("逐位基线",8,GOLD),("两位编码",4,MINT))):
        y=207+j*107
        p.text(113,y+29,label,28,WHITE)
        for k in range(n):
            p.box((244+k*68,y,305+k*68,y+59),str(k+1),active=p.step>=2,
                  accent=color,size=27)
    p.d.line((816,125,816,424),fill=LINE,width=2)
    p.text(964,158,"同工作量能量",29,MUTED)
    for j,(value,label,color) in enumerate(((100,"100",GOLD),(100/1.84,"54.35",MINT))):
        y=238+j*118
        p.d.rounded_rectangle((867,y,867+value*1.45,y+39),9,fill=p.color(3,color))
        p.text(951,y-27,label,34,p.color(3,color),True)
    p.box((47,451,517,549),"无符号八位：1.60倍",active=p.step>=4,accent=GOLD,size=30)
    p.box((558,451,1081,549),"局部重编码：面积与功耗上升",active=p.step>=5,accent=GOLD,size=28)


def _lut(p):
    changed=p.step>=5
    a,b=2,3 if changed else 5
    p.text(251,46,"固定权重：先算一次",32,MUTED)
    p.box((45,104,205,194),f"权重甲 {a}",active=p.step>=1,accent=GOLD)
    p.box((45,264,205,354),f"权重乙 {b}",active=p.step>=1,accent=GOLD)
    p.wire([(205,149),(250,149),(250,228),(290,228)],p.color(1))
    p.wire([(205,309),(250,309),(250,228)],p.color(1))
    p.box((290,184,420,273),f"和 {a+b}",active=p.step>=1)
    p.arrow([(420,228),(476,228)],p.color(1))
    p.text(651,49,"四项查找表",32,WHITE,True)
    vals=(0,a,b,a+b)
    for j,(bits,v) in enumerate(zip(("00","01","10","11"),vals)):
        y=103+j*99
        p.box((478,y,780,y+78),f"{bits}　→　{v}",active=(j==3 and p.step>=2),
              accent=GOLD if changed else MINT,size=34)
    p.text(955,48,"多输入位共享",29,p.color(4))
    for j,bits in enumerate(("00","01","10","11")):
        yy=126+j*99
        p.arrow([(780,yy+17),(832,yy+17)],p.color(4),3)
        p.box((832,yy-17,1080,yy+52),f"选 {bits} 得 {vals[j]}",active=p.step>=4,size=27)
    if changed:
        p.badge((62,475,424,550),"权重变化：5 → 3",GOLD,30)
    else:
        p.badge((62,475,424,550),"输入11：直接选出7",p.color(2),30)
    p.text(788,529,"更新权重时，查表内容必须一致",27,p.color(5,GOLD))


def _lut_tradeoff(p):
    p.text(560,48,"估算宏面积：各自原设计归一为100",32,MUTED)
    groups=((50,"四位输入",84,2),(594,"一位输入",107,3))
    for x,label,new,focus in groups:
        p.text(x+237,113,label,33,WHITE,True)
        for j,(value,name,color) in enumerate(((100,"原设计",GOLD),(new,"查表结构",MINT))):
            y=182+j*105
            p.text(x+66,y+29,name,27,MUTED)
            p.d.rounded_rectangle((x+148,y,x+148+value*2.25,y+60),10,
                                  fill=p.color(focus,color))
            p.text(x+435,y+29,str(value),34,p.color(focus,color),True)
    p.d.line((553,103,553,402),fill=LINE,width=2)
    p.text(153,451,"设计功耗对照",28,MUTED)
    p.arrow([(264,464),(323,464)],p.color(1))
    p.badge((333,425,572,503),"100 → 79",p.color(1),35)
    p.box((631,425,1079,526),"固定预计算成本","共享越少，摊销越困难",active=p.step>=4,accent=GOLD,size=30)
    p.text(309,545,"设计评估，不是两颗芯片的开关实测",26,p.color(5,GOLD))


def _ports(p):
    p.text(160,64,"独立时钟",32,MUTED)
    p.text(156,165,"读计算",29,p.color(1))
    _clock(p,42,214,248,3,p.color(1))
    p.text(156,338,"写权重",29,p.color(1,GOLD))
    _clock(p,42,387,248,5,p.color(1,GOLD))
    for row,name in enumerate(("地址甲","地址乙")):
        yy=99+row*234
        p.box((389,yy,642,yy+148),name,active=p.step>=1,accent=MINT if row==0 else GOLD)
        for c in range(4):
            p.d.rectangle((419+c*50,yy+94,450+c*50,yy+120),fill=LINE,
                          outline=p.color(1,MINT if row==0 else GOLD),width=2)
    p.arrow([(290,214),(347,214),(347,173),(389,173)],p.color(1))
    p.arrow([(290,387),(347,387),(347,407),(389,407)],p.color(1,GOLD))
    p.box((798,112,1081,260),"数字乘加","加法树兼作读出",active=p.step>=4,size=31)
    p.arrow([(642,173),(798,173)],p.color(2))
    p.text(723,131,"静态读口",26,p.color(1))
    p.badge((730,314,1081,384),"异地址：计算与写入重叠",p.color(2),27)
    p.box((730,424,1081,538),"反极性全加器","乘加电路功耗 −15%",active=p.step>=4,accent=GOLD,size=31)
    p.text(510,524,"同地址冲突需另定规则",27,p.color(3,GOLD))


def _dynamic(p):
    p.text(183,51,"多位存储共享读出",31,MUTED)
    for k in range(4):
        y=111+k*78
        p.box((54,y,274,y+58),f"存储位组 {k+1}",active=p.step>=0,size=27)
        p.wire([(274,y+29),(325,y+29),(325,248)],p.color(0))
    p.arrow([(325,248),(461,248)],p.color(0))
    p.text(540,55,"电源",29,MUTED)
    p.wire([(540,82),(540,155)],p.color(1,GOLD),4)
    p.box((479,155,601,211),"预充",active=p.step>=1,accent=GOLD,size=28)
    p.wire([(540,211),(540,248)],p.color(1,GOLD),4)
    p.dot(540,248,p.color(1),9)
    p.wire([(540,248),(633,248),(633,284)],p.color(1))
    p.wire([(608,284),(658,284)],p.color(1),4)
    p.wire([(608,299),(658,299)],p.color(1),4)
    p.wire([(633,299),(633,328)],LINE)
    p.text(654,361,"动态电荷",27,MUTED)
    p.box((454,309,601,374),"条件放电",active=p.step>=1,size=28)
    p.wire([(540,248),(540,309)],p.color(1))
    p.wire([(527,374),(527,402),(510,402),(545,402)],p.color(1))
    p.arrow([(549,248),(758,248)],p.color(2))
    p.box((758,193,1069,306),"数字锁存","后级移位、数字加法",active=p.step>=2,size=32)
    p.text(900,371,"参考转换器读出面积",27,MUTED)
    p.text(900,420,"17.5 : 1",40,p.color(3,GOLD),True)
    p.text(900,465,"只比较读出模块",27,p.color(4,GOLD))
    p.wire([(61,476),(163,476),(163,439),(269,439),(269,515),(415,515)],p.color(1),4)
    p.text(240,550,"预充高电平 → 条件放电",27,MUTED)
    p.badge((451,477,696,548),"评估 < 600ns",p.color(5,GOLD),29)


def _time_steal(p):
    header="教学示意：候选周期 1.35ns，最长路 1.8ns" if p.step<4 else "数据与锁存时钟：用同类加法器延迟跟踪"
    p.badge((41,29,1079,95),header,p.color(4) if p.step>=4 else MUTED,30)
    x0,scale=293,345
    xx=lambda ns:x0+ns*scale
    for k in range(5):
        x=xx(k*.5)
        p.wire([(x,133),(x,491)],LINE,1)
        p.text(x,526,f"{k*.5:g}",27,MUTED)
    p.text(1042,526,"ns",27,MUTED)
    for y,label in ((178,"旧短路径"),(302,"上一拍长路"),(426,"新短路径")):
        p.text(144,y,label,29,WHITE)
        p.wire([(x0,y+29),(1052,y+29)],LINE,2)
    # With a candidate next cycle at1.35ns, its short paths arrive at
    # 1.65ns/2.05ns; the previous long path arrives at1.8ns.
    p.arrow([(xx(1.35),207),(xx(1.65),207)],p.color(1,GOLD))
    p.dot(xx(1.65),207,p.color(1,GOLD),8)
    p.text(xx(1.45),157,"＋0.3",27,p.color(1,GOLD))
    p.arrow([(x0,331),(xx(1.8),331)],p.color(0))
    p.dot(xx(1.8),331,p.color(0),8)
    p.text(xx(1.8)-47,275,"1.8",28,p.color(0))
    p.arrow([(xx(1.35),455),(xx(2.05),455)],p.color(2))
    p.dot(xx(2.05),455,p.color(2),8)
    p.text(xx(1.64),405,"＋0.7",27,p.color(2))
    p.wire([(xx(1.8),226),(xx(1.8),475)],p.color(3),3)
    p.wire([(xx(2.05),226),(xx(2.05),475)],p.color(3),3)
    p.d.rounded_rectangle((xx(1.8)+5,230,xx(2.05)-5,367),13,
                          fill=None,outline=p.color(3),width=3)
    p.text(543,553,"采样窗口须留出保持裕量；不是实测芯片频率",26,p.color(5,GOLD))


def _oai(p):
    p.text(292,49,"原局部组合",32,MUTED)
    p.text(846,49,"合并读选择与位乘",32,p.color(2))
    for side,x in enumerate((43,602)):
        old=side==0
        color=p.color(0,GOLD) if old else p.color(1)
        for j in range(2):
            yy=117+j*163
            p.box((x,yy,x+184,yy+101),"12管单元" if old else "8管单元",
                  active=p.step>=0 if old else p.step>=1,accent=GOLD if old else MINT,size=28)
            p.wire([(x+184,yy+50),(x+223,yy+50),(x+223,249)],color)
        p.box((x+260,185,x+470,315),"独立位乘" if old else "选行＋位乘",
              sub="另有读选择" if old else "复合逻辑门",active=p.step>=2,accent=GOLD if old else MINT,size=29)
        p.arrow([(x+223,249),(x+260,249)],color)
        p.text(x+259,428,"28个器件" if old else "24个器件",35,p.color(3,GOLD if old else MINT),True)
        for j in range(9 if old else 6):
            xp=x+85+j*20
            p.wire([(xp,476),(xp,528)],p.color(5,GOLD if old else MINT),3)
    p.d.line((554,89,554,537),fill=LINE,width=2)
    p.badge((819,477,1083,527),"局部面积 −11%",p.color(4),27)
    p.text(293,554,"九条纵向信号",27,p.color(5,GOLD))
    p.text(734,554,"六条纵向信号",27,p.color(5))


def _vt(p):
    for j in range(4):
        x=47+j*163
        p.box((x,73,x+129,144),"存储",active=p.step>=1,size=28)
    for j in range(2):
        x=132+j*326
        for leaf in (111+j*326,274+j*326):
            p.wire([(leaf,144),(leaf,175),(x+57,175),(x+57,204)],p.color(1))
        p.box((x,204,x+114,273),"局部加法",active=p.step>=1,size=26)
    for x in (189,515):
        p.wire([(x,273),(x,302),(352,302),(352,323)],p.color(2,GOLD))
    p.box((271,323,432,392),"全局进位",active=p.step>=2,accent=GOLD,size=28)
    p.text(353,37,"大量早级用高阈值",30,p.color(1))
    p.text(560,361,"关键后级低阈值",27,p.color(2,GOLD))
    p.text(907,85,"阵列漏电对照",31,MUTED)
    for j,(value,label,color) in enumerate(((100,"全低阈值",GOLD),(61.4,"混合阈值",MINT))):
        y=167+j*118
        p.text(905,y-32,label,27,WHITE)
        p.d.rounded_rectangle((751,y,751+value*2.65,y+43),9,fill=p.color(3,color))
        p.text(1048,y+21,f"{value:g}",32,p.color(3,color),True)
    p.wire([(40,449),(1080,449)],LINE,2)
    for j,(x,n,label) in enumerate(((55,2,"第一级：门少、线长"),(610,4,"第二级：门多、线短"))):
        p.text(x+210,478,label,27,p.color(5))
        for k in range(n):
            xx=x+k*66
            p.box((xx,509,xx+42,550),"",active=p.step>=5,accent=MINT if j==0 else GOLD)
            if k:
                p.wire([(xx-24,529),(xx,529)],p.color(5),3)
        p.wire([(x+n*66-24,529),(x+400,529)],p.color(5),4)
        p.d.rectangle((x+400,505,x+412,554),fill=p.color(6,GOLD))


def _cla(p):
    p.text(558,39,"20位部分和：高位需要复制同一个符号",31,MUTED)
    p.box((44,81,493,146),"重复符号 16位",active=p.step>=3,accent=GOLD,size=31)
    p.box((493,81,1077,146),"部分和 20位",active=p.step>=3,size=31)
    p.arrow([(515,114),(468,114)],p.color(3,GOLD))
    labels=("逐位进位","普通超前进位","符号超前进位")
    frequencies=(1.14,1.36,1.49)
    for j,label in enumerate(labels):
        x=43+j*363
        p.box((x,194,x+308,315),active=p.step>=1,accent=MINT if j==2 else GOLD)
        p.text(x+154,225,label,28,WHITE,True)
        for k in range(5):
            xx=x+24+k*52
            p.d.rectangle((xx,267,xx+35,289),fill=p.color(3 if j==2 else 1,MINT if j==2 else GOLD))
            if k<4:
                p.wire([(xx+35,278),(xx+52,278)],p.color(3 if j==2 else 1),2)
        if j==2:
            p.arrow([(x+28,252),(x+277,252)],p.color(3),3)
        h=frequencies[j]*84
        p.d.rounded_rectangle((x+76,482-h,x+232,482),10,
                              fill=p.color(4,MINT if j==2 else GOLD))
        p.text(x+154,514,f"{frequencies[j]:.2f} GHz",32,p.color(4,MINT if j==2 else GOLD),True)
    p.text(316,557,"时序分析：慢角 · 0.9伏 · −40℃",26,MUTED)
    p.text(875,557,"相对逐位进位：宏面积 +0.9%",26,p.color(6,GOLD))


def _d6(p):
    p.text(238,37,"短位线：静态选行",30,p.color(1))
    for i in range(4):
        yy=98+i*49
        p.box((73,yy,228,yy+39),"六管存储",active=p.step>=1,size=26)
        p.wire([(228,yy+19),(280,yy+19),(280,181)],p.color(1))
    p.text(242,311,"每短列16单元（局部示意）",26,MUTED)
    p.arrow([(280,181),(341,181)],p.color(1))
    p.box((341,129,465,237),"位乘",active=p.step>=1,size=29)
    p.arrow([(465,181),(520,181)],p.color(2))
    p.box((520,111,743,251),"混合压缩树","传输门＋电平恢复",active=p.step>=2,accent=GOLD,size=30)
    p.arrow([(743,181),(806,181)],p.color(2))
    p.box((806,111,1076,251),"精确归约","局部器件数 −52%",active=p.step>=2,size=31)
    p.text(801,302,"范围：局部算术，不是整宏面积",27,p.color(3,GOLD))
    colors=(MINT,GOLD,"#9BC8E8","#AE9CE5",MINT,GOLD,"#9BC8E8","#AE9CE5")
    for row,label in enumerate(("跨组轮流","组内算完")):
        y=376+row*93
        p.text(109,y+22,label,28,WHITE)
        for k in range(64):
            group=k%8 if row==0 else k//8
            col=colors[group] if p.step>=4 else LINE
            xx=211+k*13.5
            p.d.rectangle((xx,y,xx+10,y+43),fill=col)
        p.text(640,y+65,"八组各八位：总运算仍为64拍" if row else "相邻色块表示换一组权重",26,
               p.color(6,GOLD) if row else MUTED)


_CH3 = (_colonnade, _spin, _tree, _booth, _booth_gain, _lut, _lut_tradeoff)
_CH4 = (_ports, _dynamic, _time_steal, _oai, _vt, _cla, _d6)


def draw(im, ch, idx, step, t):
    """Mutate the supplied panel; no files, outer title or subtitles are drawn."""
    if im.size != (1120, 580) or im.mode != "RGB":
        raise ValueError("integer_art expects a1120x580 RGB panel")
    scenes = _CH3 if int(ch) == 3 else _CH4 if int(ch) == 4 else None
    if scenes is None or not 0 <= int(idx) < len(scenes):
        raise ValueError("Integer lesson chapter/shot outside the assigned range")
    scenes[int(idx)](_Pen(im, step, t))
