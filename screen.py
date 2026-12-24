"""Abnormal-token screening rules (pure functions, no network).

A token is kept out of the watchlist when any hard rule fires:
- stablecoin / mainstream symbol clone
- zero or missing liquidity
- fake market cap: huge FDV against tiny liquidity and volume
Unknown evidence never counts as a pass; it is reported as a label.
"""

STABLE_OR_MAINSTREAM = {
    "USDT", "USDC", "DAI", "BUSD", "FDUSD", "TUSD", "USDE", "USD1",
    "BTC", "WBTC", "ETH", "WETH", "SOL", "WSOL", "BNB", "WBNB",
    "XRP", "DOGE", "ADA", "TRX", "LINK", "MATIC", "POL",
}

MIN_LIQUIDITY_USD = 1_000
FAKE_MCAP_FDV_USD = 10_000_000
FAKE_MCAP_MAX_LIQ_RATIO = 0.001   # liquidity below 0.1% of FDV
FAKE_MCAP_MAX_VOL_RATIO = 0.001   # 24h volume below 0.1% of FDV


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def screen_pair(pair):
    """Screen one DexScreener pair dict.

    Returns {"verdict": "pass"|"blocked", "reasons": [...], "labels": [...]}.
    """
    reasons, labels = [], []
    base = pair.get("baseToken") or {}
    symbol = str(base.get("symbol") or "").upper()
    if symbol in STABLE_OR_MAINSTREAM:
        reasons.append(f"stable_or_mainstream_clone:{symbol}")

    liquidity = _num((pair.get("liquidity") or {}).get("usd"))
    if liquidity is None:
        labels.append("liquidity_unknown")
        reasons.append("liquidity_unknown")
    elif liquidity < MIN_LIQUIDITY_USD:
        reasons.append(f"liquidity_too_low:{liquidity:.0f}")

    fdv = _num(pair.get("fdv"))
    volume24 = _num((pair.get("volume") or {}).get("h24"))
    if fdv and fdv >= FAKE_MCAP_FDV_USD and liquidity is not None:
        if liquidity / fdv < FAKE_MCAP_MAX_LIQ_RATIO and (
            volume24 is None or volume24 / fdv < FAKE_MCAP_MAX_VOL_RATIO
        ):
            reasons.append("fake_market_cap")

    if volume24 is None:
        labels.append("volume_unknown")

    return {
        "verdict": "blocked" if reasons else "pass",
        "reasons": reasons,
        "labels": labels,
    }
