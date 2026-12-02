"""Schematic geographic atlas; no inferred travel paths or genealogical links."""
import argparse
import html
import json
import math
from pathlib import Path

STATUSES = {"documented_movement", "historical_context", "hypothesis"}
ERAS = {"colonial", "industrial", "undated"}
# Scope is the Atlantic study area, not a world map or a historical boundary map.
BOUNDS = (-95, 45, -15, 65)

def text(v):
    return isinstance(v, str) and bool(v.strip())

def index(rows, prefix, errors):
    out = {}
    if not isinstance(rows, list) or not rows:
        errors.append(f"{prefix}: nonempty list required")
        return out
    for row in rows:
        if not isinstance(row, dict):
            errors.append(f"{prefix}: object required")
            continue
        key = row.get("id")
        if not isinstance(key, str) or len(key) != 4 or key[0] != prefix or not key[1:].isascii() or not key[1:].isdigit():
            errors.append(f"{prefix}: invalid ID")
            continue
        if key in out:
            errors.append(f"{key}: duplicate ID")
        out[key] = row
    return out

def valid_coord(v, lo, hi):
    return type(v) in (int, float) and math.isfinite(v) and lo <= v <= hi

def validate(data, claims, archives, cymru):
    if not isinstance(data, dict):
        return ["migration registry object required"]
    errors = []
    places = index(data.get("places"), "L", errors)
    routes = index(data.get("routes"), "M", errors)
    refs = {r["id"]:r for group in (claims, archives, cymru) for r in group}
    for key, p in places.items():
        if not text(p.get("label")) or p.get("precision") != "illustrative_anchor":
            errors.append(f"{key}: invalid place label or precision")
        if not valid_coord(p.get("lon"), BOUNDS[0], BOUNDS[1]) or not valid_coord(p.get("lat"), BOUNDS[2], BOUNDS[3]):
            errors.append(f"{key}: coordinate outside atlas bounds")
    for key, r in routes.items():
        a, b = r.get("from"), r.get("to")
        if not isinstance(a, str) or not isinstance(b, str) or a == b or a not in places or b not in places:
            errors.append(f"{key}: invalid endpoints")
        for f in ("title", "observation", "limitation"):
            if not text(r.get(f)):
                errors.append(f"{key}: missing {f}")
        status, era = r.get("status"), r.get("era")
        if not isinstance(status, str) or status not in STATUSES or not isinstance(era, str) or era not in ERAS:
            errors.append(f"{key}: invalid status or era")
            continue
        d = r.get("date_ce")
        if "date_ce" not in r or (d is not None and not (isinstance(d, list) and len(d) == 2 and all(type(n) is int for n in d) and 1 <= d[0] <= d[1] <= 2026)):
            errors.append(f"{key}: invalid date")
        if status == "hypothesis" and (d is not None or era != "undated"):
            errors.append(f"{key}: hypothesis must remain undated")
        if r.get("individual_descent_established") is not False:
            errors.append(f"{key}: migration cannot establish individual descent")
        ids = r.get("references")
        if not isinstance(ids, list) or not ids or any(not isinstance(i, str) or i not in refs for i in ids):
            errors.append(f"{key}: invalid references")
            continue
        if len(set(ids)) != len(ids):
            errors.append(f"{key}: duplicate reference")
        if status == "hypothesis" and not any(i.startswith("C") and refs[i].get("status") == "unverified" for i in ids):
            errors.append(f"{key}: unresolved claim required")
        if status == "historical_context" and not any(i.startswith(("A","Y")) for i in ids):
            errors.append(f"{key}: archival context required")
        # R0.8 only supports the specific movement already recorded in A001.
        # Prevent generic references being promoted into a documented movement.
        if status == "documented_movement" and (ids != ["A001"] or a != "L008" or b != "L009" or d != [1654,1654] or era != "colonial" or r.get("title") != "Jewish refugees from Dutch Brazil"):
            errors.append(f"{key}: documented movement not supported by this reviewed mapping")
    return errors

def esc(v):
    return html.escape(str(v), quote=True)

def project(p):
    # Equirectangular schematic with padding for labels.
    return (40 + (p["lon"] - BOUNDS[0]) / (BOUNDS[1] - BOUNDS[0]) * 820,
            30 + (BOUNDS[3] - p["lat"]) / (BOUNDS[3] - BOUNDS[2]) * 390)

def svg(data):
    places = {p["id"]:p for p in data["places"]}
    out = ['<svg class="migration-map" viewBox="0 0 900 450" role="group" aria-label="Atlantic geographic schematic, approximate anchors and connections, not actual itineraries">']
    for lon in (-90,-60,-30,0,30):
        x,_ = project({"lon":lon,"lat":0})
        out.append(f'<path class="map-grid" d="M{x:.1f} 30V420"/><text x="{x:.1f}" y="438" text-anchor="middle">{lon}°</text>')
    for lat in (0,20,40,60):
        _,y = project({"lon":0,"lat":lat})
        out.append(f'<path class="map-grid" d="M40 {y:.1f}H860"/><text x="35" y="{y:.1f}" text-anchor="end">{lat}°</text>')
    out.append('<text x="465" y="290" class="ocean-label" text-anchor="middle">ATLANTIC OCEAN</text>')
    for r in data["routes"]:
        x1,y1 = project(places[r["from"]]); x2,y2 = project(places[r["to"]])
        # Straight connector has no navigational meaning.
        out.append(f'<a class="map-route {esc(r["status"])}" data-route="{esc(r["id"])}" href="#{esc(r["id"])}" aria-label="{esc(r["title"])}"><title>{esc(r["title"])} — {esc(r["status"])}</title><path class="route-hit" d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}"/><path class="route-line" d="M{x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}"/></a>')
    for p in places.values():
        x,y = project(p)
        out.append(f'<circle class="map-anchor" cx="{x:.2f}" cy="{y:.2f}" r="3.5"><title>{esc(p["label"])}</title></circle>')
    # Sparse labels avoid overlapping regional anchors. All precise labels appear in cards.
    for label, lon, lat in [("North America",-78,53),("Europe",4,60),("Levant",34,25),("Brazil",-35,-12)]:
        x,y = project({"lon":lon,"lat":lat})
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle">{label}</text>')
    out.append('</svg>')
    return "".join(out)

def load():
    root = Path(__file__).resolve().parents[1] / "data"
    def read(n):
        return json.loads((root / (n + ".json")).read_text(encoding="utf-8"))
    return read("migrations"), read("claims"), read("appalachia"), read("cymru")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", choices=sorted(STATUSES))
    args = parser.parse_args()
    data, claims, archives, cymru = load()
    errors = validate(data, claims, archives, cymru)
    if errors:
        parser.error("; ".join(errors))
    rows = [r for r in data["routes"] if args.status is None or r["status"] == args.status]
    print(json.dumps({"routes":rows, "individual_descent_established":False}, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
