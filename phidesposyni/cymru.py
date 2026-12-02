"""Welsh migration and archival leads; no inferred personal pedigree."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

TRACKS = {"colonial", "industrial", "welsh_records", "us_records"}
BRANCHES = ("Hughes", "Rowe", "Meek", "Pack")

def load():
    return json.loads((Path(__file__).resolve().parents[1] / "data" / "cymru.json").read_text(encoding="utf-8"))

def validate(rows):
    if not isinstance(rows, list) or not rows:
        return ["nonempty lead list required"]
    errors, seen = [], set()
    fields = ("institution","title","locator","url","observation","limitation","next_action","dependency_group")
    for row in rows:
        if not isinstance(row, dict):
            errors.append("invalid lead")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or len(ident) != 4 or ident[0] != "Y" or not ident[1:].isascii() or not ident[1:].isdigit():
            errors.append("invalid ID")
            continue
        if ident in seen:
            errors.append(f"{ident}: duplicate ID")
        seen.add(ident)
        for field in fields:
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{ident}: missing {field}")
        try:
            parts = urlsplit(row["url"])
            if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
                raise ValueError("unsafe URL")
        except (ValueError, KeyError, TypeError, AttributeError):
            errors.append(f"{ident}: invalid URL")
        track = row.get("track")
        if not isinstance(track, str) or track not in TRACKS:
            errors.append(f"{ident}: invalid track")
        if row.get("review") != "catalog_or_summary":
            errors.append(f"{ident}: unsupported review")
        for flag in ("primary_record_acquired","founder_link_established"):
            if row.get(flag) is not False:
                errors.append(f"{ident}: unsupported {flag}")
    return errors

def plan(rows, branch=None, track=None):
    errors = validate(rows)
    if errors:
        raise ValueError("; ".join(errors))
    if branch is not None and branch not in BRANCHES:
        raise ValueError("unknown branch")
    if track is not None and track not in TRACKS:
        raise ValueError("unknown track")
    selected = [r for r in rows if track is None or r["track"] == track]
    return {"branch":branch, "selection_basis":"shared research leads, not surname matches",
            "lead_count":len(selected), "dependency_groups":sorted({r["dependency_group"] for r in selected}),
            "founder_link_established":False, "primary_records_acquired":0,
            "next_steps":["Identify a historical ancestor from documented family records.",
                          "Resolve identity and historical jurisdiction using independent records.",
                          "Locate evidence of birthplace or migration before searching Welsh parishes."],
            "leads":selected}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", choices=BRANCHES)
    parser.add_argument("--track", choices=sorted(TRACKS))
    args = parser.parse_args()
    print(json.dumps(plan(load(), args.branch, args.track), indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
