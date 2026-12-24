#!/usr/bin/env python3
"""token-screen: collect newly listed DEX pairs and screen out abnormal tokens.

Uses only public, key-free endpoints (DexScreener). No trading, no wallets.
"""
import argparse
import json
import sys
import time
import urllib.request

__version__ = "0.3.0"

PROFILES_URL = "https://api.dexscreener.com/token-profiles/latest/v1"
PAIRS_URL = "https://api.dexscreener.com/latest/dex/tokens/{address}"


def fetch_json(url, timeout=20, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "token-screen/0.3",
                              "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # transient network / truncated body
            last = exc
            time.sleep(1 + attempt)
    raise last


def collect(limit=30):
    """Return latest token profiles from DexScreener."""
    data = fetch_json(PROFILES_URL)
    return data[:limit] if isinstance(data, list) else []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--out", default="-", help="output JSON path, - for stdout")
    args = ap.parse_args(argv)
    rows = collect(args.limit)
    text = json.dumps(rows, ensure_ascii=False, indent=2)
    if args.out == "-":
        print(text)
    else:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
