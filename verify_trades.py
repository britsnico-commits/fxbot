# ============================================================
# CANIC FXBOT - AUTOMATED TRADE VERIFICATION
# ============================================================
#
# PURPOSE
# -------
# Independently verify completed paper trades using
# historical EUR/USD market observations.
#
# IMPORTANT
# ---------
# - NEVER modifies paper_trades.csv
# - NEVER changes trade status or PnL
# - NEVER creates new trades
# - NEVER settles trades
# - Preserves existing verification records
# - Rechecks pending verifications
# - Prevents duplicate verification records
#
# VERIFICATION STATUSES
# ---------------------
# VERIFIED:
#   Historical price, timestamp, spread, result and
#   payout match the recorded trade.
#
# PENDING:
#   Required evidence is unavailable.
#
# DISCREPANCY:
#   Available evidence contradicts the trade record.
#
# ============================================================

import os
import math
import pandas as pd
import yfinance as yf

from datetime import datetime, timezone, timedelta


# ============================================================
# CONFIGURATION
# ============================================================

RESULTS_DIR = "results"

TRADES_PATH = f"{RESULTS_DIR}/paper_trades.csv"

VERIFY_PATH = f"{RESULTS_DIR}/trade_verification.csv"

os.makedirs(RESULTS_DIR, exist_ok=True)

SETTLEMENT_HOURS = 20

MAX_DELAY_MINUTES = 30

SPREAD = 0.0002

PAYOUT_PCT = 0.85

PRICE_TOLERANCE = 0.00001

PRICE_INTERVAL = "15m"

now = datetime.now(timezone.utc)


# ============================================================
# UTILITIES
# ============================================================

def parse_timestamp(value):

    try:

        ts = pd.to_datetime(
            value,
            utc=True,
            errors="coerce"
        )

        if pd.isna(ts):
            return None

        return ts

    except Exception:
        return None


def safe_float(value):

    try:

        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except Exception:
        return None


def forex_market_open_at(timestamp):

    ts = parse_timestamp(timestamp)

    if ts is None:
        return False

    weekday = ts.weekday()
    hour = ts.hour

    if weekday == 5:
        return False

    if weekday == 6 and hour < 22:
        return False

    if weekday == 4 and hour >= 21:
        return False

    return True


def save_atomic(df, path):

    temp_path = path + ".tmp"

    df.to_csv(
        temp_path,
        index=False
    )

    os.replace(
        temp_path,
        path
    )


# ============================================================
# LOAD TRADES
# ============================================================

if not os.path.exists(TRADES_PATH):

    raise SystemExit(
        "Trade history unavailable."
    )


trades = pd.read_csv(TRADES_PATH)

if trades.empty:

    print("No trades available.")

    raise SystemExit(0)


# ============================================================
# LOAD EXISTING VERIFICATIONS
# ============================================================

if os.path.exists(VERIFY_PATH):

    verification = pd.read_csv(
        VERIFY_PATH
    )

else:

    verification = pd.DataFrame()


required_verification_columns = [

    "timestamp",
    "verification_status",
    "recorded_price",
    "verified_price",
    "settlement_due",
    "observation_timestamp",
    "price_difference",
    "verification_note",
    "verified_at"

]

for column in required_verification_columns:

    if column not in verification.columns:

        verification[column] = pd.NA


# ============================================================
# DOWNLOAD HISTORICAL EUR/USD
# ============================================================

print("Downloading historical EUR/USD data...")

try:

    market = yf.download(
        "EURUSD=X",
        period="60d",
        interval=PRICE_INTERVAL,
        auto_adjust=True,
        progress=False,
        threads=False
    )

    if isinstance(market.columns, pd.MultiIndex):

        market.columns = (
            market.columns.get_level_values(0)
        )

    if market.empty or "Close" not in market.columns:

        market = pd.DataFrame()

    else:

        market = market[["Close"]].copy()

        market.index = pd.to_datetime(
            market.index,
            utc=True
        )

        market = market.sort_index()

        market = market[
            ~market.index.duplicated(keep="last")
        ]

