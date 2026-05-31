"""
Hotel Booking Cancellation Dashboard
=====================================
Interactive companion to hotel_booking_analysis.ipynb.

Author: Reinaldi Santoso
Run locally: streamlit run streamlit_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ─── Brand palette ───────────────────────────────────────────────────────────
NAVY = "#0D1B2A"
TEAL = "#0E9AA7"
GOLD = "#C9A84C"
LIGHT = "#F5F5F5"
RED = "#C0392B"
PALETTE = [TEAL, GOLD, NAVY, RED, "#2ECC71", "#8E44AD"]

sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": LIGHT,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
})

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Hotel Booking Cancellation Dashboard",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS for brand consistency ────────────────────────────────────────
st.markdown(f"""
    <style>
    .main-header {{
        background: linear-gradient(135deg, {NAVY} 0%, {TEAL} 100%);
        padding: 1.5rem;
        border-radius: 8px;
        color: white;
        margin-bottom: 1.5rem;
    }}
    .metric-card {{
        background: white;
        padding: 1rem;
        border-radius: 6px;
        border-left: 4px solid {TEAL};
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }}
    .recommendation-box {{
        background: #FAFAFA;
        padding: 1rem;
        border-left: 3px solid {GOLD};
        margin: 0.5rem 0;
        border-radius: 4px;
    }}
    div[data-testid="stMetricValue"] {{
        color: {NAVY};
        font-weight: 700;
    }}
    </style>
