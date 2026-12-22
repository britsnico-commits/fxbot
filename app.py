# ============================================================
# CANIC FXBOT - RESPONSIVE TRADING DASHBOARD
# FINAL VERSION - DYNAMIC FORECAST & TRADE EXPLANATIONS
# ============================================================
#
# FEATURES
# --------
# - Desktop and mobile responsive layout
# - Single-toggle dark mode
# - Colour-coded performance statistics
# - Separate forecast and paper-trade results
# - Dynamic explanations using recorded results
# - Independent settlement verification
# - Responsive trade history
# - Equity and EUR/USD charts
# - Additional analytics
# - Full technical trade records
#
# READ-ONLY DASHBOARD
# -------------------
# Does not open, settle or modify trades.
# Does not change predictions or verification records.
#
# ============================================================

import os
import math
import html
from datetime import datetime, timezone

import pandas as pd
import streamlit as st
import yfinance as yf

try:
    import altair as alt
except ImportError:
    alt = None


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CANIC FXBOT",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

os.makedirs("results", exist_ok=True)


# ============================================================
# DARK MODE
# ============================================================

if "fx_dark_mode" not in st.session_state:
    st.session_state.fx_dark_mode = False

header_left, header_right = st.columns([4, 1])

with header_right:
    st.toggle(
        "Dark Mode",
        key="fx_dark_mode"
    )

is_dark = st.session_state.fx_dark_mode


# ============================================================
# THEME
# ============================================================

BG = "#0b1220" if is_dark else "#f3f6fb"
CARD = "#172338" if is_dark else "#ffffff"
TEXT = "#f1f5f9" if is_dark else "#172033"
MUTED = "#a7b4c8" if is_dark else "#64748b"
BORDER = "#334155" if is_dark else "#e2e8f0"

GREEN = "#16a34a"
RED = "#dc2626"
BLUE = "#3b82f6"
PURPLE = "#8b5cf6"
TEAL = "#0d9488"
AMBER = "#d97706"

STAT_BG = {
    "green": "#12392e" if is_dark else "#ecfdf5",
    "blue": "#172f55" if is_dark else "#eff6ff",
    "purple": "#302052" if is_dark else "#f5f3ff",
    "teal": "#123c3d" if is_dark else "#f0fdfa",
    "red": "#451e28" if is_dark else "#fef2f2",
    "amber": "#46331c" if is_dark else "#fffbeb",
}

STAT_COLORS = {
    "green": GREEN,
    "blue": BLUE,
    "purple": PURPLE,
    "teal": TEAL,
    "red": RED,
    "amber": AMBER,
}


# ============================================================
# CSS
# ============================================================

