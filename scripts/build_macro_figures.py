"""Original macro-level teaching diagrams, with editable SVG and print PNG.

No publisher artwork is embedded. The same drawing commands create SVG and PDF.
"""
from pathlib import Path
import html
import subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
SVG_OUT = ROOT / "reports/macro/figures"
RASTER_OUT = ROOT / "output/macro/figures"
W, H = 900, 440
INK, TEAL, MUTED, PALE = "#1c2930", "#176d6a", "#5e7379", "#eaf3ef"
pdfmetrics.registerFont(TTFont("MacroFigureCN", r"C:\Windows\Fonts\simsun.ttc", subfontIndex=0))


class Figure:
    def __init__(self, name, title, desc):
        self.name = name
        self.pdf = RASTER_OUT / (name+".pdf")
        self.c = canvas.Canvas(str(self.pdf), pagesize=(W,H))
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img">',
                    f'<title>{html.escape(title)}</title><desc>{html.escape(desc)}</desc>',
                    '<rect width="900" height="440" fill="white"/>']
        self.c.setFillColor(HexColor("#ffffff")); self.c.rect(0,0,W,H,stroke=0,fill=1)
        self.text(28, H-36, title, 23)
        self.text(28, H-62, desc, 12, MUTED)

    def text(self, x, y, text, size=14, color=INK, center=False):
        self.c.setFont("MacroFigureCN",size); self.c.setFillColor(HexColor(color))
        (self.c.drawCentredString if center else self.c.drawString)(x,y,text)
        anchor = "middle" if center else "start"
        self.svg.append(f'<text x="{x}" y="{H-y}" text-anchor="{anchor}" font-size="{size}" '
                        f'fill="{color}" font-family="SimSun, Noto Serif CJK SC, serif">{html.escape(text)}</text>')

    def box(self,x,y,w,h,lines,fill=PALE):
        self.c.setFillColor(HexColor(fill)); self.c.setStrokeColor(HexColor(TEAL))
        self.c.roundRect(x,y,w,h,7,stroke=1,fill=1)
        self.svg.append(f'<rect x="{x}" y="{H-y-h}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{TEAL}"/>')
        for i,t in enumerate(lines): self.text(x+w/2,y+h/2+(len(lines)-1)*10-i*20-5,t,14,center=True)

    def line(self,x1,y1,x2,y2,arrow=False,dashed=False):
        self.c.setStrokeColor(HexColor(TEAL)); self.c.setLineWidth(1.5)
        if dashed: self.c.setDash(5,4)
        self.c.line(x1,y1,x2,y2); self.c.setDash()
        self.svg.append(f'<line x1="{x1}" y1="{H-y1}" x2="{x2}" y2="{H-y2}" stroke="{TEAL}" stroke-width="1.5"'+(' stroke-dasharray="5 4"' if dashed else '')+'/>')
        if arrow:
            import math
            a=math.atan2(y2-y1,x2-x1)
            for delta in [-.5,.5]:
                xx=x2-8*math.cos(a+delta); yy=y2-8*math.sin(a+delta)
                self.line(xx,yy,x2,y2)

    def save(self):
        self.c.showPage(); self.c.save()
        (SVG_OUT/(self.name+".svg")).write_text("\n".join(self.svg+["</svg>"])+"\n",encoding="utf-8")
        subprocess.run(["pdftoppm","-png","-scale-to","2400","-singlefile",str(self.pdf),str(RASTER_OUT/self.name)],check=True,capture_output=True)


