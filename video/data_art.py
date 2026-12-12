from graphics import *
def draw(im,idx,k,t):
    d=ImageDraw.Draw(im)
    def label(x,y,s,c=WHITE,sz=32,w=1000):txt(d,x,y,s,sz,c,'mm',True,w)
    def tile(x,y,s,col=A,w=170,h=74):
        box(d,x-w//2,y-h//2,w,h,DIM,col,10);label(x,y,s,col,32,w-16)
    if idx==0:
        label(246,54,'广播输入',WHITE,36);label(838,54,'脉动输入',WHITE,36)
        line(d,554,30,554,550,GRID,2)
        for q in range(2):
            start=43+575*q
            for j in range(4):
                x=start+113*j
                on=(k==2 or j==0) if not q else (k>=4 and j<=(k-3)*2)
                if not q:
                    if j<3:line(d,x+47,122,x+161,122,A)
                    arrow(d,x+47,122,x+47,183,A if on else GRID)
                else:
                    if j<3:arrow(d,x+81,130,x+116,130,B if on else GRID)
                    tile(x+47,130,'x'+str(4-j),B if on else MUTED,74,49)
                    arrow(d,x+47,159,x+47,190,B if on else GRID)
                grid(d,x+1,206,3,6,33,35,lambda i,m: 2 if on and q else 1 if on else 0)
                label(x+47,447,'w'+str(1 if q else j+1),A if on else MUTED,27)
            label(start+216,521,('4 列工作' if k==2 else '仅 1 列工作') if q==0 else ('错开时刻，复用同一权重' if k>=4 else '逐列传递输入'),A if not q else B,29)
        label(255,94,'x',A,26)
    elif idx==1:
        label(102,50,'有效输出',MUTED,28);label(432,50,'广播',A);label(664,50,'脉动',B);label(956,50,'TOPS/W',MUTED,29)
        for i,(tag,a,b) in enumerate([('1 列',1.525,8.783),('4 列',6.10,9.08),('满载',24.4,9.19)]):
            y=152+151*i;on=k>=i+2
            label(103,y,tag,WHITE,32)
            for j,v in enumerate([a,b]):
                x=211;w=round(592*v/24.4);yy=y-39+j*54
                box(d,x,yy,592,34,DIM,r=4)
                if on:
                    box(d,x,yy,w,34,[A,B][j],r=4)
                    num(d,x+w+13,yy+15,f'{v:g}',27,WHITE,anchor='lm')
            if on:label(987,y,('5.76 倍','1.49 倍','0.38 倍')[i],B if b>a else A,29)
        label(558,553,'输入翻转率 12.5%    /    权重零值占比 50%',MUTED,25)
    elif idx==2:
        label(225,62,'待写数据块',WHITE,33);label(866,62,'存储阵列',WHITE,33)
        for q in range(2):
            x=58+q*636
            grid(d,x,117,12,12,29,29,lambda i,j: (1 if not q else 2 if k>=3 or k==2 and j<4 else 0))
            label(x+170,500,['32 × 32 字节','并行块写入'][q],A if not q else B)
        for i in range(5):arrow(d,436,155+i*67,650,155+i*67,B if k>=2 else GRID)
        label(542,89,'6.9 ns',B if k>=3 else MUTED,32)
        label(555,552,'8192 bit ÷ 6.9 ns ≈ 1.187 Tb/s' if k>=3 else '一格代表一组数据，示意图未按比例绘制',WHITE,28)
    elif idx==3:
        label(558,50,'固定权重  w = 7',WHITE,35)
        for i,(a,b) in enumerate([(3,21),(3,21),(5,35),(3,21)]):
            x=142+i*275
            on=k>=min(i,2)
            tile(x,147,'输入  '+str(a),WHITE if on else MUTED)
            arrow(d,x,193,x,247,A if i%2 else B)
            tile(x,297,['首次计算','命中','未命中','命中'][i],(A if i%2 else B) if on else MUTED,w=192)
            arrow(d,x,343,x,387,A if i%2 else B)
            num(d,x,434,b if on else '?',58,(A if i%2 else B) if on else MUTED)
        label(560,531,'权重改变时，旧乘积必须失效' if k>=6 else '向前看两拍，提前准备 5 × 7' if k>=4 else '命中时可直接读取之前的结果',WHITE,32)
    elif idx==4:
        label(550,48,'部分和保存在本地，窗口内挑选非零项',WHITE,34)
        for i,r in enumerate([[1,0,1,0],[0,0,1,1],[1,1,0,0],[1,0,0,1]]):
            y=139+94*i
            label(95,y,'组 '+str(i+1),MUTED,26)
            for j,v in enumerate(r):
                tile(215+j*104,y,str(v),A if v else GRID,79,61)
            arrow(d,594,y,731,y,B if k>=4 else GRID)
            for j in range(2):
                tile(804+128*j,y,'MAC' if k>=4 else '…',B if k>=4 else MUTED,114,63)
        label(560,523,'50% 稀疏示例    /    16 拍 → 8 拍' if k>=5 else '四项窗口示意    /    0 表示可跳过',A,31)
    elif idx==5:
        label(560,53,'部分和的保留位数',WHITE,35)
        for i,(bits,tag,acc) in enumerate([(24,'1.00','73.29%'),(16,'1.50','72.83%')]):
            y=170+i*178
            txt(d,51,y-5,f'{bits} bit',34,WHITE,'lm',True)
            grid(d,217,y-30,24,1,35,64,lambda j,l:1 if not i else 2 if j<16 else 0)
            if k>=3 or not i:label(578,y+63,'吞吐  ×'+tag+'        准确率  '+acc, A if i==0 else B,30)
        label(560,516,'精度下降 0.46 个百分点   >   假设预算 0.20 个百分点' if k>=5 else '灰色区域表示省去的位数',MUTED,29)
    else:
        label(554,51,'共用乘加通路，保留时间依赖',WHITE,35)
        for i,(tag,bits) in enumerate([('多位输入','1 0 1 1'),('脉冲输入','0 或 1')]):
            x=238+i*628
            tile(x,146,tag,A if i==0 else B,w=212)
            label(x,219,bits,A if not i else B,31)
            arrow(d,x,253,560+(-1 if not i else 1)*155,317,A if not i else B)
        tile(560,322,'共享归约电路',WHITE,302,83)
        for j in range(4):
            x=157+j*267
            tile(x,461,'状态 '+str(j),B if k>=5 else MUTED,173,64)
            if j<3:arrow(d,x+95,461,x+173,461,A)
        label(559,540,'时间步依次推进',MUTED,28)
