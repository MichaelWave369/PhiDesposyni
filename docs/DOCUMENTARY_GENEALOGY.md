# R0.7 — Documentary genealogy engine

This module stages individually identified historical people, source-specific records and candidate parent-child edges for human review. Production registry is deliberately empty; the only example records are fictional test fixtures, explicitly rejected by default. No new information about the founder or relatives is published.

## Gate

Each record needs repository, collection, locator, date, HTTPS reference, content SHA-256, origin/dependency group, assertion, observation, limitation and review status. The digest is a declared provenance field, not a verified file hash in this release. Acquisition and independent verification of originals are R0.9 work. A reviewed original must have a review note. Identity review is an explicit human assertion, not an automated match: same names and surnames never merge people.

A candidate becomes eligible for human review only when identity is reviewed, the conservative 12-year chronological separation screen passes, and at least two reviewed original records explicitly support biological parentage with differing declared origin groups and digests. This is a minimum gate, not a proof standard. A record predating the child's earliest possible birth cannot qualify. Any contradictory record for the pair, even unreviewed, or reversed support blocks the gate; no automatic conflict override. Shared origin and digest checks are not a full dependency analysis. Records must be manually assessed for source reliability, chronology, informant knowledge and independent corroboration.

The chain audit rejects disconnected or cyclic sequences and requires every step to pass the gate before reporting eligibility. Neither gate nor chain certifies biological parentage/descent. The R0.3 historical graph remains unchanged and cannot import these candidate edges as established facts. The module does not verify original document bytes, reviewer identity or the truth of declared record metadata. No actual acquired records or resolved historical family relationships yet.

Run:

    python -m phidesposyni.genealogy
    python -m unittest discover -s tests -v

Historical data must concern deceased individuals; do not publish private information or genetic records. Review provenance and redistribution rights before adding anything.
