"""Verify preserved excerpt bytes and provenance; never certify source authenticity."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 2 * 1024 * 1024
KINDS = {"historical_translation_excerpt", "archival_guidance_excerpt"}

def load():
    def read(name):
        return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))
    return read("acquisitions"), read("ancient_witnesses"), read("appalachia")

def verify(rows, witnesses, archives, directory):
    if not isinstance(rows, list):
        return ["acquisition list required"]
    root = Path(directory).resolve()
    refs = {r["id"]:r for r in witnesses + archives}
    errors, seen = [], set()
    for row in rows:
        if not isinstance(row, dict):
            errors.append("acquisition object required")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or not re.fullmatch(r"Q[0-9]{3,}", ident):
            errors.append("invalid acquisition ID")
            continue
        if ident in seen:
            errors.append(f"{ident}: duplicate ID")
        seen.add(ident)
        for field in ("title","reference","url","locator","edition","rights","capture","limitation"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{ident}: missing {field}")
        ref = row.get("reference")
        if not isinstance(ref, str) or ref not in refs:
            errors.append(f"{ident}: unknown reference")
        try:
            u = urlsplit(row["url"])
            if u.scheme != "https" or not u.hostname or u.username or u.password:
                raise ValueError()
        except (KeyError, ValueError, TypeError, AttributeError):
            errors.append(f"{ident}: invalid URL")
        kind = row.get("kind")
        if not isinstance(kind, str) or kind not in KINDS or row.get("review") != "transcription_only":
            errors.append(f"{ident}: unsupported kind or review")
        elif isinstance(ref,str) and ((kind == "historical_translation_excerpt" and not ref.startswith("W")) or (kind == "archival_guidance_excerpt" and not ref.startswith("A"))):
            errors.append(f"{ident}: reference type mismatch")
        if row.get("path") != ident + ".txt":
            errors.append(f"{ident}: invalid specimen filename")
            continue
        size, digest = row.get("size"), row.get("sha256")
        if type(size) is not int or not 0 < size <= MAX_BYTES or not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest):
            errors.append(f"{ident}: invalid size or digest")
            continue
        path = root / row["path"]
        try:
            if path.is_symlink() or not path.is_file() or path.resolve().parent != root:
                raise ValueError("not a regular local specimen")
            with path.open("rb") as f:
                payload = f.read(MAX_BYTES + 1)
            if len(payload) != size or hashlib.sha256(payload).hexdigest() != digest:
                errors.append(f"{ident}: byte integrity mismatch")
            decoded = payload.decode("utf-8")
            if not decoded.strip() or "\r" in decoded or not decoded.endswith("\n"):
                errors.append(f"{ident}: invalid UTF-8 LF transcription")
        except (OSError, ValueError):
            errors.append(f"{ident}: unreadable or invalid specimen")
    return errors

def report(rows,witnesses,archives,directory):
    errors = verify(rows,witnesses,archives,directory)
    if errors:
        raise ValueError("; ".join(errors))
    return {"verified_excerpt_files":len(rows),"original_document_images_acquired":0,
            "source_authenticity_certified":False,"biological_parentage_certified":False,
            "specimens":[{"id":r["id"],"title":r["title"],"sha256":r["sha256"],"size":r["size"],"reference":r["reference"]} for r in rows]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.parse_args()
    try:
        result = report(*load(), ROOT / "data" / "specimens")
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
