"""Cross-check the offline reader, native slide content and slideshow links."""
from pathlib import Path
import json
import re
from itertools import combinations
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
assert len({n["diagram"]["headline"] for n in nodes}) == 34
assert "function comparisonView(" in html and "/*DIAGRAMS*/" not in html


def check_replays():
    """Check the shipped offline snapshots, including two different finish times."""
    assert "const replay=" in html and "requestAnimationFrame(animate)" in html
    examples = {n["id"]: n["replay"] for n in nodes}
    assert len(examples) == 34 and sum(t["count"] for t in examples.values()) == 110
    for n in nodes:
        trace = n["replay"]
        assert trace["unit"] in ("拍", "步") and trace["sample"]
        assert len(trace["sides"]) == 2 and trace["count"] == max(map(len,trace["sides"]))
        for side, diagram in zip(trace["sides"], n["diagram"]["panels"]):
            seen = set()
            for i, frame in enumerate(side):
                active = set(frame["active"])
                assert frame["value"] and frame["note"] and active
                assert active <= set(range(len(diagram["nodes"])))
                seen.update(active)
                assert seen == set(frame["seen"]) and set(map(int,frame["labels"])) <= seen
                for wire in frame["wires"]:
                    a,b = diagram["edges"][wire]
                    assert a in seen and b in active
                if diagram["kind"] == "时序":
                    cols = len({b["x"] for b in diagram["nodes"]})
                    assert all(k % cols == i+1 for k in active)
    serial, booth = examples["E05_RECIM_BOOTH"]["sides"]
    assert [f["labels"]["8"] for f in serial] == ["累加/3", "累加/9", "累加/21", "累加/21"]
    assert [f["labels"]["4"] for f in booth] == ["累加/−3", "累加/21"]
    assert [len(s) for s in examples["recent-11456066"]["sides"]] == [4,2]
    assert all("(7, 7)" in s[-1]["value"] for s in examples["recent-11456066"]["sides"])
    print("PASS: 34 offline animations and 110 synchronized stops")


check_replays()


def check_figure(slide, n, visible):
    """Check labels, geometry and attached arrow endpoints against the embedded HTML data."""
    g = n["diagram"]
    assert g["headline"] in visible and g["takeaway"] in visible and len(g["panels"]) == 2
    shapes = {s.find(".//{*}cNvPr").get("name"): s for s in slide.findall(".//{*}sp")}
    pairs = []
    for side, panel in zip("AB", g["panels"]):
        assert panel["title"] in visible and panel["caption"] in visible
        block_ids = []
        for k, b in enumerate(panel["nodes"]):
            shape = shapes[f"对照 {side} · {k} · {b['lines'][0]}"]
            assert "".join(t.text or "" for t in shape.findall(".//a:t", NS)) == "".join(b["lines"])
            block_ids.append(shape.find(".//{*}cNvPr").get("id"))
            assert 0 <= b["x"] < b["x"] + b["w"] <= 550 and 0 <= b["y"] < b["y"] + b["h"] <= 278
            loc = shape.find(".//a:xfrm/a:off", NS)
            size = shape.find(".//a:xfrm/a:ext", NS)
            expected = (b["x"] + (56 if side == "A" else 674), b["y"] + 202, b["w"], b["h"])
            actual = (loc.get("x"), loc.get("y"), size.get("cx"), size.get("cy"))
            assert all(abs(int(v)/9525-u) < 0.1 for u, v in zip(expected, actual)), (n["name"], b)
        for a, b in combinations(panel["nodes"], 2):
            assert (a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"] or
                    a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"]), (n["name"], a, b)
        assert panel["edges"]
        for a, b in panel["edges"]:
            assert panel["nodes"][a]["x"] < panel["nodes"][b]["x"]
            pairs.append((block_ids[a], block_ids[b]))
    actual_pairs = []
    for arrow in slide.findall(".//{*}cxnSp"):
        assert arrow.find(".//a:tailEnd", NS).get("type") == "triangle"
        actual_pairs.append(tuple(arrow.find(f".//a:{end}Cxn", NS).get("id") for end in ("st","end")))
    assert sorted(actual_pairs) == sorted(pairs), n["name"]
    return len(pairs)


with ZipFile(OUT / "SRAM_DCIM_演进与PPA.pptx") as deck:
    assert deck.testzip() is None
    assert len([x for x in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", x)]) == 88
    assert len([x for x in deck.namelist() if x.endswith(".xlsx")]) == 10
    nav, tables, arrows = {}, 0, 0
    for i in range(1, 89):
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
        n = nodes[(i-21)//2]
        lesson = n["lesson"]
        visible = "".join(x.text or "" for x in slide.findall(".//a:t", NS))
        back = 4 if i <= 30 else 3
        assert n["url"] in "".join(notes.itertext())
        assert n["name"] in visible
        assert nav[i]["返回早期探索" if back == 4 else "返回技术路线"] == back
        if i % 2 == 0:
            assert nav[i]["返回原理与算例"] == i-1
            arrows += check_figure(slide, n, visible)
            continue
        assert nav[i]["查看前后对照图"] == i+1
        for phrase in [n["name"],n["h"],lesson["question"].rstrip("。"),lesson["caption"],lesson["reading"]]:
            assert phrase in visible, (i,phrase)
        for row in lesson["steps"] + lesson["table"]:
            assert all(cell in visible for cell in row), (i,row)
    assert tables == 44
    assert sorted(nav[3].values()) == list(range(31,88,2))
    assert sorted(nav[4].values()) == list(range(21,30,2))
    assert nav[3]["Booth"] == 37 and nav[3]["S2D-CIM"] == 55
    assert sum(map(len,nav.values())) == 170
    print(f"PASS: 34 lessons, 34 comparisons, {arrows} native arrows, 88 slides, 44 tables, 10 workbooks, 170 links")
