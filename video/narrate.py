"""Synthesize one utterance per cue. Cache by pronunciation for accurate re-edits."""
from pathlib import Path
import json, os, wave, hashlib, time, sys, re
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'tmp/course'
DIR=ROOT/'video/lesson'
DST=ROOT/'output/video'
MODEL=Path(os.environ.get('MELO_DIR',TMP/'vits-melo-tts-zh_en'))
SPEED=.97
def reading(line):
    return (line.replace('〇','零').replace('一九九二年','一九、九二年').replace('一九、九二年','一九九二年')
        .replace('行数','杭数').replace('一行','一杭').replace('每行','每杭').replace('行和列','杭和列')
        .replace('位线','位线').replace('并行','并行').replace('两行','两杭').replace('八行','八杭')
        .replace('重载权重','重新装载权重').replace('按行','按杭').replace('行选','杭选').replace('多行','多杭')
        .replace('跨行','跨杭').replace('换行','换杭').replace('行读','杭读').replace('行写','杭写').replace('同行','同杭')
        .replace('逐行','逐杭').replace('字长','字长').replace('占比','占比'))
def cached(line):
    return TMP/'speech'/(hashlib.sha1((str(SPEED)+'v1'+reading(line)).encode()).hexdigest()[:16]+'.wav')
def engine():
    import sherpa_onnx as s
    v=s.OfflineTtsVitsModelConfig(model=str(MODEL/'model.onnx'),tokens=str(MODEL/'tokens.txt'),lexicon=str(MODEL/'lexicon.txt'),dict_dir=str(MODEL/'dict'),noise_scale=.53,noise_scale_w=.55)
    config=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=v,num_threads=4),rule_fsts=str(MODEL/'new_heteronym.fst'))
    return s.OfflineTts(config)
def synth(tts,line):
    path=cached(line)
    if path.exists(): return
    audio=tts.generate(reading(line),sid=0,speed=SPEED)
    a=np.array(audio.samples,dtype=np.float32)
    sr=audio.sample_rate
    voiced=np.where(np.abs(a)>.005)[0]
    if not len(voiced):raise ValueError(line)
    a=a[max(0,voiced[0]-int(.095*sr)):voiced[-1]+int(.145*sr)]
    a-=a.mean()
    a*=min(.84/np.max(np.abs(a)),.105/np.sqrt(np.mean(a*a)))
    f=np.linspace(0,1,int(sr*.006))
    a[:len(f)]*=f
    a[-len(f):]*=f[::-1]
    if len(a)<sr or len(a)>sr*17: raise ValueError((line,len(a)/sr))
    path.parent.mkdir(exist_ok=True,parents=True)
    with wave.open(str(path.with_suffix('.part')),'wb') as w:
        w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes())
    path.with_suffix('.part').replace(path)
    print(path.name,round(len(a)/sr,2),line,flush=True)
def main():
    tts=engine()
    for p in sorted(DIR.glob('*.json')):
        if sys.argv[1:] and p.stem[:2] not in sys.argv[1:] and 'demo' not in sys.argv:continue
        for sc in json.loads(p.read_text(encoding='utf8')):
            for line in sc['lines']:synth(tts,line)
            if 'demo' in sys.argv:return
if __name__=='__main__':main()
