# ============================================================
# CANIC FXBOT - STREAMLIT DASHBOARD
# CLEAR FORECAST VS PAPER-TRADE REPORTING
# ============================================================
#
# Dashboard-only update.
#
# PRESERVED:
# - Existing CSV data sources
# - Trading statistics and calculations
# - Trade verification records
# - Signal and ADX display
# - Equity curve
# - Confidence distribution
# - Live EUR/USD chart
# - Signal history
# - Calendar PnL
# - Paper trade history
# - Dark mode
#
# IMPROVED:
# - Clear distinction between forecast accuracy and trades
# - Explicit evaluation dates
# - Separate forecast and settlement explanations
# - Clearer performance metric names
# - Verification status remains evidence-based
# - Safer handling of missing open-trade data
#
# ============================================================

import os
from datetime import datetime, timezone, timedelta

import pandas as pd
import streamlit as st
import yfinance as yf


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CANIC FXBOT",
    page_icon="📈",
    layout="wide"
)

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

col_title, col_toggle = st.columns([3, 1])

with col_title:
    st.markdown("# 📈 CANIC FXBOT")
    st.markdown(
        "**Paper Trading on LIVE Data** • "
        "Forex-only • EUR/USD • 1 trade / day • "
        "45/55 Rule • ADX Filter • Auto-refresh 60s 🔄"
    )

with col_toggle:
    st.session_state.dark_mode = st.toggle(
        "🌙 Dark Mode",
        value=st.session_state.dark_mode,
        key="dm_toggle"
    )


# ============================================================
# THEME
# ============================================================

is_dark = st.session_state.dark_mode

bg = "#0f172a" if is_dark else "#f8fafc"
card_bg = "#1e293b" if is_dark else "#ffffff"
text_color = "#f1f5f9" if is_dark else "#0f172a"
sub_text = "#94a3b8" if is_dark else "#64748b"
border = "#334155" if is_dark else "#f1f5f9"

