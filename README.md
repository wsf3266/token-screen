# token-screen

Collect newly listed DEX token profiles from public, key-free endpoints and
screen out abnormal tokens before they reach a watchlist.

- No API keys, no wallets, no trading. Read-only public data only.
- Python 3.10+, standard library only.

## Usage

```bash
python3 token_screen.py --limit 30
python3 token_screen.py --limit 30 --out data/latest.json
```

## Roadmap

- v0.1: collector for latest token profiles
- v0.2: abnormal-token screening (stable/mainstream clones, zero liquidity,
  fake market cap)
- v0.3: daily snapshot automation

## Daily snapshot

```bash
python3 snapshot.py   # writes data/latest.json
```

A GitHub Actions workflow (`.github/workflows/daily.yml`) runs this every
day and commits the refreshed snapshot.
