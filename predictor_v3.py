# ============================================================
# CANIC FXBOT - PREDICTOR V3
# FOREX ONLY - AUDIT INTEGRITY UPDATE
# ============================================================
#
# PURPOSE
# -------
# Generate EUR/USD directional predictions using:
#
# 1. Logistic Regression
# 2. Random Forest
# 3. Gradient Boosting
#
# Final probability:
# Average of the three model probabilities.
#
# PRESERVED
# ---------
# - Forex-only market data
# - Existing technical features
# - Existing model hyperparameters
# - BUY above 55%
# - SELL below 45%
# - HOLD otherwise
# - Completed daily candles only
# - Existing prediction history
# - Existing audit history
#
# AUDIT IMPROVEMENTS
# ------------------
# - Evaluate every eligible historical prediction
# - Match prediction date to next completed trading bar
# - Record reference and outcome prices
# - Record prediction and outcome dates
# - Avoid duplicate audit entries
# - Preserve existing audit records
# - Never invent missing prices
# - Never evaluate an incomplete daily candle
# - Separate directional accuracy from trade profitability
#
# IMPORTANT
# ---------
# This script does not modify paper_trades.csv.
# This script does not settle trades.
# This script does not change trading balances.
#
# ============================================================

import os
import warnings

from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yfinance as yf

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score


warnings.filterwarnings("ignore")

os.makedirs("results", exist_ok=True)


# ============================================================
# CONFIGURATION
# ============================================================

AUDIT_FILE = "results/audit_log.csv"

HISTORY_FILE = "results/prediction_history.csv"

PREDICTIONS_FILE = "results/predictions.csv"

TODAY_SIGNAL_FILE = "results/today_signal.csv"

SHOCK_FILE = "results/shock_days.csv"

BUY_THRESHOLD = 0.55

SELL_THRESHOLD = 0.45

HOLD_MOVE_THRESHOLD = 0.20

START_DATE = "2018-11-19"

MIN_MARKET_ROWS = 500

RANDOM_STATE = 42


# ============================================================
# UTILITIES
# ============================================================

def normalize_probability(value):

    try:
        probability = float(value)

        if not np.isfinite(probability):
            return None

        if probability > 1:
            probability /= 100.0

        if not 0 <= probability <= 1:
            return None

        return probability

    except (ValueError, TypeError):
        return None


def get_signal(probability):

    if probability > BUY_THRESHOLD:
        return "BUY"

    if probability < SELL_THRESHOLD:
        return "SELL"

    return "HOLD"


def normalize_date(value):

    try:

        result = pd.to_datetime(
            value,
            errors="coerce",
            utc=True
        )

        if pd.isna(result):
            return None

        return result.date()

    except Exception:
        return None


def save_csv_atomic(dataframe, path):

    temp_path = path + ".tmp"

    dataframe.to_csv(
        temp_path,
        index=False
    )

    os.replace(
        temp_path,
        path
    )


def normalize_correct(value):

    return str(value).strip().lower() in [
        "true",
        "1",
        "yes"
    ]


# ============================================================
# DOWNLOAD FOREX DATA
# ============================================================

TICKERS = {

    "eurusd": "EURUSD=X",

    "eurgbp": "EURGBP=X",

    "gbpusd": "GBPUSD=X",

    "usdchf": "USDCHF=X",

    "eurjpy": "EURJPY=X",

    "usdjpy": "USDJPY=X",

    "audusd": "AUDUSD=X",

    "usdcad": "USDCAD=X"

}


print("=" * 65)

print("CANIC FXBOT - FOREX PREDICTOR V3")

print("AUDIT INTEGRITY UPDATE")

print("=" * 65)

now_utc = datetime.now(timezone.utc)

today_utc = now_utc.date()

print(f"Current UTC: {now_utc.isoformat()}")

print("Downloading forex market data...")


data = {}


for name, ticker in TICKERS.items():

    try:

        market = yf.download(
            ticker,
            start=START_DATE,
            auto_adjust=True,
            progress=False,
            threads=False
        )

        if market is None or len(market) < MIN_MARKET_ROWS:

            print(
                f"Skipped {name}: insufficient data"
            )

            continue

        if isinstance(
            market.columns,
            pd.MultiIndex
        ):

            market.columns = (
                market.columns.get_level_values(0)
            )

        if "Close" not in market.columns:

            print(
                f"Skipped {name}: Close missing"
            )

            continue

        close = market["Close"]

        if isinstance(close, pd.DataFrame):

            close = close.iloc[:, 0]

        close = pd.to_numeric(
            close,
            errors="coerce"
        )

        close = close.rename(name)

        data[name] = close

        print(
            f"Loaded {name}: {len(close)} observations"
        )

    except Exception as error:

        print(
            f"Skipped {name}: {error}"
        )


