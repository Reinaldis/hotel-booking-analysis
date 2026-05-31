# Hotel Booking Cancellation Dashboard — Streamlit App

> Interactive companion to `notebooks/hotel_booking_analysis.ipynb`.
> Filter by hotel type, market segment, year, and lead-time range. Drill into seasonality, segment behaviour, and the deposit × segment interaction.

---

## What this app adds beyond the notebook

The notebook is the analytical record — methodology, statistical tests, and the chain of reasoning behind each finding. The app is the **interaction layer**: it lets a reviewer change the slice and immediately see whether a finding holds, without re-running cells.

Specifically:

- **Dynamic filtering** — hotel type, market segment, year, and lead-time range can be combined to test whether the headline 36.9% cancellation rate is stable across subsamples.
- **Drill-through tabs** — Overview, Seasonality, Segments, Lead Time, Recommendations.
- **Always-visible KPIs** — total bookings, cancellation rate (with delta vs. industry benchmark), estimated lost revenue, average ADR. These update with every filter change.

---

## Run locally

```bash
# from repo root
cd app
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at <http://localhost:8501>.

---

## Data

The app looks for the dataset in these locations (in order):

1. `data/raw/train.csv`
2. `data/raw/hotel_bookings.csv`
3. `../data/raw/train.csv`
4. `../data/raw/hotel_bookings.csv`
5. `train.csv` / `hotel_bookings.csv` in the working directory

If none are found, the sidebar offers a file uploader. See `data/raw/README.md` in the repo root for dataset download instructions.

---

## Deploy to Streamlit Community Cloud

1. Push the repo to GitHub.
2. Go to <https://share.streamlit.io> and connect your GitHub account.
3. Select this repo, set **main file path** to `app/streamlit_app.py`, and deploy.
4. Because the dataset isn't committed, you'll either need to:
   - Add it as a small file in `data/raw/` (check the dataset's licence first), or
   - Configure the app to read from a public URL, or
   - Leave the uploader as the input method.

---

## Design notes

The app uses Rei's personal brand palette (Navy `#0D1B2A`, Teal `#0E9AA7`, Gold `#C9A84C`) for visual continuity with the notebook and other portfolio artifacts. Cancellation-related accents use red (`#C0392B`) — the only place red is used, so it consistently signals risk.

Data cleaning logic (`load_data()`) mirrors the notebook's Section 4 exactly. This means the KPI strip and per-tab visualisations reflect the same denominators as the notebook — no silent divergence between the two artifacts.

---

## Known limitations

- **Performance.** All filtering is in-memory. For the ~119k-row dataset this is fast, but at 1M+ rows you'd want to push aggregations down to a database or DuckDB.
- **No persistence.** State is per-session; refreshing resets filters.
- **Charts are matplotlib, not Plotly.** This was a deliberate choice for visual consistency with the notebook. The trade-off is that hover-tooltips and zoom-pan aren't available — use the filters instead.
