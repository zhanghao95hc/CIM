"""Cross-check the offline reader, native slide content and slideshow links."""
from pathlib import Path
import json
import re
from zipfile import ZipFile
from xml.etree import ElementTree as XML

OUT = Path(__file__).resolve().parents[2] / "reports/evolution/atlas"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
html = (OUT / "SRAM_DCIM_交互路线图.html").read_text(encoding="utf-8")
data = json.loads(html.split('<script id="data" type="application/json">')[1].split('</script>')[0])
nodes = data["nodes"][:34]
assert len(data["rows"]) == 203
assert sum("pct" in row for row in data["rows"]) == 126
assert len({n["lesson"]["caption"] for n in nodes}) == 34
with ZipFile(OUT / "SRAM_DCIM_演进与PPA.pptx") as deck:
    assert deck.testzip() is None
    assert len([x for x in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", x)]) == 54
    assert len([x for x in deck.namelist() if x.endswith(".xlsx")]) == 10
    nav, tables = {}, 0
    for i in range(1, 55):
        slide = XML.fromstring(deck.read(f"ppt/slides/slide{i}.xml"))
        links = XML.fromstring(deck.read(f"ppt/slides/_rels/slide{i}.xml.rels"))
        notes = XML.fromstring(deck.read(f"ppt/notesSlides/notesSlide{i}.xml"))
        assert {"Notes", "Sources"}.issubset({x.text for x in notes.findall(".//a:t", NS)})
        targets = {r.get("Id"): r.get("Target") for r in links if r.get("Type")==REL+"/slide"}
        nav[i] = {}
        for run in slide.findall(".//a:r", NS):
            jump = run.find("./a:rPr/a:hlinkClick", NS)
            if jump is not None and jump.get("action") == "ppaction://hlinksldjump":
                target = targets[jump.get("{"+REL+"}id")]
                nav[i][run.findtext("a:t", namespaces=NS)] = int(re.fullmatch(r"slide(\d+)\.xml",target)[1])
        tables += len(slide.findall(".//a:tbl", NS))
        if i <= 20:
            continue
        n = nodes[i-21]
        lesson = n["lesson"]
        visible = "".join(x.text or "" for x in slide.findall(".//a:t", NS))
        for phrase in [n["name"],n["h"],lesson["question"].rstrip("。"),lesson["caption"],lesson["reading"]]:
            assert phrase in visible, (i,phrase)
        for row in lesson["steps"] + lesson["table"]:
            assert all(cell in visible for cell in row), (i,row)
        assert n["url"] in "".join(notes.itertext())
        assert list(nav[i].values()) == ([4] if i < 26 else [3]), (i,nav[i])
    assert tables == 44
    assert sorted(nav[3].values()) == list(range(26,55))
    assert sorted(nav[4].values()) == list(range(21,26))
    assert nav[3]["Booth"] == 29 and nav[3]["S2D-CIM"] == 38
    print("PASS: 34 lessons, 54 slides, 44 tables, 10 chart workbooks and 68 internal links")
