# ohlcv-resampler

Aggregate timestamped OHLCV observations to session-anchored intraday candles.

## Quick start

Python 3.10+; no third-party dependencies.

```bash
python tool.py example.json
python -m unittest discover -v
```

This repository includes a complete synthetic input fixture, so neither a broker
account nor market data access is needed. Decimal results are JSON strings to
retain their precision; counts and flags are ordinary JSON numbers/booleans.
The command exits 2 on malformed input. Import `analyze(payload)` to use it in
your own scripts.

## Input and interpretation

Pass positive integer `minutes`; each session has a symbol and explicit timezone-aware start/end. Sessions must be nonoverlapping and use half-open intervals [start, end). Bar rows have symbol, timestamp (assumed opening timestamp), valid positive OHLC values and nonnegative volume. Input rows are sorted; repeated symbol/timestamp is rejected. Buckets are anchored to the **session opening**, not midnight. Final bucket end is clipped to session close. UTC output. Out-of-session bars are returned as findings and excluded.

This does not fetch an exchange calendar, fill missing candles, assume complete source coverage, or apply corporate-action adjustments. Input observations must fit the target interval, e.g. 1-minute bars into a 5-minute bucket; ensure the bar durations do not straddle session or bucket boundaries.

## Example output highlights

Two buckets; first O=100 H=105 L=99 C=104 V=30; final bucket is shortened to session close.

All data is synthetic. This is an engineering/diagnostic utility rather than
a trading recommendation, execution system, or a promise of results. Check
your source data, timestamps, units, and fee assumptions before relying on it.

## License

MIT.
