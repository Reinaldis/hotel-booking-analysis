# Analytical Decisions Log

> A record of the non-trivial choices made during this analysis — what was decided, the alternatives considered, and why this option won. Documenting these makes the work defensible and reproducible, and lets a reader stress-test the reasoning rather than just the results.

---

## D1 — Statistical test: Mann-Whitney U over Student's t-test

**Decision:** Compare lead-time and ADR between cancelled and non-cancelled bookings using **Mann-Whitney U**, not Student's t-test.

**Alternatives considered:**
- Welch's t-test (handles unequal variance)
- Permutation test (assumption-free, but computationally heavier)
- Bootstrap CI on the mean difference

**Why this option:** Both `lead_time` and `adr` are visibly right-skewed (long tails of late bookings and luxury rates). A t-test assumes approximate normality of the sampling distribution of the mean — which holds eventually under CLT given the sample size, but the test is testing the wrong thing: a difference in **means** for a distribution where the median is more representative. Mann-Whitney U compares **distributions** (specifically, the probability that a random observation from one group exceeds one from the other) and is the appropriate choice for skewed continuous variables.

**Trade-off:** Lower power than a t-test *if* normality actually held. Given visible skew, the trade-off favours Mann-Whitney U.

---

## D2 — Outlier handling: filter ADR to [0, 500] USD, keep ADR = 0

**Decision:** Remove records with `adr < 0` (invalid, 0 rows) and `adr > 500` (extreme, 1 row); **retain** records with `adr = 0`.

**Alternatives considered:**
- Drop all `adr = 0` as anomalies
- Cap at 99.5th percentile (winsorize)
- Keep everything and use median-based statistics throughout

**Why this option:** `adr = 0` records are most likely **complementary bookings** — comped stays, staff bookings, or promotional codes — which are legitimate business events, not data errors. Dropping them would silently shift the cancellation-rate denominator and bias the segment analysis (because comped bookings cluster in certain segments). The single record above $500 was a clear extreme that distorted both the histogram and the mean without adding information.

**Trade-off:** The mean ADR is slightly lower than if comped bookings were excluded. This is the correct number for "average revenue per booked night" — but readers who want "average paid rate" can filter `adr > 0` in the app.

---

## D3 — No predictive model in this notebook

**Decision:** Stop at exploratory analysis + statistical confirmation. Do **not** build a classifier.

**Alternatives considered:**
- Fit logistic regression as a baseline
- Fit a gradient-boosted classifier (XGBoost / LightGBM) with SHAP for interpretability
- Build the model and add it as a separate notebook section

**Why this option:** Two reasons.

First, **scope discipline.** This notebook answers five business questions and ends with recommendations. Adding a model would force the narrative to also cover validation regime, threshold selection, deployment considerations, and ROI of false positives vs. false negatives — each a substantial sub-discussion. Doing them in a hurry damages the deliverable; doing them properly belongs in a separate notebook.

Second, **honest framing of R5.** Recommendation R5 ("early-warning system") describes the *system requirement*, not a finished model. Treating EDA findings as the foundation for a future model — rather than rushing a model to claim a "predictive" label — is the more credible consulting move.

**What's deferred:** A follow-up notebook benchmarking logistic regression, random forest, and gradient-boosting on this dataset, with temporal hold-out and SHAP-based feature attribution, planned as a separate portfolio entry.

---

## D4 — Feature engineering: derive features anchored to questions, not "for the model"

**Decision:** Create six derived features (`total_guests`, `total_nights`, `total_revenue`, `is_direct_booking`, `room_type_changed`, `lead_time_bucket`, `adr_bucket`) — each justified by an analytical question or visualisation, not added speculatively.

**Alternatives considered:**
- Generate exhaustive feature combinations (ratios, interactions, polynomial terms)
- Use featuretools or similar for automated feature engineering

**Why this option:** Speculative features inflate the notebook and obscure the analytical thread. Every derived feature here serves a specific visualisation or test:

| Feature | Used for |
|---|---|
| `total_guests` | Segment profile, room-type analysis |
| `total_nights` | Revenue estimation, length-of-stay patterns |
| `total_revenue` | Lost-revenue quantification |
| `is_direct_booking` | Direct vs. OTA comparison |
| `room_type_changed` | Service-quality proxy |
| `lead_time_bucket` | Lead-time × cancellation bar chart |
| `adr_bucket` | ADR-tier × cancellation analysis |

When a model is later built (see D3), additional features will be considered then — guided by the model's needs, not the notebook's.

---

## D5 — Visual identity: matplotlib + brand palette, no Plotly

**Decision:** All charts use matplotlib + seaborn with a defined Navy/Teal/Gold/Red palette.

**Alternatives considered:**
- Plotly for interactive charts in the notebook
- Altair for declarative, web-friendly outputs

**Why this option:** Visual continuity across the portfolio matters as much as the chart itself. The same palette appears in the notebook, the Streamlit app, and other portfolio artifacts — a small thing that signals coherence. The interactivity that Plotly provides in a notebook is replaced (and arguably exceeded) by the Streamlit app, where filters drive the same charts dynamically.

**Trade-off:** Static charts in the notebook. Acceptable because the app provides the interactive view.

---

## D6 — Dataset provenance flag (verify before push)

**Decision:** Document a discrepancy that requires verification before publication.

**Context:** The notebook narrative states the dataset covers **2017–2019 with 83,293 bookings**. The original source dataset by Antonio, Almeida & Nunes (2019, *Data in Brief*, [DOI: 10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126)) contains **119,390 observations from July 2015 to August 2017**.

**Three possibilities:**
1. The notebook uses a Kaggle competition variant (`train.csv`) that is a subset of the original. 83,293 ≈ 70% of 119,390, which is a plausible train-split size.
2. The years stated in the notebook narrative are mistyped (should be 2015–2017).
3. A different dataset with similar schema was used.

**Action required before push:**

```python
# Run in the notebook to confirm:
print(df_raw['arrival_date_year'].unique())
print(f"Rows: {len(df_raw):,}")
```

Update the notebook's Section 3 narrative and this repo's README accordingly. The README currently cites "2015–2017 (per the original Antonio et al. dataset)" to align with the verifiable primary source until the actual dataset coverage is confirmed.

**Why this matters:** Pushing dataset metadata that conflicts with the cited source erodes credibility with technically-literate reviewers who will check. Better to fix it now than to be asked about it later.

---

## D7 — Bilingual presentation: EN primary, ID for business narrative

**Decision:** Top-level README and code comments in English; business-context narrative sections include a parallel Indonesian paragraph.

**Why this option:** The audience is dual — international recruiters and clients (who default to English for portfolio review) and Indonesian colleagues / domestic opportunities (who appreciate that the analyst can articulate business logic in Bahasa Indonesia with the same precision as in English). Code stays in English because variable names, library APIs, and the surrounding ecosystem are English.

**What this is not:** A line-by-line translation. The Indonesian sections cover the same business context but use phrasing natural to Indonesian business writing, not direct calques from English.