except Exception as e:

    print(f"Historical download failed: {e}")

    market = pd.DataFrame()


# ============================================================
# FIND INDEPENDENT HISTORICAL OBSERVATION
# ============================================================

def find_historical_price(due):

    if market.empty:
        return None

    due = parse_timestamp(due)

    if due is None:
        return None

    observations = market.copy()

    observations["available_at"] = (
        observations.index
        + pd.Timedelta(minutes=15)
    )

    eligible = observations[
        observations["available_at"] >= due
    ]

    if eligible.empty:
        return None

    first = eligible.iloc[0]

    observation_time = first["available_at"]

    delay = (
        observation_time - due
    ).total_seconds() / 60

    if delay < 0 or delay > MAX_DELAY_MINUTES:
        return None

    if not forex_market_open_at(observation_time):
        return None

    price = safe_float(
        first["Close"]
    )

    if price is None or price <= 0:
        return None

    return {
        "price": price,
        "timestamp": observation_time,
        "delay": delay
    }


# ============================================================
# VERIFY COMPLETED TRADES
# ============================================================

verified_count = 0
pending_count = 0
discrepancy_count = 0
skipped_count = 0

for _, trade in trades.iterrows():

    status = str(
        trade.get("status", "")
    ).upper()

    if status not in ["WIN", "LOSS"]:

        continue

    trade_timestamp = parse_timestamp(
        trade.get("timestamp")
    )

    if trade_timestamp is None:

        print("Skipping trade with invalid timestamp.")

        continue

    trade_key = trade_timestamp.isoformat()

    # --------------------------------------------------------
    # CHECK EXISTING VERIFICATION
    # --------------------------------------------------------

    existing = verification[
        verification["timestamp"]
        .astype(str)
        == trade_key
    ]

    if not existing.empty:

        previous_status = str(
            existing.iloc[-1]["verification_status"]
        ).upper()

        if previous_status == "VERIFIED":

            skipped_count += 1

            continue

    # --------------------------------------------------------
    # READ TRADE VALUES
    # --------------------------------------------------------

    signal = str(
        trade.get("signal", "")
    ).upper()

    entry_price = safe_float(
        trade.get("price")
    )

    raw_entry = safe_float(
        trade.get("entry_price_real")
    )

    stake = safe_float(
        trade.get("stake")
    )

    recorded_price = safe_float(
        trade.get("settle_price")
    )

    recorded_pnl = safe_float(
        trade.get("pnl")
    )

    recorded_due = parse_timestamp(
        trade.get("settlement_due")
    )

    recorded_observation = parse_timestamp(
        trade.get("settlement_price_timestamp")
    )

    # --------------------------------------------------------
    # DEFAULT VERIFICATION RESULT
    # --------------------------------------------------------

    verification_status = "PENDING"

    verification_note = (
        "Historical verification not completed"
    )

    verified_price = None

    price_difference = None

    # --------------------------------------------------------
    # VALIDATE BASIC TRADE DETAILS
    # --------------------------------------------------------

    if (
        signal not in ["BUY", "SELL"]
        or entry_price is None
        or raw_entry is None
        or stake is None
        or recorded_price is None
        or recorded_pnl is None
        or recorded_due is None
        or recorded_observation is None
    ):

        verification_status = "PENDING"

        verification_note = (
            "Required trade fields missing or invalid"
        )

    else:

        # ----------------------------------------------------
        # VERIFY SETTLEMENT DEADLINE
        # ----------------------------------------------------

        expected_due = (
            trade_timestamp
            + timedelta(hours=SETTLEMENT_HOURS)
        )

        if abs(
            (
                recorded_due - expected_due
            ).total_seconds()
        ) > 1:

            verification_status = "DISCREPANCY"

            verification_note = (
                "Settlement deadline does not match "
                "20-hour holding period"
            )

        # ----------------------------------------------------
        # VERIFY ENTRY SPREAD
        # ----------------------------------------------------

        elif abs(
            entry_price - (
                  raw_entry + SPREAD
                  if signal == "BUY"
                  else raw_entry - SPREAD
            )
        ) > PRICE_TOLERANCE:

            verification_status = "DISCREPANCY"

            verification_note = (
                "Entry spread does not match "
                "configured 2 pips"
            )

        else:

            # ------------------------------------------------
            # INDEPENDENT HISTORICAL PRICE
            # ------------------------------------------------

            independent = find_historical_price(
                recorded_due
            )

            if independent is None:

                verification_status = "PENDING"

                verification_note = (
                    "Historical settlement observation "
                    "unavailable"
                )

            else:

                verified_price = independent["price"]

                verified_timestamp = independent[
                    "timestamp"
                ]

                price_difference = abs(
                    verified_price - recorded_price
                )

                # --------------------------------------------
                # CHECK PRICE
                # --------------------------------------------

                if price_difference > PRICE_TOLERANCE:

                    verification_status = "DISCREPANCY"

                    verification_note = (
                        "Recorded settlement price differs "
                        "from independent historical price"
                    )

                # --------------------------------------------
                # CHECK TIMESTAMP
                # --------------------------------------------

                elif (
                    verified_timestamp
                    != recorded_observation
                ):

                    verification_status = "DISCREPANCY"

                    verification_note = (
                        "Settlement observation timestamp "
                        "does not match historical data"
                    )

                else:

                    # ----------------------------------------
                    # RECOMPUTE WIN / LOSS
                    # ----------------------------------------

                    if signal == "BUY":

                        calculated_win = (
                            verified_price > entry_price
                        )

                    else:

                        calculated_win = (
                            verified_price < entry_price
                        )

                    calculated_status = (
                        "WIN"
                        if calculated_win
                        else "LOSS"
                    )

                    expected_pnl = (
                        round(
                            stake * PAYOUT_PCT,
                            2
                        )
                        if calculated_win
                        else round(-stake, 2)
                    )

                    if (
                        calculated_status != status
                        or abs(
                            expected_pnl - recorded_pnl
                        ) > 0.01
                    ):

                        verification_status = "DISCREPANCY"

                        verification_note = (
                            "Recorded result or payout "
                            "does not match independent "
                            "calculation"
                        )

                    else:

                        verification_status = "VERIFIED"

                        verification_note = (
                            "Historical price, timestamp, "
                            "spread, result and payout "
                            "independently verified"
                        )

    # --------------------------------------------------------
    # PREPARE VERIFICATION RECORD
    # --------------------------------------------------------

    new_record = {

        "timestamp": trade_key,

        "verification_status": verification_status,

        "recorded_price": recorded_price,

        "verified_price": verified_price,

        "settlement_due": (
            recorded_due.isoformat()
            if recorded_due is not None
            else ""
        ),

        "observation_timestamp": (
            recorded_observation.isoformat()
            if recorded_observation is not None
            else ""
        ),

        "price_difference": price_difference,

        "verification_note": verification_note,

        "verified_at": now.isoformat()

    }

    # --------------------------------------------------------
    # REPLACE PENDING / DISCREPANCY RECORD
    # --------------------------------------------------------

    verification = verification[
        verification["timestamp"]
        .astype(str)
        != trade_key
    ]

    verification = pd.concat(
        [
            verification,
            pd.DataFrame([new_record])
        ],
        ignore_index=True
    )

    print(
        f"Trade {trade_key}: "
        f"{verification_status} - "
        f"{verification_note}"
    )

    if verification_status == "VERIFIED":

        verified_count += 1

    elif verification_status == "DISCREPANCY":

        discrepancy_count += 1

    else:

        pending_count += 1


# ============================================================
# SAVE VERIFICATION HISTORY
# ============================================================

save_atomic(
    verification,
    VERIFY_PATH
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("=" * 60)

print("CANIC FXBOT - VERIFICATION SUMMARY")

print(f"Verified: {verified_count}")

print(f"Pending: {pending_count}")

print(f"Discrepancies: {discrepancy_count}")

print(f"Already verified: {skipped_count}")

print(f"Verification records: {len(verification)}")

print("=" * 60)
