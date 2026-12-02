"""Validate textual provenance without asserting biological descent."""
import json
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse

TRACKS = {"collateral_kinship", "magdalene_role", "reported_descendants", "marriage_interpretation"}
KINDS = {"physical_manuscript", "preserving_work", "later_copies"}

def date_range(value):
    return (isinstance(value, list) and len(value) == 2
            and all(type(n) is int for n in value)
            and 1 <= value[0] <= value[1] <= 600)

def validate_witnesses(rows):
    if not isinstance(rows, list) or not rows:
        return ["nonempty list required"]
    errors, seen = [], set()
    for row in rows:
        if not isinstance(row, dict):
            errors.append("object required")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or len(ident) != 4 or ident[0] != "W" or not ident[1:].isascii() or not ident[1:].isdigit():
            errors.append("invalid ID")
            continue
        if ident in seen:
            errors.append(f"{ident}: duplicate")
        seen.add(ident)
        for field in ("work", "locator", "url", "observation", "limitation", "dependency_group"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{ident}: missing {field}")
        url = row.get("url")
        if not isinstance(url, str) or urlparse(url).scheme != "https" or not urlparse(url).netloc:
            errors.append(f"{ident}: invalid URL")
        date = row.get("composition_ce")
        if not date_range(date):
            errors.append(f"{ident}: invalid composition date")
        carrier = row.get("carrier")
        if not isinstance(carrier, dict):
            errors.append(f"{ident}: missing carrier")
        else:
            kind, cd = carrier.get("kind"), carrier.get("date_ce")
            if not isinstance(kind, str) or kind not in KINDS:
                errors.append(f"{ident}: invalid carrier kind")
            elif kind == "later_copies":
                if cd is not None:
                    errors.append(f"{ident}: unassessed carrier date must be null")
            elif not date_range(cd) or (date_range(date) and cd[1] < date[0]):
                errors.append(f"{ident}: invalid carrier chronology")
            if not isinstance(carrier.get("description"), str) or not carrier["description"].strip():
                errors.append(f"{ident}: missing transmission description")
        if not isinstance(row.get("track"), str) or row["track"] not in TRACKS:
            errors.append(f"{ident}: invalid track")
        if row.get("assessment") != "textual_attestation":
            errors.append(f"{ident}: unsupported assessment")
        if row.get("review") != "passage_or_catalog_review":
            errors.append(f"{ident}: unsupported review level")
    return errors

def summary(rows):
    errors = validate_witnesses(rows)
    if errors:
        raise ValueError("; ".join(errors))
    return {"witness_count": len(rows), "dependency_tags": dict(sorted(Counter(r["dependency_group"] for r in rows).items())), "biological_edges_established": 0}

def load_witnesses():
    return json.loads((Path(__file__).resolve().parents[1] / "data" / "ancient_witnesses.json").read_text(encoding="utf-8"))

def main():
    rows = load_witnesses()
    errors = validate_witnesses(rows)
    if errors:
        print("\n".join(errors))
        return 1
    print(json.dumps(summary(rows), indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
