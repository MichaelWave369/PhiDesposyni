import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

STATUSES = {"documented", "attested_in_source", "unverified", "disputed", "refuted"}
KINDS = {"ancient_text", "scholarship", "archive_guide", "project_report", "secondary"}
REVIEWS = {"preliminary", "full_text_reviewed"}

def validate(sources, claims):
    errors = []
    def index(rows, fields, prefix):
        ids = set()
        for row in rows:
            ident = row.get("id", "")
            if not isinstance(ident, str) or not ident.startswith(prefix) or not ident[len(prefix):].isdigit():
                errors.append(f"invalid ID: {ident}")
                continue
            if ident in ids:
                errors.append(f"duplicate ID: {ident}")
            ids.add(ident)
            for field in fields:
                if not isinstance(row.get(field), str) or not row[field].strip():
                    errors.append(f"{ident}: missing {field}")
        return ids
    source_ids = index(sources, ("title", "kind", "url", "locator", "limitation", "review"), "S")
    index(claims, ("statement", "status", "limitation"), "C")
    for source in sources:
        url = urlparse(source.get("url", "") if isinstance(source.get("url"), str) else "")
        if url.scheme != "https" or not url.netloc:
            errors.append(f"{source.get('id')}: invalid source URL")
        if source.get("kind") not in KINDS or source.get("review") not in REVIEWS:
            errors.append(f"{source.get('id')}: invalid source classification")
    for claim in claims:
        ident = claim.get("id")
        status = claim.get("status")
        if status not in STATUSES:
            errors.append(f"{ident}: invalid status")
        for field in ("support", "challenge"):
            refs = claim.get(field)
            if not isinstance(refs, list) or any(not isinstance(ref, str) for ref in refs):
                errors.append(f"{ident}: invalid {field} references")
                continue
            if len(set(refs)) != len(refs) or set(refs) - source_ids:
                errors.append(f"{ident}: duplicate or unknown {field} reference")
        if status in {"documented", "attested_in_source"} and not claim.get("support"):
            errors.append(f"{ident}: supporting source required")
        if status in {"disputed", "refuted"} and not claim.get("challenge"):
            errors.append(f"{ident}: challenge source required")
    return errors

def main():
    root = Path(__file__).resolve().parents[1] / "data"
    sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
    claims = json.loads((root / "claims.json").read_text(encoding="utf-8"))
    errors = validate(sources, claims)
    if errors:
        print("\n".join(errors))
        return 1
    print(f"{len(sources)} sources; {len(claims)} claims; structural validation passed")
    for status, count in sorted(Counter(c["status"] for c in claims).items()):
        print(f"{status}: {count}")
    print("This validates structure, not historical truth.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
