from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import math,os,importlib
from pathlib import Path
BG='#08141F';CANVAS='#102137';WHITE='#F4F7FB';MUTED='#99B0C8';A='#52E1C2';B='#FFBF69';GRID='#38526D';DIM='#1D3650'
CH=['','从点积看存算一体','从列旁处理到可编程算术','整数点积的专用化','读口、加法树与时序','复用、访存与调度','浮点表示与精度','低压保护与正确性','宏的实现与设计取舍']
EN=['','FUNDAMENTALS','ORIGINS','INTEGER MAC','CIRCUITS','DATAFLOW','PRECISION','RELIABILITY','CO-DESIGN']
@lru_cache(256)
def font(sz,b=False,mono=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+(('consolab.ttf' if b else 'consola.ttf') if mono else ('msyhbd.ttc' if b else 'msyh.ttc')),sz)
def txt(d,x,y,s,sz=32,c=WHITE,anchor='mm',bold=False,maxw=1050,mono=False):
    s=str(s)
    f=font(sz,bold,mono)
    while f.getlength(s)>maxw and sz>14:sz-=1;f=font(sz,bold,mono)
    d.text((x,y),s,font=f,fill=c,anchor=anchor)
def box(d,x,y,w,h,color=DIM,stroke=None,r=12):
    d.rounded_rectangle((x,y,x+w,y+h),r,fill=color,outline=stroke,width=2)
def line(d,x1,y1,x2,y2,c=GRID,w=3):
    d.line((x1,y1,x2,y2),fill=c,width=w)
def arrow(d,x1,y1,x2,y2,c=A,w=4):
    line(d,x1,y1,x2,y2,c,w)
    a=math.atan2(y2-y1,x2-x1)
    d.polygon([(x2,y2)]+[(x2-16*math.cos(a+b),y2-16*math.sin(a+b)) for b in [.5,-.5]],fill=c)
def num(d,x,y,s,sz=44,c=A,**kwargs):
    txt(d,x,y,s,sz,c,bold=True,mono=True,**kwargs)
def grid(d,x,y,n,m,u,v,selected,chosen=B):
    for j in range(m):
        for i in range(n):
            on=selected(i,j)
            box(d,x+u*i,y+v*j,u-6,v-6,chosen if on==2 else A if on else GRID,r=3)
