"""Decode the finished film, verify every cue against its matching frame and voice."""
from build import *
from PIL import ImageDraw,ImageFont
def verify():
    film=next(DST.glob('*.mp4'))
    meta=json.loads(subprocess.check_output([tool('ffprobe'),'-v','error','-show_chapters','-show_streams','-print_format','json',str(film)]))
    vs,au=meta['streams'][:2]
    chapters=json.loads((DST/'chapters.json').read_text(encoding='utf8'))
    assert vs['codec_name']=='h264' and au['codec_name']=='aac' and (vs['width'],vs['height'])==(1920,1080)
    assert abs(float(vs['duration'])-float(au['duration']))<.05
    assert len(meta['chapters'])==len(chapters)==8
    cues=[]; frames=[]; samples=[];expected=0
    for ch,(chmeta,s) in enumerate(zip(meta['chapters'],chapters),1):
        assert s['title'] in chmeta['tags']['title'] and abs(s['start']-float(chmeta['start_time']))<.01
        blocks,n=timeline(ch)
        for j,b in enumerate(blocks):
            start=(expected+b['start'])/FPS;end=(expected+b['end'])/FPS
            cues.append(f"{len(cues)+1}\n{stamp(start)} --> {stamp(end)}\n{b['line']}")
            frames.append((start,TMP/f'qa{ch}'/f'{j+1:03}.jpg',ch,b['idx'],j==len(blocks)-1 or blocks[j+1]['idx']!=b['idx']))
            samples.append((start,end))
        expected+=n
    assert len(cues)==357 and film.with_suffix('.srt').read_text(encoding='utf-8-sig').strip()=='\n\n'.join(cues)
    assert abs(expected/FPS-float(vs['duration']))<.05
    print('Chapter timings and subtitles verified',flush=True)
    selected=[];cursor=0;diff=[];ld=0
    with av.open(str(film)) as inp:
        stream=inp.streams.video[0];stream.thread_type='AUTO';stream.codec_context.thread_count=3
        for i,fr in enumerate(inp.decode(video=0)):
            ld=fr.time
            if cursor>=len(frames):continue
            when,p,ch,k,save=frames[cursor]
            if ld<when-.004:continue
            assert abs(ld-when)<.004,(ld,when,p)
            im=fr.to_image().resize((768,432))
            d=np.abs(np.asarray(im,dtype='int16')-np.asarray(Image.open(p),dtype='int16'))
            diff.append(float(d[345:400].mean()))
            if save:selected.append((ch,k,im))
            cursor+=1
    print('Decoded',i+1,'frames. Matched',cursor,'cues. Largest mean caption difference',max(diff),flush=True)
    assert cursor==len(frames) and max(diff)<12
    f=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',20)
    for start in range(0,len(selected),12):
        sheet=Image.new('RGB',(3*500,4*308),BG_COLOR);dd=ImageDraw.Draw(sheet)
        for index,(ch,k,im) in enumerate(selected[start:start+12]):
            x=(index%3)*500;y=(index//3)*308
            sheet.paste(im.resize((492,277)),(x,y+26))
            dd.text((x+4,y+1),f'{ch:02} / {k+1:02}',font=f,fill='#56e6c7')
        sheet.save(TMP/f'film-{start//12}.jpg',quality=93)
    pcm=np.frombuffer(subprocess.check_output([tool('ffmpeg'),'-v','error','-i',str(film),'-map','0:a:0','-f','s16le','-ar','8000','-']),dtype='<i2').astype('float32')/32768
    rms=[20*math.log10(1e-10+np.mean(pcm[round(a*8000):round(b*8000)]**2)**.5) for a,b in samples]
    assert min(rms)>-40 and np.abs(pcm).max()<1
    result=dict(file=film.name,sha256=hashlib.sha256(film.read_bytes()).hexdigest(),bytes=film.stat().st_size,video=vs['codec_name'],audio=au['codec_name'],duration_s=float(vs['duration']),audio_duration_s=float(au['duration']),chapters=len(chapters),decoded_video_frames=i+1,matched_caption_frames=cursor,scenes=len(selected),min_cue_dbfs=min(rms),max_cue_dbfs=max(rms),peak=float(np.abs(pcm).max()),max_mean_subtitle_pixel_error=max(diff))
    print(json.dumps(result,ensure_ascii=False))
    (TMP/'video_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
BG_COLOR='#132034'
if __name__=='__main__':verify()