st.markdown(
    f"""
<style>

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
    background-color: {BG};
    color: {TEXT};
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

.block-container {{
    max-width: 1450px;
    padding-top: 0.8rem;
    padding-bottom: 3rem;
}}

[data-testid="stMarkdownContainer"] {{
    color: {TEXT};
}}

[data-testid="stMetric"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 14px;
    min-width: 0;
}}

[data-testid="stMetricLabel"] {{
    color: {MUTED};
}}

[data-testid="stMetricValue"] {{
    color: {TEXT};
}}

[data-testid="stExpander"] {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {{
    min-width: 0;
}}

[data-testid="stHorizontalBlock"] {{
    gap: 0.8rem;
}}

.fx-title {{
    font-size: 28px;
    font-weight: 850;
    color: {TEXT};
}}

.fx-subtitle {{
    font-size: 12px;
    color: {MUTED};
    margin-top: 4px;
}}

.fx-section {{
    font-size: 19px;
    font-weight: 800;
    color: {TEXT};
    margin: 22px 0 12px;
}}

.fx-card {{
    background: {CARD};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 16px;
    padding: 17px;
    margin-bottom: 12px;
    min-width: 0;
    overflow-wrap: anywhere;
}}

.fx-card-title {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    margin-bottom: 10px;
}}

.fx-value {{
    color: {TEXT};
    font-size: 28px;
    font-weight: 850;
}}

.fx-small {{
    color: {MUTED};
    font-size: 12px;
    line-height: 1.5;
}}

.fx-divider {{
    border-top: 1px solid {BORDER};
    margin: 12px 0;
}}

.fx-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin: 9px 0;
}}

.fx-row-label {{
    color: {MUTED};
    font-size: 12px;
    flex: 1;
}}

.fx-row-value {{
    color: {TEXT};
    font-size: 13px;
    font-weight: 750;
    text-align: right;
    overflow-wrap: anywhere;
    min-width: 0;
}}

.fx-signal {{
    background: linear-gradient(
        135deg,
        #f59e0b,
        #b45309
    );
    color: white;
    border-radius: 16px;
    padding: 19px;
    margin-bottom: 12px;
}}

.fx-signal-main {{
    font-size: 36px;
    font-weight: 900;
    margin: 9px 0;
}}

.fx-signal-details {{
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 15px;
}}

.fx-signal-number {{
    font-size: 23px;
    font-weight: 850;
}}

.fx-balance {{
    background: linear-gradient(
        135deg,
        #111827,
        #1e293b
    );
    color: white;
    border-radius: 16px;
    padding: 19px;
    margin-bottom: 12px;
}}

.fx-balance-value {{
    font-size: 35px;
    font-weight: 900;
    margin: 9px 0;
}}

.fx-note {{
    background: {'#172338' if is_dark else '#eaf2ff'};
    color: {TEXT};
    border-left: 3px solid {BLUE};
    padding: 11px 13px;
    border-radius: 9px;
    font-size: 12px;
    line-height: 1.6;
    margin-bottom: 12px;
}}

.fx-dynamic-note {{
    background: {'#172338' if is_dark else '#f8fafc'};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-left: 4px solid {BLUE};
    padding: 13px 15px;
    border-radius: 10px;
    font-size: 12px;
    line-height: 1.7;
    margin-bottom: 12px;
}}

.fx-comparison-note {{
    background: {'#172338' if is_dark else '#eef2ff'};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-left: 4px solid {PURPLE};
    padding: 14px 16px;
    border-radius: 10px;
    font-size: 13px;
    line-height: 1.7;
    margin: 5px 0 16px;
}}

.fx-stat {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 16px;
    min-width: 0;
    height: 100%;
}}

.fx-stat-label {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

.fx-stat-value {{
    font-size: 29px;
    font-weight: 900;
    margin: 9px 0;
}}

.fx-stat-detail {{
    font-size: 11px;
    color: {MUTED};
}}

.fx-status {{
    display: inline-block;
    font-size: 12px;
    font-weight: 800;
    padding: 5px 10px;
    border-radius: 999px;
    background: {'#243247' if is_dark else '#f1f5f9'};
}}

.fx-history {{
    width: 100%;
    min-width: 0;
}}

.fx-history-table {{
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    background: {CARD};
    border-radius: 12px;
    overflow: hidden;
    color: {TEXT};
}}

.fx-history-table th {{
    background: {'#243247' if is_dark else '#e8eef6'};
    color: {MUTED};
    padding: 11px;
    font-size: 11px;
    text-align: left;
    font-weight: 800;
}}

.fx-history-table td {{
    padding: 11px;
    border-bottom: 1px solid {BORDER};
    font-size: 12px;
    overflow-wrap: anywhere;
}}

.fx-history-table tr:last-child td {{
    border-bottom: none;
}}

.fx-mobile-trades {{
    display: none;
}}

.fx-trade-card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 9px;
    min-width: 0;
}}

.fx-trade-head {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
}}

.fx-trade-direction {{
    font-size: 15px;
    font-weight: 850;
    color: {TEXT};
}}

.fx-trade-result {{
    font-size: 12px;
    font-weight: 800;
}}

.fx-trade-pnl {{
    font-size: 16px;
    font-weight: 850;
    text-align: right;
    white-space: nowrap;
}}

.fx-trade-meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px 12px;
    margin-top: 9px;
    color: {MUTED};
    font-size: 11px;
    line-height: 1.5;
}}

.fx-trade-date {{
    color: {MUTED};
    font-size: 11px;
    margin-top: 6px;
}}

.fx-history-desktop {{
    display: block;
}}

@media (max-width: 900px) {{

    .block-container {{
        padding-left: 0.75rem;
        padding-right: 0.75rem;
    }}

    .fx-history-desktop {{
        display: none;
    }}

    .fx-mobile-trades {{
        display: block;
    }}

    .fx-title {{
        font-size: 23px;
    }}

}}

@media (max-width: 600px) {{

    .block-container {{
        padding-left: 0.55rem;
        padding-right: 0.55rem;
        padding-top: 0.5rem;
    }}

    .fx-title {{
        font-size: 21px;
    }}

    .fx-section {{
        font-size: 16px;
        margin-top: 18px;
    }}

    .fx-card {{
        padding: 13px;
    }}

    .fx-signal,
    .fx-balance {{
        padding: 15px;
    }}

    .fx-signal-main {{
        font-size: 30px;
    }}

    .fx-signal-number {{
        font-size: 20px;
    }}

    .fx-balance-value {{
        font-size: 29px;
    }}

    .fx-stat {{
        padding: 12px;
    }}

    .fx-stat-value {{
        font-size: 24px;
    }}

    .fx-trade-card {{
        padding: 11px;
    }}

    .fx-row {{
        gap: 8px;
    }}

    .fx-row-value {{
        font-size: 12px;
    }}

}}

@media (max-width: 380px) {{

    .fx-trade-head {{
        flex-wrap: wrap;
    }}

    .fx-trade-pnl {{
        font-size: 15px;
    }}

    .fx-signal-main {{
        font-size: 27px;
    }}

}}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

with header_left:

    st.markdown(
        """
<div class="fx-title">📈 CANIC FXBOT</div>
<div class="fx-subtitle">
EUR/USD • Paper Trading • Automated Forecasting & Verification
</div>
""",
        unsafe_allow_html=True
    )

st.caption(
    "45/55 probability rule • ADX filter • "
    "20-hour settlement • 2-pip spread • "
    "60-second refresh"
)


# ============================================================
# AUTO REFRESH
# ============================================================

try:
    from streamlit_autorefresh import st_autorefresh

    st_autorefresh(
        interval=60000,
        key="fxbot_refresh"
    )

except Exception:
    pass


# ============================================================
# HELPERS
# ============================================================

def load_csv(path):

    try:
        if os.path.exists(path):
            return pd.read_csv(path)
    except Exception:
        pass

    return pd.DataFrame()


def safe_float(value, default=0.0):

    try:
        number = float(value)

        if math.isfinite(number):
            return number

    except (ValueError, TypeError):
        pass

    return default


def safe_text(value, default="N/A"):

    try:
        if pd.isna(value):
            return default
    except Exception:
        pass

    if value is None:
        return default

    text = str(value).strip()

    if not text or text.lower() in ["nan", "none", "nat"]:
        return default

    return text


def normalize_probability(value):

    value = safe_float(value)

    if 0 < value <= 1:
        value *= 100

    return value


def parse_timestamp(value):

    try:
        result = pd.to_datetime(
            value,
            utc=True,
            errors="coerce"
        )

        if pd.isna(result):
            return None

        return result

    except Exception:
        return None


def format_timestamp(value, mobile=False):

    timestamp = parse_timestamp(value)

    if timestamp is None:
        return "N/A"

    if mobile:
        return timestamp.strftime("%d %b, %H:%M")

    return timestamp.strftime(
        "%d %b %Y, %H:%M UTC"
    )


def normalize_status(value):
    return safe_text(value, "").upper()


def status_color(status):

    status = normalize_status(status)

    if status in ["WIN", "VERIFIED", "CORRECT"]:
        return GREEN

    if status in ["LOSS", "WRONG", "DISCREPANCY"]:
        return RED

    if status in ["OPEN", "PENDING"]:
        return AMBER

    return MUTED


def format_signed_money(value):
    return f"${safe_float(value):+,.2f}"


def escape(value):
    return html.escape(str(value), quote=True)


def get_live_chart(live_prices_df):

    try:
        data = yf.download(
            "EURUSD=X",
            period="1d",
            interval="15m",
            auto_adjust=True,
            progress=False,
            threads=False
        )

        if data is not None and len(data) > 10:

            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)

            if "Close" in data.columns:
                return data[["Close"]].copy()

    except Exception:
        pass

    try:
        if (
            not live_prices_df.empty
            and "timestamp" in live_prices_df.columns
            and "price" in live_prices_df.columns
        ):

            data = live_prices_df.copy()

            data["timestamp"] = pd.to_datetime(
                data["timestamp"],
                utc=True,
                errors="coerce"
            )

            data["price"] = pd.to_numeric(
                data["price"],
                errors="coerce"
            )

            data = data.dropna(
                subset=["timestamp", "price"]
            )

            data = data.sort_values("timestamp")

            if not data.empty:

                latest_time = data["timestamp"].max()

                cutoff = latest_time - pd.Timedelta(hours=24)

                data = data[
                    data["timestamp"] >= cutoff
                ]

                data = data.set_index("timestamp")

                return data[["price"]].rename(
                    columns={"price": "Close"}
                )

    except Exception:
        pass

    return pd.DataFrame()


# ============================================================
# LOAD DATA
# ============================================================

today_sig = load_csv("results/today_signal.csv")
trades = load_csv("results/paper_trades.csv")
live_prices = load_csv("results/live_prices.csv")
sig_hist = load_csv("results/signal_history.csv")
audit_log = load_csv("results/audit_log.csv")
verification = load_csv("results/trade_verification.csv")


# ============================================================
# CURRENT SIGNAL
# ============================================================

prob = 0.0
price = 0.0
adx = 0.0
signal = "HOLD"
signal_date = "N/A"

if not today_sig.empty:

    row = today_sig.iloc[-1]

    prob = normalize_probability(
        row.get("prob_up", row.get("prob", 0))
    )

    price = safe_float(
        row.get("price", 0)
    )

    adx = safe_float(
        row.get("adx", 0)
    )

    signal = normalize_status(
        row.get("signal", "HOLD")
    )

    signal_date = safe_text(
        row.get("date", row.get("timestamp", ""))
    )


# ============================================================
# OPEN AND COMPLETED TRADES
# ============================================================

open_trade = None
latest_trade = None

if not trades.empty and "status" in trades.columns:

    statuses = (
        trades["status"]
        .astype(str)
        .str.upper()
    )

    open_rows = trades[
        statuses.eq("OPEN")
    ]

    completed_rows = trades[
        statuses.isin(["WIN", "LOSS"])
    ]

    if not open_rows.empty:
        open_trade = open_rows.iloc[-1]

    if not completed_rows.empty:
        latest_trade = completed_rows.iloc[-1]


# ============================================================
# LATEST LIVE PRICE
# ============================================================

current_live_price = None

if not live_prices.empty and "price" in live_prices.columns:

    current_live_price = safe_float(
        live_prices.iloc[-1].get("price"),
        None
    )


# ============================================================
# TRADING PERFORMANCE
# ============================================================

START_BALANCE = 100.0

balance = START_BALANCE
total_pnl = 0.0
reset_adjustments = 0.0

wins = 0
losses = 0
closed = 0

trading_pnls = []

if not trades.empty:

    for _, row in trades.iterrows():

        status = normalize_status(
            row.get("status")
        )

        pnl = safe_float(
            row.get("pnl", 0)
        )

        if status == "RESET":
            reset_adjustments += pnl
            continue

        if status == "VOID":
            continue

        if status not in [
            "WIN",
            "LOSS",
            "CLOSED",
            "SETTLED"
        ]:
            continue

        trading_pnls.append(pnl)

        total_pnl += pnl
        closed += 1

        if pnl > 0:
            wins += 1

        elif pnl < 0:
            losses += 1

balance = (
    START_BALANCE
    + total_pnl
    + reset_adjustments
)

win_rate = (
    wins / closed * 100
    if closed
    else 0.0
)

gross_profit = sum(
    p for p in trading_pnls if p > 0
)

gross_loss = abs(
    sum(p for p in trading_pnls if p < 0)
)

if gross_loss > 0:
    profit_factor = gross_profit / gross_loss

elif gross_profit > 0:
    profit_factor = float("inf")

else:
    profit_factor = 0.0


# ============================================================
# DRAWDOWN
# ============================================================

equity = [START_BALANCE]

for pnl in trading_pnls:
    equity.append(equity[-1] + pnl)

peak = equity[0]
max_drawdown = 0.0

for value in equity:

    peak = max(peak, value)

    max_drawdown = max(
        max_drawdown,
        peak - value
    )


# ============================================================
# STREAK
# ============================================================

streak = 0
streak_type = "NONE"

longest_win = 0
longest_loss = 0

current_type = None
current_count = 0

for pnl in trading_pnls:

    if pnl > 0:
        result = "WIN"

    elif pnl < 0:
        result = "LOSS"

    else:
        current_type = None
        current_count = 0
        continue

    if result == current_type:
        current_count += 1

    else:
        current_type = result
        current_count = 1

    if result == "WIN":
        longest_win = max(
            longest_win,
            current_count
        )

    else:
        longest_loss = max(
            longest_loss,
            current_count
        )

    streak = current_count
    streak_type = current_type


# ============================================================
# FORECAST ACCURACY
# ============================================================

pred_total = len(audit_log)
pred_correct = 0

conf_total = 0
conf_correct = 0

latest_audit = None

if not audit_log.empty:

    if "correct" in audit_log.columns:

        correct_values = (
            audit_log["correct"]
            .astype(str)
            .str.lower()
            .eq("true")
        )

        pred_correct = int(
            correct_values.sum()
        )

    if (
        "prob_up" in audit_log.columns
        and "correct" in audit_log.columns
    ):

        probabilities = pd.to_numeric(
            audit_log["prob_up"],
            errors="coerce"
        )

        probabilities = probabilities.where(
            probabilities > 1,
            probabilities * 100
        )

        confident_mask = (
            (probabilities > 55)
            | (probabilities < 45)
        )

        conf_total = int(
            confident_mask.sum()
        )

        conf_correct = int(
            correct_values[confident_mask].sum()
        )

    latest_audit = audit_log.iloc[-1]

pred_accuracy = (
    pred_correct / pred_total * 100
    if pred_total
    else 0.0
)

conf_accuracy = (
    conf_correct / conf_total * 100
    if conf_total
    else 0.0
)


# ============================================================
# VERIFICATION STATUS
# ============================================================

verification_status = "PENDING"
verification_row = None

if latest_trade is not None and not verification.empty:

    if (
        "timestamp" in verification.columns
        and "verification_status" in verification.columns
    ):

        trade_key = safe_text(
            latest_trade.get("timestamp")
        )

        matches = verification[
            verification["timestamp"]
            .astype(str)
            == trade_key
        ]

        if not matches.empty:

            verification_row = matches.iloc[-1]

            verification_status = normalize_status(
                verification_row.get(
                    "verification_status",
                    "PENDING"
                )
            )


# ============================================================
# DYNAMIC EXPLANATION HELPERS
# ============================================================

def readable_date(value):

    timestamp = parse_timestamp(value)

    if timestamp is None:
        return safe_text(value)

    return timestamp.strftime("%d %B %Y")


def build_forecast_explanation(audit_row):

    if audit_row is None:
        return (
            "No completed daily forecast is available "
            "for evaluation."
        )

    predicted = normalize_status(
        audit_row.get("predicted")
    )

    actual = normalize_status(
        audit_row.get("actual")
    )

    correct = (
        safe_text(
            audit_row.get("correct"),
            "False"
        ).lower() == "true"
    )

    prediction_date = readable_date(
        audit_row.get(
            "prediction_date",
            audit_row.get("date")
        )
    )

    outcome_date = readable_date(
        audit_row.get(
            "outcome_date",
            audit_row.get("date")
        )
    )

    movement = safe_float(
        audit_row.get("move_pct")
    )

    if predicted == "BUY":
        prediction_text = "EUR/USD would rise"

    elif predicted == "SELL":
        prediction_text = "EUR/USD would fall"

    else:
        prediction_text = (
            "EUR/USD would remain within "
            "the configured HOLD threshold"
        )

    if movement > 0:
        movement_text = (
            f"rose by {abs(movement):.3f}%"
        )

    elif movement < 0:
        movement_text = (
            f"fell by {abs(movement):.3f}%"
        )

    else:
        movement_text = "remained unchanged"

    result_text = (
        "correct"
        if correct
        else "incorrect"
    )

    if predicted == "HOLD":

        return (
            f"FXBOT predicted that EUR/USD would remain "
            f"within its configured HOLD threshold "
            f"between the completed daily candles of "
            f"{prediction_date} and {outcome_date}. "
            f"The recorded price {movement_text}. "
            f"Under the 0.20% HOLD threshold, "
            f"the forecast was {result_text}."
        )

    return (
        f"FXBOT predicted {prediction_text} between "
        f"the completed daily candles of "
        f"{prediction_date} and {outcome_date}. "
        f"The recorded price instead {movement_text}. "
        f"The daily directional forecast was "
        f"{result_text}."
        if not correct
        else
        f"FXBOT predicted {prediction_text} between "
        f"the completed daily candles of "
        f"{prediction_date} and {outcome_date}. "
        f"The recorded price {movement_text}. "
        f"The daily directional forecast was correct."
    )


def build_trade_explanation(trade_row):

    if trade_row is None:
        return (
            "No completed paper trade is available."
        )

    direction = normalize_status(
        trade_row.get("signal")
    )

    status = normalize_status(
        trade_row.get("status")
    )

    entry = safe_float(
        trade_row.get("price"),
        None
    )

    settlement = safe_float(
        trade_row.get("settle_price"),
        None
    )

    pnl = safe_float(
        trade_row.get("pnl")
    )

    opened = readable_date(
        trade_row.get("timestamp")
    )

    if entry is None or settlement is None:

        return (
            f"FXBOT recorded a {direction} paper trade "
            f"opened on {opened}. "
            f"The recorded result was {status}, "
            f"with PnL of {format_signed_money(pnl)}. "
            f"Complete entry and settlement prices "
            f"are unavailable for a price comparison."
        )

    if direction == "BUY":

        price_difference = (
            settlement - entry
        )

        favourable = price_difference > 0

    elif direction == "SELL":

        price_difference = (
            entry - settlement
        )

        favourable = price_difference > 0

    else:

        price_difference = 0
        favourable = False

    movement_pips = (
        price_difference * 10000
    )

    if favourable:

        movement_text = (
            f"moved favourably by "
            f"{abs(movement_pips):.1f} pips"
        )

    elif movement_pips < 0:

        movement_text = (
            f"moved against the position by "
            f"{abs(movement_pips):.1f} pips"
        )

    else:

        movement_text = (
            "finished at the adjusted entry price"
        )

    return (
        f"FXBOT opened a {direction} paper trade "
        f"on {opened} at {entry:.5f}, including "
        f"the configured spread. "
        f"The recorded settlement price was "
        f"{settlement:.5f}. "
        f"The price {movement_text}. "
        f"The recorded trade result was {status}, "
        f"with PnL of {format_signed_money(pnl)}."
    )


def build_comparison_explanation(
    audit_row,
    trade_row
):

    if audit_row is None or trade_row is None:

        return (
            "Daily forecast evaluations and paper-trade "
            "results use different measurement periods."
        )

    audit_correct = (
        safe_text(
            audit_row.get("correct"),
            "False"
        ).lower() == "true"
    )

    trade_status = normalize_status(
        trade_row.get("status")
    )

    if not audit_correct and trade_status == "WIN":

        return (
            "The daily forecast was WRONG, but the "
            "paper trade WON. This is possible because "
            "the forecast compares completed daily "
            "closing prices, while the paper trade "
            "uses its own entry price and 20-hour "
            "settlement period. The two results "
            "measure different market movements."
        )

    if audit_correct and trade_status == "LOSS":

        return (
            "The daily forecast was CORRECT, but the "
            "paper trade LOST. A correct daily direction "
            "does not guarantee a profitable trade. "
            "The trade uses a different entry time, "
            "20-hour holding period and spread."
        )

    if audit_correct and trade_status == "WIN":

        return (
            "The daily forecast was CORRECT and the "
            "latest settled paper trade WON. "
            "These are two separate successful results, "
            "measured over different periods."
        )

    return (
        "The daily forecast and the latest settled "
        "paper trade are evaluated independently. "
        "The forecast measures completed daily "
        "closing-price direction, while the trade "
        "measures its separate 20-hour settlement."
    )


# ============================================================
# TRADING OVERVIEW
# ============================================================

st.markdown(
    '<div class="fx-section">Trading Overview</div>',
    unsafe_allow_html=True
)

overview_left, overview_middle, overview_right = st.columns(
    [1.3, 1, 1],
    gap="medium"
)


with overview_left:

    signal_symbol = (
        "🟢" if signal == "BUY"
        else "🔴" if signal == "SELL"
        else "🟡"
    )

    st.markdown(
        f"""
<div class="fx-signal">

<div style="font-size:11px;font-weight:800;">
LATEST MODEL SIGNAL
</div>

<div class="fx-signal-main">
{signal_symbol} {escape(signal)}
</div>

<div style="font-size:12px;">
{escape(signal_date)}
</div>

<div class="fx-signal-details">

<div>
<div style="font-size:11px;">PROBABILITY UP</div>
<div class="fx-signal-number">{prob:.1f}%</div>
</div>

<div>
<div style="font-size:11px;">ADX</div>
<div class="fx-signal-number">{adx:.1f}</div>
</div>

<div>
<div style="font-size:11px;">REFERENCE PRICE</div>
<div class="fx-signal-number">{price:.4f}</div>
</div>

</div>

</div>
""",
        unsafe_allow_html=True
    )


with overview_middle:

    st.markdown(
        f"""
<div class="fx-balance">

<div style="font-size:11px;font-weight:800;">
PAPER ACCOUNT BALANCE
</div>

<div class="fx-balance-value">
${balance:,.2f}
</div>

<div style="font-size:12px;color:#cbd5e1;">
Starting balance: $100.00
</div>

<div style="
    margin-top:12px;
    font-size:16px;
    font-weight:800;
    color:{'#4ade80' if total_pnl >= 0 else '#f87171'};
">
Trading PnL: {format_signed_money(total_pnl)}
</div>

<div style="font-size:12px;color:#cbd5e1;">
Reset adjustments: {format_signed_money(reset_adjustments)}
</div>

</div>
""",
        unsafe_allow_html=True
    )


with overview_right:

    if open_trade is not None:

        direction = normalize_status(
            open_trade.get("signal")
        )

        entry_real = safe_float(
            open_trade.get("entry_price_real")
        )

        stake = safe_float(
            open_trade.get("stake")
        )

        pip_text = "N/A"

        if current_live_price is not None:

            if direction == "BUY":
                pips = (
                    current_live_price - entry_real
                ) * 10000
            else:
                pips = (
                    entry_real - current_live_price
                ) * 10000

            pip_text = f"{pips:+.1f} pips"

        st.markdown(
            f"""
<div class="fx-card">

<div class="fx-card-title">
OPEN PAPER POSITION
</div>

<div class="fx-value">
{escape(direction)}
</div>

<div class="fx-divider"></div>

<div class="fx-row">
<span class="fx-row-label">Market entry</span>
<span class="fx-row-value">{entry_real:.5f}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Current market</span>
<span class="fx-row-value">
{f'{current_live_price:.5f}' if current_live_price is not None else 'N/A'}
</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Unrealised movement</span>
<span class="fx-row-value">{pip_text}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Stake</span>
<span class="fx-row-value">${stake:.2f}</span>
</div>

<div class="fx-small" style="margin-top:12px;">
Final WIN/LOSS is determined at settlement.
</div>

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            """
<div class="fx-card">
<div class="fx-card-title">OPEN PAPER POSITION</div>
<div class="fx-value">NONE</div>
<div class="fx-small" style="margin-top:12px;">
No active paper-trading position.
</div>
</div>
""",
            unsafe_allow_html=True
        )


