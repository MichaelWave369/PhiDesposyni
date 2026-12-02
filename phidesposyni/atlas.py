"""Build an offline-capable static research atlas from validated registries."""
import argparse
import html
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from .__main__ import validate as validate_registry
from .witnesses import validate_witnesses
from .graph import validate as validate_graph, audit
from .appalachia import validate as validate_appalachia
from .cymru import validate as validate_cymru
from .migrations import validate as validate_migrations, svg as migration_svg

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))

def esc(value):
    return html.escape(str(value), quote=True)

def link(url, title):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        raise ValueError("unsafe citation URL")
    return f'<a href="{esc(url)}" rel="noreferrer noopener">{esc(title)}</a>'

def article(ident, title, status, body):
    return (f'<article class="record" id="{esc(ident)}" data-status="{esc(status)}">'
            f'<div class="meta">{esc(ident)} · {esc(status.replace("_", " "))}</div>'
            f'<h3>{esc(title)}</h3>{body}</article>')

def para(value):
    return f"<p>{esc(value)}</p>"

def section(ident, label, body):
    return f'<section id="{ident}" aria-labelledby="{ident}-title"><h2 id="{ident}-title">{esc(label)}</h2>{body}</section>'

def refs(ids):
    return " ".join(f'<a href="#{esc(i)}">{esc(i)}</a>' for i in ids) or "None recorded"

def date_text(value):
    if value is None:
        return "Date not assessed"
    return str(value[0]) if value[0] == value[1] else f"{value[0]}–{value[1]}"

def founder_errors(note):
    if not isinstance(note, dict) or set(note) != {"author","status","scope","branches","limitation"}:
        return ["unexpected founder fields"]
    if note["author"] != "MichaelWave369" or note["status"] != "self_reported_family_history":
        return ["founder attribution/status changed"]
    if not isinstance(note["scope"], str) or not note["scope"].strip() or not isinstance(note["limitation"], str) or not note["limitation"].strip():
        return ["missing founder scope or limitation"]
    expected = [("Paternal grandfather","Hughes"),("Paternal grandmother","Rowe"),("Maternal grandfather","Meek"),("Maternal grandmother","Pack")]
    rows = note["branches"]
    if not isinstance(rows, list) or len(rows) != 4:
        return ["four branches required"]
    for row, (side, surname) in zip(rows, expected):
        if not isinstance(row, dict) or set(row) != {"side","surname","oral_history"} or row["side"] != side or row["surname"] != surname or not isinstance(row["oral_history"], str) or not row["oral_history"].strip():
            return ["invalid founder branch"]
    return []

