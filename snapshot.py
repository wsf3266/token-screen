#!/usr/bin/env python3
"""Daily snapshot: collect latest profiles, screen their best pair, summarise.

Writes data/latest.json with pass/blocked counts by reason. Public data only.
"""
import datetime
import json
import time
from collections import Counter
from pathlib import Path

from screen import screen_pair
from token_screen import PAIRS_URL, collect, fetch_json

OUT = Path(__file__).parent / "data" / "latest.json"


def best_pair(address):
    try:
        data = fetch_json(PAIRS_URL.format(address=address))
    except Exception:
        return None
    pairs = data.get("pairs") or []
    if not pairs:
        return None
    return max(pairs, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)


def main(limit=20):
    profiles = collect(limit)
    rows, reasons = [], Counter()
    for prof in profiles:
        address = prof.get("tokenAddress")
        if not address:
            continue
        pair = best_pair(address)
        time.sleep(0.3)  # stay well under public rate limits
        if pair is None:
            result = {"verdict": "blocked", "reasons": ["no_pair"], "labels": []}
            symbol = None
        else:
            result = screen_pair(pair)
            symbol = (pair.get("baseToken") or {}).get("symbol")
        reasons.update(result["reasons"])
        rows.append({
            "chain": prof.get("chainId"),
            "address": address,
            "symbol": symbol,
            "verdict": result["verdict"],
            "reasons": result["reasons"],
        })
    summary = {
        "date": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "total": len(rows),
        "passed": sum(1 for r in rows if r["verdict"] == "pass"),
        "blocked": sum(1 for r in rows if r["verdict"] == "blocked"),
        "block_reasons": dict(reasons),
        "tokens": rows,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(json.dumps({k: summary[k] for k in
                      ("date", "total", "passed", "blocked", "block_reasons")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
