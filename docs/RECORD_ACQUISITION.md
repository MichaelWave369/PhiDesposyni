# R0.9 — Historical record preservation

Two actual, short excerpts were transcribed from publicly displayed sources and preserved as UTF-8 LF files. Q001 is the opening clause of Eusebius III.20.1 in the 1890 McGiffert translation; Q002 is a sentence of modern US National Archives guidance on missing 1790 schedules. Each has a stable ID, exact locator, edition, URL, rights note, normalization description, original registry reference, byte length and SHA-256.

These are excerpts, not downloaded source-page bytes or complete primary document images. A digest verifies the preserved representation, not the original document, historical authenticity, author identity or the accuracy of the transcription. No living person's data, actual family pedigree or genetic material is included.

## Reproduce

    python -m phidesposyni.acquisitions
    python -m unittest discover -s tests -v

Inspect data/acquisitions.json and data/specimens. For future additions, acquire lawful original images, record repository and call number, access date, rights, bytes and hashes; retain originals separately from transcriptions. Compare transcription against the source and document reviewer and uncertainty. This release verifies only the existing excerpt types, not original images; no automatic upgrade into genealogy records is allowed. Original-image acquisition, identity review and a source-specific genealogical bridge remain outstanding.

The existing genealogy registry and historical graph are unchanged. Do not interpret successful checksum validation as historical proof.
