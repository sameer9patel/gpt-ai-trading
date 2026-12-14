# AI Trading Agent — Local Dashboard v1

This is a local, responsive dashboard shell for Windows. It does **not** place orders and does **not** contain live prices. Market tiles show "Awaiting feed" until a licensed broker/data API is integrated.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP to a normal folder, e.g. `C:\AI-Trading-Agent`.
3. Double-click `run_windows.bat`.
4. Open `http://127.0.0.1:8000` in your browser.

## Current version
- Responsive dashboard layout
- FastAPI backend
- Status and market API endpoints
- Demo placeholders for NIFTY 50, BANKNIFTY and SENSEX
- No live trading or order placement

## Next integration steps
1. Choose a broker/data provider and obtain API access.
2. Connect authenticated market quotes and historical candles.
3. Add news sources and timestamp/source tracking.
4. Implement deterministic risk checks and paper-trading ledger.
5. Only after extensive testing, consider broker order execution with explicit user confirmation and hard risk limits.

Keep API keys in environment variables. Never paste keys into frontend JavaScript or commit them to source control.
