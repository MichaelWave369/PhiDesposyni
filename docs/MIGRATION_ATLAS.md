# R0.8 — Interactive migration atlas

Seven independent connections across eleven illustrative geographical anchors. The map is an equirectangular Atlantic coordinate schematic, not a coastline map, historical boundary map, navigation chart or reconstruction of actual voyages. Approximate anchors represent places or broad regions, not individual residences. Connectors are straight and do not represent itineraries, distances, timing or a continuous migration chain.

- Solid green: a documented historical movement, scoped to the previously indexed Library of Congress chronology for 1654.
- Dashed blue: historical migration or settlement context, not a documented individual trip.
- Dotted amber: unresolved research hypothesis, no dated voyage asserted.

All routes have an evidence-status label, limitations, source links and date or explicit unknown. Welsh Tract dates describe the indentures, not a journey. The industrial track is undated at individual journey level. The era selector, existing search/status filter and clickable SVG connections work together; text cards remain available without JS. Use the migration records' links to inspect sources. No new historical research is claimed: the map visualizes existing R0.1/R0.4/R0.6 material. No founder ancestry or biological descent inferred. The documentary registry remains separate.

    python -m phidesposyni.migrations
    python -m phidesposyni.migrations --status hypothesis
    python -m phidesposyni.atlas --output site

CI verifies registry structure, anchors, output and reference integrity. Manual browser checks of touch, keyboard and filter interactions remain outstanding; there is no calibrated coastline layer or GIS route geometry yet.
