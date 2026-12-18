# Hiring Ranking Audit

A retrospective ranking exercise using observed interview attendance from a public recruitment dataset. The outcome is whether a candidate attended a scheduled interview. The data does not record hire decisions, job performance or suitability. The ranking is an evaluation artifact for scheduling research and should not be used to screen applicants.

## Data and method

[The Interview Attendance Problem](https://www.kaggle.com/datasets/vishnusraghavan/the-interview-attendance-problem) contains historical interview records described as collected in the Indian recruitment industry. The workbook has 1,234 rows. The audit excludes 56 rows missing a usable date, label or candidate identifier. It trains on 963 earlier rows and tests on 215 later rows across seven dates. The cutoff is 1 July 2016.

Scores use interview format, venue clarity, whether the call letter was received and whether a follow-up call was acceptable. Blank or ambiguous responses become an explicit unknown category. The audit excludes candidate identifiers, gender, marital status, home and current location, and expected attendance from scoring. The workbook does not timestamp each logistics field, so a prospective test would need to confirm each field is available before scoring.

On each held-out interview date, select the top 30% of recorded candidates, rounding up. Treat tied scores at the cutoff as uniformly random and report their exact expected contribution. The daily batches are evaluation groupings. They do not establish that everyone in a batch competed for the same job.

## Holdout results

| Method | Precision at daily cutoff | Recall | ROC AUC | Brier score |
| --- | ---: | ---: | ---: | ---: |
| Uniform selection | 65.9% | 31.3% | 0.500 | 0.227 |
| Interview format only | 65.9% | 31.3% | 0.517 | 0.242 |
| Format and logistics | 72.8% | 34.6% | 0.624 | 0.215 |

The logistics model selected an expected 48.8 attendees out of 67 slots, versus 44.2 for uniform selection. The paired date-bootstrap interval for the precision gain was +1.8 to +15.8 percentage points. Only seven dates were available, so this is a descriptive uncertainty estimate with limited external validity. The model also led at the tested 15% and 50% capacities.

## Where it fails

- At the 30% cutoff, about 18 of 67 selected candidates were expected to miss their interview and about 92 of the 141 attendees were expected to fall below the cutoff. The second number reflects both ranking errors and the small selection budget.
- Walk-ins attended 64.9% of the time, while the model predicted 55.9% on average. For records with all three logistics answers unknown, observed attendance was 42.5% and mean predicted attendance was 36.7%. These are observed calibration gaps.
- On 4 December 2016, the model tied uniform selection on a batch of 86 interviews. On no holdout date did it underperform uniform selection at the chosen cutoff. Format-only also tied uniform selection on every date, illustrating the difference between pooled AUC and within-date usefulness.
- Missing logistics information may reflect recruiter contact quality, scheduling friction or how the fields were collected. Excluding sensitive inputs does not establish fairness. The records represent candidates already invited to interview, and the small, historical holdout does not establish generalisation to other employers or the UK.

For a real scheduling pilot, keep interview access unchanged and test support such as clearer venue instructions or reminders prospectively. Measure attendance effects directly.

## Reproduce

```sh
python -m pip install -r requirements.txt
python audit.py
python -m unittest test_audit.py
```

The script downloads the public ZIP if needed, or accepts a local copy with `--data /path/to/interview.zip`. It emits aggregate [results.json](results.json), including the source checksum and sensitivity by cutoff. Raw records and candidate-level rankings are excluded from this repository.

## Data source and retrieval

The data are historical, not live. The source is the public Kaggle dataset
[The Interview Attendance Problem](https://www.kaggle.com/datasets/vishnusraghavan/the-interview-attendance-problem),
described as interview records collected in the Indian recruitment industry.
`audit.py` downloads the ZIP from the Kaggle API endpoint in the `URL`
constant (30 second timeout) only when the local file is missing, or reads a
local copy supplied with `--data`. It opens `Interview.xlsx` and reads only
the date, candidate identifier, observed attendance, interview type and three
logistics fields. The committed `results.json` records the SHA-256 checksum
of the source ZIP that produced it
(`845e1ab6ba1aa142e436a696f657bf9127ce9011844628bffcb6fb77b8d77647`), the
raw, excluded, training and holdout row counts, and the training period
(18 March 2014 to 13 June 2016) and holdout period (20 August 2016 to
12 April 2017). The retrieval date of that ZIP is not recorded in
`results.json`, so it is not stated here. Raw records and candidate-level
rankings are not committed; the ZIP is gitignored.

## Error handling

- Rows missing a usable date, attendance label or candidate identifier are
  excluded and counted (56 of 1,234), rather than imputed.
- Duplicate candidate identifiers raise an error, because the temporal split
  would leak the same candidate across periods without a grouped split.
- Training and holdout periods must each contain both attended and missed
  interviews, or the run stops instead of fitting a degenerate model.
- Blank or ambiguous logistics answers become an explicit `Unknown` category,
  and the one-hot encoder ignores categories unseen in training.
- Tied scores at the daily cutoff are given fractional selection weights, so
  the reported hits are the exact expectation under uniform tie-breaking
  rather than the result of an arbitrary sort order.
- Download, ZIP and spreadsheet errors propagate with no retry. Output is
  written with `allow_nan=False`, so a non-finite metric fails the write
  instead of producing invalid JSON.

## Error analysis and limitations

- At the 30% daily cutoff the logistics model selected an expected 48.8
  attendees in 67 slots (72.8% precision, 34.6% recall, ROC AUC 0.624, Brier
  score 0.215), against 44.2 expected attendees for uniform selection. About
  18 selected candidates were expected to miss, and about 92 of the 141
  attendees fell below the cutoff, which reflects the small selection budget
  as well as ranking error.
- Calibration gaps are visible in the slices: walk-ins attended 64.9% of the
  time against a 55.9% mean prediction, and records with all three logistics
  answers unknown attended 42.5% against 36.7% predicted.
- The holdout has only seven interview dates, so the paired date-bootstrap
  interval for the precision gain (+1.8 to +15.8 percentage points) is a
  descriptive uncertainty estimate with limited external validity. On
  4 December 2016 the model tied uniform selection, and the format-only model
  tied uniform selection on every date despite a pooled AUC above 0.5.
- The workbook does not timestamp the logistics fields, so it cannot prove
  each field was known before the interview. A prospective test would need to
  confirm availability at scoring time.
- Excluding gender, marital status, location and identifiers from the features
  does not establish fairness, and missing logistics answers may reflect
  recruiter contact quality rather than candidate behaviour.
- The outcome is interview attendance among candidates already invited. It is
  not a hire decision, job performance or suitability, and the historical
  holdout does not establish generalisation to other employers or countries.
  This ranking should not be used to screen applicants.

## Run and test

```sh
python -m pip install -r requirements.txt
python audit.py
python -m pytest -q
```

`python audit.py` retrieves the historical ZIP as described above, or use
`python audit.py --data /path/to/interview.zip` for a local copy. The tests
cover fractional tie handling and reconciliation of the committed
`results.json` (row counts, slots, precision). They do not re-download the
dataset. Continuous integration installs `requirements.txt` and runs the same
tests plus a compile check.

## Licence

MIT. See [LICENSE](LICENSE). The licence covers this code; the Kaggle dataset
remains under its own terms.
