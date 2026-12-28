# Provenance and limits

| Component | Origin | What can be checked |
|---|---|---|
| prompts/screening.txt, model.stage | New reconstruction from the final three-step criteria (four alternatives in step three) and Fig. 1 | Stage logic on reviewed facts. Historical screening queries, human decisions and model calls cannot be replayed from this package. |
| prompts/extraction_v2.6.txt | Reconstructed template shared with the v1.0 data README. The scope paragraph follows Fig. 1. | Reconstructed template. The exact original model inputs are unavailable. The 21 keys are candidates, not 24 released variables. |
| model.py, research.py | Research implementation based on the current Judge request structure and observed JSON workflow | UTF-8 plain text, one request per document, non-streaming, temperature 0, system and user messages. These settings describe this implementation only. The strict JSON reader rejects malformed or duplicate keys rather than recovering them. No desktop configuration, model routing, GUI, prompt history or proprietary libraries are required. |
| data.py | Rebuilt from final study rules, coding records and data dictionary | Conversion of human-reviewed records, classification priority and cross-field checks. Individual corrections, translated identifiers and assignments require review. The release round-trip is a serialization test. |
| tests/schema.csv | Four columns of the local release dictionary | Self-contained synthetic demonstration without case rows. |
| plot2.py, plot3.py | Adapted from the study’s final four-panel and case-type plotting scripts | Figure counts and layout. Local paths, private layout helpers, audit files and preview outputs were removed. |
| tests | New mock, boundary and regression tests | Released aggregates, not independent scientific validation. |

The public CSV does not contain psychiatric findings, stage evidence or incident-specific recoding. The 21 impairment findings, the two priority overrides and the earliest-incident checks require restricted adjudication records. A fresh model run may generate different outputs. No part of this repository claims to regenerate the original 93 human-reviewed cases from raw documents alone.
