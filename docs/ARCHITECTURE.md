# Architecture Overview - v187 Enhanced

## High-Level Design
Modular, paper-only cryptocurrency trading information system emphasizing:

1. **Data Layer**: Synthetic OHLCV generation (default) or future real market data via CCXT (public endpoints). Asset-class aware volatility and characteristics. Optional funding rate proxy for perpetual futures.
2. **Strategy Layer**: Multi-factor adaptive signal generation with per-asset-class weighting, regime detection, and technical indicators (RSI, MACD histogram, Bollinger %B, Stochastic, ATR, ADX proxy, CCI, OBV, volume delta, multi-horizon trend 5/20/50).
3. **Security Layer**: Zero-trust utilities - secret redaction (exchanges, clouds, wallets, tokens, AI keys, hardware seeds, L2s, etc.), HMAC-signed Merkle audit logs with integrity verification, sequence checks, key rotation stub, rate limiting, circuit breakers with half-open, input validation (OHLC sanity + extreme jump checks), anomaly z-score integration.
4. **CLI / Orchestration**: Simple command-line interface for demo runs, integrating all layers with audit trails and validation.

## Asset Classes Supported
- major, mid_alt, small_alt, large_alt, defi, stable, high_vol, perp, yield, options_proxy, meme, layer1, layer2

## Security Principles
- No live order execution or withdrawal scopes
- Secrets only via environment (never hardcoded)
- Comprehensive redaction of API keys, tokens, private keys, addresses, JWTs, cloud credentials, Discord bots, Azure, Telegram, GCP, Solana, additional exchanges, wallets, hardware seed references, AI keys, L2 chain keys, etc.
- Audit every significant action with chain of hashes, HMACs, and sequence integrity
- Circuit breakers and rate limits to prevent abuse in research settings
- Synthetic data for safe CI and agent development (inspired by AI coding-agent harness patterns from zeekiankok92)
- OHLC input validation for data integrity

## Extensibility
- Add new indicators in strategies.py
- Plug in real data collectors
- Expand anomaly detection and regime models
- Integrate notifications or backtesting frameworks

## References
Builds upon prior versions (v186 and earlier) and modular patterns from AI agent harness examples.
