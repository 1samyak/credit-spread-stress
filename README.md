# Credit spread stress audit

Under a simultaneous rate rise and wider credit spread, portfolio P&L is not necessarily the sum of the two stand-alone moves. Full repricing exposes that difference. Use this tool to isolate rate, spread and interaction effects per instrument and across a synthetic portfolio.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python credit_spread_stress.py example.json
```

The two holdings in `example.json` have a base total value of about 280.58658. With rates +100 bp and spreads +150 bp, the portfolio changes as follows (currency units, rounded):

| Component | P&L |
|---|---:|
| Rate only | -6.25285 |
| Spread only | -9.32421 |
| Interaction | +0.21802 |
| Combined | -15.35904 |

The combined return is about -5.4739%.

## Conventions and limits

Each explicit fixed cash flow is discounted at the sum of a flat annual continuous rate and spread and scaled by positive quantity. The interaction residual reconciles base, rate-only, spread-only and combined price changes. Shocks are in basis points (1 bp = 0.0001); values must use one currency. This is deterministic repricing, not a model of default probability, recovery, liquidity, callable structures or curve-shape movements. It does not forecast returns.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