def main():
    SVG_OUT.mkdir(parents=True,exist_ok=True); RASTER_OUT.mkdir(parents=True,exist_ok=True)
    f=Figure("macro_boundary","宏的边界：存储、乘积、归约和接口须一起看","原创概念图；实线框为本专题宏级边界，不代表任何一篇论文的具体网表。")
    f.box(30,275,150,62,["输入寄存 / feeder","符号、位片、scale"])
    f.box(225,275,190,62,["SRAM阵列 + 局部计算","权重选择 / 部分积"])
    f.box(460,275,180,62,["局部 / 全局归约","树、CSA或LUT"])
    f.box(685,275,180,62,["移位累加 / 输出封装","PSUM、舍入、饱和"])
    for x1,x2 in [(180,225),(415,460),(640,685)]: f.line(x1,306,x2,306,arrow=True)
    f.box(225,160,190,62,["独立写端口 / 分组写入","不能由读端口推定"])
    f.line(320,222,320,275,arrow=True)
    f.box(460,160,180,62,["控制 / 预充 / 时钟","ECC、校验、metadata"])
    f.line(550,222,550,275,arrow=True)
    f.box(685,160,180,62,["反馈或外部PSUM状态","归属必须明确"])
    f.line(775,275,775,222,arrow=True)
    f.line(20,134,875,134,dashed=True)
    f.text(30,105,"宏外：DRAM、NoC、CPU、SoftMax等系统功能；若某功能集成进宏，须在测量范围中明确。",15)
    f.text(30,74,"容量描述可存多少权重；端口、选行和归约树决定每拍能用多少权重。两者不能互换。",15)
    f.text(30,43,"比较单位：同一算子 + 同一数值契约 + 同一电压/频率/活动 + 同一面积和功率边界。",15)
    f.save()

    f=Figure("macro_issue","位串行宏：完整向量的发起间隔与单拍部分和不同","自设16路输入、16路输出、INT8输入、200MHz；三拍尾部仅为教学假设。")
    f.box(28,277,235,66,["一组完整向量：256 MAC","8个输入位周期，共512 OP"])
    f.box(330,277,235,66,["流水：首结果11拍","下一组每8拍完成"])
    f.box(632,277,235,66,["稳态：12.8 GOPS","10组：83拍 = 415ns"])
    f.line(263,310,330,310,arrow=True);f.line(565,310,632,310,arrow=True)
    f.text(30,238,"输入组A",14); f.text(30,192,"输入组B",14)
    for i in range(8):
        f.box(115+i*36,220,34,28,[str(7-i)],"#eaf3ef")
        f.box(403+i*36,174,34,28,[str(7-i)],"#f1f3f7")
    f.box(403,220,106,28,["尾部3拍"],"#f4efe7")
    f.box(691,174,106,28,["尾部3拍"],"#f4efe7")
    f.text(115,149,"绝对时刻0",12);f.text(403,149,"8拍：B发起",12);f.text(691,149,"16拍",12)
    f.text(30,113,"绝对时间轴：A使用前8个位时隙，B随后使用8个位时隙；A的尾部可与B前端重叠。",14)
    f.text(30,80,"不能把16×16个一位部分积/拍直接当成256个完整INT8 MAC/拍。",15)
    f.text(30,47,"若位宽改为4b、权重分片合并或多发起通路改变，必须重新求II，而非沿用8拍。",15)
    f.save()

    f=Figure("macro_reuse","驻留与端口：复用收益有可检验的门槛","教学模型：16×16权重tile，INT8，共256B；64bit写端口，8拍/输入向量。")
    f.box(28,270,245,76,["写下一套权重：32拍","每次完整计算：8拍","至少复用4个输入向量"])
    f.box(330,270,245,76,["当前权重槽A：计算","下一权重槽B：独立写入","同地址冲突须定义语义"])
    f.box(632,270,235,76,["复用8个向量：计算64拍","稳态可覆盖下一次32拍写","需要真实独立端口/槽"])
    f.line(273,307,330,307,arrow=True);f.line(575,307,632,307,arrow=True)
    f.text(30,220,"16个tile，8向量/tile：计算1024拍，权重装载512拍。",17)
    f.box(30,148,390,46,["不能重叠：冷启动共1536拍"],"#f4efe7")
    f.box(465,148,400,46,["理想双槽：首次32 + 1024 = 1056拍"])
    f.text(30,108,"1056拍不含输入饥饿、PSUM端口、流水排空或舍入；它是明确假设下的调度下界。",14)
    f.text(30,75,"吞吐目标越高，写端口、输入广播、局部布线与PSUM带宽越可能成为新的瓶颈。",15)
    f.text(30,42,"提高内部burst write带宽只缩短宏内写入；上游没有及时送达权重时仍然会等待。",15)
    f.save()
    print("3 original SVG/PNG macro teaching diagrams generated")


if __name__=="__main__": main()
