# Task 3: Milk Analyser Accuracy Audit
**Shwetsar Milk Producers' Cooperative Union | Audit period: 3 Aug–29 Nov 2026**

## Executive answer
Three analysers require action: **A05 (FAIL), A09 (WATCH) and A12 (FAIL)**. A05 under-reads buffalo fat after its 14 September firmware update; A09 had unstable fat and SNF readings from early September until the 24 October chamber cleaning; A12 over-reads SNF from late September and remains faulty. The other 11 analysers PASS.

## Scorecard and laboratory checks
The scorecard contains all 14 analysers. In the last four weeks (2–29 November), A05 fat bias was **−0.125 percentage points** (79.5% within ±0.30); A12 SNF bias was **+0.304 points** (76.7% within ±0.40). A09 passed the last-four-week limits but failed spread limits in September and October, so it is WATCH. The laboratory controls were applied separately by technician, test date and measure: LT-3 fat results were excluded on 17 October dates when its control was outside 4.00 ±0.05; LT-3 SNF results were excluded on 27 November when its control was outside 8.50 ±0.08. Retests over 24 hours and samples warmer than 8°C were excluded, as were lab values above 15.

## Faults and estimated payment impact
- **A05 / fat / buffalo / 14 Sep–29 Nov:** mean difference −0.251; approximately **240,415 L** affected; estimated **₹187,283 underpaid**. Cow fat remained near zero (−0.005) after the update, so the fault is buffalo-specific.
- **A09 / fat / all milk / 7 Sep–24 Oct:** only 67.7% of valid fat differences were within ±0.30; estimated net impact **₹46,747 underpaid**.
- **A09 / SNF / all milk / 7 Sep–24 Oct:** only 84.6% were within ±0.40; estimated net impact **₹18,269 underpaid**. A09's weekly spread returned within limits after the 24 October cleaning and original tubing refit.
- **A12 / SNF / all milk / 28 Sep–29 Nov:** mean difference +0.250; approximately **373,032 L** affected; estimated **₹258,573 overpaid**. Both species and both shifts show the positive bias.

Amounts use centre daily litres × 1.030 kg/L × observed mean difference × the applicable 10-day payment-cycle rate. A09's issue is primarily excess spread, so its rupee amounts are net estimates based on the mean difference and should be interpreted with that limitation.

## Member complaint replies
- **FB-01 C05 Hirvali — Supported.** Buffalo fat changed from +0.021 before 14 September to −0.251 afterwards; cow fat stayed near zero (−0.005 after the update).
- **FB-02 C09 Nandwal — Supported in substance.** During 7 September–23 October, only 67.7% of fat differences and 84.6% of SNF differences were within their spread limits; both returned to 100% in the post-cleaning retests.
- **FB-03 C03 Dongarpada — Not supported.** Fat bias was +0.010 across 185 valid retests, SD 0.068, and 100% were within ±0.30.
- **FB-04 C10 Padali Budruk — Not supported.** October evening fat mean difference was −0.001 versus +0.022 in the morning; evening was not higher.
- **FB-05 C07 Kesurdi — Not supported by the valid October data.** October fat bias was −0.033 and 100% of valid differences were within ±0.30; this does not support a material low-reading fault.

## Early warning and actions
Weekly rule: **for each analyser and measure, issue a warning when two consecutive weeks each have at least 8 valid retests and either the weekly mean exceeds the bias limit or fewer than 95% of differences are within the spread limit.** It flagged A05 fat (week of 21 Sep), A09 fat (7 Sep), A09 SNF (14 Sep) and A12 SNF (5 Oct), all before the 2 Nov month-end audit finding week; there were **0 false-alarm analyser/measure pairs** in this dataset.

**Actions and owners:** Quality Head — approve recalibration and farmer-payment review for A05 and A12; Field Service Team — inspect A05 firmware settings and A12 SNF calibration, and document a successful reference-milk check before release; Field Service Team — retain A09's original tubing and add a weekly chamber-cleaning check; Lab Manager — maintain daily technician control checks and investigate failed control days; Data Analyst — run the two-week early-warning rule every week and report exceptions to the Quality Head.