if "eurusd" not in data:

    raise SystemExit(
        "CRITICAL: EUR/USD data unavailable."
    )


# ============================================================
# ALIGN FOREX SERIES
# ============================================================

prices = pd.concat(
    data.values(),
    axis=1
).dropna()

prices.index = pd.to_datetime(
    prices.index,
    utc=True
)

prices = prices.sort_index()

prices = prices[
    ~prices.index.duplicated(keep="last")
]


# ============================================================
# EXCLUDE CURRENT UNFINISHED DAILY CANDLE
# ============================================================

before_count = len(prices)

prices = prices[
    prices.index.date < today_utc
].copy()

after_count = len(prices)

print(
    f"Removed unfinished observations: "
    f"{before_count - after_count}"
)

if prices.empty:

    raise SystemExit(
        "No completed forex candles available."
    )

print(
    f"Completed market data: "
    f"{prices.index[0].date()} "
    f"to {prices.index[-1].date()}"
)

print(
    f"Forex series: {len(prices.columns)}"
)

print(
    "Forex-only mode. "
    "No synthetic macroeconomic features."
)


# ============================================================
# AUDIT ENGINE
# ============================================================

def check_previous_predictions(price_data):

    print("\n" + "=" * 65)

    print("CANIC FXBOT - DIRECTIONAL AUDIT")

    print("=" * 65)

    if not os.path.exists(HISTORY_FILE):

        print(
            "No prediction history available."
        )

        return

    history = pd.read_csv(HISTORY_FILE)

    if history.empty:

        print(
            "Prediction history is empty."
        )

        return

    required_history_columns = [
        "date",
        "signal",
        "price",
        "prob_up"
    ]

    missing = [
        column
        for column in required_history_columns
        if column not in history.columns
    ]

    if missing:

        print(
            f"Audit unavailable. "
            f"Missing history columns: {missing}"
        )

        return

    # --------------------------------------------------------
    # LOAD EXISTING AUDIT
    # --------------------------------------------------------

    if os.path.exists(AUDIT_FILE):

        audit = pd.read_csv(AUDIT_FILE)

    else:

        audit = pd.DataFrame()

    audit_columns = [
        "date",
        "prediction_date",
        "outcome_date",
        "predicted",
        "actual",
        "correct",
        "entry_price",
        "prob_up",
        "move_pct",
        "reference_price",
        "outcome_price",
        "reference_timestamp",
        "outcome_timestamp",
        "audit_timestamp",
        "audit_method"
    ]

    for column in audit_columns:

        if column not in audit.columns:

            audit[column] = pd.NA

    # --------------------------------------------------------
    # INDEX COMPLETED MARKET OBSERVATIONS
    # --------------------------------------------------------

    market = price_data[["eurusd"]].copy()

    market = market.sort_index()

    market = market[
        ~market.index.duplicated(keep="last")
    ]

    market_dates = list(market.index.date)

    market_lookup = {
        day: position
        for position, day in enumerate(market_dates)
    }

    # --------------------------------------------------------
    # PRESERVE EXISTING AUDIT HISTORY
    # --------------------------------------------------------

    existing_outcomes = set()

    for _, existing in audit.iterrows():

        outcome_date = normalize_date(
            existing.get("outcome_date")
        )

        if outcome_date is None:

            outcome_date = normalize_date(
                existing.get("date")
            )

        if outcome_date is not None:

            existing_outcomes.add(
                str(outcome_date)
            )

    print(
        f"Existing audit rows: {len(audit)}"
    )

    print(
        f"Prediction history rows: {len(history)}"
    )

    new_rows = []

    skipped_existing = 0

    skipped_unavailable = 0

    skipped_invalid = 0

    # --------------------------------------------------------
    # PROCESS ALL HISTORICAL PREDICTIONS
    # --------------------------------------------------------

    history = history.copy()

    history["_parsed_date"] = pd.to_datetime(
        history["date"],
        errors="coerce",
        utc=True
    )

    history = history.sort_values(
        "_parsed_date",
        kind="stable"
    )

    # One prediction per reference bar date.
    # Keep the first recorded prediction for that bar.

    history = history.drop_duplicates(
        subset=["_parsed_date"],
        keep="first"
    )

    for _, prediction in history.iterrows():

        prediction_date = normalize_date(
            prediction.get("date")
        )

        if prediction_date is None:

            skipped_invalid += 1

            continue

        predicted_signal = str(
            prediction.get("signal", "")
        ).upper().strip()

        if predicted_signal not in [
            "BUY",
            "SELL",
            "HOLD"
        ]:

            skipped_invalid += 1

            continue

        probability = normalize_probability(
            prediction.get("prob_up")
        )

        if probability is None:

            skipped_invalid += 1

            continue

        # Find the completed candle used as reference.

        if prediction_date not in market_lookup:

            skipped_unavailable += 1

            continue

        reference_index = market_lookup[
            prediction_date
        ]

        # The following completed trading candle
        # must already exist.

        outcome_index = reference_index + 1

        if outcome_index >= len(market):

            skipped_unavailable += 1

            continue

        reference_timestamp = market.index[
            reference_index
        ]

        outcome_timestamp = market.index[
            outcome_index
        ]

        outcome_date = outcome_timestamp.date()

        outcome_key = str(outcome_date)

        # Never overwrite an existing result.

        if outcome_key in existing_outcomes:

            skipped_existing += 1

            continue

        reference_price = float(
            market.iloc[reference_index]["eurusd"]
        )

        outcome_price = float(
            market.iloc[outcome_index]["eurusd"]
        )

        if (
            not np.isfinite(reference_price)
            or not np.isfinite(outcome_price)
            or reference_price <= 0
            or outcome_price <= 0
        ):

            skipped_invalid += 1

            continue

        # ----------------------------------------------------
        # CALCULATE ACTUAL DIRECTION
        # ----------------------------------------------------

        move_pct = (
            (outcome_price - reference_price)
            / reference_price
        ) * 100

        actual_direction = (
            "BUY"
            if outcome_price > reference_price
            else "SELL"
        )

        # ----------------------------------------------------
        # EVALUATE PREDICTION
        # ----------------------------------------------------

        if predicted_signal == "HOLD":

            correct = (
                abs(move_pct) < HOLD_MOVE_THRESHOLD
            )

        else:

            correct = (
                predicted_signal == actual_direction
            )

        # ----------------------------------------------------
        # CREATE AUDIT RECORD
        # ----------------------------------------------------

        audit_row = {

            "date": outcome_key,

            "prediction_date": str(
                prediction_date
            ),

            "outcome_date": outcome_key,

            "predicted": predicted_signal,

            "actual": actual_direction,

            "correct": bool(correct),

            "entry_price": float(
                prediction.get("price")
            ),

            "prob_up": probability,

            "move_pct": round(
                move_pct,
                6
            ),

            "reference_price": round(
                reference_price,
                8
            ),

            "outcome_price": round(
                outcome_price,
                8
            ),

            "reference_timestamp": (
                reference_timestamp.isoformat()
            ),

            "outcome_timestamp": (
                outcome_timestamp.isoformat()
            ),

            "audit_timestamp": (
                now_utc.isoformat()
            ),

            "audit_method": (
                "NEXT_COMPLETED_DAILY_BAR"
            )

        }

        new_rows.append(
            audit_row
        )

        existing_outcomes.add(
            outcome_key
        )

        result_text = (
            "CORRECT"
            if correct
            else "WRONG"
        )

        print("-" * 55)

        print(
            f"Prediction date: {prediction_date}"
        )

        print(
            f"Outcome date: {outcome_date}"
        )

        print(
            f"Prediction: {predicted_signal}"
        )

        print(
            f"Actual: {actual_direction}"
        )

        print(
            f"Reference: {reference_price:.5f}"
        )

        print(
            f"Outcome: {outcome_price:.5f}"
        )

        print(
            f"Movement: {move_pct:+.3f}%"
        )

        print(
            f"Result: {result_text}"
        )

    # --------------------------------------------------------
    # SAVE NEW AUDITS ONLY
    # --------------------------------------------------------

    if new_rows:

        new_audits = pd.DataFrame(
            new_rows
        )

        audit = pd.concat(
            [
                audit,
                new_audits
            ],
            ignore_index=True
        )

        audit["_sort_date"] = pd.to_datetime(
            audit["date"],
            errors="coerce"
        )

        audit = audit.sort_values(
            "_sort_date",
            kind="stable"
        )

        audit = audit.drop(
            columns=["_sort_date"]
        )

        save_csv_atomic(
            audit,
            AUDIT_FILE
        )

        print(
            f"Saved {len(new_rows)} new audit records."
        )

    else:

        print(
            "No new eligible predictions to audit."
        )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    correct_values = audit[
        "correct"
    ].apply(normalize_correct)

    total_audits = len(audit)

    correct_count = int(
        correct_values.sum()
    )

    accuracy = (
        correct_count / total_audits * 100
        if total_audits
        else 0.0
    )

    print("\n" + "=" * 65)

    print("DIRECTIONAL AUDIT SUMMARY")

    print(
        f"Total audit records: {total_audits}"
    )

    print(
        f"Correct predictions: {correct_count}"
    )

    print(
        f"Directional accuracy: {accuracy:.2f}%"
    )

    print(
        f"New records: {len(new_rows)}"
    )

    print(
        f"Already audited: {skipped_existing}"
    )

    print(
        f"Unavailable outcomes: {skipped_unavailable}"
    )

    print(
        f"Invalid predictions: {skipped_invalid}"
    )

    print("=" * 65)


