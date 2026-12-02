"""Inspect openly indexed locations for selected, already verified DOI records."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import json

ROOT = Path(__file__).resolve().parents[1]
IDS = {'10067260','10477933','10529048','11543489','10631459','11016687','11577503','11475654'}

def probe(p):
    url = 'https://api.openalex.org/works/https://doi.org/' + p['doi']
    record = {'ieee_id':p['ieee_id'],'doi':p['doi'],'api_url':url}
    try:
        data = json.load(urlopen(Request(url,headers={'User-Agent':'CIM-Literature-Review/1.0'}),timeout=25))
        record.update(open_access=data.get('open_access'),best_oa_location=data.get('best_oa_location'),locations=data.get('locations'),primary_location=data.get('primary_location'))
    except Exception as exc:
        record['error'] = f'{type(exc).__name__}: {exc}'
    return record

if __name__ == '__main__':
    data = json.loads((ROOT/'reports/文献总台账.json').read_text(encoding='utf-8'))
    papers = [p for p in data['papers'] if p['ieee_id'] in IDS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        out = list(pool.map(probe,papers))
    (ROOT/'research/round2_floating_oa_locations.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    for p in out:
        print(json.dumps({'id':p['ieee_id'],'oa':p.get('open_access'),'best':p.get('best_oa_location'),'error':p.get('error'),'locations':p.get('locations')},ensure_ascii=False))
