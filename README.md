# Hotel Booking Cancellation Analysis

> **Exploratory data analysis of hotel booking cancellations across 119k+ bookings, identifying lead-time, deposit policy, and market-segment drivers of a 36.9% cancellation rate — with five prioritised business recommendations.**

**Author:** Reinaldi Santoso · *Mining Engineer · Data Practitioner · Business & Strategy Consultant*
**Stack:** Python · Pandas · Matplotlib · Seaborn · SciPy · Streamlit
**Status:** Notebook complete · Streamlit app live

---

## TL;DR

| Question | Finding |
|---|---|
| **How big is the cancellation problem?** | 36.9% of bookings are cancelled — well above the 20–30% industry benchmark. |
| **Who drives it?** | Groups and Online TA segments dominate volume *and* cancellation rate. |
| **What predicts cancellation best?** | Long lead time (>90 days) more than doubles cancellation risk; deposit type interacts strongly with segment. |
| **What should the business do?** | Five recommendations across deposit policy, dynamic pricing, direct-booking incentives, retention, and an early-warning system — prioritised by impact × effort. |

📓 **[Open the notebook →](notebooks/hotel_booking_analysis.ipynb)**
🚀 **[Try the Streamlit app →](app/)**

---

## Repository Structure

```
hotel-booking-analysis/
├── README.md                      ← you are here
├── notebooks/
│   └── hotel_booking_analysis.ipynb
├── app/
│   ├── streamlit_app.py           ← interactive dashboard
│   ├── requirements.txt
│   └── README.md                  ← app-specific docs
├── data/
│   └── raw/
│       └── README.md              ← how to obtain the dataset
├── assets/                        ← charts, screenshots
├── DECISIONS.md                   ← analytical choices & trade-offs
├── requirements.txt
└── .gitignore
```

---

## Business Context — Konteks Bisnis

A hotel-aggregator platform sits on three years of booking history (2015–2017, per the original Antonio et al. dataset). The platform's cancellation rate — **36.9%** — is high enough to question whether the cost is structural (driven by booking-channel mix and lead-time distribution) or behavioural (driven by customer segments with weak commitment). The distinction matters: structural drivers call for policy changes, behavioural drivers call for incentive design. This analysis disentangles the two and quantifies which lever moves the needle.

Tingkat pembatalan **36,9%** signifikan di atas rata-rata industri (20–30%). Pertanyaan strategis yang dijawab oleh analisis ini bukan hanya *"berapa booking yang batal"*, tetapi **lever mana yang paling efektif untuk diturunkan** — kebijakan deposit, strategi pricing, atau program loyalitas. Lima rekomendasi diakhir notebook diprioritaskan berdasarkan matriks impact × effort, sehingga siap dieksekusi tanpa perlu re-prioritisation di level operasional.

---

## Analytical Questions

The notebook is organised around five business-anchored questions:

1. **Q1** — What factors contribute most to cancellation? *(Reduce cancellation rate)*
2. **Q2** — How do bookings and cancellations move over time? *(Identify seasonality)*
3. **Q3** — Which customer segments are most profitable vs. most at-risk? *(Customer segmentation)*
4. **Q4** — How does lead time interact with cancellation probability? *(Pricing & policy strategy)*
5. **Q5** — How is ADR (Average Daily Rate) distributed and what shifts it? *(Revenue optimization)*

Each question is answered with a visualisation block + statistical test (Mann-Whitney U where distributions are non-normal) + written interpretation. See [`DECISIONS.md`](DECISIONS.md) for methodology choices.

---

## Key Findings

### 1 · Cancellation is concentrated in predictable segments

| Segment | Cancel rate | Volume share |
|---|---:|---:|
| Groups | Very high (>40%) | High |
| Online TA | Above average | Highest |
| Direct | Below average | Lower |
| Corporate | Lower | Lower |

> Direct bookings cancel less *and* generate higher unit economics (no OTA commission of 15–25%) — making them the most attractive volume to defend.

### 2 · Lead time is a leading indicator, not just a correlate

Bookings made >180 days ahead cancel at roughly double the rate of bookings made within 7 days. The Mann-Whitney U test confirms the difference is statistically significant (p < 0.001). The business implication: lead-time-tiered deposit policy can capture commitment without deterring late, high-conversion bookings.

