import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict

from ..models import OHLC_Candle, Instrument

# Utility functions
def _candles_to_df(candles: List[OHLC_Candle]) -> pd.DataFrame:
    """Convert a list of OHLC_Candle ORM objects to a pandas DataFrame sorted by timestamp."""
    data = [{
        "timestamp": c.timestamp,
        "open": float(c.open),
        "high": float(c.high),
        "low": float(c.low),
        "close": float(c.close),
        "volume": float(c.volume) if c.volume is not None else 0,
    } for c in candles]
    df = pd.DataFrame(data)
    df.set_index("timestamp", inplace=True)
    df.sort_index(inplace=True)
    return df

# Detection algorithms
def detect_break_of_structure(df: pd.DataFrame) -> List[Dict]:
    """Detect Break of Structure (BOS).
    Simple rule: a new high (for uptrend) or new low (for downtrend) that breaks the previous swing.
    Returns list of dicts with confidence and evidence.
    """
    events = []
    # Identify swing highs/lows using a rolling window
    window = 5
    high_roll = df["high"].rolling(window=window, center=True).max()
    low_roll = df["low"].rolling(window=window, center=True).min()
    # Uptrend BOS: close exceeds previous swing high
    for idx, row in df.iterrows():
        if row["close"] > high_roll.get(idx, -np.inf):
            events.append({
                "type": "BOS",
                "timestamp": idx.isoformat(),
                "confidence": 0.8,
                "evidence": {"price": row["close"], "reference_high": high_roll.get(idx)}
            })
        # Downtrend BOS
        if row["close"] < low_roll.get(idx, np.inf):
            events.append({
                "type": "BOS",
                "timestamp": idx.isoformat(),
                "confidence": 0.8,
                "evidence": {"price": row["close"], "reference_low": low_roll.get(idx)}
            })
    return events

def detect_change_of_character(df: pd.DataFrame) -> List[Dict]:
    """Detect Change of Character (CHoCH).
    Simple heuristic: a switch from higher highs to lower highs (or vice‑versa) over a short window.
    """
    events = []
    window = 10
    highs = df["high"].rolling(window=window).max()
    lows = df["low"].rolling(window=window).min()
    prev_trend = None
    for idx, row in df.iterrows():
        up = row["high"] > highs.get(idx, row["high"])
        down = row["low"] < lows.get(idx, row["low"])
        current_trend = "up" if up else "down" if down else prev_trend
        if prev_trend and current_trend and current_trend != prev_trend:
            events.append({
                "type": "CHoCH",
                "timestamp": idx.isoformat(),
                "confidence": 0.7,
                "evidence": {"prev_trend": prev_trend, "new_trend": current_trend}
            })
        prev_trend = current_trend
    return events

# Placeholder functions for the remaining patterns (to be expanded later)
def detect_liquidity_sweep(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_equal_highs(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_equal_lows(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_order_blocks(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_fair_value_gaps(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_premium_discount_zones(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_supply_demand_zones(df: pd.DataFrame) -> List[Dict]:
    return []

def detect_structure_shifts(df: pd.DataFrame) -> List[Dict]:
    return []

# Master function
def analyse_market_structure(instrument: Instrument, period: str, start: datetime, end: datetime) -> List[Dict]:
    """Run all detection algorithms on the specified candle window.
    Returns a flat list of event dictionaries.
    """
    # Load candles from DB (SQLAlchemy session will be provided by caller)
    # This function expects a pre‑fetched list of OHLC_Candle objects.
    # Caller should query: session.query(OHLC_Candle).filter_by(instrument_id=instrument.id, period=period).filter(OHLC_Candle.timestamp >= start, OHLC_Candle.timestamp <= end).all()
    # For safety we accept the list as a parameter, but keep the signature simple for now.
    raise NotImplementedError("Candle fetching should be performed in the service layer and passed to this function.")
