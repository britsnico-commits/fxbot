# ============================================================
# CANIC FXBOT - LIVE ACCURACY AND TRADE SETTLEMENT
# ============================================================
#
# Strategy:
# - Monday to Thursday trade entries (controlled elsewhere)
# - 20-hour settlement
# - 2-pip spread included in trade entry price
# - Winning trade: +85% of stake
# - Losing trade: -100% of stake
#
# Improvements:
# - Uses timestamped historical settlement prices
# - Does not use arbitrary current prices
# - Records intended and actual settlement timestamps
# - Protects trades whose deadlines fall outside market hours
# - Preserves existing trade history
# - Prevents duplicate settlement
# - Preserves live accuracy history
# - Excludes RESET entries from trading performance
# ============================================================

import os
import pandas as pd
import yfinance as yf

from datetime import datetime, timezone, timedelta


# ============================================================
# CONFIGURATION
# ============================================================

os.makedirs("results", exist_ok=True)

TRADES_PATH = "results/paper_trades.csv"
ACCURACY_PATH = "results/live_accuracy.csv"
LIVE_PATH = "results/live_prices.csv"

SPREAD_PIPS = 0.0002

SETTLE_HOURS = 20

PAYOUT_PCT = 0.85

START_BALANCE = 100.0

# Maximum permitted delay between intended settlement
# and the market observation used to settle the trade.
#
# With 15-minute market bars, allow up to 30 minutes.
MAX_SETTLEMENT_DELAY_MINUTES = 30

# Yahoo intraday data has limited historical availability.
# Missing historical data must never trigger a live-price
# fallback.

PRICE_INTERVAL = "15m"

now = datetime.now(timezone.utc)


print("=" * 60)
print("CANIC FXBOT - LIVE ACCURACY")
print("=" * 60)

print(f"Current UTC: {now.isoformat()}")
print(f"Settlement: {SETTLE_HOURS} hours")
print(f"Spread: {SPREAD_PIPS * 10000:.1f} pips")
print(f"Winning payout: {PAYOUT_PCT * 100:.0f}%")
print(
    "Maximum settlement observation delay: "
    f"{MAX_SETTLEMENT_DELAY_MINUTES} minutes"
)


# ============================================================
# MARKET HOURS
# ============================================================

def forex_market_open_at(timestamp):

    timestamp = pd.Timestamp(timestamp)

    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize("UTC")
    else:
        timestamp = timestamp.tz_convert("UTC")

    weekday = timestamp.weekday()
    hour = timestamp.hour

    # Saturday
    if weekday == 5:
        return False

    # Sunday before market reopening
    if weekday == 6 and hour < 22:
        return False

    # Friday after market close
    if weekday == 4 and hour >= 21:
        return False

    return True


# ============================================================
# LOAD TRADES
# ============================================================

if not os.path.exists(TRADES_PATH):

    print("No paper_trades.csv found.")
    print("Nothing to settle.")

    raise SystemExit(0)


try:

    trades = pd.read_csv(TRADES_PATH)

except Exception as e:

    print(f"Unable to load trade history: {e}")

    raise SystemExit(1)


if trades.empty:

    print("Trade history is empty.")

    raise SystemExit(0)


# ============================================================
# ENSURE REQUIRED COLUMNS
# ============================================================

required_defaults = {

    "status": "OPEN",
    "pnl": 0.0,
    "spread_cost": SPREAD_PIPS,
    "entry_price_real": 0.0,
    "settle_price": float("nan"),
    "settle_timestamp": "",
    "settlement_due": "",
    "settlement_price_timestamp": "",
    "settlement_delay_minutes": float("nan"),
    "settlement_note": ""

}

for column, default in required_defaults.items():

    if column not in trades.columns:

        trades[column] = default

# ============================================================
# FIX TIMESTAMP COLUMN DATA TYPES
# ============================================================

timestamp_columns = [
    "settle_timestamp",
    "settlement_due",
    "settlement_price_timestamp",
    "settlement_note"
]

for column in timestamp_columns:

    trades[column] = trades[column].astype("string")


# ============================================================
# DOWNLOAD HISTORICAL MARKET PRICES
# ============================================================

