"""Typed, directed research graph. Connectivity is not evidence of descent."""
import argparse
import json
from pathlib import Path

NODE_KINDS = {"historical_person", "reported_person", "reported_group",
              "hypothetical_person", "historical_group", "historical_event"}
PERSON_KINDS = {"historical_person", "reported_person"}
RELATION_STATUS = {
    "reported_kinship": {"attested"},
    "reported_descendants": {"attested"},
    "association": {"attested"},
    "biological_parent": {"hypothesis", "documented"},
    "genealogical_gap": {"unresolved"},
    "participation": {"documented"},
    "research_question": {"hypothesis"},
}

def load():
    root = Path(__file__).resolve().parents[1] / "data"
    def read(name):
        return json.loads((root / name).read_text(encoding="utf-8"))
    return read("relationship_graph.json"), read("claims.json"), read("ancient_witnesses.json")

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def index(rows, prefix, errors):
    result = {}
    if not isinstance(rows, list):
        errors.append(f"{prefix}: list required")
        return result
    for row in rows:
        if not isinstance(row, dict):
            errors.append(f"{prefix}: object required")
            continue
        ident = row.get("id")
        if not isinstance(ident, str) or len(ident) != 4 or ident[0] != prefix or not ident[1:].isascii() or not ident[1:].isdigit():
            errors.append(f"{prefix}: invalid ID")
            continue
        if ident in result:
            errors.append(f"{ident}: duplicate ID")
        result[ident] = row
    return result

def validate(graph, claims, witnesses):
    if not isinstance(graph, dict):
        return ["graph object required"]
    errors = []
    ns = index(graph.get("nodes"), "N", errors)
    es = index(graph.get("edges"), "E", errors)
    rs = index(graph.get("routes"), "R", errors)
    cs = index(claims, "C", errors)
    ws = index(witnesses, "W", errors)
    for ident, n in ns.items():
        if not nonempty(n.get("label")) or not isinstance(n.get("kind"), str) or n["kind"] not in NODE_KINDS:
            errors.append(f"{ident}: invalid node")
    for ident, e in es.items():
        a, b = e.get("source"), e.get("target")
        if not isinstance(a, str) or not isinstance(b, str) or a not in ns or b not in ns or a == b:
            errors.append(f"{ident}: invalid endpoints")
            continue
        rel, status = e.get("relation"), e.get("status")
        if not isinstance(rel, str) or not isinstance(status, str) or status not in RELATION_STATUS.get(rel, set()):
            errors.append(f"{ident}: invalid relation/status")
            continue
        if not nonempty(e.get("limitation")):
            errors.append(f"{ident}: missing limitation")
        refs = e.get("references")
        if not isinstance(refs, list) or not refs or any(not isinstance(r, str) for r in refs):
            errors.append(f"{ident}: references required")
            continue
        if len(set(refs)) != len(refs) or any(r not in cs and r not in ws for r in refs):
            errors.append(f"{ident}: duplicate or unknown reference")
        if status == "attested" and not any(r in ws or cs.get(r, {}).get("status") == "attested_in_source" for r in refs):
            errors.append(f"{ident}: textual witness required")
        if status == "documented" and not any(cs.get(r, {}).get("status") == "documented" for r in refs):
            errors.append(f"{ident}: documented claim required")
        if rel == "biological_parent" and status == "documented":
            # R0.3 has no independently reviewed parent-child evidence type.
            # A future schema must explicitly add one; unrelated documented claims cannot qualify.
            errors.append(f"{ident}: documented biological parentage unsupported in R0.3")
        if rel == "biological_parent" and (ns[a].get("kind") not in PERSON_KINDS | {"hypothetical_person"} or ns[b].get("kind") not in PERSON_KINDS | {"hypothetical_person"}):
            errors.append(f"{ident}: parentage requires individual endpoints")
    for ident, route in rs.items():
        start, end, seq = route.get("start"), route.get("end"), route.get("edges")
        if not nonempty(route.get("label")) or not isinstance(start, str) or not isinstance(end, str) or start not in ns or end not in ns or start == end:
            errors.append(f"{ident}: invalid route endpoints or label")
            continue
        if not isinstance(seq, list) or not seq or any(not isinstance(e, str) or e not in es for e in seq):
            errors.append(f"{ident}: invalid route edges")
            continue
        cursor, visited = start, {start}
        for eid in seq:
            e = es[eid]
            target = e.get("target")
            if e.get("source") != cursor or not isinstance(target, str) or target in visited:
                errors.append(f"{ident}: disconnected or cyclic route")
                break
            visited.add(target)
            cursor = target
        if cursor != end:
            errors.append(f"{ident}: route does not reach endpoint")
    return errors

def audit(graph, claims, witnesses, route_id):
    errors = validate(graph, claims, witnesses)
    if errors:
        raise ValueError("; ".join(errors))
    routes = {r["id"]: r for r in graph["routes"]}
    if route_id not in routes:
        raise ValueError(f"unknown route: {route_id}")
    route = routes[route_id]
    edges = {e["id"]: e for e in graph["edges"]}
    blockers = []
    for eid in route["edges"]:
        e = edges[eid]
        if e["relation"] != "biological_parent" or e["status"] != "documented":
            blockers.append({"edge": eid, "relation": e["relation"], "status": e["status"],
                             "references": e["references"], "limitation": e["limitation"]})
    return {"route": route_id, "label": route["label"], "start": route["start"],
            "end": route["end"], "connected_research_route": True,
            "biological_descent_established": not blockers, "blockers": blockers}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", help="audit a named research route")
    args = parser.parse_args()
    graph, claims, witnesses = load()
    errors = validate(graph, claims, witnesses)
    if errors:
        print("\n".join(errors))
        return 1
    try:
        reports = [audit(graph, claims, witnesses, r["id"]) for r in graph["routes"]] if args.route is None else [audit(graph, claims, witnesses, args.route)]
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({"nodes": len(graph["nodes"]), "edges": len(graph["edges"]), "routes": reports}, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