st.markdown(
    f"""
<style>
.stApp {{
    background-color: {bg};
    color: {text_color};
}}

header {{
    visibility: hidden;
}}

.block-container {{
    padding-top: 0.5rem;
    padding-bottom: 2rem;
}}

.card {{
    background: {card_bg};
    border-radius: 18px;
    padding: 16px 18px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.12);
    margin-bottom: 14px;
    border: 1px solid {border};
    color: {text_color};
}}

.signal-card {{
    background: linear-gradient(
        135deg,
        #f59e0b 0%,
        #d97706 50%,
        #92400e 100%
    );
    color: white;
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0 10px 30px rgba(245,158,11,0.35);
}}

.balance-card {{
    background: linear-gradient(
        135deg,
        #0f172a 0%,
        #1e293b 100%
    );
    color: white;
    border-radius: 20px;
    padding: 20px;
}}

.stat-green {{
    background: {'#064e3b' if is_dark else '#ecfdf5'};
    border-left: 5px solid #10b981;
}}

.stat-blue {{
    background: {'#1e3a5f' if is_dark else '#eff6ff'};
    border-left: 5px solid #3b82f6;
}}

.stat-red {{
    background: {'#7f1d1d' if is_dark else '#fef2f2'};
    border-left: 5px solid #ef4444;
}}

.stat-purple {{
    background: {'#4c1d95' if is_dark else '#f5f3ff'};
    border-left: 5px solid #8b5cf6;
}}

.kill-dot {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    display: inline-block;
    animation: pulse 2s infinite;
}}

@keyframes pulse {{
    0% {{
        box-shadow: 0 0 0 0 rgba(34,197,94,0.7);
    }}
    70% {{
        box-shadow: 0 0 0 10px rgba(34,197,94,0);
    }}
    100% {{
        box-shadow: 0 0 0 0 rgba(34,197,94,0);
    }}
}}

.small-label {{
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    opacity: 0.7;
    font-weight: 700;
    color: {sub_text};
}}

.forecast-card {{
    background: {'#172554' if is_dark else '#eff6ff'};
    border-left: 6px solid #3b82f6;
    border-radius: 14px;
    padding: 16px;
    color: {text_color};
    margin-bottom: 14px;
}}

.forecast-explanation {{
    background: {'#1e293b' if is_dark else '#e0f2fe'};
    border-left: 4px solid #0284c7;
    border-radius: 10px;
    padding: 12px;
    color: {text_color};
    margin-top: 10px;
}}

.trade-explanation {{
    background: {'#1e293b' if is_dark else '#ecfdf5'};
    border-left: 4px solid #10b981;
    border-radius: 10px;
    padding: 12px;
    color: {text_color};
    margin-bottom: 14px;
}}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# AUTO REFRESH
# ============================================================

try:
    from streamlit_autorefresh import st_autorefresh

    st_autorefresh(
        interval=60 * 1000,
        key="refresh"
    )

except Exception:
    pass


# ============================================================
# DATA LOADING
# ============================================================

os.makedirs("results", exist_ok=True)


def load_csv(path):
    try:
        if os.path.exists(path):
            return pd.read_csv(path)
    except Exception:
        pass

    return pd.DataFrame()


def get_live_chart(live_prices_df):

    try:
        df = yf.download(
            "EURUSD=X",
            period="1d",
            interval="15m",
            auto_adjust=True,
            progress=False
        )

        if df is not None and len(df) > 10:

            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            return df

    except Exception:
        pass

    try:
        if (
            len(live_prices_df) > 0
            and "price" in live_prices_df.columns
        ):

            tail = live_prices_df.tail(96).copy()

            tail["timestamp"] = pd.to_datetime(
                tail["timestamp"],
                utc=True
            )

            tail = tail.set_index("timestamp")

            tail = tail.rename(
                columns={"price": "Close"}
            )

            return tail

    except Exception:
        pass

    return pd.DataFrame()


today_sig = load_csv("results/today_signal.csv")
trades = load_csv("results/paper_trades.csv")
live_prices = load_csv("results/live_prices.csv")
sig_hist = load_csv("results/signal_history.csv")
audit_log = load_csv("results/audit_log.csv")
verification = load_csv("results/trade_verification.csv")


# ============================================================
# OPEN POSITION
# ============================================================

open_trade = None
open_rows = pd.DataFrame()

if len(trades) > 0 and "status" in trades.columns:

    open_rows = trades[
        trades["status"]
        .astype(str)
        .str.upper()
        .eq("OPEN")
    ]

if not open_rows.empty:
    open_trade = open_rows.iloc[-1]


current_live_price = None

if len(live_prices) > 0 and "price" in live_prices.columns:

    try:
        current_live_price = float(
            live_prices.iloc[-1]["price"]
        )
    except Exception:
        current_live_price = None


# ============================================================
# DAILY FORECAST ACCURACY STATISTICS
# ============================================================

pred_accuracy = 0.0
pred_correct = 0
pred_total = 0

conf_accuracy = 0.0
conf_correct = 0
conf_total = 0

latest_audit = None

if len(audit_log) > 0:

    pred_total = len(audit_log)

    if "correct" in audit_log.columns:

        pred_correct = (
            audit_log["correct"]
            .astype(str)
            .str.lower()
            .eq("true")
            .sum()
        )

    if pred_total > 0:
        pred_accuracy = pred_correct / pred_total * 100

    try:

        prob_values = pd.to_numeric(
            audit_log["prob_up"],
            errors="coerce"
        )

        prob_values = prob_values.where(
            prob_values > 1,
            prob_values * 100
        )

        confident = audit_log[
            (prob_values > 55)
            | (prob_values < 45)
        ]

        conf_total = len(confident)

        if conf_total > 0:

            conf_correct = (
                confident["correct"]
                .astype(str)
                .str.lower()
                .eq("true")
                .sum()
            )

            conf_accuracy = (
                conf_correct / conf_total * 100
            )

    except Exception:
        pass

    latest_audit = audit_log.iloc[-1]


# ============================================================
# TODAY'S SIGNAL
# ============================================================

if len(today_sig) > 0:

    row = today_sig.iloc[-1]

    prob = float(
        row.get("prob_up", row.get("prob", 50))
    )

    if 0 < prob <= 1:
        prob *= 100

    price = float(row.get("price", 0) or 0)
    adx = float(row.get("adx", 0) or 0)

    signal = str(
        row.get("signal", "HOLD")
    ).upper()

    source = str(
        row.get("source", row.get("model", ""))
    )[:18]

    ts = str(
        row.get("timestamp", row.get("date", ""))
    )

else:
    prob = 0.0
    price = 0.0
    adx = 0.0
    signal = "HOLD"
    source = ""
    ts = ""


emoji = (
    "🟢" if signal == "BUY"
    else "🔴" if signal == "SELL"
    else "🟡"
)

adx_label = (
    "TRENDING ✅"
    if adx >= 20
    else "CHOPPY ⚠️"
)

lean = (
    "Lean UP 📈"
    if prob > 55
    else "Lean DOWN 📉"
    if prob < 45
    else "No Edge 😴"
)


# ============================================================
# PAPER-TRADING STATISTICS
# ============================================================

balance = 100.0
total_pnl = 0.0

wins = 0
losses = 0
closed = 0

profit_factor = 0.0
max_dd = 0.0

streak = 0
longest_win = 0
longest_loss = 0
streak_type = "NONE"

trading_pnls = []
balance_adjustments = 0.0

if len(trades) > 0 and "pnl" in trades.columns:

    for _, r in trades.iterrows():

        status = str(
            r.get("status", "")
        ).upper()

        try:
            pnl = float(
                r.get("pnl", 0) or 0
            )
        except (ValueError, TypeError):
            pnl = 0.0

        if status == "RESET":
            balance_adjustments += pnl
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
        100.0
        + total_pnl
        + balance_adjustments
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

    trading_equity = [100.0]

    for pnl in trading_pnls:
        trading_equity.append(
            trading_equity[-1] + pnl
        )

    peak = trading_equity[0]

    for value in trading_equity:

        peak = max(peak, value)

        drawdown = peak - value

        max_dd = max(
            max_dd,
            drawdown
        )

    current_streak = 0
    current_type = None

    for pnl in trading_pnls:

        if pnl > 0:
            result_type = "WIN"

        elif pnl < 0:
            result_type = "LOSS"

        else:
            current_streak = 0
            current_type = None
            continue

        if result_type == current_type:
            current_streak += 1

        else:
            current_streak = 1
            current_type = result_type

        streak = current_streak
        streak_type = current_type or "NONE"

        if result_type == "WIN":
            longest_win = max(
                longest_win,
                current_streak
            )

        else:
            longest_loss = max(
                longest_loss,
                current_streak
            )


win_rate = (
    wins / closed * 100
    if closed > 0
    else 0.0
)

kill_color = (
    "#22c55e"
    if balance >= 85
    else "#eab308"
    if balance >= 70
    else "#ef4444"
)


# ============================================================
# TOP DASHBOARD
# ============================================================

st.markdown("---")

c1, c2 = st.columns([1.6, 1])

with c1:

    st.markdown(
        f"""
<div class="signal-card">

<div style="
    display:flex;
    justify-content:space-between;
    align-items:center;
">

<div style="
    font-size:12px;
    opacity:0.9;
    font-weight:700;
    letter-spacing:1px;
">
TODAY'S SIGNAL • {ts}
</div>

<div style="
    font-size:12px;
    background:rgba(255,255,255,0.25);
    padding:4px 10px;
    border-radius:20px;
">
{source}
</div>

</div>

<div style="
    display:flex;
    align-items:center;
    gap:16px;
    margin-top:14px;
">

<div style="font-size:56px;">
{emoji}
</div>

<div style="
    font-size:52px;
    font-weight:900;
">
{signal}
</div>

<div style="
    margin-left:auto;
    text-align:right;
">

<div style="
    font-size:12px;
    opacity:0.8;
">
PRICE
</div>

<div style="
    font-size:22px;
    font-weight:800;
">
{price:.4f}
</div>

</div>
</div>

<div style="
    display:flex;
    justify-content:space-between;
    margin-top:18px;
    background:rgba(0,0,0,0.18);
    border-radius:14px;
    padding:12px 14px;
">

<div>

<div style="
    font-size:10px;
    opacity:0.8;
    font-weight:700;
">
PROB UP TOMORROW
</div>

<div style="
    font-size:36px;
    font-weight:900;
">
{prob:.1f}%
</div>

<div style="
    font-size:12px;
    background:white;
    color:#92400e;
    padding:2px 8px;
    border-radius:10px;
    display:inline-block;
    font-weight:700;
">
{lean}
</div>

</div>

<div style="text-align:right;">

<div style="
    font-size:10px;
    opacity:0.8;
    font-weight:700;
">
ADX
</div>

<div style="
    font-size:36px;
    font-weight:900;
">
{adx:.1f}
</div>

<div style="font-size:12px;">
{adx_label}
</div>

</div>
</div>
</div>
""",
        unsafe_allow_html=True
    )


with c2:

    st.markdown(
        f"""
<div class="balance-card">

<div style="
    display:flex;
    justify-content:space-between;
">

<div style="
    font-size:11px;
    opacity:0.7;
    font-weight:700;
">
💰 FAKE BALANCE
</div>

<div>
<span
    class="kill-dot"
    style="background:{kill_color};">
</span>
</div>

</div>

<div style="
    font-size:44px;
    font-weight:900;
    margin-top:6px;
">
${balance:.2f}
</div>

<div style="
    display:flex;
    gap:8px;
    margin-top:8px;
">

<div style="
    background:rgba(255,255,255,0.12);
    padding:4px 10px;
    border-radius:10px;
    font-size:12px;
">
Start $100
</div>

<div style="
    background:{
        '#10b981'
        if total_pnl >= 0
        else '#ef4444'
    };
    padding:4px 10px;
    border-radius:10px;
    font-size:12px;
    font-weight:800;
">
{total_pnl:+.2f}
</div>

</div>
</div>
""",
        unsafe_allow_html=True
    )


# ============================================================
# DAILY FORECAST EVALUATION
# ============================================================

audit_col, position_col = st.columns(2)

with audit_col:

    if latest_audit is not None:

        audit_correct = (
            str(
                latest_audit.get("correct", "")
            ).lower() == "true"
        )

        audit_result = (
            "CORRECT"
            if audit_correct
            else "WRONG"
        )

        pred_conf = float(
            latest_audit.get("prob_up", 0)
        )

        if 0 < pred_conf <= 1:
            pred_conf *= 100

        prediction_date = latest_audit.get(
            "prediction_date",
            latest_audit.get("date", "Unknown")
        )

        outcome_date = latest_audit.get(
            "outcome_date",
            latest_audit.get("date", "Unknown")
        )

        audit_color = (
            "#16a34a"
            if audit_correct
            else "#dc2626"
        )

        audit_bg = (
            "#dcfce7"
            if audit_correct
            else "#fee2e2"
        )

        st.markdown(
            f"""
<div style="
    background:{audit_bg};
    border-left:6px solid {audit_color};
    padding:16px;
    border-radius:14px;
    color:#0f172a;
">

<div style="
    font-size:15px;
    font-weight:800;
    margin-bottom:12px;
">
DAILY FORECAST ACCURACY
(CLOSE-TO-CLOSE)
</div>

<div style="
    font-size:22px;
    font-weight:900;
    color:{audit_color};
">
{latest_audit['predicted']} →
{audit_result}
</div>

<br>

<b>Actual daily direction:</b>
{latest_audit['actual']}<br>

<b>Forecast confidence:</b>
{pred_conf:.1f}%<br>

<b>Daily price movement:</b>
{float(latest_audit.get('move_pct', 0)):+.3f}%<br>

<b>Prediction reference date:</b>
{prediction_date}<br>

<b>Outcome candle date:</b>
{outcome_date}

</div>
""",
            unsafe_allow_html=True
        )

        st.markdown(
            """
<div class="forecast-explanation">

<b>What this measures</b><br>

Whether EUR/USD moved in the predicted direction
between completed daily closing prices.

<br><br>

<b>This is NOT the paper-trade result.</b>

A daily forecast can be marked WRONG even when
a separately timed paper trade closes as a WIN.

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.info(
            "No completed daily forecast evaluations available."
        )


# ============================================================
# OPEN PAPER POSITION
# ============================================================

with position_col:

    if open_trade is not None:

        live_text = "N/A"
        pip_text = "N/A"

        if current_live_price is not None:

            live_text = (
                f"{current_live_price:.4f}"
            )

            entry_price = float(
                open_trade["entry_price_real"]
            )

            if (
                str(open_trade["signal"]).upper()
                == "BUY"
            ):

                pips = (
                    current_live_price - entry_price
                ) * 10000

            else:

                pips = (
                    entry_price - current_live_price
                ) * 10000

            pip_text = (
                f"{pips:+.1f} pips"
            )

        position_color = (
            "#dc2626"
            if "-" in pip_text
            else "#16a34a"
        )

        st.markdown(
            f"""
<div style="
    background:{card_bg};
    border-left:6px solid #64748b;
    padding:14px;
    border-radius:12px;
    color:{text_color};
">

<b>OPEN PAPER POSITION</b><br><br>

<b>Direction:</b>
{open_trade['signal']}<br>

<b>Market entry price:</b>
{float(open_trade['entry_price_real']):.4f}<br>

<b>Current market:</b>
{live_text}<br>

<div style="
    font-size:22px;
    font-weight:800;
    color:{position_color};
    margin-top:8px;
">
{pip_text}
</div>

<b>Stake:</b>
${float(open_trade['stake']):.2f}

<br><br>

<span style="
    font-size:12px;
    opacity:0.75;
">
Unrealised movement only.
Final WIN/LOSS is determined at settlement.
</span>

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.info(
            "No paper-trading position currently open."
        )


# ============================================================
# CLEAR SEPARATION BETWEEN METRICS
# ============================================================

st.caption(
    "DAILY FORECAST: next completed trading-day "
    "close-to-close direction. "
    "PAPER TRADE: actual position outcome after "
    "20-hour settlement, including spread."
)


# ============================================================
# PAPER TRADE RESULTS & VERIFICATION
# ============================================================

st.markdown(
    "### 🔎 Paper Trade Results & Verification"
)

st.markdown(
    """
<div class="trade-explanation">

<b>What this measures</b><br>

The actual paper-trade outcome after the
20-hour holding period, including the
configured 2-pip spread.

<br><br>

<b>WIN/LOSS here is separate from daily forecast accuracy.</b>

</div>
""",
    unsafe_allow_html=True
)


if not trades.empty and "status" in trades.columns:

    completed_trades = trades[
        trades["status"]
        .astype(str)
        .str.upper()
        .isin(["WIN", "LOSS"])
    ]

    if not completed_trades.empty:

        latest_trade = completed_trades.iloc[-1]

        trade_time = str(
            latest_trade.get("timestamp", "")
        )

        trade_signal = str(
            latest_trade.get("signal", "")
        ).upper()

        entry_price = float(
            latest_trade.get("price", 0)
        )

        settlement_price = float(
            latest_trade.get("settle_price", 0)
        )

        settlement_due = str(
            latest_trade.get("settlement_due", "")
        )

        observation_time = str(
            latest_trade.get(
                "settlement_price_timestamp", ""
            )
        )

        pnl = float(
            latest_trade.get("pnl", 0)
        )

        trade_status = str(
            latest_trade.get("status", "")
        ).upper()

        verification_status = "PENDING"

        if not verification.empty:

            if (
                "timestamp" in verification.columns
                and "verification_status"
                in verification.columns
            ):

                match = verification[
                    verification["timestamp"]
                    .astype(str)
                    == trade_time
                ]

                if not match.empty:

                    verification_status = str(
                        match.iloc[-1][
                            "verification_status"
                        ]
                    ).upper()

        if verification_status == "VERIFIED":

            st.success(
                "Independent settlement verification: VERIFIED"
            )

        elif verification_status == "DISCREPANCY":

            st.error(
                "Independent settlement verification: DISCREPANCY"
            )

        else:

            st.warning(
                "Independent settlement verification: PENDING"
            )

        c1, c2, c3 = st.columns(3)

        with c1:

            st.metric(
                "Settled Trade Result",
                trade_status
            )

            st.metric(
                "Trade Direction",
                trade_signal
            )

        with c2:

            st.metric(
                "Entry Price After Spread",
                f"{entry_price:.5f}"
            )

            st.metric(
                "Settlement Price",
                f"{settlement_price:.5f}"
            )

        with c3:

            st.metric(
                "Profit / Loss",
                f"${pnl:+.2f}"
            )

            st.metric(
                "Settlement Verification",
                verification_status
            )

        with st.expander(
            "View settlement evidence"
        ):

            st.write(
                "Trade opened:",
                trade_time
            )

            st.write(
                "Settlement deadline:",
                settlement_due
            )

            st.write(
                "Historical price observation:",
                observation_time
            )

            st.write(
                "Recorded settlement result:",
                trade_status
            )

            st.caption(
                "VERIFIED means an independent historical "
                "market-price comparison has passed. "
                "PENDING means verification is incomplete. "
                "DISCREPANCY means recorded and independently "
                "checked evidence disagree."
            )

    else:

        st.info(
            "No completed paper trades available."
        )

else:

    st.info(
        "Paper-trade history is unavailable."
    )


# ============================================================
# PERFORMANCE STATISTICS
# ============================================================

st.markdown("### 📊 Performance Statistics")

st.caption(
    "Forecast accuracy measures daily directional calls. "
    "Paper-trade win rate measures completed trade outcomes."
)

s1, s2, s3, s4, s5, s6, s7 = st.columns(7)

with s1:

    st.markdown(
        f"""
<div class="card stat-green">
<div class="small-label">
Paper Trade Win Rate
</div>
<div style="
    font-size:32px;
    font-weight:900;
">
{win_rate:.1f}%
</div>
<div style="
    font-size:12px;
    margin-top:4px;
">
{wins}W / {losses}L • {closed} closed
</div>
</div>
""",
        unsafe_allow_html=True
    )


with s2:

    st.markdown(
        f"""
<div class="card stat-blue">
<div class="small-label">
Trading Profit Factor
</div>
<div style="
    font-size:32px;
    font-weight:900;
">
{profit_factor:.2f}
</div>
</div>
""",
        unsafe_allow_html=True
    )


with s3:

    st.markdown(
        f"""
<div class="card stat-red">
<div class="small-label">
Trading Max Drawdown
</div>
<div style="
    font-size:32px;
    font-weight:900;
">
-${max_dd:.2f}
</div>
</div>
""",
        unsafe_allow_html=True
    )


with s4:

    st.markdown(
        f"""
<div class="card stat-purple">
<div class="small-label">
Trading Streak
</div>
<div style="
    font-size:32px;
    font-weight:900;
">
{streak} {streak_type}
</div>
<div style="
    font-size:12px;
    margin-top:4px;
">
Best W{longest_win} / L{longest_loss}
</div>
</div>
""",
        unsafe_allow_html=True
    )


with s5:

    last_result = "—"

    if latest_audit is not None:

        last_result = (
            "✅"
            if str(
                latest_audit["correct"]
            ).lower() == "true"
            else "❌"
        )

    st.metric(
        label="Daily Forecast Accuracy",
        value=f"{pred_accuracy:.1f}%"
    )

    st.caption(
        f"{pred_correct}/{pred_total} correct daily forecasts "
        f"| Last: {last_result}"
    )


with s6:

    st.metric(
        label="Confident Forecast Accuracy",
        value=f"{conf_accuracy:.1f}%"
    )

    st.caption(
        f"{conf_correct}/{conf_total} confident daily calls"
    )


with s7:

    st.metric(
        label="Paper Trade Win Rate",
        value=f"{win_rate:.1f}%"
    )

    st.caption(
        f"{wins}/{closed} winning completed trades"
    )


# ============================================================
# CHARTS
# ============================================================

e1, e2 = st.columns([1.3, 1])


# ============================================================
# EQUITY CURVE
# ============================================================

with e1:

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "#### 📈 Equity Curve — Zoomed"
    )

    if len(trades) > 0 and "pnl" in trades.columns:

        eq = [100.0]

        for _, r in trades.iterrows():

            try:

                if str(
                    r.get("status", "")
                ).upper() in [
                    "WIN",
                    "LOSS",
                    "CLOSED",
                    "SETTLED",
                    "RESET"
                ]:

                    eq.append(
                        eq[-1]
                        + float(
                            r.get("pnl", 0) or 0
                        )
                    )

            except Exception:
                pass

        try:

            import altair as alt

            eq_df = pd.DataFrame({
                "idx": range(len(eq)),
                "Equity": eq
            })

            min_e = min(eq) - 1
            max_e = max(eq) + 1

            if min_e == max_e:
                min_e -= 2
                max_e += 2

            eq_chart = (
                alt.Chart(eq_df)
                .mark_line(
                    color="#10b981",
                    strokeWidth=3
                )
                .encode(
                    x=alt.X(
                        "idx:Q",
                        title="Trades"
                    ),
                    y=alt.Y(
                        "Equity:Q",
                        scale=alt.Scale(
                            domain=[min_e, max_e]
                        ),
                        title="Balance $"
                    )
                )
                .properties(height=220)
            )

            st.altair_chart(
                eq_chart,
                use_container_width=True
            )

        except Exception:

            st.line_chart(
                pd.DataFrame({
                    "Equity": eq
                })
            )

    else:

        st.line_chart(
            pd.DataFrame({
                "Equity": [100.0]
            })
        )

        st.caption(
            "No completed trades yet."
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# CONFIDENCE DISTRIBUTION
# ============================================================

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "#### 🎯 Confidence Distribution"
    )

    if len(trades) > 0 and "prob" in trades.columns:

        probs = []

        for _, r in trades.iterrows():

            try:

                if str(
                    r.get("type", "")
                ).upper() == "RESET":
                    continue

                p = float(
                    r.get("prob", 0)
                )

                if 0 < p <= 1:
                    p *= 100

                probs.append(p)

            except Exception:
                pass

        if len(probs) > 0:

            hist = pd.DataFrame({
                "prob": probs
            })

            st.bar_chart(
                hist["prob"]
                .value_counts()
                .sort_index()
            )

        else:

            st.caption(
                "No trade-confidence data yet."
            )

    else:

        st.caption(
            "No trade-confidence data available."
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# LIVE EUR/USD CHART
# ============================================================

with e2:

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "#### 💱 Live EUR/USD — Last 24h — ZOOMED to show pips"
    )

    chart_df = get_live_chart(
        live_prices
    )

    if (
        len(chart_df) > 0
        and "Close" in chart_df.columns
    ):

        try:

            import altair as alt

            df_plot = chart_df.reset_index()

            if "timestamp" not in df_plot.columns:

                first_col = df_plot.columns[0]

                df_plot = df_plot.rename(
                    columns={
                        first_col: "timestamp"
                    }
                )

            df_plot = df_plot.tail(96)

            min_p = float(
                df_plot["Close"].min()
            )

            max_p = float(
                df_plot["Close"].max()
            )

            if min_p == max_p:

                y_min = min_p - 0.001
                y_max = max_p + 0.001

            else:

                pad = (
                    max_p - min_p
                ) * 0.6

                pad = max(
                    pad,
                    0.0003
                )

                y_min = min_p - pad
                y_max = max_p + pad

            chart = (
                alt.Chart(df_plot)
                .mark_line(
                    color="#0ea5e9",
                    strokeWidth=3,
                    point=alt.OverlayMarkDef(
                        color="#0ea5e9",
                        size=30
                    )
                )
                .encode(
                    x=alt.X(
                        "timestamp:T",
                        title="Time"
                    ),
                    y=alt.Y(
                        "Close:Q",
                        title="EUR/USD",
                        scale=alt.Scale(
                            domain=[
                                y_min,
                                y_max
                            ]
                        )
                    )
                )
                .properties(height=300)
            )

            st.altair_chart(
                chart,
                use_container_width=True
            )

            move_pips = (
                max_p - min_p
            ) * 10000

            st.caption(
                f"🔍 Zoomed: "
                f"{y_min:.5f} - {y_max:.5f} "
                f"| Move: {move_pips:.1f} pips "
                f"| {len(df_plot)} points"
            )

            if len(live_prices) > 0:

                st.dataframe(
                    live_prices.tail(3),
                    use_container_width=True
                )

        except Exception as e:

            st.line_chart(
                chart_df["Close"]
            )

            st.caption(
                f"Fallback chart: {e}"
            )

    else:

        st.warning(
            "Chart empty — waiting for live price data."
        )

        if len(live_prices) > 0:

            st.dataframe(
                live_prices.tail(5),
                use_container_width=True
            )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# SIGNAL HISTORY
# ============================================================

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "#### 🔮 Signal History + ADX Trend — ZOOMED 45-55"
    )

    if len(sig_hist) > 0:

        try:

            import altair as alt

            hist_df = sig_hist.tail(30).copy()

            if "prob_up" in hist_df.columns:

                hist_df["prob_up"] = (
                    hist_df["prob_up"]
                    .apply(
                        lambda x:
                        x * 100
                        if 0 < x <= 1
                        else x
                    )
                )

                hist_df = hist_df.reset_index()

                min_h = (
                    float(
                        hist_df["prob_up"].min()
                    ) - 0.5
                )

                max_h = (
                    float(
                        hist_df["prob_up"].max()
                    ) + 0.5
                )

                min_h = min(
                    min_h,
                    45
                )

                max_h = max(
                    max_h,
                    55
                )

                if min_h == max_h:
                    min_h -= 1
                    max_h += 1

                chart_h = (
                    alt.Chart(hist_df)
                    .mark_line(
                        color="#8b5cf6",
                        strokeWidth=3,
                        point=alt.OverlayMarkDef(
                            color="#8b5cf6",
                            size=40
                        )
                    )
                    .encode(
                        x=alt.X(
                            "index:Q",
                            title="Signals"
                        ),
                        y=alt.Y(
                            "prob_up:Q",
                            title="Prob %",
                            scale=alt.Scale(
                                domain=[
                                    min_h,
                                    max_h
                                ]
                            )
                        )
                    )
                    .properties(height=200)
                )

                st.altair_chart(
                    chart_h,
                    use_container_width=True
                )

                st.caption(
                    f"Zoomed {min_h:.1f}% - {max_h:.1f}% "
                    f"| Last {len(hist_df)} signals "
                    f"| 45/55 rule"
                )

            else:

                st.line_chart(
                    hist_df.tail(30)
                )

        except Exception as e:

            st.dataframe(
                sig_hist.tail(10),
                use_container_width=True
            )

            st.caption(
                f"Fallback: {e}"
            )

    else:

        if len(today_sig) > 0:

            st.line_chart(
                pd.DataFrame({
                    "prob": [prob]
                })
            )

            st.caption(
                "Signal history is still building."
            )

        else:

            st.caption(
                "No signal history yet."
            )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# CALENDAR PNL
# ============================================================

    st.markdown(
        '<div class="card">',
        unsafe_allow_html=True
    )

    st.markdown(
        "#### 🗓️ Calendar Heatmap (PnL per day)"
    )

    if (
        len(trades) > 0
        and "timestamp" in trades.columns
        and "pnl" in trades.columns
    ):

        try:

            t = trades.copy()

            t["date"] = pd.to_datetime(
                t["timestamp"],
                utc=True
            ).dt.date

            daily = (
                t.groupby("date")["pnl"]
                .sum()
                .reset_index()
            )

            st.dataframe(
                daily.tail(10),
                use_container_width=True
            )

        except Exception as e:

            st.caption(
                f"No calendar data: {e}"
            )

    else:

        st.caption(
            "No paper-trade PnL history yet."
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# PAPER TRADE HISTORY
# ============================================================

st.markdown(
    '<div class="card">',
    unsafe_allow_html=True
)

st.markdown(
    "#### 📋 Paper Trade History"
)

if len(trades) > 0:

    st.dataframe(
        trades.tail(20),
        use_container_width=True
    )

else:

    st.info(
        "No paper trades yet. "
        "Trades open only when the probability, "
        "ADX and trading restrictions permit."
    )

st.markdown(
    "</div>",
    unsafe_allow_html=True
)


# ============================================================
# FOOTER
# ============================================================

st.caption(
    f"{'🌙 Dark' if is_dark else '☀️ Light'} Mode "
    f"| Last refresh: "
    f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
    f"| Kill < $70 "
    f"| Spread 2 pips "
    f"| Forex-only "
    f"| No tooltips"
)
