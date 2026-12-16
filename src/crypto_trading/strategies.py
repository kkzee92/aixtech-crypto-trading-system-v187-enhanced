"""Multi-factor adaptive strategies per asset class (enhanced v187)."""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

def _rsi(close: pd.Series, period: int = 14) -> float:
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / (loss + 1e-8)
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50.0

def _macd_hist(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> float:
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    hist = macd - signal_line
    return float(hist.iloc[-1]) if not pd.isna(hist.iloc[-1]) else 0.0

def _bb_percent_b(close: pd.Series, period: int = 20, std: float = 2.0) -> float:
    sma = close.rolling(window=period).mean()
    rolling_std = close.rolling(window=period).std()
    upper = sma + std * rolling_std
    lower = sma - std * rolling_std
    if upper.iloc[-1] == lower.iloc[-1]:
        return 0.5
    pb = (close.iloc[-1] - lower.iloc[-1]) / (upper.iloc[-1] - lower.iloc[-1])
    return float(np.clip(pb, 0, 1)) if not pd.isna(pb) else 0.5

def _stochastic(high: pd.Series, low: pd.Series, close: pd.Series, k_period: int = 14) -> float:
    lowest = low.rolling(window=k_period).min()
    highest = high.rolling(window=k_period).max()
    stoch = 100 * (close - lowest) / (highest - lowest + 1e-8)
    return float(stoch.iloc[-1]) if not pd.isna(stoch.iloc[-1]) else 50.0

def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    return float(atr.iloc[-1]) if not pd.isna(atr.iloc[-1]) else 0.0

def _adx_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    """Simplified ADX proxy using directional movement."""
    up = high.diff()
    down = -low.diff()
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    plus_di = 100 * pd.Series(plus_dm).rolling(period).mean() / (atr + 1e-8)
    minus_di = 100 * pd.Series(minus_dm).rolling(period).mean() / (atr + 1e-8)
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-8)
    adx = dx.rolling(period).mean()
    return float(adx.iloc[-1]) if not pd.isna(adx.iloc[-1]) else 20.0

def _cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> float:
    tp = (high + low + close) / 3
    sma = tp.rolling(period).mean()
    mad = tp.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    cci = (tp - sma) / (0.015 * mad + 1e-8)
    return float(cci.iloc[-1]) if not pd.isna(cci.iloc[-1]) else 0.0

def _obv(close: pd.Series, volume: pd.Series) -> float:
    direction = np.sign(close.diff()).fillna(0)
    obv = (direction * volume).cumsum()
    return float(obv.iloc[-1]) if not pd.isna(obv.iloc[-1]) else 0.0

def _volume_delta_proxy(volume: pd.Series, close: pd.Series) -> float:
    vol_change = volume.pct_change().iloc[-1] if len(volume) > 1 else 0.0
    price_change = close.pct_change().iloc[-1] if len(close) > 1 else 0.0
    return float(vol_change * np.sign(price_change)) if not pd.isna(vol_change) else 0.0

def _multi_horizon_trend(close: pd.Series) -> float:
    if len(close) < 50:
        return 0.0
    t5 = (close.iloc[-1] - close.iloc[-5]) / close.iloc[-5]
    t20 = (close.iloc[-1] - close.iloc[-20]) / close.iloc[-20]
    t50 = (close.iloc[-1] - close.iloc[-50]) / close.iloc[-50]
    return float(np.tanh((t5 * 0.5 + t20 * 0.3 + t50 * 0.2) * 10))

def _regime(close: pd.Series, atr_val: float) -> str:
    returns = close.pct_change().dropna()
    vol = returns.std() * np.sqrt(24) if len(returns) > 5 else 0.02
    trend = (close.iloc[-1] - close.iloc[-20]) / close.iloc[-20] if len(close) > 20 else 0.0
    if atr_val > close.iloc[-1] * 0.03 or vol > 0.04:
        return "high_vol"
    if abs(trend) > 0.05 and vol < 0.03:
        return "trending"
    if abs(trend) > 0.03:
        return "volatile_trending"
    return "ranging"

def _anomaly_zscore(close: pd.Series, volume: pd.Series) -> float:
    if len(close) < 20:
        return 0.0
    ret_z = (close.pct_change().iloc[-1] - close.pct_change().rolling(20).mean().iloc[-1]) / (close.pct_change().rolling(20).std().iloc[-1] + 1e-8)
    vol_z = (volume.iloc[-1] - volume.rolling(20).mean().iloc[-1]) / (volume.rolling(20).std().iloc[-1] + 1e-8)
    return float(max(abs(ret_z), abs(vol_z))) if not pd.isna(ret_z) else 0.0

