# AIxTech Crypto Trading System v187-Enhanced

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class (incl. refined RSI, MACD histogram, Bollinger %B, Stochastic, ATR, ADX proxy, CCI, OBV, volume delta, multi-horizon trend 5/20/50, improved regime detection and anomaly dampening with z-score), advanced anomaly detection, and strengthened zero-trust cyber and data security architecture. Research and educational purposes only. Builds on v186 and prior + agent harness patterns from zeekiankok92.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Further enhancements over v186:

- Added ADX proxy, CCI, OBV (On-Balance Volume), multi-horizon trend (5/20/50 bars)
- Enhanced anomaly detection with z-score on volume and returns
- Refined asset-class specific weighting and adaptive thresholds
- Strengthened zero-trust security: expanded secret redaction patterns (additional exchanges, wallets, AI providers), improved AuditLog with sequence and Merkle integrity, circuit breaker half-open, OHLC validation
- Support for expanded asset classes
- Synthetic data mode by default for CI and safe development (optional funding proxy for perps)

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class layer2
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