# ============================================================
# FEATURE ENGINEERING
# ============================================================

def add_pair_features(
    dataframe,
    column,
    prefix
):

    returns = dataframe[
        column
    ].pct_change()

    dataframe[
        f"{prefix}_ret_1"
    ] = returns

    dataframe[
        f"{prefix}_ret_5"
    ] = dataframe[column].pct_change(5)

    dataframe[
        f"{prefix}_ret_20"
    ] = dataframe[column].pct_change(20)

    dataframe[
        f"{prefix}_vol_20"
    ] = returns.rolling(20).std()

    ma20 = dataframe[
        column
    ].rolling(20).mean()

    ma50 = dataframe[
        column
    ].rolling(50).mean()

    dataframe[
        f"{prefix}_dist_ma20"
    ] = dataframe[column] / ma20 - 1

    dataframe[
        f"{prefix}_dist_ma50"
    ] = dataframe[column] / ma50 - 1

    return dataframe


df = prices.copy()


for column in prices.columns:

    df = add_pair_features(
        df,
        column,
        column
    )


# ============================================================
# EUR/USD FEATURES
# ============================================================

eur = df["eurusd"]

ret1 = eur.pct_change()

df["ret_1"] = ret1

df["ret_5"] = eur.pct_change(5)

df["ret_20"] = eur.pct_change(20)

