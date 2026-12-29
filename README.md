# Extreme Violence Research

Research code for *A dataset of individual acts of extreme violence in China based on criminal judgments*. Version 2.1.1 accompanies the 94-case, 24-field dataset. It runs offline with no Judge installation, API credentials or original judgments.

## Reproduce the tables of counts and Figures 2 and 3

Use Python 3.12. Place the matching `dataset.csv` and `data_dictionary.csv` together in a directory called `data`. These files and the reconstructed extraction prompt are distributed separately with the dataset. Run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python validation.py data > counts.json
python figure2.py data figures
python figure3.py data figures
EV_DATA=data python -m unittest discover -s tests -v
```

On PowerShell, set `$env:EV_DATA = "data"` before running `python -m unittest discover -s tests -v`. Without EV_DATA the tests that need the dataset are skipped. The rules and validation use only the standard library. Plots use Times New Roman when available and DejaVu Serif otherwise. Output formats are PDF, SVG and PNG.

- `validation.py` checks the dictionary, dates, identifiers, label combinations, sentencing and purpose fields. The JSON report includes counts for the manuscript and both figures.
- `figure2.py` displays year, selection modes by case type, documented and inferred purposes, and scope by offence. A case may contribute to multiple labels or offences. Panel d shows the four search offences present in the convictions. The count of cases with multiple offences in the CSV includes all offence codes, whereas the panel overlap counts only cases with at least two of the four displayed offences.
- `figure3.py` displays violence types by case type. Percentages use the number of cases in each group. Diamonds show the pooled proportions across 94 cases. The two single-case categories show counts only.

## Purpose fields

The summary counts each case once per purpose. During coding, documented evidence takes priority when the same purpose is supported at different stages. The release validator rejects a purpose duplicated across fields. The inferred labels listed in the dictionary describe this dataset. The counts distinguish cases with only documented purposes, only inferred purposes, both sources for different purposes, and no identifiable purpose.

## Applying Figure 1 to reviewed facts

`coding.py` implements the study rules. Each stage requires five Boolean findings. Keep stages separate when the purpose, target selection or scope of danger changes. Determine the following from the source judgment.

1. **Extreme violence** (`extreme`). One person acting alone intentionally used exceptionally brutal or forceful violence causing physical harm or a real risk of serious physical harm.
2. **Exclusion** (`exclusion`). True if the sole aim was escape, evading restraint or interception, or obtaining property unlawfully. Also true if the sole aim was suicide, resolving a dispute or retaliating against a party to it and others faced only incidental danger.
3. **Target selection or public danger**. At least one of these three findings must be true in the same stage.
   - `on_site` — the perpetrator selected someone at the scene without choosing that person in advance.
   - `association` — the perpetrator deliberately targeted an uninvolved person because of a group characteristic or a connection to a person or organisation.
   - `public_risk` — the perpetrator knowingly exposed members of the public to a real risk of serious physical harm.

A stage qualifies when the first finding is true, the exclusion is false and at least one finding in step 3 is true. One qualifying stage suffices. No minimum casualty count applies. The example below uses synthetic findings.

```python
from coding import eligible

stages = [
    dict(extreme=True, exclusion=True, on_site=False, association=False, public_risk=False),
    dict(extreme=True, exclusion=False, on_site=False, association=True, public_risk=False),
]
assert eligible(stages)
```

After selection, code the complete qualifying incident. Combine qualifying incidents by docket. Count each person once across all qualifying incidents for casualties, excluding the perpetrator and unrelated incidents that do not qualify. For the earliest qualifying incident, `classify` takes a dictionary of five reviewed Boolean findings in the following priority order — `substance_influenced`, `mental_disorder`, `cumulative`, `acute`, `other`. If none applies, it returns `indeterminate`. Case type does not determine eligibility.

## Scope and provenance

The screening and classification functions take reviewed findings as inputs. The validation and plotting scripts use the case records and data dictionary. The dataset README describes the reconstructed extraction prompt. [Judge installers](https://github.com/EMingZ/Judge-Release/releases) are distributed separately.

The plotting scripts are adapted from the scripts used for the manuscript. The tests check the decision logic and compare computed aggregates with the 94-case results. They do not estimate screening accuracy.

[PolyForm Noncommercial 1.0.0](LICENSE) applies to this research code. See [NOTICE.md](NOTICE.md) for scope and third-party rights.
