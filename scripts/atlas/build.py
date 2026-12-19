"""Build the offline reader and the shared slide dataset with Python 3.10+."""
from pathlib import Path
import csv, json, math, hashlib
from diagrams import DIAGRAMS
from playback import build_traces
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "reports/evolution/atlas"
TMP = ROOT / "tmp/atlas"
SRC = ROOT / "research/evolution"
read = lambda path: path.read_text(encoding="utf-8-sig")
def dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
def lessons_by_id():
    """Key lessons by source ID so a changed node order cannot mislabel an example."""
    lessons = {}
    for block in read(HERE / 'lessons.txt').strip().split('\n\n'):
        key, question, *lines = block.splitlines()
        assert key.startswith('# ') and len(lines)==9, key
        uid=key[2:]
        steps=[s.split('|') for s in lines[:3]]
        table=[s.split('|') for s in lines[4:8]]
        assert uid not in lessons and all(len(s)==2 and all(s) for s in steps), uid
        assert all(len(row)==3 and all(row) for row in table), uid
        lessons[uid]=dict(question=question,steps=steps,caption=lines[3],table=table,reading=lines[-1])
    return lessons
def main():
    OUT.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True, parents=True)
    source = json.loads(read(SRC / "evolution_evidence.json"))
    pdf = OUT.parent / "SRAM_DCIM_技术路线演进与PPA研究.pdf"
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == 'c3755490601843631893e873fcdf4a101c8f8b601a409c18eb4e882d1a4b82ed', "Review page references"
    with open(SRC / 'ppa_comparisons.csv',encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    fields = 'metric baseline before after value unit pct ratio reported_ratio reported_percentage scope conditions evidencekind source_locator'.split()
    records = [{k:r[k] for k in fields if r[k]} for r in rows]
    assert len(rows)==203 and sum('pct' in r for r in records)==126
    for r in records:
        if 'pct' in r:
            assert math.isclose(float(r['pct']),100*(float(r['after'])/float(r['before'])-1),abs_tol=1e-5)
    core = [s.split('|') for s in read(HERE / 'nodes.txt').splitlines() if s and not s.startswith('#')]
    assert len(core)==len(source['milestones'])==34
    boundary = ['模拟电压域的 SAD 计算','可重构 SRAM，未核全文','布尔感测的边界案例','位线电压承担求和','Neural Cache，未核全文','Duality Cache，未核全文','SLICE 预印本，算术口径待核']
    lessons=lessons_by_id()
    assert set(lessons) == set(DIAGRAMS), "One comparison per lesson"
    pairs={}
    for line in read(HERE / 'comparisons.txt').splitlines():
        uid,base,variant,context=line.split('|')
        assert uid not in pairs
        pairs[uid]=dict(base=base,variant=variant,context=context)
    nodes=[]
    for i,t in enumerate(source['milestones']+source['boundary_and_unverified']):
        a=t['_integration']
        key=a['node_id']
        url=a['source_url'] or ''
        n=dict(id=key,year=int(t['year']),url=url,title=a['title'],rows=[j for j,r in enumerate(rows) if r['node']==key])
        if i < len(core):
            uid,name,kpi,page,main_id,why,h,how,cost=core[i]
            assert uid==key and (main_id=='-' or int(main_id) in n['rows'])
            n.update(name=name,kpi=kpi,page=int(page),pick=-1 if main_id=='-' else int(main_id),kind=why,h=h,how=how,cost=cost,
                     lesson=lessons.pop(uid), diagram=DIAGRAMS[uid])
            if n['pick']>=0:
                n['comparison']=pairs.pop(uid)
        else:
            n.update(name=boundary[i-34])
        nodes.append(n)
    assert not lessons and not pairs and len(nodes)==41 and sum(len(n['rows']) for n in nodes)==203
    # The 11 positions allow same-year work to sit side by side.
    tracks=[
        ['早期探索','#B8CBDE',list(range(5))],
        ['乘法与归约','#5BE1CC',[5,8,9,14,None,None,None,None,None,None,26]],
        ['存储与读写','#80BAFF',[None,6,7,12,None,16,None,24,None,28,30]],
        ['复用与调度','#FFBE75',[None,None,None,None,15,17,None,21,25,29,None]],
        ['数值与精度','#CEABFF',[None,None,None,11,None,18,20,22,23,27,32]],
        ['时序与容错','#FF93A7',[None,None,10,None,13,None,19,None,None,31,33]]]
    for i,(name,color,indices) in enumerate(tracks):
        for j,k in enumerate(indices):
            if k is None: continue
            assert 'track' not in nodes[k]
            nodes[k]['track']=i
            if i: assert nodes[k]['year']==2021+(j+1)//2
    assert all('track' in n for n in nodes[:34])
    payload=dump(dict(nodes=nodes,rows=records,tracks=tracks))
    (TMP/'data.json').write_text(payload,encoding='utf8')
    # Traces belong to the interactive reader only. Keep the native slides' input stable.
    traces = build_traces()
    for n in nodes[:34]:
        n["replay"] = traces[n["id"]]
    payload = dump(dict(nodes=nodes,rows=records,tracks=tracks))
    app = read(HERE/'reader.js').replace('/*DIAGRAMS*/', read(HERE/'diagrams.js') + '\n' + read(HERE/'playback.js'))
    html=read(HERE/'reader.html').replace('/*ATLAS_DATA*/',payload).replace('/*STYLE*/',read(HERE/'style.css')).replace('/*APP*/',app)
    (OUT/'SRAM_DCIM_交互路线图.html').write_text(html,encoding='utf8',newline='\n')
    print("34 stops, 7 context entries, 203 records, 126 recalculated comparisons")
if __name__=='__main__':
    main()
