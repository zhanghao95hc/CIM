"""Merge evolution evidence without rewriting authors' claims.

Offline validation: local PDF identity, URL syntax/IEEE identity, dates and
independent arithmetic. URL syntax checks are not claims of live accessibility.
No downloads, report rendering, main-library changes or source-note edits.

Run with .venv/Scripts/python.exe -X utf8 scripts/build_evolution_evidence.py.
Use --check-only for a read-only check, or --inputs FILE FILE --allow-partial
--check-only to inspect an explicitly incomplete subset during authoring.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import io
import json
import math
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research/evolution"
INPUT_NAMES = (
    "integer_2020_2023_milestones.json",
    "recent_milestones.json",
    "early_origins_evidence.json",
    "frontier_milestones.json",
)
DEFAULT_INPUTS = tuple(OUT / name for name in INPUT_NAMES)
HASH_KEYS = ("primaryfileSHA", "file_sha256", "fileSHA", "sha256",
             "source_sha256", "primary_sha256")
CSV_FIELDS = (
    "node", "year", "title", "branch", "in_core_lineage", "ieee_id",
    "record_type", "metric", "baseline", "before", "after", "value",
    "unit", "ratio", "pct", "reported_ratio", "reported_percentage",
    "scope", "conditions", "evidencekind", "source_locator",
    "comparison_type", "source_url", "source_pdf", "source_sha256",
    "calculation_status", "reciprocal_ratio", "reciprocal_pct",
    "ratio_only_unverified_direction", "source_bundle", "source_record",
)


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256")
    return digest.hexdigest()


def numeric(value):
    """Accept literal finite scalars; never parse ranges, units or 'x' ratios."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value if math.isfinite(value) else None
    if isinstance(value, str) and re.fullmatch(
            r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value.strip()):
        number = float(value)
        return number if math.isfinite(number) else None
    return None


def cell(value):
    """Keep CSV records one physical LF line, retaining list/object content."""
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value).replace("\r", "\\r").replace("\n", "\\n")


def normalized_id(node, fallback):
    return str(node.get("milestone_id") or node.get("node_id")
               or node.get("id") or fallback)


def ieee_id(node):
    value = node.get("ieee_id", node.get("IEEEID"))
    return str(value) if value is not None else None


def pick_url(node):
    for key in ("source_url", "ieee_url", "url", "fulltext_url"):
        value = node.get(key)
        if isinstance(value, str) and value.startswith(("https://", "http://")):
            return value
    return None


def local_pdf_ref(node):
    for key in ("source_pdf", "path", "pdf_path", "source_path", "file"):
        value = node.get(key)
        if isinstance(value, str) and value.lower().endswith(".pdf") \
                and not value.startswith(("https://", "http://")):
            return value
    return None


def declared_hashes(node):
    return {str(node[key]).lower() for key in HASH_KEYS if node.get(key)}


