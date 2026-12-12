from graphics import *
def compose(ch,idx,sc,step,total,seconds,leave=False):
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    # Local visual index always uses the speech segment as its clock.
    art=Image.new('RGB',(1120,580),CANVAS)
    if ch==1:art1(art,idx,step,1)
    elif ch==2:importlib.import_module('history_art').draw(art,idx,step,1)
    elif ch in (3,4):importlib.import_module('integer_art').draw(art,ch,idx,step,1)
    elif ch in (6,7):importlib.import_module('float_art').draw(art,ch,idx,step,1)
    elif ch==8:importlib.import_module('design_art').draw(art,idx,step,1)
    else:importlib.import_module('data_art').draw(art,idx,step,1)
    im.paste(art,(78,198))
    for j in range(8):
        x=78+j*222
        line(d,x,32,x+209,32,A if j<ch else '#284051',6)
    txt(d,78,88,f'{ch:02d}    /    '+CH[ch],33,A,'lm',True)
    txt(d,1843,87,'SRAM DCIM    /    '+EN[ch],27,MUTED,'rm',True,mono=True)
    txt(d,78,151,sc['title'],52,WHITE,'lm',True,1400)
    txt(d,1843,147,str(sc['year']),42,B,'rm',True,360)
    x0=1250; n=len(sc['visual'])
    num(d,x0,229,f'{idx+1:02d} / {total:02d}',26,A,anchor='lm')
    txt(d,x0+170,228,'本节要点',28,MUTED,'lm')
    progress=[min(n-1,int((s+.28)*n/len(sc['lines']))) for s in range(len(sc['lines']))]
    active=sc.get('focus',progress)[step]
    for j,(label,v) in enumerate(sc['visual']):
        y=306+j*(124 if n==4 else 163)
        line(d,x0,y-28,x0,y+62,A if j==active else GRID,6)
        txt(d,x0+26,y-10,label,29,A if j==active else MUTED,'lm',True,540)
        txt(d,x0+26,y+37,v,38,WHITE if j<=active else '#ADBED1','lm',True,557)
    txt(d,79,823,sc['take'],36,B,'lm',True,1110)
    txt(d,1841,822,sc['source'],24,MUTED,'rm',False,623)
    line(d,77,869,1843,869,'#2A3F50',2)
    s=sc['lines'][step]
    txt(d,960,952,s,46,WHITE,'mm',False,1730)
    for j in range(len(sc['lines'])):
        d.ellipse((934-11*len(sc['lines'])+22*j,1030,944-11*len(sc['lines'])+22*j,1040),fill=A if j<=step else GRID)
    return im
def chapter(ch,scenes):
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    for i in range(-11,19):
        x=1330+27*i
        for j in range(14):
            y=60+j*65+(i%2)*12
            if x>940 and x<1870:
                box(d,x,y,17,42,A if (j-i)%9==0 else '#244054' if (j*i)%5 else '#36556B',r=3)
    for i in range(5):
        x=1560+i*67
        line(d,1010,640+i*47,x,640+i*47,B if i==1 else A,4)
        line(d,x,640+i*47,x,323+i*25,B if i==1 else A,4)
        d.ellipse((x-8,315+i*25,x+8,331+i*25),fill=B if i==1 else A)
    txt(d,108,121,'SRAM  /  DIGITAL COMPUTE-IN-MEMORY',34,A,'lm',True,mono=True)
    num(d,102,360,f'{ch:02d}',218,A,anchor='lm')
    txt(d,105,555,CH[ch],79,WHITE,'lm',True,1100)
    txt(d,111,702,scenes[0]['title']+'   /   '+scenes[-1]['title'],37,MUTED,'lm',False,865)
    txt(d,107,945,EN[ch]+'    •    0'+str(ch)+' / 08',32,B,'lm',True)
    return im