df["vol_60"] = ret1.rolling(60).std()

df["ma20_vs_ma50"] = (
    eur.rolling(20).mean()
    / eur.rolling(50).mean()
    - 1
)

df["dist_ma20"] = (
    eur / eur.rolling(20).mean() - 1
)

df["dist_ma50"] = (
    eur / eur.rolling(50).mean() - 1
)


# ============================================================
# RSI
# ============================================================

delta = eur.diff()

gain = delta.clip(
    lower=0
).rolling(14).mean()

loss = -delta.clip(
    upper=0
).rolling(14).mean()

df["rsi_14"] = (
    100
    - (
        100
        / (
            1
            + gain / loss.replace(0, np.nan)
        )
    )
)


# ============================================================
# MACD
# ============================================================

ema12 = eur.ewm(
    span=12,
    adjust=False
).mean()

ema26 = eur.ewm(
    span=26,
    adjust=False
).mean()

macd = ema12 - ema26

df["macd_hist"] = (
    macd
    - macd.ewm(
        span=9,
        adjust=False
    ).mean()
)


# ============================================================
# LAG FEATURES
# ============================================================

for lag in [1, 2, 3, 5]:

    df[
        f"ret1_lag{lag}"
    ] = ret1.shift(lag)


# ============================================================
# CALENDAR FEATURES
# ============================================================

df["dow"] = df.index.dayofweek

df["month"] = df.index.month


# ============================================================
# CLEAN FEATURES
# ============================================================

df = df.replace(
    [np.inf, -np.inf],
    np.nan
)

df = df.dropna().copy()

if len(df) < 100:

    raise SystemExit(
        "Insufficient valid feature observations."
    )


# ============================================================
# TARGET ALIGNMENT
# ============================================================

next_close = df[
    "eurusd"
].shift(-1)

df["target"] = (
    next_close > df["eurusd"]
).astype(int)

