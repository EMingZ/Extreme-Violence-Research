# Individual acts of extreme violence in China · research code

Research companion to *A dataset of individual acts of extreme violence in China based on criminal judgments* (93 cases, 24 fields). This is a portable research implementation, independent of the Judge desktop application. It does not include application sources, credentials, judgments or adjudication logs. See [Provenance](PROVENANCE.md) for which parts were reconstructed.

**Licence** · [PolyForm Noncommercial 1.0.0](LICENSE) · [Intellectual property and scope](NOTICE.md)

## Quick check without data or API access

From the repository root, run `python -m unittest discover -s tests -v`. Offline tests run with synthetic inputs. Four additional tests require the study data. Neither test mode calls an external model.

## Reproduce the data checks

Use Python 3.12. The validation, offline examples and tests use the standard library. From this directory, set D to a local copy of the data release containing dataset.csv and data_dictionary.csv. Keep private inputs and derived files outside this directory.

```sh
D=/path/to/data-release
python research.py validate "$D/dataset.csv" "$D/data_dictionary.csv"
EV_DATA="$D" python -m unittest discover -s tests -v
python -m pip install -r requirements.txt
python research.py figures "$D/dataset.csv" "$D/data_dictionary.csv" ../figure-output
```

The scripts read the input files without altering them. Use a new output path on each run. The figures command writes two figures as PNG, PDF and SVG. Install Times New Roman locally to match the manuscript typography. DejaVu Serif is the fallback. Font rendering may differ between machines. Figures and regression tests target version 1.0 only. Tests compare counts against fixed numerical expectations. Without EV_DATA, four dataset tests are skipped.

The JSON report gives case counts, label counts and cross-tabulations. Fig. 2c uses a pair of counts for each purpose, documented alone and the union with inferred labels. Fig. 2d uses the column total for each displayed offence. Of 11 cases with multiple recorded offences, two appear in more than one of the four displayed groups. Fig. 3 includes all 93 cases. Percentages use the size of each of the four main groups or all 93 cases for the pooled reference. Other and indeterminate show counts only. Forms can overlap. Review the data dictionary and dataset README before interpretation.

The public files support the main counts and cross-tabulations. Checks that require evidence about individual stages, the earliest qualifying incident or the basis for inferring substance influence rely on internal records. The published case types do not identify these subsets.

## Offline demonstration

These commands use synthetic text and prewritten mock responses. No network connection or account is needed. The test schema contains only the machine-readable columns of the v1.0 dictionary. Use the full dictionary for any substantive work.

```sh
mkdir ../demo-output
O=../demo-output
python research.py screen examples/judgment.txt "$O/screen.json" --response examples/stages.json
python research.py extract examples/judgment.txt "$O/candidates.json" --response examples/response.json
python research.py draft "$O/candidates.json" tests/schema.csv "$O/review.json"
python research.py encode examples/reviewed.json tests/schema.csv "$O/demo.csv"
python research.py validate "$O/demo.csv" tests/schema.csv
```

The fourth command uses an independently reviewed example. A model response cannot by itself generate a final row. Inspect review.json alongside the synthetic text and compare the reviewed object with examples/reviewed.json. The mock output intentionally omits the victim group that is identifiable from the text.

## Using new material

1. Supply UTF-8 text for one judgment or a directory of .txt files. For batch replay provide a directory of same-stem .json responses as --response. Use separate directories for screening and extraction. A batch stops at the first error. Earlier results remain in the output directory.
2. Screen suggestions follow stage order in Fig. 1. After the first two steps, any one of four alternatives suffices. The first three are on-the-spot selection, selection by a shared characteristic and knowing exposure of the public to serious physical danger. The fourth concerns distorted beliefs or perceptions linked to a mental disorder or substance use that affected target selection. It requires court_link or both target_link and impaired. Null means unresolved. Use the stage fields in examples/stages.json in place of the former aggregate target flag. These fields are internal to screening. A qualifying stage flags the case for inclusion. Every decision requires human review, including exclusions. Reconcile duplicate judgments and retain the most detailed source before extracting. Do not infer inclusion from an offence alone.
3. Extraction checks the reconstructed 21-key template. A review draft pairs the model candidates with an empty human coding form. The form requires the reconciled docket and approved translations for case_id and court. Use the data release crosswalk for existing cases. For new dockets, verify the identifiers manually.
4. Prepare a JSON list of the completed reviewed objects only. Use decision values include or exclude. For exclusions only docket and decision are needed. Each accepted case must contain all 24 fields, except that event_year can be derived from an exact date. Supply ISO or Chinese calendar dates, lists of codes for multilabel variables, empty lists for blank multilabel cells, null for permissible missing scalar values, and integers for known counts including zero. The encoder normalises dates, rejects duplicate dockets, preserves first occurrence of each label and writes UTF-8 CSV with BOM in dictionary order.
5. Apply the data dictionary and study rules by hand. For optional priority checking, supply case_evidence with five Boolean keys in the reviewed object, substance_influenced, mental_disorder, cumulative, acute and other. Each indicates whether that criterion is supported for the earliest qualifying incident. The first supported criterion determines case_type. With no supported criterion, the code is indeterminate. Neither a positive substance test nor psychiatric assessment alone establishes a category. If supplied without case_evidence, case_type is the reviewer’s final determination.
6. Run validate on the new CSV. This checks format and internal consistency. It does not measure agreement between reviewers, screening recall or the accuracy of the model.

## Optional live requests

Only use authorised inputs. The explicit --send-to-deepseek option replaces --response and sends the entire document or all .txt documents in the selected directory to the DeepSeek chat completions service. Fees and provider data policies apply. Supply DEEPSEEK_API_KEY in the local environment. The default model string is deepseek-flash, configurable with --model. Check model availability and supported parameters before use. No live service was used for the offline tests. Never commit secrets, prompts containing personal data, candidate outputs or private document paths.

## Licence and reuse

The original research software is available under the [PolyForm Noncommercial License 1.0.0](LICENSE). See [NOTICE.md](NOTICE.md) for scope and exclusions. The licence includes specific permissions for qualifying organisations. Commercial uses outside the licence require separate authorisation. The Judge application, its private source code and its branding are outside this grant.

The accompanying dataset is distributed separately. See [PROVENANCE.md](PROVENANCE.md) for the origin of the reconstructed prompts and schema. Keep source judgments, model responses, review drafts and all other private records outside the repository.
