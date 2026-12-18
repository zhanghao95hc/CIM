"""Add source notes outside the chart ranges in Artifact Tool's embedded workbooks."""
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
from io import BytesIO
import json, re, sys
def edit(buf,fn):
    out=BytesIO()
    with ZipFile(BytesIO(buf)) as src, ZipFile(out,"w",compression=ZIP_DEFLATED) as target:
        for f in src.namelist():
            target.writestr(f,fn(f,src.read(f)))
    return out.getvalue()
def inline(coord,text):
    return f'<x:c r="{coord}" t="inlineStr"><x:is><x:t>{escape(text)}</x:t></x:is></x:c>'
def annotate(f,data):
    m=re.search(r'/embeddings/package(\d*)\.xlsx$',f)
    if not m:
        return data
    note=notes[int(m.group(1) or '1')-1]
    def change(k,x):
        if k=='xl/styles.xml':
            return x.replace(b'<x:font />',b'<x:font><x:sz val="11"/><x:name val="Microsoft YaHei"/></x:font>')
        if k!='xl/worksheets/sheet1.xml': return x
        s=x.decode()
        n=max(map(int,re.findall(r'<x:row r="(\d+)"',s)))+2
        s=s.replace('<x:sheetData>', '<x:cols><x:col min="1" max="4" width="30" customWidth="1"/></x:cols><x:sheetData>')
        s=s.replace('<x:row r="1">','<x:row r="1">'+inline('A1','比较项'))
        s=s.replace('</x:sheetData>',f'<x:row r="{n}">'+inline('A'+str(n),'Source: '+note)+'</x:row></x:sheetData>')
        return s.encode()
    return edit(data,change)
folder=Path(sys.argv[1])
notes=list(json.loads((folder/'sources.json').read_text(encoding='utf8')).values())
(folder/'candidate.pptx').write_bytes(edit((folder/'raw.pptx').read_bytes(),annotate))
