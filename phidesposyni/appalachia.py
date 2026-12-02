"""Archival acquisition leads and migration context, never proof of pedigree."""
import argparse
import json
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse

REVIEWS = {"migration_context":"public_summary", "archive_lead":"finding_aid",
           "record_gap":"public_summary", "community_history":"public_summary",
           "study_lead":"abstract_only"}

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def load():
    return json.loads((Path(__file__).resolve().parents[1] / "data" / "appalachia.json").read_text(encoding="utf-8"))

def validate(rows):
    if not isinstance(rows, list) or not rows:
        return ["nonempty lead list required"]
    errors, seen = [], set()
    for row in rows:
        if not isinstance(row, dict):
            errors.append("lead object required")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or len(ident) != 4 or ident[0] != "A" or not ident[1:].isascii() or not ident[1:].isdigit():
            errors.append("invalid lead ID")
            continue
        if ident in seen:
            errors.append(f"{ident}: duplicate ID")
        seen.add(ident)
        for field in ("institution","title","locator","url","observation","limitation","next_action"):
            if not nonempty(row.get(field)):
                errors.append(f"{ident}: missing {field}")
        url = row.get("url")
        try:
            parsed = urlparse(url) if isinstance(url, str) else None
            if parsed is None or parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                errors.append(f"{ident}: invalid URL")
        except ValueError:
            errors.append(f"{ident}: invalid URL")
        kind = row.get("kind")
        if not isinstance(kind, str) or kind not in REVIEWS or row.get("review") != REVIEWS[kind]:
            errors.append(f"{ident}: invalid kind/review combination")
        regions = row.get("regions")
        if not isinstance(regions, list) or not regions or any(not nonempty(r) for r in regions):
            errors.append(f"{ident}: missing regions")
        elif len({r.casefold() for r in regions}) != len(regions):
            errors.append(f"{ident}: duplicate region")
        date = row.get("event_ce")
        if "event_ce" not in row or (date is not None and not (isinstance(date, list) and len(date) == 2 and all(type(n) is int for n in date) and 1 <= date[0] <= date[1] <= 2026)):
            errors.append(f"{ident}: invalid date range")
        if row.get("acquisition") != "not_acquired":
            errors.append(f"{ident}: no primary acquisition supported by this registry")
        if row.get("individual_parentage_established") is not False:
            errors.append(f"{ident}: lead cannot certify individual parentage")
    return errors

def select(rows, region=None, kind=None):
    errors = validate(rows)
    if errors:
        raise ValueError("; ".join(errors))
    if kind is not None and kind not in REVIEWS:
        raise ValueError("unknown kind")
    return [r for r in rows if (kind is None or r["kind"] == kind)
            and (region is None or any(region.casefold() == x.casefold() for x in r["regions"]))]

def report(rows, region=None, kind=None):
    selected = select(rows, region, kind)
    return {"lead_count": len(selected), "kinds": dict(sorted(Counter(r["kind"] for r in selected).items())),
            "primary_records_acquired": 0, "individual_parentage_established": False, "leads": selected}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region")
    parser.add_argument("--kind", choices=sorted(REVIEWS))
    args = parser.parse_args()
    try:
        result = report(load(), args.region, args.kind)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
