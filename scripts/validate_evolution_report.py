"""Read-only validation of the assembled evolution report and its evidence.

Only research/evolution/evolution_report_validation.json is written. This is
structural/provenance validation, not automatic visual approval or RTL replication.
Missing or stale manual review is pending until --require-review is requested.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

from PIL import Image
from pypdf import PdfReader
from pypdf.generic import ContentStream

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/evolution"
SOURCE = ROOT / "reports/evolution/SRAM_DCIM_技术路线演进与PPA研究.md"
PDF = ROOT / "output/pdf/SRAM_DCIM_技术路线演进与PPA研究.pdf"
TRACKED = SOURCE.with_suffix(".pdf")
OUTPUT = BASE / "evolution_report_validation.json"


def sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def canonical_sha(path):
    text = Path(path).read_bytes().decode("utf-8")
    return hashlib.sha256(text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")).hexdigest()


def number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value if math.isfinite(value) else None
    if isinstance(value, str) and re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?", value.strip(), re.I):
        value = float(value)
        return value if math.isfinite(value) else None
    return None


def norm(text):
    text = unicodedata.normalize("NFKC", str(text))
    text = re.sub(r"[‐‑‒–—−]", "-", text)
    return re.sub(r"\s+", "", text)


def obj(value):
    return value.get_object() if hasattr(value, "get_object") else value


class Validator:
    def __init__(self):
        self.issues = []
        self.pending = []
        self.checks = {}
        self.files = {}

    def check(self, condition, code, message, **details):
        if not condition:
            self.issues.append(dict(code=code, message=message, **details))
        return bool(condition)

    def local(self, relative):
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT.resolve()):
            raise ValueError(f"Reference outside checkout: {relative}")
        return path

    def load(self, path):
        path = Path(path)
        self.check(path.is_file(), "missing_file", "Required file is missing.", path=str(path))
        if not path.is_file():
            return {}
        self.files[path.relative_to(ROOT).as_posix()] = sha(path)
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError) as exc:
            self.check(False, "invalid_json", str(exc), path=str(path))
            return {}

    def input_hashes(self, document, owner):
        entries = document.get("input_manifest", [])
        self.check(len(entries) == 4, "input_manifest_count", "Expected four evidence inputs.", owner=owner)
        for entry in entries:
            path = self.local(entry["path"])
            self.check(path.is_file() and sha(path) == entry["sha256"],
                       "input_snapshot_stale", "Input JSON changed after evidence integration.",
                       owner=owner, path=entry["path"])

    def evidence(self, expected_pairs):
        evidence = self.load(BASE / "evolution_evidence.json")
        manifest = self.load(BASE / "evolution_source_manifest.json")
        calculation_validation = self.load(BASE / "evidence_validation.json")
        build = self.load(BASE / "evolution_report_build.json")
        for name, data in (("evidence", evidence), ("source_manifest", manifest),
                           ("evidence_validation", calculation_validation)):
            self.check(data.get("input_set_complete") is True, "incomplete_input_set", "Evidence input set is incomplete.", owner=name)
            self.input_hashes(data, name)
        self.check(calculation_validation.get("status") == "pass"
                   and not calculation_validation.get("issues"), "evidence_check_failed",
                   "Independent evidence builder did not pass cleanly.")
        ev_path = BASE / "evolution_evidence.json"
        self.check(ev_path.is_file() and sha(ev_path) == build.get("evidence_sha256"),
                   "report_evidence_stale", "Assembled report is bound to another evidence JSON.")
        components = build.get("source_components", [])
        self.check(len(components) == 5, "component_count", "Expected five research modules.")
        for component in components:
            path = self.local(component["path"])
            scope = component.get("sha256_scope")
            self.check(scope == "utf8_lf", "component_hash_scope", "Component hash must declare canonical UTF8 LF.", path=component["path"])
            self.check(path.is_file() and canonical_sha(path) == component["sha256"],
                       "component_changed", "Research module changed after assembly.", path=component["path"])
        self.checks["source_components"] = components

        verified = []
        for entry in manifest.get("local_pdfs", []):
            path = self.local(entry["path"])
            if not self.check(path.is_file(), "missing_source_pdf", "Cited original PDF is missing.", path=entry["path"]):
                continue
            try:
                actual_sha = sha(path)
                pages = len(PdfReader(path).pages)
                with path.open("rb") as handle:
                    header = handle.read(8).startswith(b"%PDF-")
                self.check(header and pages > 0, "bad_source_pdf", "Invalid original PDF.", path=entry["path"])
                self.check(actual_sha == entry.get("sha256"), "source_sha_changed", "Original PDF bytes changed.", path=entry["path"])
                self.check(all(x == actual_sha for x in entry.get("expected_sha256_values", [])),
                           "source_declared_sha_changed", "Declared source identity differs.", path=entry["path"])
                self.check(pages == entry.get("pages") and path.stat().st_size == entry.get("bytes"),
                           "source_size_changed", "Source page/byte count changed.", path=entry["path"])
                verified.append(dict(path=entry["path"], sha256=actual_sha, pages=pages, bytes=path.stat().st_size))
            except Exception as exc:
                self.check(False, "source_pdf_unreadable", str(exc), path=entry["path"])
        self.checks["source_pdfs"] = verified
        self.checks["source_pdf_count"] = len(verified)
        self.checks["primary_web_source_count"] = len(manifest.get("primary_web_sources", []))
        for entry in manifest.get("primary_web_sources", []):
            parts = urlsplit(entry.get("url", ""))
            self.check(parts.scheme in {"http", "https"} and bool(parts.hostname)
                       and entry.get("syntax_valid") is True, "source_url_invalid",
                       "Source URL is not syntactically valid.", url=entry.get("url"))

        pairs = []
        records = {}
        nodes = evidence.get("milestones", []) + evidence.get("boundary_and_unverified", [])
        for node in nodes:
            integration = node.get("_integration", {})
            ident = integration.get("node_id")
            for record in integration.get("comparison_records", []):
                original, computed = record["original"], record["computed"]
                key = (ident, record["source_record"])
                records[key] = record
                before, after = number(original.get("before")), number(original.get("after"))
                if before is None or after is None or before == 0:
                    self.check(computed.get("ratio") is None, "invented_ratio",
                               "No independent ratio is allowed without a numeric pair.", node=ident, record=key[1])
                    continue
                ratio, pct = after / before, (after / before - 1) * 100
                valid = (computed.get("status") == "independently_recalculated"
                         and math.isclose(computed.get("ratio", math.inf), ratio, rel_tol=1e-10, abs_tol=1e-10)
                         and math.isclose(computed.get("pct", math.inf), pct, rel_tol=1e-10, abs_tol=1e-8))
                self.check(valid, "ratio_recalculation_failed", "Stored calculation differs from an independent recomputation.", node=ident, record=key[1])
                inverse = computed.get("reciprocal_derived")
                if ratio and inverse:
                    self.check(math.isclose(inverse["ratio"], 1/ratio, rel_tol=1e-10)
                               and math.isclose(inverse["pct"], (1/ratio-1)*100, rel_tol=1e-10, abs_tol=1e-8),
                               "reciprocal_failed", "Stored reciprocal is incorrect.", node=ident, record=key[1])
                pairs.append(dict(node=ident, source_record=key[1], ratio=ratio, pct=pct))
        self.check(len(pairs) == expected_pairs, "numeric_pair_count", "Unexpected number of numeric pairs.", actual=len(pairs), expected=expected_pairs)
        for name, counts in (("evidence", evidence.get("counting", {})),
                              ("report_build", build.get("counts", {})),
                              ("evidence_validation", calculation_validation.get("checks", {}))):
            self.check(counts.get("independently_recalculated_numeric_pairs") == len(pairs),
                       "numeric_count_snapshot", "Reported numeric-pair count is stale.", owner=name)
        self.checks["independent_numeric_pair_count"] = len(pairs)
        self.checks["recalculated_pairs"] = pairs

        csv_path = BASE / "ppa_comparisons.csv"
        payload = csv_path.read_bytes()
        self.check(payload.startswith(b"\xef\xbb\xbf") and b"\r" not in payload,
                   "csv_encoding", "CSV must use UTF8 BOM and LF only.")
        rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
        self.check(len(rows) == len(records), "csv_record_count", "CSV and evidence records disagree.")
        seen = set()
        for row in rows:
            key = (row.get("node"), row.get("source_record"))
            self.check(key in records and key not in seen, "csv_record_identity", "CSV record missing or repeated.", key=key)
            seen.add(key)
            if key not in records:
                continue
            calc = records[key]["computed"]
            if calc.get("ratio") is not None:
                self.check(number(row.get("ratio")) is not None and number(row.get("pct")) is not None
                           and math.isclose(float(row["ratio"]), calc["ratio"], rel_tol=1e-10, abs_tol=1e-10)
                           and math.isclose(float(row["pct"]), calc["pct"], rel_tol=1e-10, abs_tol=1e-8),
                           "csv_numeric_value", "CSV numeric value differs from JSON.", key=key)
        self.checks["csv_records"] = len(rows)
        return build

    def markdown(self, build):
        text = SOURCE.read_text(encoding="utf-8")
        plain = re.sub(r"```.*?```", "", text, flags=re.S)
        self.check(not re.search(r"\\[\[\]()]", plain), "raw_latex", "Unrendered LaTeX delimiter remains.")
        image_paths = []
        local_links = 0
        for is_image, label, target in re.findall(r"(!?)\[([^\]]*)\]\(([^)]+)\)", plain):
            target = target.strip("<>")
            if target.startswith(("http://", "https://", "#")):
                continue
            relative = target.split("#", 1)[0]
            path = (SOURCE.parent / relative).resolve()
            self.check(path.is_relative_to(ROOT), "outside_local_link", "Markdown link leaves checkout.", target=target)
            self.check(path.is_file(), "broken_local_link", "Markdown local file is missing.", target=target)
            local_links += 1
            if is_image:
                image_paths.append(path)
                if path.suffix == ".svg" and path.is_file():
                    try:
                        ET.parse(path)
                    except ET.ParseError as exc:
                        self.check(False, "bad_svg", str(exc), target=target)
                    png = ROOT / "output/evolution/figures" / (path.stem + ".png")
                    self.check(png.is_file(), "missing_figure_png", "Rendered report figure is absent.", path=str(png))
        self.check(len(image_paths) == 3 and len(set(image_paths)) == 3,
                   "figure_count", "Expected three distinct original figures.")
        figure_review = self.load(BASE / "evolution_figures_visual_review.json")
        self.check(figure_review.get("status") == "passed" and not figure_review.get("blocking_issues"),
                   "figure_review_not_passed", "Figure review is missing or not passed.")
        for entry in figure_review.get("reviewed_figures", []):
            path = self.local(entry["png"])
            self.check(path.is_file() and sha(path) == entry.get("sha256")
                       and entry.get("actually_viewed") is True,
                       "figure_review_stale", "Figure bytes or actual-view flag differ from review.", path=entry["png"])
            if path.is_file():
                with Image.open(path) as im:
                    self.check(list(im.size) == entry.get("dimensions"), "figure_size_changed", "Figure dimensions changed.", path=entry["png"])
        self.checks.update(markdown_canonical_sha256=canonical_sha(SOURCE),
                           markdown_local_links=local_links, original_figures=len(image_paths))
        headings = [line[2:].strip() for line in plain.splitlines() if line.startswith("# ")][1:]
        self.check(len(headings) == 8, "expected_chapter_count", "Expected eight navigable chapter titles.", titles=headings)
        return headings

    @staticmethod
    def font_embedded(font):
        descriptor = obj(font.get("/FontDescriptor"))
        if descriptor and any(descriptor.get(k) for k in ("/FontFile", "/FontFile2", "/FontFile3")):
            return True
        descendants = obj(font.get("/DescendantFonts", []))
        return any(Validator.font_embedded(obj(child)) for child in descendants)

    def pdf(self, headings):
        metadata = self.load(BASE / "evolution_pdf_build.json")
        self.check(PDF.is_file() and TRACKED.is_file(), "report_pdf_missing", "Output or tracked PDF missing.")
        if not PDF.is_file():
            return None
        digest = sha(PDF)
        self.check(TRACKED.is_file() and sha(TRACKED) == digest, "tracked_pdf_differs", "Output and tracked PDF bytes differ.")
        self.check(digest == metadata.get("sha256") and PDF.stat().st_size == metadata.get("bytes"),
                   "pdf_build_stale", "PDF build metadata refers to different bytes.")
        reader = PdfReader(PDF)
        self.check(len(reader.pages) == metadata.get("pages"), "report_page_count", "PDF page count differs from build metadata.")
        texts = [page.extract_text() or "" for page in reader.pages]
        used_fonts = {}
        resources_fonts = {}
        internal_links = []
        page_ids = {(page.indirect_reference.idnum, page.indirect_reference.generation): i
                    for i, page in enumerate(reader.pages)}

        def destination_page(destination):
            destination = obj(destination)
            if isinstance(destination, str):
                known = reader.named_destinations.get(destination)
                return reader.get_destination_page_number(known) if known else None
            if isinstance(destination, dict):
                destination = destination.get("/D", destination.get("/Page"))
            target = destination[0] if isinstance(destination, list) and destination else destination
            if hasattr(target, "idnum"):
                return page_ids.get((target.idnum, target.generation))
            return None

        def font_key(font):
            ref = getattr(font, "indirect_reference", None)
            return f"{font.get('/BaseFont')}:{ref.idnum if ref else id(font)}"

        def scan_content(stream, resources, seen_forms=None):
            if stream is None:
                return
            resources = obj(resources) or {}
            fonts = obj(resources.get("/Font")) or {}
            for ref in fonts.values():
                font = obj(ref)
                resources_fonts[font_key(font)] = font
            current = None
            stack = []
            for operands, operator in ContentStream(stream, reader).operations:
                if operator == b"Tf":
                    current = operands[0]
                elif operator == b"q":
                    stack.append(current)
                elif operator == b"Q" and stack:
                    current = stack.pop()
                elif operator in (b"Tj", b"TJ", b"'", b'"'):
                    has_text = any(isinstance(x, (str, bytes)) and len(x) for x in operands)
                    if operator == b"TJ" and operands:
                        has_text = any(isinstance(x, (str, bytes)) and len(x) for x in operands[0])
                    if has_text and current in fonts:
                        font = obj(fonts[current]); used_fonts[font_key(font)] = font
                elif operator == b"Do" and operands:
                    xobjects = obj(resources.get("/XObject")) or {}
                    child = obj(xobjects.get(operands[0]))
                    seen_forms = seen_forms if seen_forms is not None else set()
                    if child and child.get("/Subtype") == "/Form" and id(child) not in seen_forms:
                        seen_forms.add(id(child))
                        scan_content(child, child.get("/Resources", resources), seen_forms)

        nonempty = []
        for index, page in enumerate(reader.pages):
            body = re.sub(r"(?m)^SRAM DCIM 演进研究.*$|^\d+\s*$", "", texts[index]).strip()
            image_resources = obj(obj(page.get("/Resources")).get("/XObject")) or {}
            has_image = any(obj(x).get("/Subtype") == "/Image" for x in image_resources.values())
            self.check(len(norm(body)) >= 20 or has_image, "empty_pdf_page", "Page contains only footer/empty content.", page=index+1)
            nonempty.append(dict(page=index+1, body_characters=len(norm(body)), has_image=has_image))
            scan_content(page.get_contents(), page.get("/Resources"))
            for raw in page.get("/Annots", []):
                annotation = obj(raw)
                action = obj(annotation.get("/A")) or {}
                destination = annotation.get("/Dest") or (action.get("/D") if action.get("/S") == "/GoTo" else None)
                if destination is not None:
                    target = destination_page(destination)
                    self.check(target is not None and 0 <= target < len(reader.pages),
                               "broken_pdf_destination", "Internal PDF destination is invalid.", page=index+1)
                    internal_links.append(dict(page=index+1, target_page=None if target is None else target+1))
        font_results = []
        for key, font in used_fonts.items():
            embedded = self.font_embedded(font)
            self.check(embedded, "font_not_embedded", "Font actually used to draw glyphs is not embedded.", font=str(font.get("/BaseFont")))
            font_results.append(dict(base_font=str(font.get("/BaseFont")), subtype=str(font.get("/Subtype")), embedded=embedded))
        self.check(bool(font_results), "no_text_fonts", "No used text fonts were detected.")

        outline = []
        def flatten(items):
            for item in items:
                if isinstance(item, list):
                    yield from flatten(item)
                else:
                    yield item
        all_destinations = list(flatten(reader.outline))
        toc_pages = [i+1 for i,t in enumerate(texts) if re.search(r"(?m)^目录\s*$", t)]
        toc_links = [link for link in internal_links if link["page"] in toc_pages]
        self.check(len(toc_pages) == 1, "toc_page_count", "Expected one PDF contents page.", pages=toc_pages)
        self.check(len(toc_links) == 16, "toc_link_count", "Expected 16 contents links for eight entries.", actual=len(toc_links))
        link_counts = Counter(link["target_page"] for link in toc_links)
        for heading in headings:
            matches = [d for d in all_destinations if norm(d.title) == norm(heading)]
            self.check(len(matches) == 1, "outline_title", "Chapter outline missing or duplicated.", title=heading)
            if len(matches) != 1:
                continue
            target = reader.get_destination_page_number(matches[0])
            self.check(target is not None and 0 <= target < len(texts), "outline_destination", "Chapter outline has invalid page.", title=heading)
            if target is None or not 0 <= target < len(texts):
                continue
            self.check(norm(heading) in norm(texts[target]), "destination_title_mismatch", "Target page does not contain its chapter title.", title=heading, page=target+1)
            self.check(link_counts[target+1] == 2, "toc_target_pair", "Each contents entry needs title/page-number links to its own chapter.", title=heading, page=target+1, links=link_counts[target+1])
            self.check(all(norm(heading) in norm(texts[p-1]) for p in toc_pages), "toc_entry_title", "Contents entry title is missing.", title=heading)
            outline.append(dict(title=heading, page=target+1, toc_links=link_counts[target+1]))
        self.checks.update(pdf_sha256=digest, pdf_pages=len(reader.pages), pdf_bytes=PDF.stat().st_size,
                           nonempty_pages=nonempty, used_embedded_fonts=font_results,
                           unused_font_resources=len(set(resources_fonts)-set(used_fonts)),
                           contents_pages=toc_pages, contents_links=toc_links,
                           chapter_destinations=outline, tracked_pdf_matches=TRACKED.is_file() and sha(TRACKED)==digest)
        return digest

    def review(self, digest, require_review, explicit=None):
        candidates = [explicit] if explicit else [BASE/"evolution_pdf_visual_review.json",
            BASE/"evolution_report_visual_review.json", BASE/"evolution_visual_review.json"]
        path = next((Path(p) for p in candidates if p and Path(p).is_file()), None)
        reasons = []
        data = {}
        if path is None:
            reasons.append("manual visual review record is not present")
        else:
            data = self.load(path)
            recorded = data.get("sha256", data.get("pdf_sha256", data.get("report_sha256")))
            if recorded != digest:
                reasons.append("manual review does not match current PDF SHA256")
            if data.get("status") not in {"passed", "complete", "completed", "reviewed"}:
                reasons.append("manual visual review status is not passed")
            if data.get("blocking_issues"):
                reasons.append("manual review records blocking issues")
            if data.get("pages") not in (None, self.checks.get("pdf_pages")):
                reasons.append("manual review page count differs")
            for field in ("reviewed_pages", "actually_viewed_pages"):
                if field in data:
                    if set(data[field]) != set(range(1, self.checks.get("pdf_pages",0)+1)):
                        reasons.append(f"{field} does not cover the full report")
        if reasons:
            self.pending.extend(reasons)
            if require_review:
                self.check(False, "manual_review_pending", "; ".join(reasons))
        self.checks["manual_visual_review"] = dict(status="pending" if reasons else "passed",
            record=path.relative_to(ROOT).as_posix() if path else None, required=require_review,
            reasons=reasons, claim="Only checks the external review record; this validator never claims to have viewed rendered pages.")

    def run(self, require_review=False, expected_pairs=126, review_file=None):
        try:
            build = self.evidence(expected_pairs)
            headings = self.markdown(build)
            digest = self.pdf(headings)
            self.review(digest, require_review, review_file)
        except Exception as exc:
            self.check(False, "validation_exception", f"{type(exc).__name__}: {exc}")
        # Recheck metadata files used in validation to catch concurrent rebuilds.
        for relative, digest in self.files.items():
            path = self.local(relative)
            self.check(path.is_file() and sha(path) == digest, "changed_during_validation", "An input changed while validating.", path=relative)
        result = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(),
            status="failed" if self.issues else "passed_with_review_pending" if self.pending else "passed",
            issues=self.issues, pending=self.pending, checks=self.checks,
            validated_metadata_sha256=self.files,
            scope="Offline structural and provenance checks. No visual review, browsing, chip remeasurement or RTL replication performed.")
        OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
        print(json.dumps(dict(status=result["status"],issues=self.issues,pending=self.pending,
            pdf_sha256=self.checks.get("pdf_sha256"),pages=self.checks.get("pdf_pages"),
            numeric_pairs=self.checks.get("independent_numeric_pair_count"),
            chapter_entries=len(self.checks.get("chapter_destinations",[])),
            contents_links=len(self.checks.get("contents_links",[]))),ensure_ascii=False,indent=2))
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-review",action="store_true")
    parser.add_argument("--expected-pairs",type=int,default=126)
    parser.add_argument("--review-file",type=Path)
    args=parser.parse_args()
    result=Validator().run(args.require_review,args.expected_pairs,args.review_file)
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
