"""Render current-hash evolution PDF contact sheets and selected high-resolution pages.

This records generated images, never an automatic claim that a person/agent viewed them.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'output/pdf/SRAM_DCIM_技术路线演进与PPA研究.pdf'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--high-pages',default='');args=parser.parse_args()
    digest=hashlib.sha256(PDF.read_bytes()).hexdigest()
    out=ROOT/'tmp/pdfs'/('evolution_final_'+digest[:8]);out.mkdir(parents=True,exist_ok=True)
    r=PdfReader(PDF)
    subprocess.run(['pdftoppm','-r','42','-png',str(PDF),str(out/'thumb')],check=True,capture_output=True)
    paths=sorted(out.glob('thumb-*.png'))
    assert len(paths)==len(r.pages)
    contacts=[]
    font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',16)
    for start in range(0,len(paths),24):
        subset=paths[start:start+24];sheet=Image.new('RGB',(4*302,6*448),'#dce3e2');draw=ImageDraw.Draw(sheet)
        for i,p in enumerate(subset):
            im=Image.open(p).convert('RGB');im.thumbnail((286,405))
            x=(i%4)*302+(302-im.width)//2;y=(i//4)*448+29
            sheet.paste(im,(x,y));draw.text(((i%4)*302+10,(i//4)*448+6),f'p{start+i+1}',fill='#1c2930',font=font)
        dest=out/f'contact-{len(contacts)+1:02}.png';sheet.save(dest);contacts.append(dest.relative_to(ROOT).as_posix())
    requested={int(x) for x in args.high_pages.split(',') if x.strip()}
    highs=[]
    for n in sorted(requested):
        if not 1<=n<=len(r.pages):raise ValueError(f'Page outside report: {n}')
        dest=out/f'high-{n:03}'
        subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-r','140','-png','-singlefile',str(PDF),str(dest)],check=True,capture_output=True)
        highs.append(dest.with_suffix('.png').relative_to(ROOT).as_posix())
    chapters=[{'title':x.title,'page':r.get_destination_page_number(x)+1} for x in r.outline if isinstance(x,dict)]
    meta=dict(pdf=PDF.relative_to(ROOT).as_posix(),sha256=digest,pages=len(r.pages),bytes=PDF.stat().st_size,
              rendered_thumbnail_pages=list(range(1,len(r.pages)+1)),contact_sheets=contacts,
              rendered_high_resolution_pages=sorted(requested),high_resolution_images=highs,
              actual_viewing_status='not_recorded_by_renderer',chapters=chapters)
    (out/'render_scope.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(meta,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