def download_settlement_prices():

    try:

        # Fetch a recent window of historical intraday data.
        # Yahoo may not retain older 15-minute observations.

        data = yf.download(
            "EURUSD=X",
            period="60d",
            interval=PRICE_INTERVAL,
            auto_adjust=True,
            progress=False,
            threads=False
        )

        if data is None or data.empty:

            print("Historical price download returned no data.")

            return pd.DataFrame()

        if isinstance(data.columns, pd.MultiIndex):

            data.columns = data.columns.get_level_values(0)

        if "Close" not in data.columns:

            print("Historical data has no Close column.")

            return pd.DataFrame()

        data = data[["Close"]].copy()

        data.index = pd.to_datetime(
            data.index,
            utc=True
        )

        data = data.dropna()

        data = data.sort_index()

        data = data[
            ~data.index.duplicated(keep="last")
        ]

        print(
            f"Downloaded {len(data)} historical price bars."
        )

        return data

    except Exception as e:

        print(f"Historical price download failed: {e}")

        return pd.DataFrame()


historical_prices = download_settlement_prices()


# ============================================================
# FIND SETTLEMENT PRICE
# ============================================================

def get_settlement_price(due_timestamp):

    if historical_prices.empty:

        return None

    due_timestamp = pd.Timestamp(due_timestamp)

    if due_timestamp.tzinfo is None:

        due_timestamp = due_timestamp.tz_localize("UTC")

    else:

        due_timestamp = due_timestamp.tz_convert("UTC")

    # Yahoo timestamps intraday bars at their start.
    # A 15-minute Close becomes observable at bar end.

    bar_duration = pd.Timedelta(minutes=15)

    candidate_bars = historical_prices.copy()

    candidate_bars["available_at"] = (
        candidate_bars.index + bar_duration
    )

    # Use only observations available at or after
    # the intended settlement deadline.

    candidates = candidate_bars[
        candidate_bars["available_at"] >= due_timestamp
    ]

    if candidates.empty:

        return None

    candidate = candidates.iloc[0]

    observation_time = candidate["available_at"]

    delay_minutes = (
        observation_time - due_timestamp
    ).total_seconds() / 60

    if delay_minutes < 0:

        return None

    if delay_minutes > MAX_SETTLEMENT_DELAY_MINUTES:

        return None

    # Do not use a price from a closed market period.

    if not forex_market_open_at(observation_time):

        return None

    price = float(candidate["Close"])

    if price <= 0:

        return None

    return {

        "price": price,

        "timestamp": observation_time,

        "delay_minutes": delay_minutes

    }


# ============================================================
# SETTLE OPEN TRADES
# ============================================================

settled_count = 0
review_count = 0

