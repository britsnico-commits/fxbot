# check.py - Computes real verdict, no hardcoded PASS
import pandas as pd
import os

def check():
    if not os.path.exists("results/predictions.csv"):
        print("No predictions.csv yet")
        return
    pred = pd.read_csv("results/predictions.csv")
    if len(pred) == 0:
        print("Empty predictions")
        return
    row = pred.iloc[-1]
    prob = float(row.get("prob_up", 0))
    if prob <= 1: prob *= 100
    print(f"Last prediction: {row.get('date')} prob_up={prob:.1f}% signal={row.get('signal')} model={row.get('model')}")
    # Compute verdict from real data, not hardcoded string
    if 45 <= prob <= 55:
        print("Verdict: HOLD - No edge (45-55%)")
    elif prob > 55:
        print(f"Verdict: BUY edge {prob-50:.1f}% above random")
    else:
        print(f"Verdict: SELL edge {50-prob:.1f}% below random")
    
    # Check for stale results
    if "BTC" in str(row.get("model","")).upper() or os.path.exists("results/feature_importance.csv"):
        print("WARNING: Stale BTC-era results still in repo - delete results/")

if __name__ == "__main__":
    check()

# ============================================================
# TRADE 6 - HISTORICAL SETTLEMENT PRICE VERIFICATION
# ============================================================

def verify_trade_6():

    import yfinance as yf
    import pandas as pd

    print("\n=== TRADE 6 SETTLEMENT VERIFICATION ===")

    expected_price = 1.07055

    try:
        data = yf.download(
            "EURUSD=X",
            start="2026-12-16",
            end="2026-12-17",
            interval="15m",
            auto_adjust=True,
            progress=False,
            threads=False
        )

        if data is None or data.empty:
            print("No historical data returned.")
            return

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        data.index = pd.to_datetime(data.index, utc=True)

        # Yahoo timestamps 15-minute bars at their start.
        # The 12:00 candle closes at approximately 12:15.

        target_start = pd.Timestamp(
            "2026-12-16 12:00:00",
            tz="UTC"
        )

        print("\nNearby Yahoo candles:")

        nearby = data.loc[
            "2026-12-16 11:45:00+00:00":
            "2026-12-16 12:30:00+00:00"
        ]

        print(nearby.to_string())

        if target_start not in data.index:
            print("\n12:00 UTC candle not found.")
            return

        actual_price = float(
            data.loc[target_start, "Close"]
        )

        difference = abs(actual_price - expected_price)

        print("\n=== VERIFICATION RESULT ===")
        print(f"Candle start: {target_start}")
        print("Expected candle end: 12:15 UTC")
        print(f"Yahoo close: {actual_price:.5f}")
        print(f"FXBOT recorded: {expected_price:.5f}")
        print(f"Difference: {difference:.8f}")

        if round(actual_price, 5) == expected_price:
            print("RESULT: MATCH")
        else:
            print("RESULT: MISMATCH - REVIEW REQUIRED")

    except Exception as e:
        print(f"Verification error: {e}")


if __name__ == "__main__":
    verify_trade_6()
