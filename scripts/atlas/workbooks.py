"""Set Chinese line breaks, add slide links and annotate chart workbooks."""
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
    # PowerPoint's internal hyperlinks require both a run action and a slide relationship.
    part=re.fullmatch(r'ppt/slides/(_rels/)?slide(\d+)\.xml(?:\.rels)?', f)
    if part and part[2] in links:
        xml=data.decode('utf8')
        if not part[1] and int(part[2]) >= 21:
            # The generated body runs inherit an English locale. Set East Asian
            # line breaking on the lesson text so punctuation stays with its clause.
            xml=re.sub(r'<a:rPr(?=[ />])(?![^>]*\blang=)', '<a:rPr lang="zh-CN"',xml)
            xml=re.sub(r'<a:pPr(?=[ />])(?![^>]*(?:eaLnBrk|hangingPunct)=)',
                       '<a:pPr eaLnBrk="1" hangingPunct="0"',xml)
            xml=re.sub(r'(<a:p(?: [^>]*)?>)<a:r><a:t>',
                       r'\1<a:pPr eaLnBrk="1" hangingPunct="0"/><a:r><a:rPr lang="zh-CN"/><a:t>',xml)
        for i,(label,dest) in enumerate(links[part[2]].items()):
            rel='atlasJump'+str(i)
            if part[1]:
                add=f'<Relationship Type="{office}/slide" Target="slide{dest}.xml" Id="{rel}"/>'
                xml=xml.replace('</Relationships>',add+'</Relationships>')
            else:
                target='</a:rPr><a:t>'+escape(label)+'</a:t>'
                assert xml.count(target)==1, (f,label,xml.count(target))
                action=f'<a:hlinkClick xmlns:r="{office}" r:id="{rel}" action="ppaction://hlinksldjump"/>'
                xml=xml.replace(target,action+target)
        return xml.encode()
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
office='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
links=json.loads((folder/'links.json').read_text(encoding='utf8'))
notes=list(json.loads((folder/'sources.json').read_text(encoding='utf8')).values())
(folder/'candidate.pptx').write_bytes(edit((folder/'raw.pptx').read_bytes(),annotate))
