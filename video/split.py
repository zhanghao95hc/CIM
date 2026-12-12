"""Offer portable chapter files by copying the independently rendered video streams."""
from build import *
def export():
    target=DST/'分章视频';target.mkdir(exist_ok=True)
    chapters=json.loads((DST/'chapters.json').read_text(encoding='utf8'))
    report=[]
    for ch in chapters:
        i=ch['ch'];name=f"{i:02} {ch['title']}"
        out=target/(name+'.mp4')
        ff('-i',TMP/f'c{i}.mp4','-i',TMP/f'c{i}.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','144k','-af','highpass=f=65,alimiter=limit=0.91:level=false:latency=1','-metadata','title='+name,'-metadata:s:a','language=zho','-movflags','+faststart',out)
        stats=json.loads(subprocess.check_output([tool('ffprobe'),'-v','error','-show_streams','-of','json',str(out)]))
        v,a=stats['streams']
        assert v['codec_name']=='h264' and a['codec_name']=='aac' and (v['width'],v['height'])==(1920,1080)
        assert abs(float(v['duration'])-float(a['duration']))<.05 and abs(ch['end']-ch['start']-float(v['duration']))<.05
        report.append([name,float(v['duration']),out.stat().st_size])
        print(name,v['duration'],flush=True)
    (TMP/'split_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':export()