# Final completed candle has no known next-day target.

training_df = df.iloc[:-1].copy()


# ============================================================
# FEATURE SELECTION
# ============================================================

excluded_columns = [
    "target",
    "eurusd",
    "eurgbp",
    "gbpusd",
    "usdchf",
    "eurjpy",
    "usdjpy",
    "audusd",
    "usdcad"
]

feature_cols = [
    column
    for column in df.columns
    if column not in excluded_columns
]

print(
    f"Features: {len(feature_cols)}"
)

print(
    f"Training observations: {len(training_df)}"
)


# ============================================================
# SHOCK DAYS
# ============================================================

training_df["is_shock"] = (
    training_df["ret_1"].abs()
    > 2.5 * training_df["vol_60"]
).astype(int)

shock = training_df[
    training_df["is_shock"] == 1
][["ret_1"]].copy()

shock.to_csv(
    SHOCK_FILE
)

print(
    f"Logged {len(shock)} shock days."
)


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

test_n = min(
    1268,
    int(len(training_df) * 0.35)
)

if test_n < 1 or len(training_df) <= test_n:

    raise SystemExit(
        "Insufficient data for train/test split."
    )

train = training_df.iloc[
    :-test_n
]

test = training_df.iloc[
    -test_n:
]

X_train = train[
    feature_cols
]

y_train = train[
    "target"
]

X_test = test[
    feature_cols
]

y_test = test[
    "target"
]


# ============================================================
# SCALING
# ============================================================

scaler = StandardScaler()

Xtr_s = scaler.fit_transform(
    X_train
)

Xte_s = scaler.transform(
    X_test
)


# ============================================================
# REPORTING
# ============================================================

def report(
    name,
    predictions,
    probabilities=None
):

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print(
        f"{name} accuracy: "
        f"{accuracy * 100:.1f}%"
    )

    if probabilities is not None:

        confident = (
            (probabilities > BUY_THRESHOLD)
            | (probabilities < SELL_THRESHOLD)
        )

        confident_count = int(
            confident.sum()
        )

        if confident_count > 0:

            confident_accuracy = accuracy_score(
                y_test[confident],
                predictions[confident]
            )

        else:

            confident_accuracy = 0.0

        print(
            f"Confident calls: {confident_count}"
        )

        print(
            f"Confident accuracy: "
            f"{confident_accuracy * 100:.1f}%"
        )

    return accuracy


# ============================================================
# LOGISTIC REGRESSION
# ============================================================

print("\n=== LOGISTIC REGRESSION ===")

log = LogisticRegression(
    max_iter=1000,
    random_state=RANDOM_STATE
)

log.fit(
    Xtr_s,
    y_train
)

log_proba = log.predict_proba(
    Xte_s
)[:, 1]

report(
    "Logistic",
    (log_proba > 0.5).astype(int),
    log_proba
)


# ============================================================
# RANDOM FOREST
# ============================================================

print("\n=== RANDOM FOREST ===")

rf = RandomForestClassifier(
    n_estimators=300,
    max_depth=8,
    min_samples_leaf=20,
    n_jobs=-1,
    random_state=RANDOM_STATE
)

rf.fit(
    X_train,
    y_train
)

rf_proba = rf.predict_proba(
    X_test
)[:, 1]

report(
    "Random Forest",
    (rf_proba > 0.5).astype(int),
    rf_proba
)


# ============================================================
# GRADIENT BOOSTING
# ============================================================

print("\n=== GRADIENT BOOSTING ===")

gb = GradientBoostingClassifier(
    n_estimators=200,
    max_depth=3,
    learning_rate=0.05,
    random_state=RANDOM_STATE
)

gb.fit(
    X_train,
    y_train
)

gb_proba = gb.predict_proba(
    X_test
)[:, 1]

report(
    "Gradient Boosting",
    (gb_proba > 0.5).astype(int),
    gb_proba
)


# ============================================================
# ENSEMBLE BACKTEST
# ============================================================

print("\n=== ENSEMBLE ===")

ens_proba = (
    log_proba
    + rf_proba
    + gb_proba
) / 3

ens_pred = (
    ens_proba > 0.5
).astype(int)

ens_acc = accuracy_score(
    y_test,
    ens_pred
)

print(
    f"Ensemble accuracy: "
    f"{ens_acc * 100:.1f}%"
)


# ============================================================
# FEATURE IMPORTANCE
# ============================================================