# ============================================================
# PERFORMANCE STATISTICS
# ============================================================

st.markdown(
    '<div class="fx-section">Performance</div>',
    unsafe_allow_html=True
)


def stat_card(title, value, detail, colour):

    accent = STAT_COLORS[colour]
    background = STAT_BG[colour]

    st.markdown(
        f"""
<div class="fx-stat" style="
    background:{background};
    border-left:5px solid {accent};
">

<div class="fx-stat-label">
{escape(title)}
</div>

<div class="fx-stat-value" style="color:{accent};">
{escape(value)}
</div>

<div class="fx-stat-detail">
{escape(detail)}
</div>

</div>
""",
        unsafe_allow_html=True
    )


p1, p2, p3 = st.columns(3)

with p1:
    stat_card(
        "Paper Trade Win Rate",
        f"{win_rate:.1f}%",
        f"{wins} wins / {losses} losses • {closed} closed",
        "green"
    )

with p2:
    stat_card(
        "Daily Forecast Accuracy",
        f"{pred_accuracy:.1f}%",
        f"{pred_correct}/{pred_total} correct forecasts",
        "blue"
    )

with p3:
    stat_card(
        "Confident Forecast Accuracy",
        f"{conf_accuracy:.1f}%",
        f"{conf_correct}/{conf_total} confident forecasts",
        "purple"
    )


