# Φ PhiDesposyni

Open historical research into early Christian kinship, Magdalene traditions, European genealogies and Appalachian migration histories.

**Research question:** Can independently verifiable evidence establish a continuous genealogical connection between Jesus of Nazareth or Mary Magdalene (or their extended families) and historical Appalachian populations?

No such connection is established by this project. Literary depictions, biological descent, cultural transmission and population ancestry are separate hypotheses. No community or living individual is assigned a sacred pedigree or ranked by ancestry.

## R0.1

- [Research charter and nine divisions](docs/RESEARCH.md)
- [Evidence methodology](docs/METHODOLOGY.md)
- [Preliminary source registry](data/sources.json)
- [Claim ledger](data/claims.json)

Python 3.11+; no third-party runtime dependencies.

    python -m phidesposyni
    python -m unittest discover -s tests -v

The validator checks internal consistency, not historical truth. Sources are preliminary leads, not exhaustive literature reviews. Contributions should include precise citations, limitations, counterevidence and explicit unresolved gaps. No private pedigrees, personal DNA, or claims about living individuals without consent.

Existing repository license retained.

## R0.2 — Ancient witnesses

See [ancient witness methodology](docs/ANCIENT_WITNESSES.md) and [registry](data/ancient_witnesses.json). Run `python -m phidesposyni.witnesses`.

## R0.3 — Relationship graph

See [graph methodology](docs/RELATIONSHIP_GRAPH.md) and [graph registry](data/relationship_graph.json). Run `python -m phidesposyni.graph` or `python -m phidesposyni.graph --route R003` to inspect evidence gaps.

## R0.4 — Operation Appalachia

See [acquisition protocol](docs/OPERATION_APPALACHIA.md) and [archival leads](data/appalachia.json). Run `python -m phidesposyni.appalachia --region Kentucky`.

## R0.5 — Desposyni Atlas

Build the mobile-friendly static research atlas with `python -m phidesposyni.atlas --output site`. See [Atlas guide](docs/ATLAS.md) and [Operation Cymru founder note](data/founder.json). The note is self-reported oral history, not verified genealogy.

## R0.6 — Operation Cymru

See [Welsh migration and archive research](docs/OPERATION_CYMRU.md). Run `python -m phidesposyni.cymru --branch Rowe --track us_records`. Shared leads are not surname matches.

## R0.7 — Documentary genealogy

See [documentary review gate](docs/DOCUMENTARY_GENEALOGY.md). Run `python -m phidesposyni.genealogy`. The historical registry is empty; synthetic tests demonstrate the gate without asserting actual genealogy.

## R0.8 — Migration atlas

See [geographic schematic and evidence legend](docs/MIGRATION_ATLAS.md). Run `python -m phidesposyni.migrations` and rebuild the Atlas. Connections are independent illustrations, not a continuous genealogy or voyage.

## R0.9 — Historical record preservation

See [acquisition protocol](docs/RECORD_ACQUISITION.md) and [specimen manifest](data/acquisitions.json). Run `python -m phidesposyni.acquisitions` to verify the two preserved excerpt files. Original images remain unacquired.