importances = pd.Series(
    rf.feature_importances_,
    index=feature_cols
).sort_values(
    ascending=False
)

print("\nTOP 15 FOREX FEATURES")

for feature, importance in importances.head(15).items():

    print(
        f"{feature:<25} "
        f"{importance:.4f}"
    )


# ============================================================
# TRAIN FINAL MODELS
# ============================================================

print("\nTraining final models...")


X_all_s = scaler.fit_transform(
    training_df[feature_cols]
)


log_full = LogisticRegression(
    max_iter=1000,
    random_state=RANDOM_STATE
)

log_full.fit(
    X_all_s,
    training_df["target"]
)


rf_full = RandomForestClassifier(
    n_estimators=300,
    max_depth=8,
    min_samples_leaf=20,
    n_jobs=-1,
    random_state=RANDOM_STATE
)

rf_full.fit(
    training_df[feature_cols],
    training_df["target"]
)


gb_full = GradientBoostingClassifier(
    n_estimators=200,
    max_depth=3,
    learning_rate=0.05,
    random_state=RANDOM_STATE
)

gb_full.fit(
    training_df[feature_cols],
    training_df["target"]
)


# ============================================================
# GENERATE LATEST PREDICTION
# ============================================================

print(
    "PRICES LAST DATE:",
    prices.index[-1].date()
)

print(
    "FEATURE DF LAST DATE:",
    df.index[-1].date()
)

print(
    "TRAINING DF LAST DATE:",
    training_df.index[-1].date()
)


last = df.iloc[[-1]][
    feature_cols
]

last_s = scaler.transform(
    last
)


p_log = log_full.predict_proba(
    last_s
)[0, 1]

p_rf = rf_full.predict_proba(
    last
)[0, 1]

p_gb = gb_full.predict_proba(
    last
)[0, 1]


p_ens = (
    p_log
    + p_rf
    + p_gb
) / 3


prob_up = float(
    p_ens
)

last_price = float(
    df.iloc[-1]["eurusd"]
)

last_date = df.index[-1].date()


# ============================================================
# PREPARE PREDICTION
# ============================================================

out = pd.DataFrame([{

    "date": str(last_date),

    "price": last_price,

    "prob_up": prob_up,

    "prob_logistic": float(p_log),

    "prob_rf": float(p_rf),

    "prob_gb": float(p_gb),

    "signal": get_signal(prob_up),

    "model": (
        "FOREX_ONLY_ENSEMBLE_COMPLETED_BARS"
    )

}])


# ============================================================
# AUDIT EXISTING PREDICTIONS
# ============================================================

# Evaluate historical predictions before saving
# the latest prediction.

check_previous_predictions(
    prices
)


# ============================================================
# SAVE PREDICTION HISTORY
# ============================================================

if os.path.exists(HISTORY_FILE):

    history = pd.read_csv(
        HISTORY_FILE
    )

    if "date" not in history.columns:

        raise SystemExit(
            "Prediction history missing date column."
        )

    duplicate = (
        history["date"]
        .astype(str)
        == str(last_date)
    ).any()

    if not duplicate:

        history = pd.concat(
            [
                history,
                out
            ],
            ignore_index=True
        )

        save_csv_atomic(
            history,
            HISTORY_FILE
        )

        print(
            "New prediction appended to history."
        )

    else:

        print(
            "Prediction already exists for this date."
        )

else:

    history = out.copy()

    save_csv_atomic(
        history,
        HISTORY_FILE
    )

    print(
        "Prediction history created."
    )


# ============================================================
# SAVE LATEST PREDICTION
# ============================================================

save_csv_atomic(
    out,
    PREDICTIONS_FILE
)

# Preserve existing workflow compatibility.
# today_signal.py will subsequently apply ADX.

save_csv_atomic(
    out,
    TODAY_SIGNAL_FILE
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 65)

print("CANIC FXBOT - PREDICTION COMPLETE")

print("=" * 65)

print(
    f"Reference date: {last_date}"
)

print(
    f"Reference price: {last_price:.5f}"
)

print(
    f"Probability UP: {prob_up * 100:.1f}%"
)

print(
    f"Signal: {get_signal(prob_up)}"
)

print(
    f"Prediction history rows: {len(history)}"
)

print(
    "Audit engine: historical predictions checked"
)

print(
    "Existing audit results preserved"
)

print(
    "Trading history unchanged"
)

print("=" * 65)
