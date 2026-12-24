import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screen import screen_pair  # noqa: E402


def pair(symbol="ABC", liq=50_000, fdv=500_000, vol=20_000):
    return {
        "baseToken": {"symbol": symbol},
        "liquidity": {"usd": liq},
        "fdv": fdv,
        "volume": {"h24": vol},
    }


def test_normal_passes():
    assert screen_pair(pair())["verdict"] == "pass"


def test_stable_clone_blocked():
    r = screen_pair(pair(symbol="USDT"))
    assert r["verdict"] == "blocked"
    assert any("stable_or_mainstream" in x for x in r["reasons"])


def test_zero_liquidity_blocked():
    assert screen_pair(pair(liq=0))["verdict"] == "blocked"


def test_unknown_liquidity_blocked_not_passed():
    p = pair()
    p["liquidity"] = {}
    r = screen_pair(p)
    assert r["verdict"] == "blocked"
    assert "liquidity_unknown" in r["labels"]


def test_fake_market_cap_blocked():
    r = screen_pair(pair(liq=2_000, fdv=900_000_000, vol=500))
    assert r["verdict"] == "blocked"
    assert "fake_market_cap" in r["reasons"]