for idx, row in trades.iterrows():

    try:

        status = str(
            row.get("status", "")
        ).upper()

        if status != "OPEN":

            continue

        timestamp_value = row.get("timestamp", "")

        trade_timestamp = pd.to_datetime(
            timestamp_value,
            utc=True,
            errors="coerce"
        )

        if pd.isna(trade_timestamp):

            print(
                f"Trade {idx}: invalid opening timestamp."
            )

            trades.at[
                idx,
                "settlement_note"
            ] = "Invalid opening timestamp"

            review_count += 1

            continue

        # Calculate exact intended settlement time.

        settlement_due = (
            trade_timestamp
            + timedelta(hours=SETTLE_HOURS)
        )

        trades.at[
            idx,
            "settlement_due"
        ] = settlement_due.isoformat()

        age_hours = (
            now - trade_timestamp
        ).total_seconds() / 3600

        # ----------------------------------------------------
        # NOT YET DUE
        # ----------------------------------------------------

        if now < settlement_due:

            print(
                f"Trade {idx}: "
                f"{age_hours:.1f}h old. "
                "Not ready for settlement."
            )

            continue

        # ----------------------------------------------------
        # DEADLINE DURING MARKET CLOSURE
        # ----------------------------------------------------

        if not forex_market_open_at(settlement_due):

            print(
                f"Trade {idx}: settlement deadline "
                "falls outside market hours."
            )

            trades.at[
                idx,
                "settlement_note"
            ] = (
                "REVIEW_REQUIRED: "
                "20-hour deadline outside market hours"
            )

            review_count += 1

            # Keep original trade status OPEN.
            # Do not fabricate a settlement result.

            continue

        # ----------------------------------------------------
        # GET TIMESTAMPED SETTLEMENT PRICE
        # ----------------------------------------------------

        settlement_data = get_settlement_price(
            settlement_due
        )

        if settlement_data is None:

            print(
                f"Trade {idx}: no valid historical "
                "settlement price available."
            )

            trades.at[
                idx,
                "settlement_note"
            ] = (
                "REVIEW_REQUIRED: "
                "Historical settlement price unavailable"
            )

            review_count += 1

            continue

        settlement_price = settlement_data["price"]

        price_timestamp = settlement_data["timestamp"]

        delay_minutes = settlement_data["delay_minutes"]

        # ----------------------------------------------------
        # READ ORIGINAL TRADE
        # ----------------------------------------------------

        entry_price = float(
            row.get("price", 0)
        )

        signal = str(
            row.get("signal", "")
        ).upper()

        stake = float(
            row.get("stake", 0)
        )

        if (
            entry_price <= 0
            or stake <= 0
            or signal not in ["BUY", "SELL"]
        ):

            print(
                f"Trade {idx}: invalid trade details."
            )

            trades.at[
                idx,
                "settlement_note"
            ] = (
                "REVIEW_REQUIRED: "
                "Invalid trade details"
            )

            review_count += 1

            continue

        # ----------------------------------------------------
        # WIN / LOSS CALCULATION
        # ----------------------------------------------------

        # Entry price already includes the 2-pip spread.
        #
        # BUY:
        # Settlement price must exceed adjusted entry.
        #
        # SELL:
        # Settlement price must fall below adjusted entry.

        if signal == "BUY":

            is_win = (
                settlement_price > entry_price
            )

        else:

            is_win = (
                settlement_price < entry_price
            )

        if is_win:

            pnl = round(
                stake * PAYOUT_PCT,
                2
            )

            new_status = "WIN"

        else:

            pnl = round(
                -stake,
                2
            )

            new_status = "LOSS"

        # ----------------------------------------------------
        # UPDATE TRADE
        # ----------------------------------------------------

        # ----------------------------------------------------
        # UPDATE TRADE - SAFE TRANSACTION
        # ----------------------------------------------------

        # Prepare and validate all settlement values first.

        settlement_values = {
            "pnl": round(float(pnl), 2),
            "status": str(new_status),
            "settle_price": round(float(settlement_price), 5),
            "settle_timestamp": now.isoformat(),
            "settlement_price_timestamp": price_timestamp.isoformat(),
            "settlement_delay_minutes": round(
                float(delay_minutes), 2
            ),
            "settlement_note": (
                "Settled using timestamped historical price"
            )
        }

        # Update a temporary copy.
        # The original trade remains unchanged if an
        # assignment fails.

        updated_trades = trades.copy(deep=True)

        for column, value in settlement_values.items():
            updated_trades.at[idx, column] = value

        # Only accept the completed update after every
        # settlement field has been assigned successfully.

        trades = updated_trades

        settled_count += 1

        print("-" * 50)

        print(f"SETTLED TRADE {idx}")

        print(f"Signal: {signal}")

        print(f"Entry: {entry_price:.5f}")

        print(
            f"Settlement price: "
            f"{settlement_price:.5f}"
        )

        print(
            f"Intended settlement: "
            f"{settlement_due.isoformat()}"
        )

        print(
            f"Price observation: "
            f"{price_timestamp.isoformat()}"
        )

        print(
            f"Observation delay: "
            f"{delay_minutes:.1f} minutes"
        )

        print(f"Result: {new_status}")

        print(f"PnL: ${pnl:+.2f}")

        print("-" * 50)

    except Exception as e:

        print(
            f"Error processing trade {idx}: {e}"
        )

        trades.at[
            idx,
            "settlement_note"
        ] = (
            f"REVIEW_REQUIRED: Processing error: {e}"
        )

        review_count += 1


# ============================================================
# SAVE UPDATED TRADE HISTORY
# ============================================================

    try:
try:
    temp_path = TRADES_PATH + ".tmp"

    trades.to_csv(
        temp_path,
        index=False
    )

    os.replace(
        temp_path,
        TRADES_PATH
    )

    print(
        f"Saved trade history: {TRADES_PATH}"
    )

except Exception as e:
    print(
        f"CRITICAL: Could not save trade history: {e}"
    )
    raise SystemExit(1)


print(f"Trades settled: {settled_count}")
print(f"Trades requiring review: {review_count}")


# ============================================================
# RECOVER LIVE POINT COUNT
# ============================================================

live_points = 0

if os.path.exists(LIVE_PATH):

    try:

        live_df = pd.read_csv(LIVE_PATH)

        live_points = len(live_df)

    except Exception as e:

        print(
            f"Could not read live prices: {e}"
        )