### 3 · Deposit policy effect is non-uniform

The Market Segment × Deposit Type heatmap shows that "Non-Refund" deposits don't reduce cancellation uniformly — in certain segments, cancellation remains high despite the deposit. This suggests the deposit policy interacts with segment-level booking behaviour (potentially gaming, group block cancellations, or industry practice) and shouldn't be deployed as a single-lever fix.

### 4 · Seasonality concentrates risk

July–August–October carry the highest booking volumes *and* meaningful cancellation rates. This concentration creates a revenue-optimization opportunity: dynamic pricing in the 2–4 weeks before peak season can defend ADR without suppressing demand.

---

## Business Recommendations

Five recommendations, prioritised by impact × effort:

| # | Recommendation | Focus | Impact | Effort | Priority |
|---|---|---|---|---|---|
| **R1** | Lead-time-tiered deposit policy (>90 days → 20–30% deposit) | Reduce cancellation | High | Low | 🔴 High |
| **R2** | Dynamic pricing 2–4 weeks before peak months | Revenue optimization | High | Medium | 🔴 High |
| **R3** | Direct-booking incentive bundle (breakfast, early check-in, points) | Cost reduction | Medium | Medium | 🟡 Medium |
| **R4** | Targeted retention for repeat guests | Retention | Medium | High | 🟡 Medium |
| **R5** | Early warning system using lead-time × deposit × segment | Operational | High | High | 🟢 Long-term |

Full justification per recommendation is in Section 7 of the notebook.

---

## How to Reproduce

### 1 · Clone and install

```bash
git clone https://github.com/<github-username>/hotel-booking-analysis.git
cd hotel-booking-analysis
pip install -r requirements.txt
```

### 2 · Get the dataset

The dataset is **not** committed to the repo (size + licensing). See [`data/raw/README.md`](data/raw/README.md) for download instructions — it takes ~30 seconds.

### 3 · Run the notebook

```bash
jupyter notebook notebooks/hotel_booking_analysis.ipynb
```

Or open it directly in Google Colab:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/<github-username>/hotel-booking-analysis/blob/main/notebooks/hotel_booking_analysis.ipynb)

### 4 · Launch the Streamlit app

```bash
cd app
pip install -r requirements.txt
streamlit run streamlit_app.py
```

See [`app/README.md`](app/README.md) for app-specific guidance.

---

## Methodology Notes

- **Statistical testing:** Mann-Whitney U is used over Student's t-test because lead time and ADR are right-skewed and fail normality assumptions. See [`DECISIONS.md`](DECISIONS.md).
- **Outlier handling:** ADR is filtered to `[0, 500]` USD to remove one extreme record while preserving complementary bookings (ADR = 0). Rationale documented in notebook Section 4.2.
- **Feature engineering:** Six derived features (`total_guests`, `total_nights`, `total_revenue`, `is_direct_booking`, `room_type_changed`, `lead_time_bucket`, `adr_bucket`) — each justified by an analytical question, not added speculatively.
- **No modelling:** This is an exploratory analysis. The findings inform what a predictive model *should* target; the model itself is out of scope for this deliverable.

---

## What's Not in This Analysis

Honest scoping — to set reader expectations:

- **No predictive model.** R5 (early warning system) describes the *requirement*, not the model. A separate notebook (planned) will benchmark gradient-boosted models against this baseline.
- **No causal inference.** Lead time *correlates* with cancellation; whether it *causes* cancellation (vs. proxies for booking-channel behaviour) requires a different design.
- **No external benchmarking.** The 20–30% industry benchmark is cited from secondary sources, not computed from a competitor dataset.

---

## License

Code: MIT.
Dataset: original dataset by Antonio, Almeida & Nunes (2019), *Data in Brief*, [DOI: 10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126). Subject to the original authors' terms.

---

## Contact

**Reinaldi Santoso** — *Where mining expertise meets data intelligence and business strategy.*

🔗 LinkedIn · 📧 Email · 🐙 GitHub *(add your links here)*

---

*This repository is part of an evolving portfolio at the intersection of domain knowledge, analytical capability, and business judgement.*
