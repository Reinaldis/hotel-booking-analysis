# Dataset — Hotel Booking Demand

The dataset is **not committed to this repository** for two reasons: file size, and respecting the original dataset's distribution terms.

---

## Where the dataset comes from

The dataset originates from:

> Antonio, N., de Almeida, A., & Nunes, L. (2019).
> **Hotel booking demand datasets.**
> *Data in Brief*, 22, 41–49.
> [DOI: 10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126)

It contains two hotels (H1 — resort, H2 — city) located in Portugal, with bookings due to arrive between **1 July 2015 and 31 August 2017**. Total: **119,390 observations** across 32 variables.

---

## How to download

Several mirrors of the dataset exist. Pick whichever works for you:

### Option 1 — Kaggle (most common)

1. Go to <https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand>
2. Download `hotel_bookings.csv` (~17 MB)
3. Place it at `data/raw/hotel_bookings.csv` *(or rename to `train.csv`)*

You'll need a free Kaggle account.

### Option 2 — TidyTuesday mirror (no account required)

```bash
curl -L -o data/raw/hotel_bookings.csv \
  https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2020/2020-02-11/hotels.csv
```

### Option 3 — Direct from original repo

Available on the authors' GitHub at <https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11>.

---

## Expected file location

After download, your structure should look like:

```
data/
└── raw/
    ├── README.md       ← this file
    └── hotel_bookings.csv   (or train.csv)
```

The notebook and the Streamlit app will look for either filename in this directory.

---

## Schema reference

Key columns the analysis relies on:

| Column | Type | Description |
|---|---|---|
| `hotel` | str | "Resort Hotel" or "City Hotel" |
| `is_canceled` | int (0/1) | **Target** — whether the booking was cancelled |
| `lead_time` | int | Days between booking and arrival |
| `arrival_date_year` | int | Year of arrival |
| `arrival_date_month` | str | Month of arrival (text) |
| `adults` / `children` / `babies` | int | Guest counts |
| `stays_in_weekend_nights` / `stays_in_week_nights` | int | Length of stay components |
| `meal` | str | Meal plan |
| `country` | str | Country of origin (ISO code) |
| `market_segment` | str | Booking source category |
| `distribution_channel` | str | Distribution channel |
| `is_repeated_guest` | int (0/1) | Loyalty flag |
| `previous_cancellations` | int | Prior cancellation count |
| `reserved_room_type` / `assigned_room_type` | str | Room codes |
| `deposit_type` | str | "No Deposit", "Refundable", "Non Refund" |
| `agent` | float | Travel agent ID (NaN = direct) |
| `customer_type` | str | Transient / Group / Contract / Transient-Party |
| `adr` | float | **Average Daily Rate** (USD) |
| `total_of_special_requests` | int | Special-request count |
| `reservation_status` | str | Final status (Check-Out / Canceled / No-Show) |

Full schema documentation is in the original *Data in Brief* paper (Table 1).

---

## Licence

The dataset is published under the terms of *Data in Brief*. Refer to the original article for redistribution and attribution requirements. Attribution example for any derivative work:

> Data: Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief*, 22, 41–49.
