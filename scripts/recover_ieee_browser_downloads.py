"""Recover completed local IEEE downloads without issuing network requests.

Use --dry-run to inspect matching catalogue papers without writing any files.
The default manifest is research/recovered_browser_downloads.json. Original
downloads are retained, and a different archived SHA-256 is never overwritten.
DOI/title agreement alone does not establish an IEEE original: a download banner
or matching IEEE Article ID plus Subject DOI is required for automatic archival.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "library"
ALIASES = ("CIM-Spin", "Colonnade", "TranCIM", "MulTCIM", "TensorCIM", "iMCU",
           "NVE", "VIP-Sat", "Vecim", "STAR-SRAM", "S2D-CIM", "Quartet", "ETCIM",
           "NeuroPilot", "FlashAttention", "Pro-Cache-CIM", "LLM-CIM", "D2CIM",
           "TOKCIM", "OS-CIM", "Denim", "MTDiff")
COMMON = set("a an the for with and in of to based compute computing memory digital sram macro nm tops mm w b bit ieee paper using on at by from all full precision supporting energy efficient neural network networks data input output weight weights operations configurable reconfigurable acceleration accelerator architecture system processor cim int fp bf v x kb mb".split())


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def words(value):
    return set(re.findall(r"[a-z]+|\d+(?:\.\d+)?", unicodedata.normalize("NFKC", value).lower()))


def compact(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value))).lower()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def candidate_papers(filename, papers):
    found = []
    tokens = words(filename)
    for paper in papers:
        title_tokens = words(paper["title"])
        shared = tokens & title_tokens
        overlap = len(shared) / max(1, len(title_tokens))
        alias_match = any(
            compact(alias) in compact(paper["title"])
            and re.search(r"(?<![a-z0-9])" + re.escape(alias.lower()).replace(r"\-", "[-_]") + r"(?![a-z0-9])", filename.lower())
            for alias in ALIASES
        )
        if (paper["ieee_id"] in filename or alias_match
                or (overlap >= .65 and len(shared) >= 7)
                or (overlap >= .35 and len(shared - COMMON) >= 3)):
            found.append(paper)
    return found


def verify_identity(reader, possible):
    first_pages = [(page.extract_text() or "") for page in reader.pages[:2]]
    text = compact("\n".join(first_pages))
    metadata = dict(reader.metadata or {})
    declared_id = str(metadata.get("/IEEE Article ID", "")).strip()
    subject = compact(metadata.get("/Subject", ""))
    title_text = words((first_pages[0] if first_pages else "") + " " + str(metadata.get("/Title", "")))
    ieee_banner = "Downloaded on" in "\n".join(first_pages) and "IEEE Xplore" in "\n".join(first_pages)
    matches = []
    for paper in possible:
        # An explicit article ID takes precedence over DOIs in cited references.
        if declared_id and declared_id != paper["ieee_id"]:
            continue
        doi = compact(paper["doi"])
        doi_in_text, doi_in_metadata = doi in text, doi in subject
        ieee_id_match = declared_id == paper["ieee_id"]
        title_tokens = words(paper["title"])
        overlap = len(title_tokens & title_text) / max(1, len(title_tokens))
        if overlap >= .8 and (doi_in_text or doi_in_metadata or ieee_id_match):
            matches.append((paper, {
                "article_doi_found_in_first_two_pages": paper["doi"] if doi_in_text else False,
                "article_doi_verified_in_pdf_metadata_subject": paper["doi"] if doi_in_metadata else False,
                "ieee_article_id_in_pdf_metadata": declared_id or None,
                "first_page_or_metadata_title_overlap": round(overlap, 4),
                "ieee_download_banner": ieee_banner,
                "ieee_original_version_verified": ieee_banner or (ieee_id_match and doi_in_metadata),
                "version_verification_basis": "IEEE download banner" if ieee_banner else "Exact IEEE Article ID and matching Subject DOI" if ieee_id_match and doi_in_metadata else "Article identity only; version requires manual confirmation",
            }))
    return matches[0] if len(matches) == 1 else None


def archive_path(paper):
    venue = paper["venue"]
    group = "01_ISSCC" if "ISSCC" in venue else "02_JSSC" if venue == "JSSC" or "journal of solid-state circuits" in venue.lower() else "03_其他会议期刊"
    path = LIBRARY / group / str(paper["year"]) / paper["classification"] / f"{paper['year']}_{paper['ieee_id']}_ieee.pdf"
    if not path.resolve().is_relative_to(LIBRARY.resolve()):
        raise ValueError("Archive destination escapes the project library")
    return path


def write_exclusive(path, raw):
    """Return a status; never replace an existing different file, including races."""
    try:
        with path.open("xb") as stream:
            stream.write(raw)
        return "copied"
    except FileExistsError:
        return "already_archived" if digest(path.read_bytes()) == digest(raw) else "conflict_preserved"


def write_json_atomic(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=path.name + ".", suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(value, stream, ensure_ascii=False, indent=2)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-dir", type=Path, default=Path("D:/Download"))
    parser.add_argument("--catalogue", type=Path, default=ROOT / "reports/文献总台账.json")
    parser.add_argument("--manifest", type=Path, default=ROOT / "research/recovered_browser_downloads.json")
    parser.add_argument("--ieee-id", action="append", help="Restrict inspection to a catalogue article; repeat as needed.")
    parser.add_argument("--confirmed-id", action="append", default=[], help="Only for an explicitly confirmed successful request; otherwise local recovery is recorded.")
    parser.add_argument("--request-round", choices=("unspecified", "current", "previous"), default="unspecified", help="Known request provenance; never inferred from file mtime.")
    parser.add_argument("--recursive", action="store_true")
    parser.add_argument("--include-archived", action="store_true", help="Also validate matching variants of papers with an existing IEEE PDF.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    directory = args.download_dir.resolve()
    if not directory.is_dir():
        parser.error("The explicitly selected download directory does not exist")
    catalogue_path = args.catalogue if args.catalogue.is_absolute() else ROOT / args.catalogue
    manifest_path = (args.manifest if args.manifest.is_absolute() else ROOT / args.manifest).resolve()
    if not manifest_path.is_relative_to(ROOT.resolve()):
        parser.error("Manifest must remain inside this project")
    papers = read_json(catalogue_path)["papers"]
    if args.ieee_id:
        unknown = set(args.ieee_id) - {p["ieee_id"] for p in papers}
        if unknown:
            parser.error("Unknown catalogue article IDs: " + ", ".join(sorted(unknown)))
        papers = [p for p in papers if p["ieee_id"] in args.ieee_id]
    if not args.include_archived:
        papers = [p for p in papers if not any(f.get("version") == "ieee" for f in p.get("files", []))]
    groups = collections.defaultdict(list)
    inspected = rejected = 0
    manual_candidates = []
    paths = directory.rglob("*.pdf") if args.recursive else directory.glob("*.pdf")
    for source in paths:
        if not source.resolve().is_relative_to(directory):
            continue
        possible = candidate_papers(source.stem, papers)
        if not possible:
            continue
        inspected += 1
        try:
            raw = source.read_bytes()
            if not raw.startswith(b"%PDF-"):
                rejected += 1
                continue
            reader = PdfReader(source)
            identity = verify_identity(reader, possible) if reader.pages else None
            if not identity:
                rejected += 1
                continue
            paper, proof = identity
            if not proof["ieee_original_version_verified"]:
                manual_candidates.append({"ieee_id": paper["ieee_id"], "doi": paper["doi"], "title": paper["title"], "status": "manual_confirmation_required", "version": None, "source_path": str(source), "sha256": digest(raw), "pages": len(reader.pages), "bytes": len(raw), "identity_validation": proof, "reason": "DOI/title identifies the article but does not establish an IEEE original version. No archive, extraction or verified_pdf manifest entry was created."})
                continue
            groups[paper["ieee_id"]].append((source, raw, reader, paper, proof))
        except Exception:
            # Do not print unrelated or unverified filenames or document text.
            rejected += 1
    records = read_json(manifest_path) if manifest_path.exists() else []
    if not isinstance(records, list):
        raise ValueError("Acquisition manifest must be a JSON array")
    results = []
    now = datetime.datetime.now(datetime.timezone.utc)
    for identifier, variants in sorted(groups.items()):
        variants.sort(key=lambda v: v[0].stat().st_mtime, reverse=True)
        destination = archive_path(variants[0][3])
        if destination.exists():
            existing_hash = digest(destination.read_bytes())
            variants.sort(key=lambda v: digest(v[1]) == existing_hash, reverse=True)
        source, raw, reader, paper, proof = variants[0]
        sha = digest(raw)
        relative = destination.relative_to(ROOT).as_posix()
        if destination.exists() and digest(destination.read_bytes()) != sha:
            results.append({"ieee_id": identifier, "status": "conflict_preserved", "path": relative})
            continue
        if args.dry_run:
            results.append({"ieee_id": identifier, "status": "already_archived" if destination.exists() else "would_archive", "pages": len(reader.pages), "sha256": sha, "path": relative})
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        status = write_exclusive(destination, raw)
        if status == "conflict_preserved":
            results.append({"ieee_id": identifier, "status": status, "path": relative})
            continue
        if digest(destination.read_bytes()) != sha:
            raise ValueError("Archived PDF hash mismatch: " + identifier)
        text_path = ROOT / "research/extracted_fulltext" / f"{identifier}.txt"
        text_path.parent.mkdir(parents=True, exist_ok=True)
        text_path.write_text("\n\n".join(f"--- PDF page {i+1} ---\n" + (page.extract_text() or "") for i, page in enumerate(reader.pages)), encoding="utf-8")
        confirmed = identifier in args.confirmed_id
        acquisition = "confirmed_successful_current_ieee_browser_download" if confirmed else "recovered_delayed_current_ieee_browser_download" if args.request_round == "current" else "recovered_delayed_previous_ieee_browser_download" if args.request_round == "previous" else "recovered_local_ieee_browser_download_request_round_unconfirmed"
        acquisition_detail = "Validated and archived the file after an explicitly confirmed successful user-authorized IEEE browser download." if confirmed else "Recovered an existing local file after a user-authorized IEEE browser request."
        entry = dict(ieee_id=identifier, doi=paper["doi"], title=paper["title"], version="ieee", status="verified_pdf", source_type="confirmed_current_ieee_browser_download" if confirmed else "recovered_local_ieee_browser_download", acquisition=acquisition, source_url=paper["publisher_url"], path=relative, pages=len(reader.pages), bytes=len(raw), sha256=sha, recovered_date=now.date().isoformat(), checked_date=(now + datetime.timedelta(hours=8)).date().isoformat(), checked_date_timezone="Asia/Shanghai", mtime=datetime.datetime.fromtimestamp(source.stat().st_mtime, datetime.timezone.utc).isoformat(), source_path=str(source), extracted_text=text_path.relative_to(ROOT).as_posix(), identity_validation={"pdf_signature_valid": True, **proof}, provenance={"acquisition": acquisition_detail + " This archive script initiated no network request. source_url is the matching publisher record; mtime does not establish the original request time or round.", "original_file_preserved": True, "verified_variants": [{"source_path": str(v[0]), "sha256": digest(v[1]), "pages": len(v[2].pages), "bytes": len(v[1])} for v in variants]})
        records = [r for r in records if (str(r.get("ieee_id")), r.get("version")) != (identifier, "ieee")] + [entry]
        write_json_atomic(manifest_path, records)
        results.append({"ieee_id": identifier, "status": status, "path": relative, "sha256": sha, "pages": len(reader.pages)})
    audit_path = manifest_path.with_suffix(".audit.json")
    if manual_candidates and not args.dry_run:
        previous_candidates = read_json(audit_path).get("candidates", []) if audit_path.exists() else []
        combined = {(r["ieee_id"], r["source_path"], r["sha256"]): r for r in previous_candidates + manual_candidates}
        write_json_atomic(audit_path, {"as_of": now.isoformat(), "scope": "Matching catalogue articles whose PDF version requires manual confirmation; none automatically archived as IEEE originals.", "candidates": list(combined.values())})
    print(json.dumps({"dry_run": args.dry_run, "new_network_requests": 0, "candidate_files_inspected": inspected, "unverified_candidates_skipped": rejected, "manual_version_candidates": manual_candidates, "results": results, "manifest": str(manifest_path), "manual_audit_manifest": str(audit_path) if manual_candidates and not args.dry_run else None}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
