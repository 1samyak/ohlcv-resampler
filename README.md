# OHLCV Resampler

Intraday aggregation often goes wrong at the edges of a trading session. A candle aligned to midnight can disagree with one aligned to a 9:15 open, and the last period may be shorter than five minutes. This resampler anchors its buckets at the supplied session opening and clips the final bucket at the close.

```sh
python tool.py example.json
```

The included synthetic session opens at 09:15 IST and closes at 09:23 IST. Five-minute aggregation produces:

| Interval (UTC) | Open | High | Low | Close | Volume | Input observations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 03:45–03:50 | 100 | 105 | 99 | 104 | 30 | 2 |
| 03:50–03:53 | 104 | 105 | 103 | 103 | 7 | 1 |

No bars are invented to cover missing timestamps.

## Session and bar inputs

Choose a positive integer `minutes`, then provide the symbol with its explicit timezone-aware session start/end. Sessions for the same symbol cannot overlap and follow [start, end). Each input bar contains symbol, timezone-aware opening timestamp, positive open/high/low/close and nonnegative volume. The code sorts observations, rejects duplicate symbol/timestamp pairs and invalid OHLC relationships, and includes out-of-session timestamps in a separate result field instead of aggregating them.

Only supply source bars that fit within the destination buckets. A bar starting in one bucket but ending in the next cannot be split correctly from a single OHLCV observation. The tool does not infer exchange holidays, repair gaps, or adjust for corporate actions.

Use Python 3.10 or newer, with no dependencies. Import `analyze(payload)` for library use; command output is JSON (Decimal numbers are strings, times UTC). Input errors return 2; a completed aggregation returns 0 even if out-of-session evidence exists.

## Tests

```sh
python -m unittest discover -v
```

[MIT license](LICENSE).
