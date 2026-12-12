"""Render the lesson from sentence-level audio and original progressive diagrams."""
from pathlib import Path
from fractions import Fraction
import av, numpy as np, sys, wave, json, os, shutil, subprocess, time, math, re, hashlib
from narrate import ROOT,DIR,TMP,DST,cached
from lesson_frame import compose,chapter,CH,Image,BG
FPS=24; SR=44100
def tool(name):
    folder=os.environ.get('FFMPEG_DIR')
    return str(Path(folder)/(name+'.exe')) if folder else (shutil.which(name) or name)
def run(args):subprocess.run([str(a) for a in args],check=True)
def ff(*args):run([tool('ffmpeg'),'-hide_banner','-loglevel','error','-y',*args])
def rnd(x):return round(x*SR/FPS)
def stamp(x):
    n=round(x*1000);h,n=divmod(n,3600000);m,n=divmod(n,60000);s,ms=divmod(n,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
def scenes(ch):return json.loads(next(DIR.glob(f'{ch:02}*')).read_text(encoding='utf8'))
def timeline(ch):
    data=scenes(ch)
    blks=[]; f=58 if ch>1 else 12
    for i,sc in enumerate(data):
        for j,s in enumerate(sc['lines']):
            wav=cached(s)
            with wave.open(str(wav)) as w:
                assert w.getframerate()==SR and w.getnchannels()==1
                sz=math.ceil(w.getnframes()/SR*FPS)
            pause=16 if j==len(sc['lines'])-1 else 6
            if s.endswith('？'):pause+=8
            blks.append(dict(idx=i,step=j,line=s,start=f,end=f+sz,stop=f+sz+pause,path=wav))
            f+=sz+pause
    return blks,f+15
def write_sound(ch,blks,frames):
    arr=np.zeros(rnd(frames),dtype=np.int16)
    for b in blks:
        with wave.open(str(b['path'])) as w:
            samples=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        offset=rnd(b['start'])
        arr[offset:offset+len(samples)]=samples
    # A brief original two-note ident leaves speech unmasked.
    if ch>1:
        for f,pos in [(440,.10),(659.255,.31),(880,.54)]:
            t=np.arange(int(1.12*SR))/SR
            offset=int(pos*SR)
            arr[offset:offset+len(t)]+=(np.sin(2*np.pi*f*t)*np.exp(-4*t)*(1-np.exp(-80*t))*2200).astype(np.int16)
    with wave.open(str(TMP/f'c{ch}.wav'),'wb') as w:
        w.setparams((1,2,SR,0,'NONE',''));w.writeframes(arr.tobytes())
def render(ch):
    s=scenes(ch);blks,frames=timeline(ch)
    write_sound(ch,blks,frames)
    dest=TMP/f'c{ch}.mp4'
    container=av.open(str(dest.with_suffix('.part.mp4')),'w',options={'video_track_timescale':'24000'})
    stream=container.add_stream('libx264',rate=FPS)
    stream.width,stream.height=1920,1080
    stream.pix_fmt='yuv420p'
    stream.time_base=Fraction(1,FPS);stream.codec_context.time_base=Fraction(1,FPS)
    stream.options={'preset':'veryfast','crf':'16','bf':'0','g':'96','threads':'4','tune':'stillimage','x264-params':'scenecut=0'}
    def send(im,pts,key=False):
        f=av.VideoFrame.from_image(im).reformat(format='yuv420p')
        f.pts=int(pts);f.time_base=Fraction(1,FPS)
        if key:f.pict_type=av.video.frame.PictureType.I
        for packet in stream.encode(f):container.mux(packet)
    thumbs=TMP/f'qa{ch}';thumbs.mkdir(exist_ok=True)
    prev=chapter(ch,s) if ch>1 else compose(ch,0,s[0],0,len(s),0)
    send(prev,0,True)
    prev.resize((768,432)).save(thumbs/'000.jpg',quality=91)
    for i,b in enumerate(blks):
        j=b['idx'];k=b['step'];sc=s[j]
        frame=compose(ch,j,sc,k,len(s),0)
        frame.resize((768,432)).save(thumbs/f'{i+1:03}.jpg',quality=90)
        # Separate incoming and outgoing text during scene changes.
        if k==0 and not (i==0 and ch==1):
            dark=Image.new('RGB',frame.size,BG)
            for l in range(1,6):send(Image.blend(prev,dark,l/6),b['start']-12+l)
            for l in range(6):send(Image.blend(dark,frame,(l+1)/7),b['start']-6+l)
        elif k:
            # Only transition the diagram and cue column. Captions stay sharp.
            roi=(72,195,1852,789)
            aa=prev.crop(roi);bb=frame.crop(roi)
            if aa.tobytes()!=bb.tobytes():
                tween=frame.copy()
                for l in range(1,6):
                    tween.paste(Image.blend(aa,bb,(1-math.cos(math.pi*l/6))/2),roi)
                    send(tween,b['start']-6+l)
        send(frame,b['start'],k==0)
        # Hold full-resolution diagrams for reading. Repeat at 1 s for seeking.
        for f in range(b['start']+FPS,b['end'],FPS):
            send(frame,f)
        if k==0:print(ch,j+1,sc['title'],flush=True)
        prev=frame
    send(prev,frames-1)
    for packet in stream.encode():container.mux(packet)
    container.close()
    dest.with_suffix('.part.mp4').replace(dest)
    print('finished',ch,frames/FPS,'s',flush=True)
def join():
    DST.mkdir(parents=True,exist_ok=True)
    prefix=DST/'SRAM_DCIM_技术演进公开课'
    out=prefix.with_suffix('.mp4')
    frame=0; cues=[];marks=[]; chapters=[]; total=[]
    meta=[';FFMETADATA1','title=SRAM 数字存算一体 | 技术演进公开课','artist=DCIM 研究笔记','comment=普通话合成旁白 · 逐句中文字幕 · 资料截至 2026-12-10']
    guide=['# SRAM 数字存算一体技术演进公开课','','原始研究截至 2026 年 12 月 10 日。视频按技术问题分章，同一年可有多种并行路线。图中的缩小阵列、逐拍算例和波形用来解释原理。各技术的测量条件与证据范围请参看[研究报告](../../reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md)和[数值台账](../../research/evolution/ppa_comparisons.csv)。','','## 章节导航','']
    lists=[]
    for ch in range(1,9):
        b,n=timeline(ch);sc=scenes(ch)
        chapters.append(dict(ch=ch,title=CH[ch],start=frame/FPS,end=(frame+n)/FPS,scenes=len(sc),lines=len(b)))
        meta+=['[CHAPTER]','TIMEBASE=1/1000',f'START={round(frame/FPS*1000)}',f'END={round((frame+n)/FPS*1000)}',f'title={ch:02}  {CH[ch]}']
        guide.append(f'- {stamp(frame/FPS)[:8]}　{ch:02}　{CH[ch]}')
        marks.append(f'\n## {ch:02}　{CH[ch]}\n')
        lists.append(f"file 'c{ch}.mp4'\nduration {n/FPS:.9f}\n")
        for x in b:
            pos=(frame+x['start'])/FPS
            stop=(frame+x['end'])/FPS
            scene=sc[x['idx']]
            if x['step']==0:marks.extend([f"### {stamp(pos)[:8]}　{scene['title']}\n",scene['source']+'　|　'+scene['take']+'\n'])
            marks.append(x['line']+'\n')
            cues.append(f"{len(cues)+1}\n{stamp(pos)} --> {stamp(stop)}\n{x['line']}\n")
        frame+=n
    (TMP/'chapters.txt').write_text('\n'.join(meta)+'\n',encoding='utf8')
    (TMP/'concat.txt').write_text(''.join(lists),encoding='utf8')
    prefix.with_suffix('.srt').write_text('\n'.join(cues),encoding='utf-8-sig')
    (DST/'章节与讲义.md').write_text('\n'.join(guide+marks),encoding='utf8')
    with wave.open(str(TMP/'full.wav'),'wb') as w:
        w.setparams((1,2,SR,0,'NONE',''))
        for ch in range(1,9):
            with wave.open(str(TMP/f'c{ch}.wav'),'rb') as ww:w.writeframes(ww.readframes(ww.getnframes()))
    ff('-f','concat','-safe','0','-i',TMP/'concat.txt','-i',TMP/'full.wav','-i',TMP/'chapters.txt','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','144k','-af','highpass=f=65,alimiter=limit=0.91:level=false:latency=1','-metadata:s:a','language=zho','-movflags','+faststart',out)
    (DST/'chapters.json').write_text(json.dumps(chapters,ensure_ascii=False,indent=2),encoding='utf8')
    print('Complete',frame/FPS,'s',len(cues),'subtitles',out.stat().st_size,'bytes')
if __name__=='__main__':
    for v in sys.argv[1:]:
        if v=='join':join()
        else:render(int(v))