def art1(im,idx,k,t):
    d=ImageDraw.Draw(im)
    if idx==0:
        # Control lines to the edges of a memory die, drawn in oblique projection.
        def pt(i,j,z=0):return (540+(i-j)*33,92+(i+j)*16-z)
        for z,color in [(-66,'#162C47'),(-42,'#21445D'),(-18,'#276273'),(6,'#183A52')]:
            d.polygon([pt(-.8,-.8,z),pt(12.8,-.8,z),pt(12.8,12.8,z),pt(-.8,12.8,z)],color,GRID,width=2)
        for i in range(12):
            for j in range(12):
                z=7
                co=(B if j==(k*2+2)%12 else (A if i in [1,4,7,10] else ['#2D5166','#346278','#3C7084'][(i*9+j)%3]))
                d.polygon([pt(i,j,z),pt(i+.89,j,z),pt(i+.89,j+.89,z),pt(i,j+.89,z)],co)
        for i in range(1,12,2):
            x,y=pt(i,13,-22);line(d,x,y,x-70,y+36,A,2);line(d,x-70,y+36,x-130,y+36,A,2)
            d.ellipse((x-134,y+32,x-126,y+40),fill=B)
        txt(d,42,42,'SRAM  /  DCIM',30,A,'lm',True,mono=True)
        txt(d,1078,510,'数字乘加',34,WHITE,'rm',True)
        txt(d,1078,550,'WEIGHT STATIONARY',20,MUTED,'rm',mono=True)
    elif idx==1:
        txt(d,65,60,'输入向量  x',30,MUTED,'lm')
        txt(d,65,195,'驻留权重  w',30,MUTED,'lm')
        for i,(x,w) in enumerate([(3,5),(2,7)]):
            px=382+350*i
            for y,v,c in [(60,x,A),(195,w,B)]:
                box(d,px-88,y-46,176,93,DIM,c)
                num(d,px,y,v,62,c)
            arrow(d,px,110,px,145,GRID);arrow(d,px,246,px,297,A if k>=1 else GRID)
            txt(d,px+132,126,'×',52,WHITE)
            if k>=1:num(d,px,336,x*w,64,WHITE)
            else:txt(d,px,336,'？',46,MUTED)
            if k>=2:arrow(d,px,380,558,448,A)
        if k>=2:
            txt(d,556,336,'+',52,A);box(d,350,449,416,104,'#183B44',A)
            txt(d,558,499,'15 + 14 = 29',51,A,bold=True)
        if k>=3:txt(d,1053,195,'保留',33,B,'rm',True)
    elif idx==2:
        for x,h in [(125,'输入'),(335,'高位 ×2'),(550,'低位 ×1'),(875,'权重')]:txt(d,x,60,h,30,MUTED,bold=True)
        for j,(a,b,c,w) in enumerate([(3,1,1,5),(2,1,0,7)]):
            y=161+j*123
            for x,v,on in [(125,a,False),(335,b,k>=3),(550,c,2<=k<3),(875,w,False)]:
                box(d,x-77,y-50,154,100,'#1F4A50' if on else DIM,A if on else GRID)
                num(d,x,y,v,56,B if x==875 else A if on else WHITE)
            txt(d,728,y,'×',45,MUTED)
        line(d,55,365,1065,365)
        txt(d,280,419,'低位和   5 + 0 = 5' if k>=2 else '低位和   ？',37,A if k>=2 else MUTED,bold=True)
        txt(d,822,419,'高位和   5 + 7 = 12' if k>=3 else '高位和   ？',37,B if k>=3 else MUTED,bold=True)
        if k>=4:txt(d,560,517,'5   +   (12 × 2)   =   29',53,WHITE,bold=True)
    elif idx==3:
        txt(d,50,47,'8 路示意   /   实际算例为 64 路',28,MUTED,'lm')
        for level in range(4):
            n=8>>level
            x=90+level*249
            for j in range(n):
                y=80+(j+.5)*466/n
                active=k>=(1 if level==0 else 3 if level==1 else 4)
                if level:
                    for sign in [-1,1]:
                        yi=y+sign*466/n/4
                        line(d,x-197,yi,x-55,y,A if active else GRID,4)
                box(d,x-52,y-22,104,44,'#214958' if active else DIM, A if active else GRID,9)
                txt(d,x,y,'x · w' if level==0 else '+',28,WHITE if active else MUTED,bold=True)
        arrow(d,893,313,956,313,B)
        box(d,961,246,133,134,DIM,B);txt(d,1027,313,'累加',34,B,bold=True)
        txt(d,736,536,'64 → 32 → 16 → 8 → 4 → 2 → 1',32,WHITE)
    elif idx==4:
        txt(d,47,58,'四级流水线  /  每两拍接收一组',32,WHITE,'lm',True)
        for j in range(8):num(d,217+j*112,147,j+1,30,MUTED)
        for i in range(3):
            y=225+97*i
            txt(d,99,y,'第'+str(i+1)+'组',29,WHITE)
            for j in range(4):
                x=217+(2*i+j)*112
                box(d,x-52,y-35,104,70,[A,B,'#99C4F5'][i] if k>=i or k>=4 else DIM)
                txt(d,x,y,['读','乘','加','写'][j],29,BG if k>=i else MUTED,bold=True)
        txt(d,560,520,'2 × 64 × 8 × 500 MHz ÷ 2 = 256 GOPS' if k>=3 else '每组  2 × 64 × 8 = 1024 OP',38,A,bold=True)
    elif idx==5:
        txt(d,58,58,'同样多的运算需要多少能量？',38,WHITE,'lm',True)
        for i,(label,v,col) in enumerate([('原能量',1,MUTED),('新能量',1/1.3,A)]):
            y=179+i*127
            txt(d,42,y,label,32,WHITE,'lm');box(d,200,y-32,688,64,DIM,r=5)
            if not i or k>=3:
                box(d,200,y-32,int(688*v),64,col,r=5)
                num(d,1000,y,'100%' if not i else '76.92%',38,col)
        txt(d,560,422,'能效 = 运算量 ÷ 能量',36,MUTED)
        txt(d,560,509,'1 − 1 ÷ 1.30 = 23.08%' if k>=4 else '节能比例  =  ？',52,A,bold=True)