ASSET_WEIGHTS = {
    "major": {"trend": 0.32, "momentum": 0.22, "mean_rev": 0.15, "volume": 0.16, "vol": 0.15},
    "mid_alt": {"trend": 0.28, "momentum": 0.28, "mean_rev": 0.15, "volume": 0.16, "vol": 0.13},
    "defi": {"trend": 0.24, "momentum": 0.32, "mean_rev": 0.15, "volume": 0.16, "vol": 0.13},
    "high_vol": {"trend": 0.18, "momentum": 0.38, "mean_rev": 0.10, "volume": 0.22, "vol": 0.12},
    "meme": {"trend": 0.14, "momentum": 0.42, "mean_rev": 0.10, "volume": 0.22, "vol": 0.12},
    "perp": {"trend": 0.38, "momentum": 0.22, "mean_rev": 0.10, "volume": 0.16, "vol": 0.14},
    "stable": {"trend": 0.10, "momentum": 0.10, "mean_rev": 0.48, "volume": 0.16, "vol": 0.16},
    "layer1": {"trend": 0.33, "momentum": 0.23, "mean_rev": 0.15, "volume": 0.16, "vol": 0.13},
    "layer2": {"trend": 0.28, "momentum": 0.28, "mean_rev": 0.15, "volume": 0.16, "vol": 0.13},
    "yield": {"trend": 0.14, "momentum": 0.14, "mean_rev": 0.38, "volume": 0.16, "vol": 0.18},
    "options_proxy": {"trend": 0.23, "momentum": 0.28, "mean_rev": 0.20, "volume": 0.16, "vol": 0.13},
    "small_alt": {"trend": 0.18, "momentum": 0.33, "mean_rev": 0.15, "volume": 0.22, "vol": 0.12},
    "large_alt": {"trend": 0.28, "momentum": 0.28, "mean_rev": 0.15, "volume": 0.16, "vol": 0.13},
}

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    """Generate a single latest signal based on multi-factor score (demo style)."""
    if len(df) < 50:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]

    rsi = _rsi(close)
    macd_h = _macd_hist(close)
    bb_b = _bb_percent_b(close)
    stoch = _stochastic(high, low, close)
    atr_val = _atr(high, low, close)
    adx = _adx_proxy(high, low, close)
    cci = _cci(high, low, close)
    obv_val = _obv(close, volume)
    vol_delta = _volume_delta_proxy(volume, close)
    mh_trend = _multi_horizon_trend(close)
    regime = _regime(close, atr_val)
    anomaly = _anomaly_zscore(close, volume)

    weights = ASSET_WEIGHTS.get(asset_class, ASSET_WEIGHTS["major"])

    # Normalized contributions [-1, 1]
    mom_score = np.tanh((rsi - 50) / 20) * 0.4 + np.tanh(macd_h / (close.iloc[-1] * 0.01 + 1e-8)) * 0.3 + np.tanh(cci / 100) * 0.3
    mean_rev_score = np.tanh((0.5 - bb_b) * 2) * 0.5 + np.tanh((50 - stoch) / 25) * 0.3 + np.tanh(-cci / 150) * 0.2
    trend_score = mh_trend * 0.7 + np.tanh((adx - 25) / 15) * 0.3
    vol_score = np.tanh(vol_delta * 5) * 0.6 + np.tanh(obv_val / (volume.mean() * 10 + 1e-8)) * 0.4
    vol_regime = -0.35 if regime == "high_vol" else 0.1

    composite = (
        weights["trend"] * trend_score +
        weights["momentum"] * mom_score +
        weights["mean_rev"] * mean_rev_score +
        weights["volume"] * vol_score +
        weights["vol"] * vol_regime
    )

    # Adaptive threshold
    thresh = 0.22 if regime in ("trending", "volatile_trending") else 0.32
    if asset_class in ("high_vol", "meme"):
        thresh *= 0.75
    if adx > 30:
        thresh *= 0.9  # stronger trend lowers threshold

    # Anomaly dampening
    if abs(bb_b - 0.5) > 0.45 or rsi > 85 or rsi < 15 or atr_val > close.iloc[-1] * 0.05 or anomaly > 2.5:
        composite *= 0.35

    signal = "hold"
    if composite > thresh:
        signal = "buy"
    elif composite < -thresh:
        signal = "sell"

    reason = f"regime={regime}, rsi={rsi:.1f}, bb%B={bb_b:.2f}, adx={adx:.1f}, cci={cci:.1f}, anomaly={anomaly:.2f}, score={composite:.3f}"

    return [{
        "timestamp": str(df["timestamp"].iloc[-1]),
        "asset_class": asset_class,
        "signal": signal,
        "score": round(composite, 4),
        "regime": regime,
        "components": {
            "rsi": round(rsi, 2),
            "macd_hist": round(macd_h, 6),
            "bb_percent_b": round(bb_b, 3),
            "stochastic": round(stoch, 2),
            "atr": round(atr_val, 4),
            "adx_proxy": round(adx, 2),
            "cci": round(cci, 2),
            "obv": round(obv_val, 2),
            "volume_delta": round(vol_delta, 4),
            "multi_horizon_trend": round(mh_trend, 4),
            "anomaly_z": round(anomaly, 2),
        },
        "reason": reason,
        "version": "187-enhanced"
    }]
