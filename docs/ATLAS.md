# R0.5 — Desposyni Atlas

Generate the complete static site using Python 3.11+ with no runtime dependencies:

    python -m phidesposyni.atlas --output site
    python -m http.server 8000 --directory site

Open http://localhost:8000. The atlas contains the existing claim ledger, source citations, dated witnesses, route audit and Appalachian acquisition registry. Search and status filtering are progressive enhancements; all records are visible without JavaScript. No external JavaScript, fonts, tracking or API calls. The geography is textual region indexing, not a calibrated map; geographic visualization and browser-based UI testing remain future work.

The founder's Operation Cymru note is self-reported oral history, intentionally separate from the evidence graph. The founder authorized public publication of the four surnames and grandmothers' Welsh oral tradition. No full relative names, dates, addresses or genetic records were supplied to the public note. Do not infer a sacred pedigree from it.

CI builds a downloadable static site artifact. To publish, enable GitHub Pages in repository Settings > Pages > Build and deployment > Source: GitHub Actions, then run the manual Publish Desposyni Atlas workflow from main. Pages enablement is not assumed and no live URL is claimed until the deployment succeeds.

The source material remains preliminary; the atlas does not independently authenticate manuscripts or genealogical records. The tests cover generator output, anchors, escaping, validation and data separation, not browser interaction.
