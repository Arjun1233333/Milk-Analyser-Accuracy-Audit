# Milk Analyser Accuracy Audit – Task 3

## Project contents
- `scorecard.csv`: 14 analyser rows using the supplied scorecard template columns.
- `impact.csv`: estimated rupee impact for each identified fault.
- `exclusions.csv`: separate fat and SNF exclusions by QC rule.
- `early_warning.csv`: two-consecutive-week warning results.
- `charts/`: weekly charts for every non-PASS analyser (A05, A09, A12), with service-log dates.
- `findings_note.pdf` and `findings_note.md`: findings and recommended actions.
- `audit.py`: full Python/pandas script to rebuild the scorecard, impact table, exclusions, charts and early-warning CSV.
- `data/`: original task source files.

## Key findings
- FAIL: A05 and A12.
- WATCH: A09.
- PASS: the other 11 analysers.
- A05: buffalo fat under-reading after 14 Sep firmware update.
- A09: fat and SNF spread failure in Sep–Oct; readings stabilised after 24 Oct cleaning.
- A12: SNF over-reading from late Sep through Nov.

## Run
Use Python 3 with `pandas`, `numpy` and `matplotlib`. Keep the `data/` folder beside `audit.py`, then run:
```bash
python audit.py
```
The final audit tables and charts in this repository were generated from the supplied data using the QC protocol. The full detailed calculations are represented in the output CSV files.

## Important method notes
- Difference = centre reading minus lab reading.
- Retests must be tested within 24 hours and arrive at 8°C or colder.
- Fat and SNF technician-control failures are applied separately by test date and technician.
- Lab values above 15 are excluded as typing errors.
- Bias and spread acceptance limits follow `data/qc_protocol.md`.
- Money uses litres × 1.030 kg/L × (bias/100) × the relevant payment-cycle rate.