""", unsafe_allow_html=True)


# ─── Data loading ────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading dataset…")
def load_data(path: str) -> pd.DataFrame:
    """Load and apply the same cleaning as the notebook (Section 4)."""
    df = pd.read_csv(path)

    # Imputation (matches notebook Section 4.1)
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    df["agent"] = df["agent"].fillna(0).astype(int)
    if "company" in df.columns:
        df = df.drop(columns=["company"])

    # ADR outlier filter (notebook Section 4.2)
    df = df[(df["adr"] >= 0) & (df["adr"] <= 500)].copy()

    # Feature engineering (notebook Section 4.3)
    df["arrival_date_month"] = pd.Categorical(
        df["arrival_date_month"], categories=MONTH_ORDER, ordered=True
    )
    df["total_guests"] = df["adults"] + df["children"] + df["babies"]
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_revenue"] = df["adr"] * df["total_nights"]
    df["is_direct_booking"] = (df["agent"] == 0).astype(int)
    df["room_type_changed"] = (
        df["reserved_room_type"] != df["assigned_room_type"]
    ).astype(int)
    df["lead_time_bucket"] = pd.cut(
        df["lead_time"],
        bins=[-1, 7, 30, 90, 180, 365, 737],
        labels=["0–7 d", "8–30 d", "31–90 d", "91–180 d", "181–365 d", ">365 d"],
    )
    df["adr_bucket"] = pd.cut(
        df["adr"],
        bins=[0, 50, 100, 150, 200, 500],
        labels=["<50", "50–100", "100–150", "150–200", ">200"],
        include_lowest=True,
    )
    return df


def find_dataset() -> Path | None:
    """Look for the dataset in conventional locations."""
    candidates = [
        Path("data/raw/train.csv"),
        Path("data/raw/hotel_bookings.csv"),
        Path("../data/raw/train.csv"),
        Path("../data/raw/hotel_bookings.csv"),
        Path("train.csv"),
        Path("hotel_bookings.csv"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
    <div class="main-header">
        <h1 style="margin:0">🏨 Hotel Booking Cancellation Dashboard</h1>
        <p style="margin:0.25rem 0 0 0; opacity:0.9">
            Interactive companion to the EDA notebook ·
            <i>Where mining expertise meets data intelligence and business strategy</i>
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── Sidebar: data source ────────────────────────────────────────────────────
st.sidebar.header("📁 Data Source")

uploaded = st.sidebar.file_uploader(
    "Upload dataset (CSV)",
    type=["csv"],
    help="Or place the file in data/raw/ as train.csv / hotel_bookings.csv",
)

if uploaded is not None:
    df = load_data(uploaded)
    st.sidebar.success(f"✓ Loaded uploaded file ({len(df):,} rows after cleaning)")
else:
    found = find_dataset()
    if found:
        df = load_data(str(found))
        st.sidebar.success(f"✓ Loaded from `{found}` ({len(df):,} rows)")
    else:
        st.warning(
            "📂 **Dataset not found.** Upload a CSV in the sidebar, "
            "or place it at `data/raw/train.csv`. "
            "See [`data/raw/README.md`](https://github.com/) for download instructions."
        )
        st.stop()

# ─── Sidebar: filters ────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.header("🎛️ Filters")

hotels = st.sidebar.multiselect(
    "Hotel type",
    options=sorted(df["hotel"].unique()),
    default=sorted(df["hotel"].unique()),
)

segments = st.sidebar.multiselect(
    "Market segment",
    options=sorted(df["market_segment"].dropna().unique()),
    default=sorted(df["market_segment"].dropna().unique()),
)

years = st.sidebar.multiselect(
    "Arrival year",
    options=sorted(df["arrival_date_year"].unique()),
    default=sorted(df["arrival_date_year"].unique()),
)

lead_min, lead_max = st.sidebar.slider(
    "Lead time range (days)",
    min_value=int(df["lead_time"].min()),
    max_value=int(df["lead_time"].max()),
    value=(0, int(df["lead_time"].max())),
)

# Apply filters
mask = (
    df["hotel"].isin(hotels)
    & df["market_segment"].isin(segments)
    & df["arrival_date_year"].isin(years)
    & df["lead_time"].between(lead_min, lead_max)
)
dff = df[mask].copy()

if len(dff) == 0:
    st.error("No data matches the current filters. Try widening the selection.")
    st.stop()

st.sidebar.caption(f"**{len(dff):,}** bookings selected ({len(dff)/len(df)*100:.1f}% of total)")

# ─── KPI strip ───────────────────────────────────────────────────────────────
st.markdown("### 📊 Headline Metrics")
k1, k2, k3, k4 = st.columns(4)

cancel_rate = dff["is_canceled"].mean() * 100
canceled_revenue = dff.loc[dff["is_canceled"] == 1, "total_revenue"].sum()
mean_lead_canceled = dff.loc[dff["is_canceled"] == 1, "lead_time"].mean()
mean_adr = dff["adr"].mean()

k1.metric("Total bookings", f"{len(dff):,}")
k2.metric(
    "Cancellation rate",
    f"{cancel_rate:.1f}%",
    delta=f"{cancel_rate - 25:.1f} pts vs. 25% benchmark",
    delta_color="inverse",
)
k3.metric("Estimated lost revenue", f"${canceled_revenue/1e6:.2f}M")
k4.metric("Avg ADR", f"${mean_adr:.0f}")

st.markdown("---")

# ─── Tabs ────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview",
    "📅 Seasonality",
    "👥 Segments",
    "⏱️ Lead Time",
    "💡 Recommendations",
])


# ─── Tab 1: Overview ─────────────────────────────────────────────────────────
with tab1:
    st.subheader("Cancellation overview")

    c1, c2 = st.columns(2)

    with c1:
        fig, ax = plt.subplots(figsize=(6, 5))
        cancel_counts = dff["is_canceled"].value_counts()
        ax.pie(
            cancel_counts,
            labels=["Not cancelled", "Cancelled"],
            colors=[TEAL, RED],
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 11},
        )
        ax.set_title(f"Booking status distribution\n(Total: {len(dff):,})")
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with c2:
        fig, ax = plt.subplots(figsize=(7, 5))
        by_deposit = (
            dff.groupby("deposit_type", observed=True)["is_canceled"].mean() * 100
        ).sort_values()
        bars = ax.barh(by_deposit.index, by_deposit.values, color=[TEAL, GOLD, RED])
        ax.set_xlabel("Cancellation rate (%)")
        ax.set_title("Cancellation rate by deposit type")
        for bar in bars:
            ax.text(
                bar.get_width() + 0.5,
                bar.get_y() + bar.get_height() / 2,
                f"{bar.get_width():.1f}%",
                va="center",
                fontsize=10,
            )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.info(
        "**Interpretation:** The aggregate cancellation rate is well above the "
        "20–30% industry benchmark. Deposit type creates meaningful variation — "
        "but interactions with market segment matter more than the headline split (see *Segments* tab)."
    )


# ─── Tab 2: Seasonality ──────────────────────────────────────────────────────
with tab2:
    st.subheader("Booking and cancellation trends over time")

    monthly = (
        dff.groupby("arrival_date_month", observed=True)
        .agg(total=("is_canceled", "count"), canceled=("is_canceled", "sum"))
        .reset_index()
    )
    monthly["cancel_rate"] = monthly["canceled"] / monthly["total"] * 100

    fig, axes = plt.subplots(2, 1, figsize=(12, 8))

    axes[0].bar(monthly["arrival_date_month"].astype(str), monthly["total"],
                color=TEAL, alpha=0.85, label="Total bookings")
    axes[0].bar(monthly["arrival_date_month"].astype(str), monthly["canceled"],
                color=RED, alpha=0.85, label="Cancelled")
    axes[0].set_ylabel("Booking count")
    axes[0].set_title("Booking volume vs. cancellations by month")
    axes[0].legend()
    axes[0].tick_params(axis="x", rotation=45)

    axes[1].plot(monthly["arrival_date_month"].astype(str), monthly["cancel_rate"],
                 marker="o", color=GOLD, linewidth=2.5, markersize=7)
    axes[1].axhline(monthly["cancel_rate"].mean(), linestyle="--", color=RED,
                    label=f"Average: {monthly['cancel_rate'].mean():.1f}%")
    axes[1].set_ylabel("Cancellation rate (%)")
    axes[1].set_title("Cancellation rate by month")
    axes[1].tick_params(axis="x", rotation=45)
    axes[1].legend()

    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.markdown("**Top 3 peak months by volume:**")
    st.dataframe(
        monthly.nlargest(3, "total")[["arrival_date_month", "total", "cancel_rate"]]
        .rename(columns={
            "arrival_date_month": "Month",
            "total": "Bookings",
            "cancel_rate": "Cancel rate (%)",
        })
        .style.format({"Bookings": "{:,.0f}", "Cancel rate (%)": "{:.1f}"}),
        use_container_width=True,
    )


# ─── Tab 3: Segments ─────────────────────────────────────────────────────────
with tab3:
    st.subheader("Customer segmentation")

    seg = (
        dff.groupby("market_segment", observed=True)
        .agg(count=("is_canceled", "count"),
             cancel_rate=("is_canceled", "mean"),
             avg_adr=("adr", "mean"))
        .reset_index()
    )
    seg["cancel_rate"] *= 100
    seg = seg.sort_values("count", ascending=False)

    c1, c2 = st.columns(2)

    with c1:
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.bar(seg["market_segment"], seg["count"], color=PALETTE[: len(seg)])
        ax.set_title("Volume by market segment")
        ax.set_ylabel("Bookings")
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with c2:
        fig, ax = plt.subplots(figsize=(7, 5))
        sorted_seg = seg.sort_values("cancel_rate")
        ax.barh(
            sorted_seg["market_segment"],
            sorted_seg["cancel_rate"],
            color=[RED if r > 35 else TEAL for r in sorted_seg["cancel_rate"]],
        )
        ax.axvline(
            dff["is_canceled"].mean() * 100,
            linestyle="--",
            color=NAVY,
            label=f"Overall: {dff['is_canceled'].mean()*100:.1f}%",
        )
        ax.set_title("Cancellation rate by segment")
        ax.set_xlabel("Cancellation rate (%)")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.markdown("**Segment detail:**")
    st.dataframe(
        seg.rename(columns={
            "market_segment": "Segment",
            "count": "Bookings",
            "cancel_rate": "Cancel rate (%)",
            "avg_adr": "Avg ADR (USD)",
        }).style.format({
            "Bookings": "{:,.0f}",
            "Cancel rate (%)": "{:.1f}",
            "Avg ADR (USD)": "${:.2f}",
        }),
        use_container_width=True,
    )

    # Deposit × Segment heatmap
    st.markdown("**Cancellation rate (%) — Market Segment × Deposit Type**")
    pivot = dff.pivot_table(
        values="is_canceled",
        index="market_segment",
        columns="deposit_type",
        aggfunc="mean",
    ) * 100
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="RdYlGn_r",
                linewidths=0.5, ax=ax, vmin=0, vmax=100)
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# ─── Tab 4: Lead Time ────────────────────────────────────────────────────────
with tab4:
    st.subheader("Lead time and cancellation probability")

    lt = (
        dff.groupby("lead_time_bucket", observed=True)
        .agg(count=("is_canceled", "count"), cancel_rate=("is_canceled", "mean"))
        .reset_index()
    )
    lt["cancel_rate"] *= 100

    c1, c2 = st.columns(2)

    with c1:
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.hist(dff["lead_time"], bins=50, color=TEAL, edgecolor="white", alpha=0.85)
        ax.axvline(dff["lead_time"].median(), color=RED, linestyle="--",
                   label=f"Median: {dff['lead_time'].median():.0f} d")
        ax.axvline(dff["lead_time"].mean(), color=GOLD, linestyle="--",
                   label=f"Mean: {dff['lead_time'].mean():.0f} d")
        ax.set_title("Lead time distribution")
        ax.set_xlabel("Lead time (days)")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with c2:
        fig, ax = plt.subplots(figsize=(7, 5))
        bars = ax.bar(
            lt["lead_time_bucket"].astype(str),
            lt["cancel_rate"],
            color=[RED if r > 40 else GOLD if r > 25 else TEAL
                   for r in lt["cancel_rate"]],
        )
        ax.bar_label(bars, fmt="%.1f%%", padding=3)
        ax.axhline(dff["is_canceled"].mean() * 100, linestyle="--", color=NAVY,
                   label=f"Avg: {dff['is_canceled'].mean()*100:.1f}%")
        ax.set_title("Cancellation rate by lead-time bucket")
        ax.set_ylabel("Cancellation rate (%)")
        ax.tick_params(axis="x", rotation=30)
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.info(
        "**Pattern:** Cancellation rises monotonically with lead time. "
        "This justifies a **tiered deposit policy** rather than a flat rate — "
        "the marginal commitment cost should match the marginal cancellation risk."
    )


# ─── Tab 5: Recommendations ──────────────────────────────────────────────────
with tab5:
    st.subheader("Business recommendations — prioritised")

    recommendations = [
        {
            "id": "R1",
            "title": "Lead-time-tiered deposit policy",
            "priority": "🔴 High",
            "impact": "High",
            "effort": "Low",
            "body": (
                "Bookings with lead time >90 days require a 20–30% deposit. "
                "Reduces phantom bookings without deterring late, high-conversion traffic."
            ),
        },
        {
            "id": "R2",
            "title": "Dynamic pricing before peak season",
            "priority": "🔴 High",
            "impact": "High",
            "effort": "Medium",
            "body": (
                "Stage ADR increases in the 2–4 weeks before July–August–October peaks "
                "to optimise revenue per available room without demand suppression."
            ),
        },
        {
            "id": "R3",
            "title": "Direct-booking incentive bundle",
            "priority": "🟡 Medium",
            "impact": "Medium",
            "effort": "Medium",
            "body": (
                "Free breakfast, early check-in, loyalty points for direct bookings — "
                "cuts 15–25% OTA commission and builds repeat-customer base."
            ),
        },
        {
            "id": "R4",
            "title": "Repeat-guest retention programme",
            "priority": "🟡 Medium",
            "impact": "Medium",
            "effort": "High",
            "body": (
                "Repeat guests (is_repeated_guest = 1) historically cancel less and "
                "transact at higher values. Prioritise loyalty programme spend here."
            ),
        },
        {
            "id": "R5",
            "title": "Early-warning cancellation system",
            "priority": "🟢 Long-term",
            "impact": "High",
            "effort": "High",
            "body": (
                "Score booking-level cancellation risk using lead time × deposit × segment. "
                "Trigger proactive outreach (reminder, special offer) at T-30 days for high-risk bookings."
            ),
        },
    ]

    for r in recommendations:
        st.markdown(f"""
            <div class="recommendation-box">
                <strong>{r['id']} — {r['title']}</strong> &nbsp; {r['priority']}<br>
                <small><i>Impact: {r['impact']} · Effort: {r['effort']}</i></small><br><br>
                {r['body']}
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption(
        "These recommendations are derived from the patterns shown in the data above. "
        "Implementation details — particularly deposit threshold optimisation and "
        "dynamic pricing band design — require A/B testing on live booking flow."
    )


# ─── Footer ──────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"""
    <div style='text-align: center; color: #888780; font-size: 0.85rem;'>
        Built by <strong>Reinaldi Santoso</strong> ·
        <i>Mining Engineer · Data Practitioner · Business & Strategy Consultant</i><br>
        Companion to <a href='../notebooks/hotel_booking_analysis.ipynb'>hotel_booking_analysis.ipynb</a>
    </div>
    """,
    unsafe_allow_html=True,
)
