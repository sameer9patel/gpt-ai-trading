import sys
import os
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Add parent directory
sys.path.insert(0, str(Path(__file__).parent))

from trading_holidays import is_trading_holiday, is_market_open_day, get_holiday_calendar_list
import app
from fastapi.testclient import TestClient

IST = timezone(timedelta(hours=5, minutes=30))
now_ist = datetime.now(IST)

print("=" * 60)
print(f"VERIFICATION: NSE/BSE TRADING HOLIDAY LOCKDOWN SYSTEM")
print(f"Current System Time: {now_ist.strftime('%Y-%m-%d %H:%M:%S %A IST')}")
print("=" * 60)

# 1. Test is_trading_holiday
is_hol, hol_name, meta = is_trading_holiday(now_ist)
print(f"[TEST 1] is_trading_holiday():")
print(f"  - is_holiday: {is_hol}")
print(f"  - holiday_name: {hol_name}")
print(f"  - metadata: {meta}")
assert is_hol is True, "Failed: 2026-11-24 must be detected as a Trading Holiday!"
assert "Guru Nanak" in hol_name, f"Failed: Holiday name mismatch ({hol_name})"
print("  => PASSED [OK]\n")

# 2. Test is_market_open_day
is_open, open_desc = is_market_open_day(now_ist)
print(f"[TEST 2] is_market_open_day():")
print(f"  - is_open: {is_open}")
print(f"  - description: {open_desc}")
assert is_open is False, "Failed: Today must NOT be an open market day!"
print("  => PASSED [OK]\n")

# 3. Test check_market_hours_status in app.py
mkt_status = app.check_market_hours_status()
print(f"[TEST 3] app.check_market_hours_status():")
print(f"  - active: {mkt_status.get('active')}")
print(f"  - in_trading_hours: {mkt_status.get('in_trading_hours')}")
print(f"  - is_holiday: {mkt_status.get('is_holiday')}")
print(f"  - holiday_name: {mkt_status.get('holiday_name')}")
print(f"  - reason: {mkt_status.get('reason')}")
assert mkt_status.get('is_holiday') is True
assert mkt_status.get('active') is False
assert mkt_status.get('in_trading_hours') is False
print("  => PASSED [OK]\n")

# 4. Test FastAPI client endpoints
client = TestClient(app.app)

# 4a. GET /api/market/holidays
resp_hol = client.get("/api/market/holidays?year=2026")
print(f"[TEST 4a] GET /api/market/holidays?year=2026:")
print(f"  - status_code: {resp_hol.status_code}")
hol_json = resp_hol.json()
print(f"  - is_trading_holiday_today: {hol_json.get('is_trading_holiday_today')}")
print(f"  - today_holiday_name: {hol_json.get('today_holiday_name')}")
print(f"  - holidays_count: {hol_json.get('holidays_count')}")
assert resp_hol.status_code == 200
assert hol_json.get('is_trading_holiday_today') is True
print("  => PASSED [OK]\n")

# 4b. GET /api/status
resp_status = client.get("/api/status")
print(f"[TEST 4b] GET /api/status:")
print(f"  - status_code: {resp_status.status_code}")
status_json = resp_status.json()
print(f"  - market_hours.is_holiday: {status_json.get('market_hours', {}).get('is_holiday')}")
print(f"  - market_hours.holiday_name: {status_json.get('market_hours', {}).get('holiday_name')}")
assert status_json.get('market_hours', {}).get('is_holiday') is True
print("  => PASSED [OK]\n")

# 4c. POST /api/paper/order (Attempt to trade on holiday - MUST BE BLOCKED!)
resp_order = client.post("/api/paper/order", json={
    "symbol": "RELIANCE",
    "action": "BUY",
    "qty": 10,
    "price": 2500.0
})
print(f"[TEST 4c] POST /api/paper/order on Trading Holiday:")
print(f"  - status_code: {resp_order.status_code}")
print(f"  - detail: {resp_order.json().get('detail')}")
assert resp_order.status_code == 400
assert "Trading Prohibited Today" in resp_order.json().get('detail', '')
print("  => PASSED [OK] (Trade correctly rejected on holiday)\n")

# 5. Test Arbitrage Sentinel Bot Window Check
from arbitrage_scanner import is_arbitrage_trading_window, run_arbitrage_sentinel_bot
in_arb_win, arb_reason, arb_details = is_arbitrage_trading_window()
print(f"[TEST 5] is_arbitrage_trading_window():")
print(f"  - in_window: {in_arb_win}")
print(f"  - reason: {arb_reason}")
print(f"  - is_holiday: {arb_details.get('is_holiday')}")
print(f"  - holiday_name: {arb_details.get('holiday_name')}")
assert in_arb_win is False
assert arb_details.get('is_holiday') is True
bot_run = run_arbitrage_sentinel_bot()
print(f"  - bot_run status: {bot_run.get('status')}")
print("  => PASSED [OK]\n")

print("=" * 60)
print("ALL 5 TRADING HOLIDAY LOCKDOWN TESTS PASSED PERFECTLY!")
print("=" * 60)
