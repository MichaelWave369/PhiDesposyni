"""Conservative documentary review gate; never an automatic ancestry certificate."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

def text(value):
    return isinstance(value, str) and bool(value.strip())

def date_range(value):
    return (isinstance(value, list) and len(value) == 2
            and all(type(n) is int for n in value)
            and 1 <= value[0] <= value[1] <= 2026)

def index(rows, prefix, errors):
    out = {}
    if not isinstance(rows, list):
        errors.append(f"{prefix}: list required")
        return out
    for row in rows:
        if not isinstance(row, dict):
            errors.append(f"{prefix}: object required")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or not re.fullmatch(prefix + r"[0-9]{3,}", ident):
            errors.append(f"{prefix}: invalid ID")
            continue
        if ident in out:
            errors.append(f"{ident}: duplicate ID")
        out[ident] = row
    return out

def url_ok(value):
    try:
        p = urlsplit(value)
        return p.scheme == "https" and bool(p.hostname) and not p.username and not p.password
    except (ValueError, TypeError, AttributeError):
        return False

def pair_ok(row, people):
    a, b = row.get("parent"), row.get("child")
    return isinstance(a, str) and isinstance(b, str) and a != b and a in people and b in people

def validate(data, allow_synthetic=False):
    if not isinstance(data, dict):
        return ["registry object required"]
    errors = []
    mode = data.get("mode")
    if mode != "historical" and not (mode == "synthetic" and allow_synthetic is True):
        errors.append("historical mode required; synthetic data is test-only")
    people = index(data.get("people"), "P", errors)
    records = index(data.get("records"), "D", errors)
    candidates = index(data.get("candidates"), "K", errors)
    for ident, person in people.items():
        if not text(person.get("label")) or not date_range(person.get("birth_ce")):
            errors.append(f"{ident}: label and birth range required")
        if person.get("classification") != ("synthetic" if mode == "synthetic" else "historical_deceased"):
            errors.append(f"{ident}: invalid person classification")
        if not text(person.get("identity_note")):
            errors.append(f"{ident}: identity note required")
    for ident, record in records.items():
        if not pair_ok(record, people):
            errors.append(f"{ident}: invalid record endpoints")
        for field in ("repository", "collection", "locator", "origin_group", "observation", "limitation"):
            if not text(record.get(field)):
                errors.append(f"{ident}: missing {field}")
        if not url_ok(record.get("url")) or not date_range(record.get("record_ce")):
            errors.append(f"{ident}: invalid source locator or date")
        digest = record.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            errors.append(f"{ident}: invalid SHA-256")
        if record.get("assertion") not in ("supports_biological_parent", "contradicts_biological_parent", "context_only"):
            errors.append(f"{ident}: invalid assertion")
        if record.get("review") not in ("unreviewed", "reviewed_original", "reviewed_derivative"):
            errors.append(f"{ident}: invalid review")
        if record.get("review") == "reviewed_original" and not text(record.get("review_note")):
            errors.append(f"{ident}: review note required")
    pairs = set()
    for ident, candidate in candidates.items():
        if not pair_ok(candidate, people):
            errors.append(f"{ident}: invalid candidate endpoints")
            continue
        pair = candidate["parent"], candidate["child"]
        if pair in pairs:
            errors.append(f"{ident}: duplicate candidate pair")
        pairs.add(pair)
        if candidate.get("identity_review") not in ("unresolved", "reviewed"):
            errors.append(f"{ident}: invalid identity review")
        if not text(candidate.get("identity_rationale")) or not text(candidate.get("limitation")):
            errors.append(f"{ident}: missing rationale or limitation")
    return errors

def assess(data, candidate_id, *, allow_synthetic=False):
    errors = validate(data, allow_synthetic)
    if errors:
        raise ValueError("; ".join(errors))
    candidates = {r["id"]: r for r in data["candidates"]}
    if candidate_id not in candidates:
        raise ValueError("unknown candidate")
    c = candidates[candidate_id]
    people = {p["id"]: p for p in data["people"]}
    p, child = people[c["parent"]], people[c["child"]]
    # All pair records are considered; a candidate cannot omit a contrary record.
    records = [r for r in data["records"] if r["parent"] == c["parent"] and r["child"] == c["child"]]
    # Reversed support is also a conflict, not supporting evidence.
    reverse = [r for r in data["records"] if r["parent"] == c["child"] and r["child"] == c["parent"] and r["assertion"] == "supports_biological_parent"]
    conflicts = [r["id"] for r in records if r["assertion"] == "contradicts_biological_parent"] + [r["id"] for r in reverse]
    supports = [r for r in records if r["assertion"] == "supports_biological_parent" and r["review"] == "reviewed_original"
                and r["record_ce"][1] >= child["birth_ce"][0]]
    # Identical content OR shared origin prevents independent corroboration.
    # Require at least one pair differing in both attributes; mere record count is insufficient.
    independent_pair = any(a["origin_group"].strip().casefold() != b["origin_group"].strip().casefold()
                           and a["sha256"] != b["sha256"]
                           for i, a in enumerate(supports) for b in supports[i+1:])
    blockers = []
    if c["identity_review"] != "reviewed":
        blockers.append("identity_unresolved")
    # Conservative screening policy, not a universal biological claim.
    if p["birth_ce"][1] + 12 > child["birth_ce"][0]:
        blockers.append("chronology_unresolved")
    if not independent_pair:
        blockers.append("insufficient_independent_originals")
    if conflicts:
        blockers.append("contradictory_evidence")
    return {"candidate":candidate_id, "parent":c["parent"], "child":c["child"],
            "mode":data["mode"], "review_gate":"blocked" if blockers else "eligible_for_human_review",
            "blockers":blockers, "support_records":[r["id"] for r in supports],
            "conflict_records":conflicts, "considered_records":[r["id"] for r in records + reverse],
            "biological_parentage_certified":False, "limitation":c["limitation"]}

def audit_chain(data, ids, *, allow_synthetic=False):
    errors = validate(data, allow_synthetic)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(ids, list) or not ids or any(not isinstance(i, str) for i in ids):
        raise ValueError("nonempty ordered candidate IDs required")
    reports = [assess(data, i, allow_synthetic=allow_synthetic) for i in ids]
    visited = {reports[0]["parent"]}
    cursor = reports[0]["parent"]
    for r in reports:
        if r["parent"] != cursor or r["child"] in visited:
            raise ValueError("disconnected or cyclic chain")
        cursor = r["child"]
        visited.add(cursor)
    return {"mode":data["mode"], "steps":reports,
            "all_steps_eligible_for_human_review":all(r["review_gate"] == "eligible_for_human_review" for r in reports),
            "biological_descent_established":False}

def load():
    return json.loads((Path(__file__).resolve().parents[1] / "data" / "genealogy.json").read_text(encoding="utf-8"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate")
    parser.add_argument("--chain", nargs="+")
    args = parser.parse_args()
    data = load()
    errors = validate(data)
    if errors:
        parser.error("; ".join(errors))
    if args.candidate and args.chain:
        parser.error("choose candidate or chain")
    try:
        if args.chain:
            result = audit_chain(data, args.chain)
        elif args.candidate:
            result = assess(data, args.candidate)
        else:
            result = {"mode":data["mode"], "people":len(data["people"]), "records":len(data["records"]),
                      "candidates":[assess(data,c["id"]) for c in data["candidates"]],
                      "biological_descent_established":False}
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