def render(sources, claims, witnesses, graph, leads, founder, cymru, *, migrations=None):
    errors = (validate_registry(sources, claims) + validate_witnesses(witnesses)
              + validate_graph(graph, claims, witnesses) + validate_appalachia(leads)
              + founder_errors(founder) + validate_cymru(cymru))
    if errors:
        raise ValueError("; ".join(errors))
    if migrations is not None:
        errors = validate_migrations(migrations, claims, leads, cymru)
        if errors:
            raise ValueError("; ".join(errors))
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    reports = [audit(graph, claims, witnesses, r["id"]) for r in graph["routes"]]
    route_cards = []
    for route, report in zip(graph["routes"], reports):
        steps = [f'<li><strong>{esc(nodes[route["start"]]["label"])}</strong></li>']
        for eid in route["edges"]:
            edge = edges[eid]
            steps.append(f'<li><span class="meta">{esc(eid)} · {esc(edge["relation"])} · {esc(edge["status"])}</span>'
                         f'<p>{esc(edge["limitation"])}</p><p>References: {refs(edge["references"])}</p>'
                         f'<strong>{esc(nodes[edge["target"]]["label"])}</strong></li>')
        verdict = "Biological descent not established" if not report["biological_descent_established"] else "Review required"
        route_cards.append(article(route["id"], route["label"], "unresolved", para(verdict) + "<ol class='route'>" + "".join(steps) + "</ol>"))
    claim_cards = [article(c["id"], c["statement"], c["status"], para(c["limitation"])
                     + f'<p>Supporting or relevant sources: {refs(c["support"])}</p><p>Challenges: {refs(c["challenge"])}</p>') for c in claims]
    source_cards = [article(s["id"], s["title"], s["review"], para(s["locator"]) + para(s["limitation"]) + para(s["kind"]) + link(s["url"], "Open source")) for s in sources]
    witness_cards = [article(w["id"], w["work"], w["assessment"], para("Composition CE: " + date_text(w["composition_ce"]))
                      + para(w["locator"]) + para(w["observation"]) + para(w["limitation"])
                      + para("Carrier: " + w["carrier"]["description"]) + para("Dependency: " + w["dependency_group"])
                      + link(w["url"], "Open witness reference")) for w in sorted(witnesses, key=lambda w:(w["composition_ce"][0],w["id"]))]
    lead_cards = [article(a["id"], a["title"], a["review"], para(a["institution"] + " · " + ", ".join(a["regions"]))
                   + para("Event or coverage CE: " + date_text(a["event_ce"])) + para(a["locator"]) + para(a["observation"])
                   + para(a["limitation"]) + para("Next action: " + a["next_action"]) + para("Primary record: not acquired")
                   + link(a["url"], "Open archival lead")) for a in leads]
    cymru_cards = [article(y["id"], y["title"], y["review"], para(y["institution"] + " · " + y["track"].replace("_", " ")) + para(y["locator"]) + para(y["observation"]) + para(y["limitation"]) + para("Next action: " + y["next_action"]) + para("No founder-family connection established") + link(y["url"], "Open Welsh research lead")) for y in cymru]
    family = para("Founder: " + founder["author"]) + para(founder["limitation"]) + "".join(
        '<article class="family"><h3>' + esc(b["surname"]) + '</h3>' + para(b["side"]) + para(b["oral_history"]) + '</article>' for b in founder["branches"])
    migration_content = ""
    if migrations is not None:
        places = {p["id"]: p for p in migrations["places"]}
        cards = []
        for m in migrations["routes"]:
            card = article(m["id"], m["title"], m["status"],
                para(places[m["from"]]["label"] + " → " + places[m["to"]]["label"])
                + para("Era: " + m["era"] + " · Date CE: " + date_text(m["date_ce"]))
                + para(m["observation"]) + para(m["limitation"])
                + f'<p>References: {refs(m["references"])}</p>')
            cards.append(card.replace('class="record"', f'class="record migration-record" data-era="{esc(m["era"])}"', 1))
        legend = '<p class="map-legend"><span class="legend-documented">Solid: documented movement</span> · <span class="legend-context">Dashed: historical context</span> · <span class="legend-hypothesis">Dotted: hypothesis</span></p>'
        era = '<label id="migration-controls" hidden>Migration era <select id="migration-era"><option value="">All eras</option><option value="colonial">Colonial</option><option value="industrial">Industrial</option><option value="undated">Undated hypotheses</option></select></label>'
        migration_content = section("migration","Interactive migration atlas",para("Approximate geographic anchors and independent connections, not actual itineraries or a continuous family tree.") + legend + era + migration_svg(migrations) + "".join(cards))
    counts = [("Ancient witnesses",len(witnesses)),("Claim ledger",len(claims)),("Research routes",len(reports)),("Archival leads",len(leads)),("Welsh leads",len(cymru))]
    if migrations is not None:
        counts.append(("Migration connections", len(migrations["routes"])))
    metrics = '<div class="metrics">' + "".join(f'<div><strong>{n}</strong><span>{esc(label)}</span></div>' for label,n in counts) + '</div>'
    all_statuses = sorted({c["status"] for c in claims} | {s["review"] for s in sources} | {w["assessment"] for w in witnesses} | {a["review"] for a in leads} | {y["review"] for y in cymru} | {"unresolved"})
    if migrations is not None:
        all_statuses = sorted(set(all_statuses) | {m["status"] for m in migrations["routes"]})
    options = '<option value="">All statuses</option>' + "".join(f'<option value="{esc(s)}">{esc(s.replace("_"," "))}</option>' for s in all_statuses)
    controls = '<div class="controls" hidden id="controls"><label>Search research records<input id="search" type="search" placeholder="Surname, region, source…"></label><label>Evidence status<select id="status">' + options + '</select></label><button type="button" id="reset">Reset</button><p id="result" role="status"></p></div>'
    nav = '<nav aria-label="Sections">' + "".join(f'<a href="#{i}">{esc(t)}</a>' for i,t in [("routes","Routes"),("claims","Claims"),("witnesses","Witness timeline"),("archives","Archives"),("sources","Sources"),("cymru","Welsh archives"),("founder","Operation Cymru")]) + '</nav>'
    if migrations is not None:
        nav = nav.replace('</nav>', '<a href="#migration">Migration atlas</a></nav>')
    content = "".join([migration_content,section("routes","Relationship explorer","".join(route_cards)),section("claims","Claim ledger","".join(claim_cards)),section("witnesses","Ancient witness timeline (composition dates)","".join(witness_cards)),section("archives","Operation Appalachia","".join(lead_cards)),section("sources","Source registry","".join(source_cards)),section("cymru","Operation Cymru · Welsh research leads","".join(cymru_cards)),section("founder","Operation Cymru · Founder’s family history",family)])
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="description" content="Open historical evidence atlas, not a verified sacred pedigree.">'
            '<title>Φ Desposyni Atlas</title><link rel="stylesheet" href="atlas.css"><script defer src="atlas.js"></script></head>'
            '<body><header><p class="eyebrow">Φ369 Labs · R0.8</p><h1>Desposyni Atlas</h1><p>Ancient witnesses. Appalachian archives. Open evidence.</p>'
            '<p class="notice">No continuous biological descent from Jesus or Mary Magdalene to Appalachia has been established. Connected research routes are not verified family trees.</p>'
            + nav + '</header><main>' + metrics + controls + content + '</main><footer>Truth above slop · <a href="https://github.com/MichaelWave369/PhiDesposyni">Open repository</a></footer></body></html>\n')

def build(output):
    output = Path(output)
    document = render(read("sources"), read("claims"), read("ancient_witnesses"), read("relationship_graph"), read("appalachia"), read("founder"), read("cymru"), migrations=read("migrations"))
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(document, encoding="utf-8")
    for name in ("atlas.css", "atlas.js"):
        shutil.copyfile(ROOT / "web" / name, output / name)
    (output / ".nojekyll").touch()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="site")
    build(parser.parse_args().output)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
