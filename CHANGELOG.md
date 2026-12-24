# Changelog

## v0.3.0
- Daily snapshot (`snapshot.py`): screen latest profiles, summarise
  pass/blocked counts by reason into `data/latest.json`
- GitHub Actions workflow runs the snapshot daily and commits the result
- Fetch retries with backoff for transient network errors

## v0.2.0
- Abnormal-token screening rules: stable/mainstream clones, zero or unknown
  liquidity, fake market cap
- Unit tests for every rule

## v0.1.0
- Collector for latest DEX token profiles (public, key-free endpoint)
