import httpx
import csv
import json
import datetime
from pathlib import Path
from collections import defaultdict

CACHE_FILE = Path(__file__).parent / "dhan_expiries_cache.json"

STOCK_LIST = [
    {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy"},
    {"symbol": "HDFCBANK", "name": "HDFC Bank", "sector": "Banking"},
    {"symbol": "ICICIBANK", "name": "ICICI Bank", "sector": "Banking"},
    {"symbol": "INFY", "name": "Infosys Ltd", "sector": "IT"},
    {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "IT"},
    {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking"},
    {"symbol": "TATASTEEL", "name": "Tata Steel", "sector": "Metals"},
    {"symbol": "BHARTIARTL", "name": "Bharti Airtel", "sector": "Telecom"},
    {"symbol": "LT", "name": "Larsen & Toubro", "sector": "Infrastructure"},
    {"symbol": "ITC", "name": "ITC Ltd", "sector": "FMCG"},
    {"symbol": "BAJFINANCE", "name": "Bajaj Finance", "sector": "Financial Services"},
    {"symbol": "KOTAKBANK", "name": "Kotak Mahindra Bank", "sector": "Banking"},
    {"symbol": "MARUTI", "name": "Maruti Suzuki", "sector": "Automobile"},
    {"symbol": "AXISBANK", "name": "Axis Bank", "sector": "Banking"}
]

def sync_dhan_scrip_master():
    url = 'https://images.dhan.co/api-data/api-scrip-master.csv'
    print('Downloading Dhan Master CSV...')
    expiries = defaultdict(set)
    lots = {}
    
    target_indices = ['NIFTY', 'BANKNIFTY', 'FINNIFTY', 'MIDCPNIFTY', 'SENSEX', 'BANKEX']
    stock_syms = {s["symbol"] for s in STOCK_LIST}
    
    index_lots_by_exp = defaultdict(dict)
    stock_lots_by_exp = defaultdict(dict)
    stock_expiries = defaultdict(set)
    stock_strikes = defaultdict(set)
    
    with httpx.Client(timeout=90) as client:
        with client.stream('GET', url) as response:
            reader = csv.DictReader(response.iter_lines())
            for row in reader:
                inst = row.get('SEM_INSTRUMENT_NAME', '').strip()
                custom = row.get('SEM_CUSTOM_SYMBOL', '').strip()
                trading = row.get('SEM_TRADING_SYMBOL', '').strip()
                lot = row.get('SEM_LOT_UNITS', '').strip()
                exp = row.get('SEM_EXPIRY_DATE', '')[:10]
                
                if inst == 'OPTIDX':
                    for idx in target_indices:
                        if custom.startswith(idx + ' '):
                            if exp and exp != '0001-01-01':
                                expiries[idx].add(exp)
                                if lot:
                                    try:
                                        index_lots_by_exp[idx][exp] = int(float(lot))
                                    except:
                                        pass
                            break
                            
                elif inst == 'OPTSTK':
                    for sym in stock_syms:
                        if trading.startswith(sym + '-') or custom.startswith(sym + ' '):
                            if exp and exp != '0001-01-01':
                                stock_expiries[sym].add(exp)
                                if lot:
                                    try:
                                        stock_lots_by_exp[sym][exp] = int(float(lot))
                                    except:
                                        pass
                            strike = row.get('SEM_STRIKE_PRICE', '').strip()
                            if strike:
                                try:
                                    stock_strikes[sym].add(float(strike))
                                except:
                                    pass
                            break

    payload = {
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "indices": {},
        "stocks": {}
    }
    
    today_str = datetime.date.today().isoformat()
    for idx in target_indices:
        dates = sorted(list(expiries.get(idx, [])))
        # Pick lot size from the nearest active/upcoming expiry
        active_dates = [d for d in dates if d >= today_str]
        chosen_date = active_dates[0] if active_dates else (dates[0] if dates else None)
        active_lot = index_lots_by_exp[idx].get(chosen_date, 0) if chosen_date else 0
        if not active_lot and dates:
            active_lot = index_lots_by_exp[idx].get(dates[0], 0)
        payload["indices"][idx] = {
            "lot_size": active_lot,
            "expiries": dates
        }

    for s in STOCK_LIST:
        sym = s["symbol"]
        dates = sorted(list(stock_expiries.get(sym, [])))
        active_dates = [d for d in dates if d >= today_str]
        chosen_date = active_dates[0] if active_dates else (dates[0] if dates else None)
        active_lot = stock_lots_by_exp[sym].get(chosen_date, 500) if chosen_date else 500
        if not active_lot and dates:
            active_lot = stock_lots_by_exp[sym].get(dates[0], 500)
        # compute min strike step
        strikes = sorted(list(stock_strikes.get(sym, [])))
        diffs = [round(strikes[i+1] - strikes[i], 2) for i in range(len(strikes)-1)] if len(strikes) > 1 else [10]
        step = min(diffs) if diffs else 10
        payload["stocks"][sym] = {
            "name": s["name"],
            "sector": s["sector"],
            "lot_size": active_lot,
            "strike_step": step,
            "expiries": dates
        }

    CACHE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved {CACHE_FILE} with data for {len(payload['indices'])} indices and {len(payload['stocks'])} stocks.")
    return payload

if __name__ == "__main__":
    data = sync_dhan_scrip_master()
    print("Done. Indices:", list(data["indices"].keys()))
    print("Stocks:", list(data["stocks"].keys()))