# ============================================================
# LOAD EXISTING ACCURACY HISTORY
# ============================================================

if os.path.exists(ACCURACY_PATH):

    try:

        accuracy_history = pd.read_csv(
            ACCURACY_PATH
        )

    except Exception:

        accuracy_history = pd.DataFrame()

else:

    accuracy_history = pd.DataFrame()


if (
    not accuracy_history.empty
    and "live_points" in accuracy_history.columns
):

    try:

        previous_max = pd.to_numeric(
            accuracy_history["live_points"],
            errors="coerce"
        ).max()

        if pd.notna(previous_max):

            live_points = max(
                live_points,
                int(previous_max)
            )

    except Exception:

        pass


# ============================================================
# CALCULATE REAL TRADING PERFORMANCE
# ============================================================

closed = 0
wins = 0
losses = 0

trading_pnl = 0.0
reset_adjustments = 0.0

for _, row in trades.iterrows():

    status = str(
        row.get("status", "")
    ).upper()

    try:

        pnl = float(
            row.get("pnl", 0)
        )

    except Exception:

        pnl = 0.0

    # RESET is an accounting adjustment,
    # not a successful trade.

    if status == "RESET":

        reset_adjustments += pnl

        continue

    if status in [
        "WIN",
        "LOSS",
        "CLOSED",
        "SETTLED"
    ]:

        closed += 1

        trading_pnl += pnl

        if pnl > 0:

            wins += 1

        elif pnl < 0:

            losses += 1


win_rate = (
    wins / closed * 100
    if closed > 0
    else 0.0
)

# Balance includes reset adjustments.
# Trading PnL excludes reset adjustments.

balance = (
    START_BALANCE
    + trading_pnl
    + reset_adjustments
)

total_trades = len(
    trades[
        trades["status"]
        .astype(str)
        .str.upper()
        .ne("RESET")
    ]
)


print("=" * 60)

print("TRADING PERFORMANCE")

print(f"Total trades: {total_trades}")
print(f"Closed trades: {closed}")
print(f"Wins: {wins}")
print(f"Losses: {losses}")
print(f"Win rate: {win_rate:.1f}%")
print(f"Trading PnL: ${trading_pnl:+.2f}")
print(f"Reset adjustments: ${reset_adjustments:+.2f}")
print(f"Account balance: ${balance:.2f}")

print("=" * 60)


# ============================================================
# UPDATE LIVE ACCURACY HISTORY
# ============================================================

try:

    new_accuracy_row = pd.DataFrame([{

        "timestamp": now.isoformat(),

        "live_points": live_points,

        "total_trades": total_trades,

        "win_rate_pct": round(
            win_rate,
            1
        ),

        "total_pnl": round(
            trading_pnl,
            2
        ),

        "balance": round(
            balance,
            2
        )

    }])

    should_append = True

    if not accuracy_history.empty:

        try:

            previous = accuracy_history.iloc[-1]

            same_points = (
                int(previous.get("live_points", -1))
                == live_points
            )

            same_trades = (
                int(previous.get("total_trades", -1))
                == total_trades
            )

            same_pnl = (
                round(
                    float(previous.get("total_pnl", 0)),
                    2
                )
                == round(trading_pnl, 2)
            )

            same_balance = (
                round(
                    float(previous.get("balance", 0)),
                    2
                )
                == round(balance, 2)
            )

            if (
                same_points
                and same_trades
                and same_pnl
                and same_balance
                and settled_count == 0
            ):

                should_append = False

        except Exception:

            pass

    if should_append:

        accuracy_history = pd.concat(
            [
                accuracy_history,
                new_accuracy_row
            ],
            ignore_index=True
        )

        accuracy_history.to_csv(
            ACCURACY_PATH,
            index=False
        )

        print(
            "Updated live_accuracy.csv"
        )

    else:

        print(
            "No accuracy changes - duplicate skipped."
        )

except Exception as e:

    print(
        f"Accuracy update failed: {e}"
    )


# ============================================================
# FINAL SUMMARY
# ============================================================

print("=" * 60)

print("CANIC FXBOT SETTLEMENT COMPLETE")

print(f"Settled: {settled_count}")

print(f"Review required: {review_count}")

print(f"Open positions remaining: {len(trades[trades['status'].astype(str).str.upper() == 'OPEN'])}")

print(f"Balance: ${balance:.2f}")

print("=" * 60)