def walk_objects(value, trail="$", include_self=True):
    if isinstance(value, dict):
        if include_self:
            yield trail, value
        for key, child in value.items():
            yield from walk_objects(child, f"{trail}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_objects(child, f"{trail}[{index}]")


def unique_comparisons(node):
    """The singular comparison often aliases the first comparisons item."""
    seen = set()
    for field in ("comparisons", "comparison", "PPA"):
        raw = node.get(field)
        values = raw if isinstance(raw, list) else [raw] if isinstance(raw, dict) else []
        for index, value in enumerate(values):
            if not isinstance(value, dict):
                continue
            marker = json.dumps(value, ensure_ascii=False, sort_keys=True)
            if marker in seen:
                continue
            seen.add(marker)
            yield f"{field}[{index}]", value


class Builder:
    def __init__(self):
        self.issues = []
        self.files = {}
        self.web = {}
        self.nodes = []
        self.rows = []
        self.inputs = []
        self.node_ids = set()
        self.numeric_pairs = 0
        self.current_date = date.today()

    def issue(self, severity, code, message, node=None, record=None, **details):
        self.issues.append(dict(severity=severity, code=code, node=node,
                                record=record, message=message, **details))

    def source_path(self, value):
        path = Path(value)
        resolved = (ROOT / path).resolve() if not path.is_absolute() else path.resolve()
        if not resolved.is_relative_to(ROOT.resolve()):
            raise ValueError("Source path is outside this checkout")
        return resolved

    def verify_file(self, record, node, trail, role):
        reference = local_pdf_ref(record)
        if not reference:
            return None
        try:
            path = self.source_path(reference)
        except (ValueError, OSError) as exc:
            self.issue("error", "invalid_source_path", str(exc), node, trail,
                       source_pdf=reference)
            return None
        key = path.relative_to(ROOT.resolve()).as_posix()
        expected = declared_hashes(record)
        if len(expected) > 1:
            self.issue("error", "conflicting_hash_aliases",
                       "Declared SHA aliases disagree; none was silently preferred.",
                       node, trail, expected=sorted(expected))
        if key not in self.files:
            entry = dict(source_type="local_pdf", path=key, exists=path.is_file(),
                         used_by=[], expected_sha256_values=[], verified=False)
            if path.is_file():
                try:
                    with path.open("rb") as handle:
                        entry["pdf_header_valid"] = handle.read(8).startswith(b"%PDF-")
                    if not entry["pdf_header_valid"]:
                        raise ValueError("File does not start with a PDF header")
                    entry.update(sha256=sha256(path), pages=len(PdfReader(path).pages),
                                 bytes=path.stat().st_size)
                except Exception as exc:
                    entry["read_error"] = str(exc)
            self.files[key] = entry
        entry = self.files[key]
        entry["used_by"].append(dict(node=node, record=trail, role=role,
                                     declared_reference=reference))
        entry["expected_sha256_values"] = sorted(
            set(entry["expected_sha256_values"]) | expected)
        if not entry["exists"]:
            self.issue("error", "missing_source_pdf", "Declared PDF is missing.",
                       node, trail, source_pdf=key)
        elif entry.get("read_error"):
            self.issue("error", "unreadable_source_pdf", entry["read_error"],
                       node, trail, source_pdf=key)
        elif not expected:
            self.issue("error", "missing_expected_sha256",
                       "Actual SHA calculated, but there is no input identity to verify.",
                       node, trail, source_pdf=key)
        else:
            for digest in expected:
                if not re.fullmatch(r"[a-f0-9]{64}", digest):
                    self.issue("error", "invalid_sha256", "Expected SHA is malformed.",
                               node, trail, source_pdf=key, expected=digest)
                elif digest != entry.get("sha256"):
                    self.issue("error", "sha256_mismatch", "Actual source bytes differ.",
                               node, trail, source_pdf=key, expected=digest,
                               actual=entry.get("sha256"))
            for field in ("pages", "source_pages", "bytes"):
                expected_number = numeric(record.get(field))
                actual_number = entry.get("pages" if field == "source_pages" else field)
                if expected_number is not None and expected_number != actual_number:
                    self.issue("error", "source_size_mismatch", f"{field} differs.",
                               node, trail, source_pdf=key, expected=expected_number,
                               actual=actual_number)
        entry["verified"] = bool(entry.get("pdf_header_valid") and entry.get("pages")
                                 and entry["expected_sha256_values"]
                                 and all(d == entry.get("sha256")
                                         for d in entry["expected_sha256_values"]))
        return key

    def inspect_urls(self, record, node, trail, primary=False):
        for key, value in record.items():
            if not isinstance(value, str):
                continue
            explicit_url = key.lower() in {"url", "uri", "link"} or key.lower().endswith("_url")
            if not value.startswith(("https://", "http://")):
                if explicit_url and value.strip():
                    self.issue("error", "unsupported_source_url",
                               "Explicit source URL is not HTTP/HTTPS.", node, trail,
                               field=key, url=value)
                continue
            # A locator can legitimately be "https://... Abstract". Validate
            # its URL token and preserve the complete locator, rather than
            # reporting that citation prose as a malformed standalone URL.
            url = value.strip() if explicit_url else value.split()[0]
            try:
                parts = urlsplit(url)
                valid = bool(parts.scheme in {"https", "http"} and parts.hostname
                             and not parts.username and not parts.password
                             and not re.search(r"\s", url))
                # Force port validation, without making any network request.
                _ = parts.port
            except ValueError:
                valid = False
            entry = self.web.setdefault(url, dict(source_type="primary_web_page_or_pdf_url",
                                                   url=url, syntax_valid=valid,
                                                   network_checked=False, used_by=[]))
            entry["used_by"].append(dict(node=node, field=f"{trail}.{key}",
                                         role="primary_node_reference" if primary
                                         else "related_or_metadata_reference",
                                         original_reference=value))
            if not valid:
                self.issue("error", "malformed_source_url", "HTTP URL syntax is invalid.",
                           node, trail, url=url)
                continue
            identity = ieee_id(record)
            if primary and identity and parts.hostname == "ieeexplore.ieee.org":
                match = re.search(r"/document/(\d+)", parts.path)
                arnumber = parse_qs(parts.query).get("arnumber", [None])[0]
                actual_id = match.group(1) if match else arnumber
                if actual_id and actual_id != identity:
                    self.issue("error", "ieee_url_identity_mismatch",
                               "IEEE document URL names another article.", node, trail,
                               declared_ieee_id=identity, url_ieee_id=actual_id, url=url)

    def check_dates(self, node, ident):
        year = numeric(node.get("year"))
        if year is None or year != int(year) or not 1900 <= year <= self.current_date.year:
            self.issue("error", "invalid_milestone_year", "Invalid first-disclosure year.", ident)
            return dict(first_disclosure_year=node.get("year"), status="invalid")
        pub = node.get("publication") or {}
        if not isinstance(pub, dict):
            self.issue("warning", "publication_not_structured", "Publication metadata is text.", ident)
            return dict(first_disclosure_year=int(year), status="limited_metadata")
        published = numeric(pub.get("public_year", pub.get("year")))
        formal = numeric(pub.get("formal_issue_year"))
        online = pub.get("online_date")
        online_year = None
        if online:
            try:
                parsed = date.fromisoformat(str(online))
                online_year = parsed.year
                if parsed > self.current_date:
                    self.issue("warning", "future_publication_date",
                               "Publication date is later than this check.", ident, online_date=online)
            except ValueError:
                self.issue("warning", "non_iso_online_date", "Online date is not YYYY-MM-DD.", ident,
                           online_date=online)
        lineage = node.get("lineage")
        first_lineage = numeric(lineage.get("first_disclosure_year")) \
            if isinstance(lineage, dict) else None
        explanation = bool(lineage or pub.get("first_publication") or node.get("firstclaimcaveat"))
        if first_lineage is not None and first_lineage != year:
            self.issue("error", "lineage_year_mismatch", "Node year and lineage first year disagree.",
                       ident, node_year=year, lineage_year=first_lineage)
        if published is not None and year > published:
            self.issue("error", "first_year_after_publication",
                       "First disclosure cannot follow the cited version's public year.", ident,
                       first_year=year, public_year=published)
        if online_year is not None and year > online_year:
            self.issue("error", "first_year_after_online",
                       "First-disclosure year follows primary online publication.", ident)
        if formal is not None and online_year is not None and formal < online_year:
            self.issue("error", "issue_before_online", "Formal issue year precedes online year.", ident)
        if published is not None and year < published and not explanation:
            self.issue("warning", "earlier_year_without_lineage",
                       "Earlier mechanism year needs a conference/lineage explanation.", ident)
        return dict(first_disclosure_year=int(year), cited_version_public_year=published,
                    online_date=online, formal_issue_year=formal,
                    lineage_explanation_present=explanation,
                    note="Bibliographic consistency only; no network or automatic priority claim.")

    def calculate(self, original, ident, record):
        before, after = numeric(original.get("before")), numeric(original.get("after"))
        result = dict(formula="ratio=after/before; pct=(ratio-1)*100",
                      original_fields_preserved=True, ratio=None, pct=None,
                      reciprocal_derived=None)
        if before is None or after is None:
            ratio = numeric(original.get("ratio"))
            if ratio is not None:
                result.update(status="reported_ratio_only_no_independent_pair",
                              reported_ratio_only=ratio,
                              ratio_only_unverified_direction=True)
                if ratio != 0:
                    result["reciprocal_derived"] = dict(
                        ratio=1/ratio, pct=(1/ratio-1)*100,
                        formula="1/reported_ratio; no reconstructed raw before/after",
                        evidence_kind="reciprocal_of_author_ratio_only_not_independently_verified",
                        ratio_direction_unverified=True,
                        physical_interpretation="Algebra only; do not infer a measured inverse metric.")
            elif original.get("value") is not None:
                result["status"] = "absolute_only_not_a_before_after_comparison"
            else:
                result["status"] = "NR_or_non_numeric_pair"
            return result
        if before == 0:
            result["status"] = "undefined_zero_baseline"
            self.issue("warning", "zero_numeric_baseline", "Cannot divide by zero.", ident, record)
            return result
        ratio = after / before
        percentage = (ratio - 1) * 100
        self.numeric_pairs += 1
        result.update(status="independently_recalculated", ratio=ratio, pct=percentage,
                      numeric_before=before, numeric_after=after,
                      evidence_kind="arithmetic_derivation_not_new_measurement")
        if ratio != 0:
            inverse = 1 / ratio
            result["reciprocal_derived"] = dict(
                ratio=inverse, pct=(inverse-1)*100,
                formula="1/(after/before)",
                evidence_kind="mathematical_reciprocal_not_primary_measurement",
                physical_interpretation="Not automatically a power/energy/latency gain; requires same work, scope and reciprocal metric.")
        for key, computed in (("ratio", ratio), ("percentage", percentage), ("pct", percentage)):
            reported = numeric(original.get(key))
            if reported is None:
                continue
            tolerance = 1e-8 if key == "ratio" else 1e-6
            if not math.isclose(reported, computed, rel_tol=1e-8, abs_tol=tolerance):
                self.issue("warning", "reported_numeric_difference",
                           "Kept the reported value; independent calculation differs.",
                           ident, record, field=key, reported=reported,
                           recalculated=computed, difference=computed-reported)
        return result

    def add_node(self, raw, bundle, index):
        ident = normalized_id(raw, f"{bundle.stem}-{index}")
        if ident in self.node_ids:
            self.issue("error", "duplicate_node_id", "Nodes were not silently overwritten.", ident)
        self.node_ids.add(ident)
        node = copy.deepcopy(raw)
        primary = None
        for trail, record in walk_objects(raw):
            key = self.verify_file(record, ident, trail, "primary" if trail == "$" else "related")
            if trail == "$":
                primary = key
            self.inspect_urls(record, ident, trail, primary=trail == "$")
        verified = bool(primary and self.files[primary]["verified"])
        reasons = []
        if raw.get("in_core_lineage") is False:
            reasons.append("explicit in_core_lineage=false")
        if raw.get("full_text_read") is False:
            reasons.append("full_text_read=false: retained as a candidate, not verified technical fulltext")
        if "analog_boundary" in ident.lower():
            reasons.append("explicit analog_boundary node identity")
        status = str(raw.get("status", raw.get("verification_status", ""))).lower()
        if any(word in status for word in ("pending", "unverified", "not_read", "abstract_only")):
            reasons.append("explicit pending/unverified status")
        if not verified:
            reasons.append("no verified local primary PDF; primary-web evidence remains separately identified")
        core = not reasons
        if raw.get("in_core_lineage") is True and not core:
            self.issue("warning", "core_flag_without_verified_fulltext",
                       "Input core flag retained; integrated verified chain excludes pending source.",
                       ident, reasons=reasons)
        branch = raw.get("branch") or raw.get("design_branch") or (
            "数字PIM前史/边界" if bundle.name == "early_origins_evidence.json"
            else "早期整数/存储与累加" if bundle.name == "integer_2020_2023_milestones.json"
            else "未单列")
        publication_check = self.check_dates(raw, ident)
        lineage = raw.get("lineage")
        first_id = lineage.get("first_disclosure_id") if isinstance(lineage, dict) else None
        family = str(raw.get("design_family") or first_id or ieee_id(raw)
                     or ("pdf:" + primary if primary else ident))
        integration = dict(node_id=ident, source_bundle=bundle.relative_to(ROOT).as_posix(),
                           source_index=index, title=raw.get("title", raw.get("name", ident)),
                           branch=branch, verified_core_lineage=core,
                           exclusion_reasons=reasons, primary_pdf=primary,
                           primary_pdf_verified=verified, source_url=pick_url(raw),
                           publication_check=publication_check, family_key=family,
                           comparison_records=[])
        if not integration["source_url"]:
            self.issue("warning", "no_primary_source_url", "Node has no explicit primary URL.", ident)
        for origin, comparison in unique_comparisons(raw):
            calculated = self.calculate(comparison, ident, origin)
            integration["comparison_records"].append(dict(source_record=origin,
                original=copy.deepcopy(comparison), computed=calculated))
            reciprocal = calculated.get("reciprocal_derived") or {}
            self.rows.append(dict(
                node=ident, year=raw.get("year"), title=integration["title"], branch=branch,
                in_core_lineage=core, ieee_id=ieee_id(raw),
                record_type="absolute" if comparison.get("value") is not None
                    and comparison.get("before") is None else "comparison_or_NR",
                metric=comparison.get("metric"), baseline=comparison.get("baseline"),
                before=comparison.get("before"), after=comparison.get("after"),
                value=comparison.get("value"), unit=comparison.get("unit"),
                ratio=calculated.get("ratio"), pct=calculated.get("pct"),
                reported_ratio=comparison.get("ratio"),
                reported_percentage=comparison.get("percentage", comparison.get("pct")),
                scope=comparison.get("scope", raw.get("scope")),
                conditions=comparison.get("conditions"),
                evidencekind=comparison.get("evidence_kind", comparison.get("evidence_type")),
                source_locator=comparison.get("source_locator", comparison.get("locator")),
                comparison_type=comparison.get("comparison_type", raw.get("comparison_type")),
                source_url=comparison.get("source_url") or integration["source_url"],
                source_pdf=primary,
                source_sha256=self.files.get(primary, {}).get("sha256"),
                calculation_status=calculated["status"],
                reciprocal_ratio=reciprocal.get("ratio"), reciprocal_pct=reciprocal.get("pct"),
                ratio_only_unverified_direction=calculated.get("ratio_only_unverified_direction"),
                source_bundle=integration["source_bundle"], source_record=origin))
        # Never replace original year/publication/comparisons/lineage fields.
        node["_integration"] = integration
        self.nodes.append(node)

    def load(self, paths, allow_partial=False):
        supplied = {p.resolve() for p in paths}
        complete = supplied == {p.resolve() for p in DEFAULT_INPUTS}
        for path in paths:
            if not path.exists():
                complete = False
                self.issue("warning" if allow_partial else "error", "missing_input_bundle",
                           "Required input is absent; never treated as an empty final bundle.",
                           source_bundle=str(path))
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"))
                nodes = data.get("milestones", data.get("nodes")) if isinstance(data, dict) else data
                if not isinstance(nodes, list):
                    raise ValueError("Input needs a milestones or nodes array")
                self.inputs.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=sha256(path),
                    node_count=len(nodes), original_metadata={k:copy.deepcopy(v) for k,v in data.items()
                    if k not in {"milestones", "nodes"}} if isinstance(data, dict) else {}))
                # Bibliographic pages, author records and failed acquisition URLs
                # may live in bundle metadata. Retain them in the source manifest
                # with their exact metadata role, never as proof of fulltext access.
                for trail, record in walk_objects(self.inputs[-1]["original_metadata"]):
                    self.inspect_urls(record, "bundle:"+path.name, "metadata"+trail)
                for index, node in enumerate(nodes):
                    if not isinstance(node, dict):
                        self.issue("error", "non_object_node", "Node is not an object.",
                                   source_bundle=str(path), index=index)
                        continue
                    self.add_node(node, path, index)
            except (ValueError, OSError, json.JSONDecodeError) as exc:
                self.issue("error", "unreadable_input_bundle", str(exc), source_bundle=str(path))
                complete = False
        if not complete and not allow_partial:
            self.issue("error", "incomplete_input_set", "All four canonical inputs are required.")
        return complete

    def artifacts(self, complete):
        stamp = datetime.now(timezone.utc).isoformat()
        ordered = sorted(self.nodes, key=lambda n:(numeric(n.get("year")) or 9999,
            n.get("sort_order", 0), n["_integration"]["node_id"]))
        core = [n for n in ordered if n["_integration"]["verified_core_lineage"]]
        boundary = [n for n in ordered if not n["_integration"]["verified_core_lineage"]]
        for entry in self.inputs:
            path = ROOT / entry["path"]
            if sha256(path) != entry["sha256"]:
                self.issue("error", "input_changed_during_build",
                           "Input changed while checking; rerun after authors finish.", source_bundle=entry["path"])
        errors = [i for i in self.issues if i["severity"] == "error"]
        checks = dict(input_set_complete=complete, errors=len(errors),
                      warnings=sum(i["severity"]=="warning" for i in self.issues),
                      input_nodes=len(ordered), verified_core_nodes=len(core),
                      boundary_or_unverified_nodes=len(boundary),
                      independently_recalculated_numeric_pairs=self.numeric_pairs,
                      csv_records=len(self.rows),
                      unique_verified_primary_documents=len({n["_integration"]["primary_pdf"] for n in core}),
                      verified_design_family_keys=len({n["_integration"]["family_key"] for n in core}),
                      prototype_count=None,
                      prototype_count_note="Mechanism nodes, document versions and simulated/preprint designs are not automatically distinct silicon chips.")
        common = dict(schema_version="1.0", generated_at_utc=stamp,
                      input_set_complete=complete,
                      input_manifest=[{k:v for k,v in x.items() if k!="original_metadata"} for x in self.inputs])
        evidence = dict(**common, scope="Independent integration; original input fields preserved verbatim.",
            counting=checks, comparison_policy="Original claims are untouched. _integration.comparison_records.computed uses after/before; reciprocals are arithmetic, not new measurements.",
            source_bundles=self.inputs, milestones=core, boundary_and_unverified=boundary)
        validation = dict(**common, status="pass" if complete and not errors else
                          "partial_check" if not complete and not errors else "issues_found",
                          checks=checks, issues=self.issues,
                          validation_scope=["Local PDF header/pages/bytes/SHA against declared inputs",
                              "HTTP URL syntax and IEEE article ID when explicit; no network accessibility check",
                              "Publication/first-disclosure/online/issue consistency, not historical priority proof",
                              "Independent ratio/pct calculation; no recovery of absent raw numbers"],
                          network_access_performed=False)
        manifest = dict(**common, scope="All node primary/related PDFs and explicitly recorded HTTP references.",
                        local_pdfs=sorted(self.files.values(),key=lambda f:f["path"]),
                        primary_web_sources=sorted(self.web.values(),key=lambda f:f["url"]),
                        url_validation_note="Syntax and identity only. Existing source notes carry any actual page/fulltext review; this script does not browse or download.")
        return evidence, validation, manifest


