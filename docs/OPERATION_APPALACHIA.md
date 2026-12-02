# R0.4 — Operation Appalachia

Work backward from historical records rather than forward from a legendary pedigree.

## Acquisition registry

- **A001 — Jewish refugees from Dutch Brazil:** [Library of Congress](https://www.loc.gov/exhibits/haventohome/timeline/haven-timeline_0.html); 1654 timeline. Locate passenger and congregation records; distinguish New Amsterdam arrivals from later migrations.
- **A002 — Huguenot arrivals:** [Library of Virginia](https://old.lva.virginia.gov/public/guides/rn16_biographical.htm); C.O. 5/1312, survey report 381, reel 37. Acquire the referenced list; transcribe entries with page references.
- **A003 — Manakin settlement:** [Library of Virginia](https://www.lva.virginia.gov/collections/dvb/bio/de-joux-benjamin); Benjamin de Joux biography; King William Parish. Locate parish and colonial papers; compare dates and named individuals.
- **A004 — Great Wagon Road:** [National Park Service](https://www.nps.gov/cowp/learn/education/otherresources.htm); Other Resources; Scots-Irish migration discussion. Find land, church and tax records in successive jurisdictions.
- **A005 — Wilderness Road:** [National Park Service](https://www.nps.gov/cuga/learn/historyculture/cumberland-gap.htm); Cumberland Gap history; 1775 trail. Compare settlement records, survey plats and historical jurisdictions.
- **A006 — Warriors' Path:** [National Park Service](https://www.nps.gov/cuga/learn/historyculture/warriors-path.htm); History of the trail. Consult Indigenous-authored histories and tribal historical offices before further interpretation.
- **A007 — Missing 1790 census schedules:** [National Archives](https://www.archives.gov/research/census/1790); 1790 Census Records; missing schedules and Virginia substitute. Search substitute state enumerations, tax lists and other independently dated records.
- **A008 — Personal property tax records:** [Library of Virginia](https://lva-virginia.libguides.com/personal-property-tax); Collection guide; county and independent city holdings. Select county and year; acquire images and record exact roll/page.
- **A009 — Kentucky county research guides:** [Kentucky Department for Libraries and Archives](https://kdla.ky.gov/Archives-and-Reference/Pages/Research-Guides.aspx); Research Guides; genealogy and land records. Confirm jurisdiction and date, then retrieve relevant historical records.
- **A010 — Kentucky tax lists:** [Kentucky Secretary of State](https://www.sos.ky.gov/land/resources/legislation/Pages/Tax-Lists.aspx); Early Kentucky tax lists, 1792–1840. Review year-specific tax law and match entries with deeds or probate.
- **A011 — Hancock County resources:** [Tennessee State Library and Archives](https://sharetngov.tnsosfiles.com.s3.amazonaws.com/tsla/history/county/facthancock.htm); County genealogical fact sheet. Check earliest record holdings and predecessor counties.
- **A012 — Grohse manuscript collection:** [Tennessee State Library and Archives](https://sharetngov.tnsosfiles.com.s3.amazonaws.com/tsla/history/manuscripts/mguide06.htm); Manuscript microfilm guide; William Paul Grohse papers. Inspect collection scope and original source citations; request relevant historical items.
- **A013 — Windows on the Past:** [Vardy Community History Museum](https://vardymuseum.org/resource/overbay-2005/); DruAnna Williams Overbay, 2005, resource description. Review historical accounts with community context and permission where needed.
- **A014 — DNA Evidence for a Colonial Jewish Settlement in Appalachia:** [Ethnic Studies Review](https://online.ucpress.edu/esr/article-abstract/42/1/95/34249/DNA-Evidence-for-a-Colonial-Jewish-Settlement-in?redirectedFrom=fulltext); 2019, vol. 42 issue 1, p. 95; abstract. Obtain full methods and independent critique; do not infer descent from named ancient people.

## Protocol

1. Start with a deceased historical person whose identity and jurisdiction can be assessed. Do not select people by perceived ethnicity or claimed sacred descent.
2. Establish the actual county boundary at the date of each record. Look for predecessor counties and alternate spellings without assuming same-name identity.
3. Acquire lawful copies of relevant records and log repository, collection, call number, image/page, record date, access date, transcription and limitations. Store checksums where redistribution is permitted.
4. Use independent corroboration and document contradictions. A household, surname, land transfer, race label, religious affiliation or migration route is not by itself a biological parent-child edge.
5. If records are missing, record the gap and use appropriate substitutes. The lost 1790 schedules are a concrete example; reconstructed Virginia lists are not federal originals.
6. Distinguish community history, genetic study claims, archival catalogs and acquired original records. No private or living person's data belongs in this public registry.

These 14 leads were checked against public web summaries or finding aids, not original record images. Date ranges describe events or collection/guide coverage as identified in the locator, not publication dates; unknown ranges remain null. No genealogical records have been acquired and no individual parentage established. The research graph remains unchanged. Full-text genetics study review, Irish and Welsh source-specific research, and actual historical pedigree acquisition remain open.

Run:

    python -m phidesposyni.appalachia --region Kentucky
    python -m phidesposyni.appalachia --kind record_gap
    python -m unittest discover -s tests -v

The CLI validates structure and filters archival leads, not the historical truth of the contents.