p4, p5, p6 = st.columns(3)

with p4:

    pf_text = (
        "∞"
        if math.isinf(profit_factor)
        else f"{profit_factor:.2f}"
    )

    stat_card(
        "Trading Profit Factor",
        pf_text,
        "Gross profits / gross losses",
        "teal"
    )

with p5:
    stat_card(
        "Maximum Trading Drawdown",
        f"-${max_drawdown:.2f}",
        "Trading PnL only",
        "red"
    )

with p6:
    stat_card(
        "Current Trading Streak",
        f"{streak} {streak_type}",
        f"Best W{longest_win} / L{longest_loss}",
        "amber"
    )


# ============================================================
# FORECAST VS TRADE RESULTS
# ============================================================

st.markdown(
    '<div class="fx-section">Forecast vs Trade Results</div>',
    unsafe_allow_html=True
)

forecast_col, trade_col = st.columns(
    2,
    gap="medium"
)


with forecast_col:

    if latest_audit is not None:

        audit_correct = (
            safe_text(
                latest_audit.get("correct"),
                "False"
            ).lower() == "true"
        )

        audit_result = (
            "CORRECT"
            if audit_correct
            else "WRONG"
        )

        audit_color = status_color(
            audit_result
        )

        predicted = normalize_status(
            latest_audit.get("predicted")
        )

        actual = normalize_status(
            latest_audit.get("actual")
        )

        prediction_date = safe_text(
            latest_audit.get(
                "prediction_date",
                latest_audit.get("date")
            )
        )

        outcome_date = safe_text(
            latest_audit.get(
                "outcome_date",
                latest_audit.get("date")
            )
        )

        audit_confidence = normalize_probability(
            latest_audit.get("prob_up")
        )

        movement = safe_float(
            latest_audit.get("move_pct")
        )

        st.markdown(
            f"""
<div class="fx-card" style="border-top:4px solid {BLUE};">

<div class="fx-card-title">
DAILY FORECAST EVALUATION
</div>

<div class="fx-row">

<div class="fx-value">
{escape(predicted)}
</div>

<div class="fx-status" style="color:{audit_color};">
{audit_result}
</div>

</div>

<div class="fx-divider"></div>

<div class="fx-row">
<span class="fx-row-label">Actual daily direction</span>
<span class="fx-row-value">{escape(actual)}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Forecast confidence</span>
<span class="fx-row-value">{audit_confidence:.1f}%</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Daily movement</span>
<span class="fx-row-value">{movement:+.3f}%</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Reference candle</span>
<span class="fx-row-value">{escape(prediction_date)}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Outcome candle</span>
<span class="fx-row-value">{escape(outcome_date)}</span>
</div>

</div>
""",
            unsafe_allow_html=True
        )

        forecast_explanation = (
            build_forecast_explanation(latest_audit)
        )

        st.markdown(
            f"""
<div class="fx-dynamic-note">

<b>What happened to the forecast?</b><br>

{escape(forecast_explanation)}

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.info(
            "No completed daily forecast evaluation."
        )


with trade_col:

    if latest_trade is not None:

        trade_status = normalize_status(
            latest_trade.get("status")
        )

        trade_signal = normalize_status(
            latest_trade.get("signal")
        )

        trade_pnl = safe_float(
            latest_trade.get("pnl")
        )

        entry_price = safe_float(
            latest_trade.get("price")
        )

        settle_price = safe_float(
            latest_trade.get("settle_price")
        )

        trade_timestamp = safe_text(
            latest_trade.get("timestamp")
        )

        trade_color = status_color(
            trade_status
        )

        st.markdown(
            f"""
<div class="fx-card" style="border-top:4px solid {trade_color};">

<div class="fx-card-title">
LATEST SETTLED PAPER TRADE
</div>

<div class="fx-row">

<div class="fx-value">
{escape(trade_signal)}
</div>

<div class="fx-status" style="color:{trade_color};">
{escape(trade_status)}
</div>

</div>

<div class="fx-divider"></div>

<div class="fx-row">
<span class="fx-row-label">Trade opened</span>
<span class="fx-row-value">
{escape(format_timestamp(trade_timestamp))}
</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Entry after spread</span>
<span class="fx-row-value">{entry_price:.5f}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Settlement price</span>
<span class="fx-row-value">{settle_price:.5f}</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Profit / Loss</span>
<span class="fx-row-value" style="color:{trade_color};">
{format_signed_money(trade_pnl)}
</span>
</div>

<div class="fx-row">
<span class="fx-row-label">Verification</span>
<span class="fx-row-value" style="
    color:{status_color(verification_status)};
">
{escape(verification_status)}
</span>
</div>

</div>
""",
            unsafe_allow_html=True
        )

        trade_explanation = (
            build_trade_explanation(latest_trade)
        )

        st.markdown(
            f"""
<div class="fx-dynamic-note" style="
    border-left-color:{trade_color};
">

<b>What happened to the trade?</b><br>

{escape(trade_explanation)}

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.info(
            "No settled paper trades available."
        )


# ============================================================
# WHY RESULTS CAN DIFFER
# ============================================================

comparison_explanation = (
    build_comparison_explanation(
        latest_audit,
        latest_trade
    )
)

st.markdown(
    f"""
<div class="fx-comparison-note">

<b>Why can forecast accuracy and trading results differ?</b>

<br><br>

{escape(comparison_explanation)}

</div>
""",
    unsafe_allow_html=True
)


# ============================================================
# INDEPENDENT VERIFICATION
# ============================================================

st.markdown(
    '<div class="fx-section">Independent Trade Verification</div>',
    unsafe_allow_html=True
)

if latest_trade is not None:

    if verification_status == "VERIFIED":

        st.success(
            "Latest settled trade: VERIFIED"
        )

    elif verification_status == "DISCREPANCY":

        st.error(
            "Latest settled trade: DISCREPANCY"
        )

    else:

        st.warning(
            "Latest settled trade: PENDING verification"
        )

    with st.expander(
        "View settlement evidence",
        expanded=False
    ):

        trade_time = safe_text(
            latest_trade.get("timestamp")
        )

        settlement_due = safe_text(
            latest_trade.get("settlement_due")
        )

        observation_time = safe_text(
            latest_trade.get(
                "settlement_price_timestamp"
            )
        )

        settlement_delay = safe_float(
            latest_trade.get(
                "settlement_delay_minutes"
            ),
            None
        )

        st.write(
            "**Trade opened:**",
            format_timestamp(trade_time)
        )

        st.write(
            "**Settlement deadline:**",
            format_timestamp(settlement_due)
        )

        st.write(
            "**Historical observation:**",
            format_timestamp(observation_time)
        )

        st.write(
            "**Observation delay:**",
            (
                f"{settlement_delay:.2f} minutes"
                if settlement_delay is not None
                else "N/A"
            )
        )

        st.write(
            "**Recorded result:**",
            normalize_status(
                latest_trade.get("status")
            )
        )

        if verification_row is not None:

            st.write(
                "**Verification note:**",
                safe_text(
                    verification_row.get(
                        "verification_note"
                    )
                )
            )

            st.write(
                "**Independent price:**",
                safe_text(
                    verification_row.get(
                        "verified_price"
                    )
                )
            )

        st.caption(
            "VERIFIED requires independent historical "
            "price, timing, spread, result and payout checks. "
            "PENDING means evidence is incomplete. "
            "DISCREPANCY means the evidence conflicts."
        )

else:

    st.info(
        "Verification details will appear after a trade settles."
    )


# ============================================================
# ANALYTICS
# ============================================================

st.markdown(
    '<div class="fx-section">Market & Performance Analytics</div>',
    unsafe_allow_html=True
)

chart_left, chart_right = st.columns(
    2,
    gap="medium"
)


with chart_left:

    st.markdown("#### Equity Curve")

    equity_values = [START_BALANCE]

    if not trades.empty:

        for _, row in trades.iterrows():

            status = normalize_status(
                row.get("status")
            )

            if status in [
                "WIN",
                "LOSS",
                "CLOSED",
                "SETTLED",
                "RESET"
            ]:

                equity_values.append(
                    equity_values[-1]
                    + safe_float(
                        row.get("pnl")
                    )
                )

    equity_df = pd.DataFrame({
        "Trade": range(len(equity_values)),
        "Balance": equity_values
    })

    if alt is not None:

        chart = (
            alt.Chart(equity_df)
            .mark_line(
                color="#10b981",
                strokeWidth=3,
                point=True
            )
            .encode(
                x=alt.X(
                    "Trade:Q",
                    title="Completed entries"
                ),
                y=alt.Y(
                    "Balance:Q",
                    scale=alt.Scale(zero=False),
                    title="Balance ($)"
                )
            )
            .properties(height=250)
        )

        st.altair_chart(
            chart,
            use_container_width=True
        )

    else:

        st.line_chart(
            equity_df.set_index("Trade")
        )


with chart_right:

    st.markdown("#### Live EUR/USD")

    chart_data = get_live_chart(
        live_prices
    )

    if not chart_data.empty:

        plot = chart_data.reset_index()

        plot = plot.rename(
            columns={
                plot.columns[0]: "timestamp"
            }
        )

        plot["Close"] = pd.to_numeric(
            plot["Close"],
            errors="coerce"
        )

        plot = plot.dropna(
            subset=["Close"]
        )

        if alt is not None and not plot.empty:

            chart = (
                alt.Chart(plot)
                .mark_line(
                    color="#0ea5e9",
                    strokeWidth=2.5
                )
                .encode(
                    x=alt.X(
                        "timestamp:T",
                        title="Time"
                    ),
                    y=alt.Y(
                        "Close:Q",
                        scale=alt.Scale(zero=False),
                        title="EUR/USD"
                    )
                )
                .properties(height=250)
            )

            st.altair_chart(
                chart,
                use_container_width=True
            )

        else:

            st.line_chart(
                plot.set_index("timestamp")["Close"]
            )

    else:

        st.info(
            "Waiting for live EUR/USD price observations."
        )


# ============================================================
# ADDITIONAL ANALYTICS
# ============================================================

with st.expander(
    "Additional Analytics",
    expanded=False
):

    extra_left, extra_right = st.columns(2)

    with extra_left:

        st.markdown(
            "#### Trade Confidence Distribution"
        )

        if (
            not trades.empty
            and "prob" in trades.columns
        ):

            probabilities = []

            for _, row in trades.iterrows():

                if normalize_status(
                    row.get("status")
                ) == "RESET":
                    continue

                probabilities.append(
                    normalize_probability(
                        row.get("prob")
                    )
                )

            if probabilities:

                probability_df = pd.DataFrame({
                    "Probability": probabilities
                })

                counts = (
                    probability_df["Probability"]
                    .value_counts()
                    .sort_index()
                )

                st.bar_chart(counts)

            else:

                st.info(
                    "No trade confidence records."
                )

        else:

            st.info(
                "No trade confidence records."
            )

    with extra_right:

        st.markdown(
            "#### Signal History"
        )

        if (
            not sig_hist.empty
            and "prob_up" in sig_hist.columns
        ):

            history = sig_hist.tail(30).copy()

            history["prob_up"] = (
                history["prob_up"]
                .apply(normalize_probability)
            )

            history = history.reset_index(drop=True)

            history["Signal"] = range(
                1,
                len(history) + 1
            )

            if alt is not None:

                signal_chart = (
                    alt.Chart(history)
                    .mark_line(
                        color=PURPLE,
                        strokeWidth=2.5,
                        point=True
                    )
                    .encode(
                        x=alt.X(
                            "Signal:Q",
                            title="Signal number"
                        ),
                        y=alt.Y(
                            "prob_up:Q",
                            scale=alt.Scale(zero=False),
                            title="Probability UP (%)"
                        )
                    )
                    .properties(height=230)
                )

                st.altair_chart(
                    signal_chart,
                    use_container_width=True
                )

            else:

                st.line_chart(
                    history.set_index("Signal")["prob_up"]
                )

        else:

            st.info(
                "No signal history available."
            )


# ============================================================
# DAILY PNL
# ============================================================

with st.expander(
    "Daily Profit / Loss History",
    expanded=False
):

    if (
        not trades.empty
        and "timestamp" in trades.columns
        and "pnl" in trades.columns
    ):

        daily = trades.copy()

        daily["date"] = pd.to_datetime(
            daily["timestamp"],
            utc=True,
            errors="coerce"
        ).dt.date

        daily["pnl"] = pd.to_numeric(
            daily["pnl"],
            errors="coerce"
        ).fillna(0)

        daily = (
            daily.groupby("date")["pnl"]
            .sum()
            .reset_index()
        )

        st.dataframe(
            daily.tail(30),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No daily profit/loss history available."
        )


# ============================================================
# RESPONSIVE TRADE HISTORY
# ============================================================

st.markdown(
    '<div class="fx-section">Paper Trade History</div>',
    unsafe_allow_html=True
)

if not trades.empty:

    recent = trades.tail(10).iloc[::-1].copy()

    table_rows = []
    mobile_cards = []

    for _, row in recent.iterrows():

        direction = normalize_status(
            row.get("signal")
        )

        status = normalize_status(
            row.get("status")
        )

        pnl = safe_float(
            row.get("pnl")
        )

        probability = normalize_probability(
            row.get("prob")
        )

        stake = safe_float(
            row.get("stake")
        )

        timestamp_full = format_timestamp(
            row.get("timestamp")
        )

        timestamp_short = format_timestamp(
            row.get("timestamp"),
            mobile=True
        )

        colour = status_color(status)

        table_rows.append(
            f"""
<tr>
<td>{escape(timestamp_full)}</td>
<td>{escape(direction)}</td>
<td>{probability:.1f}%</td>
<td>${stake:.2f}</td>
<td style="color:{colour};font-weight:800;">
{format_signed_money(pnl)}
</td>
<td style="color:{colour};font-weight:800;">
{escape(status)}
</td>
</tr>
"""
        )

        mobile_cards.append(
            f"""
<div class="fx-trade-card">

<div class="fx-trade-head">

<div>

<div class="fx-trade-direction">
{escape(direction)}
<span class="fx-trade-result" style="color:{colour};">
{escape(status)}
</span>
</div>

<div class="fx-trade-date">
{escape(timestamp_short)} UTC
</div>

</div>

<div class="fx-trade-pnl" style="color:{colour};">
{format_signed_money(pnl)}
</div>

</div>

<div class="fx-trade-meta">

<span>Confidence: {probability:.1f}%</span>
<span>Stake: ${stake:.2f}</span>

</div>

</div>
"""
        )

    history_html = f"""
<div class="fx-history">

<div class="fx-history-desktop">

<table class="fx-history-table">

<colgroup>
<col style="width:28%;">
<col style="width:12%;">
<col style="width:13%;">
<col style="width:13%;">
<col style="width:17%;">
<col style="width:17%;">
</colgroup>

<thead>
<tr>
<th>Opened (UTC)</th>
<th>Signal</th>
<th>Confidence</th>
<th>Stake</th>
<th>PnL</th>
<th>Status</th>
</tr>
</thead>

<tbody>
{''.join(table_rows)}
</tbody>

</table>

</div>

<div class="fx-mobile-trades">
{''.join(mobile_cards)}
</div>

</div>
"""

    st.markdown(
        history_html,
        unsafe_allow_html=True
    )

    with st.expander(
        "Full Technical Trade History",
        expanded=False
    ):

        st.dataframe(
            trades,
            use_container_width=True,
            hide_index=True
        )

    with st.expander(
        "Individual Trade Details",
        expanded=False
    ):

        options = list(range(len(trades)))

        selected = st.selectbox(
            "Select trade",
            options=options,
            format_func=lambda i: (
                f"Row {i + 1} | "
                f"{safe_text(trades.iloc[i].get('timestamp'))} | "
                f"{normalize_status(trades.iloc[i].get('signal'))} | "
                f"{normalize_status(trades.iloc[i].get('status'))}"
            )
        )

        selected_trade = trades.iloc[selected]

        details = pd.DataFrame({
            "Field": selected_trade.index,
            "Value": selected_trade.astype(str).values
        })

        st.dataframe(
            details,
            use_container_width=True,
            hide_index=True
        )

else:

    st.info(
        "No paper trades recorded yet."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "CANIC FXBOT | Paper Trading Only | "
    "EUR/USD | 2-pip spread | "
    "20-hour settlement | "
    "Independent verification enabled"
)

st.caption(
    "Dashboard refreshed: "
    + datetime.now(timezone.utc).strftime(
        "%d %b %Y, %H:%M UTC"
    )
)