def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


def write_csv(path, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer,fieldnames=CSV_FIELDS,lineterminator="\n")
    writer.writeheader()
    for row in sorted(rows,key=lambda r:(numeric(r.get("year")) or 9999,r["node"],r["source_record"])):
        writer.writerow({key:cell(row.get(key)) for key in CSV_FIELDS})
    payload = buffer.getvalue().encode("utf-8-sig")
    if b"\r" in payload:
        raise ValueError("CSV must be UTF8 BOM + LF only; embedded CR was not escaped")
    path.write_bytes(payload)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",nargs="+",type=Path,default=list(DEFAULT_INPUTS))
    parser.add_argument("--allow-partial",action="store_true")
    parser.add_argument("--check-only",action="store_true",help="Do not write any artifacts")
    parser.add_argument("--output-dir",type=Path,default=OUT)
    args=parser.parse_args(argv)
    paths=[(ROOT/p).resolve() if not p.is_absolute() else p.resolve() for p in args.inputs]
    builder=Builder()
    complete=builder.load(paths,args.allow_partial)
    evidence,validation,manifest=builder.artifacts(complete)
    if not args.check_only:
        # The validation is useful even for errors. Avoid publishing a new merged
        # evidence/CSV/manifest that looks final when the inputs failed checks.
        args.output_dir.mkdir(parents=True,exist_ok=True)
        write_json(args.output_dir/"evidence_validation.json",validation)
        if validation["checks"]["errors"]==0:
            write_json(args.output_dir/"evolution_evidence.json",evidence)
            write_json(args.output_dir/"evolution_source_manifest.json",manifest)
            write_csv(args.output_dir/"ppa_comparisons.csv",builder.rows)
    print(json.dumps(dict(status=validation["status"],**validation["checks"],
                          written=not args.check_only),ensure_ascii=False,indent=2))
    for issue in validation["issues"]:
        print(json.dumps(issue,ensure_ascii=False))
    return 1 if validation["checks"]["errors"] else 0


if __name__=="__main__":
    raise SystemExit(main())
