# R0.3 — Relationship graph and gap audit

A directed graph of research entities and candidate relationships, not a verified family tree. Nodes may represent historical individuals, reported individuals, hypothetical individuals, groups or events. The two reported grandsons are a collective node to avoid inventing identities or an intermediate parent.

| Route | Interpretation | Current result |
|---|---|---|
| R001 | Proposed direct Jesus descent | Unestablished |
| R002 | Proposed direct Magdalene descent | Unestablished |
| R003 | Proposed collateral Jude tradition | Unestablished |
| R004 | Colonial settlement context | Not a genealogy |

The JSON registry contains 10 nodes, 11 edges and 4 named routes. References resolve to existing claim or ancient-witness IDs. A reference identifies the relevant claim or witness, not necessarily evidence in favor of the relationship. Each edge records a limitation.

Run:

    python -m phidesposyni.graph
    python -m phidesposyni.graph --route R003
    python -m unittest discover -s tests -v

The audit checks directed route continuity and rejects cyclic routes, invalid IDs and unknown references. A route is only a proposed sequence; no search algorithm may silently insert missing edges. All non-parentage edges and all non-documented statuses block a biological descent conclusion. R0.3 intentionally rejects even a claimed documented biological parent edge because the existing source schema lacks independently assessed parent-child records. A future schema must explicitly model identity, chronology, original records and review before permitting such edges. A documented settlement claim cannot be used as parentage evidence.

The current data is an internal representation of R0.1 and R0.2, not newly verified historical research. The Merovingian and Appalachian links are placeholders for questions, not assertions of ancestral relationships. No private or living individual is included. The software validates internal structure, not source authenticity.
