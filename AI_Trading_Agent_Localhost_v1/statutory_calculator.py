"""
Profit & Statutory Cost Calculator Module for Indian Financial Markets (NSE / BSE).
Accurately computes:
  - Brokerage (Dhan / Discount Broker benchmark: Flat ₹20 or 0.03%)
  - STT / CTT (Securities Transaction Tax as per current Indian Finance Act & SEBI guidelines)
  - Exchange Turnover Charges (NSE / BSE official rates for Equity, Options, Futures)
  - SEBI Turnover Fees (₹10 / Crore)
  - Stamp Duty (Indian Stamp Act rates on Buy turnover)
  - GST (18% on Brokerage + Exchange + SEBI fees)
  - Gross PnL, Total Statutory Deductions, Net Realized Profit, Break-Even Price & Ticks
"""

from typing import Dict, Any, Optional

# Official Indian Market Statutory Fee Rates
FEES_CONFIG = {
    "EQUITY_INTRADAY": {
        "brokerage_per_order_max": 20.0,
        "brokerage_pct": 0.0003,       # 0.03% or ₹20 whichever is lower
        "stt_sell_pct": 0.00025,       # 0.025% on sell side only
        "stt_buy_pct": 0.0,
        "exchange_nse_pct": 0.0000297, # 0.00297%
        "exchange_bse_pct": 0.0000375, # 0.00375%
        "sebi_turnover_pct": 0.000001, # ₹10 per crore (0.0001%)
        "stamp_duty_buy_pct": 0.00003, # 0.003% on buy side
        "gst_pct": 0.18                # 18% on (Brokerage + Exchange + SEBI)
    },
    "EQUITY_DELIVERY": {
        "brokerage_per_order_max": 0.0, # Dhan zero brokerage on equity delivery
        "brokerage_pct": 0.0,
        "stt_sell_pct": 0.001,         # 0.1% on sell side
        "stt_buy_pct": 0.001,          # 0.1% on buy side
        "exchange_nse_pct": 0.0000297,
        "exchange_bse_pct": 0.0000375,
        "sebi_turnover_pct": 0.000001,
        "stamp_duty_buy_pct": 0.00015, # 0.015% on buy side
        "gst_pct": 0.18
    },
    "OPTIONS": {
        "brokerage_per_order_max": 20.0, # Flat ₹20 per order
        "brokerage_pct": 0.0,            # Flat ₹20
        "stt_sell_pct": 0.001,           # 0.1% on Option Premium sell side
        "stt_buy_pct": 0.0,
        "exchange_nse_pct": 0.0003503,   # 0.03503% on Option Premium turnover
        "exchange_bse_pct": 0.0003250,   # 0.0325% on Option Premium turnover
        "sebi_turnover_pct": 0.000001,   # ₹10 per crore
        "stamp_duty_buy_pct": 0.00003,   # 0.003% on buy side option premium
        "gst_pct": 0.18
    },
    "FUTURES": {
        "brokerage_per_order_max": 20.0, # Flat ₹20 per order or 0.03%
        "brokerage_pct": 0.0003,
        "stt_sell_pct": 0.0002,          # 0.02% on sell side futures turnover
        "stt_buy_pct": 0.0,
        "exchange_nse_pct": 0.0000173,   # 0.00173% on turnover
        "exchange_bse_pct": 0.0000175,
        "sebi_turnover_pct": 0.000001,
        "stamp_duty_buy_pct": 0.00002,   # 0.002% on buy side
        "gst_pct": 0.18
    }
}

def detect_instrument_type(symbol: str, is_option: Optional[bool] = None) -> str:
    """Classifies instrument as OPTION, FUTURES, or EQUITY."""
    if is_option is True:
        return "OPTIONS"
    s = (symbol or "").upper().strip()
    if any(tag in s for tag in [" CE", " PE", " CALL", " PUT", " OPTION", "-CE", "-PE"]) or ("(" in s and "CE" in s) or ("(" in s and "PE" in s):
        return "OPTIONS"
    if " FUT" in s or s.endswith("FUT") or "-FUT" in s:
        return "FUTURES"
    return "EQUITY_INTRADAY"

def calculate_statutory_charges(
    symbol: str,
    action: str,
    entry_price: float,
    exit_price: float,
    qty: int,
    instrument_type: Optional[str] = None,
    trade_type: str = "INTRADAY",
    exchange: str = "NSE"
) -> Dict[str, Any]:
    """
    Computes precise Indian statutory taxes, exchange fees, brokerage, and net profit.
    action: 'BUY' (Long) or 'SELL' (Short) at entry.
    """
    if instrument_type is None:
        instrument_type = detect_instrument_type(symbol)
    
    cat = instrument_type.upper()
    if cat not in FEES_CONFIG:
        cat = "EQUITY_DELIVERY" if trade_type.upper() == "DELIVERY" else "EQUITY_INTRADAY"
        
    cfg = FEES_CONFIG[cat]
    exch = exchange.upper()
    
    qty = max(1, abs(int(qty)))
    entry_p = max(0.01, float(entry_price))
    exit_p = max(0.01, float(exit_price))
    
    is_long = (action.upper() == "BUY")
    
    # Identify buy vs sell price
    if is_long:
        buy_p, sell_p = entry_p, exit_p
    else:
        sell_p, buy_p = entry_p, exit_p
        
    buy_turnover = round(buy_p * qty, 2)
    sell_turnover = round(sell_p * qty, 2)
    total_turnover = round(buy_turnover + sell_turnover, 2)
    
    # 1. Brokerage calculation
    if cat == "OPTIONS":
        # Flat ₹20 per executed order leg
        brokerage_entry = 20.0
        brokerage_exit = 20.0
    elif cat == "EQUITY_DELIVERY":
        brokerage_entry = 0.0
        brokerage_exit = 0.0
    else:
        brokerage_entry = min(cfg["brokerage_per_order_max"], round(buy_turnover * cfg["brokerage_pct"], 2)) if is_long else min(cfg["brokerage_per_order_max"], round(sell_turnover * cfg["brokerage_pct"], 2))
        brokerage_exit = min(cfg["brokerage_per_order_max"], round(sell_turnover * cfg["brokerage_pct"], 2)) if is_long else min(cfg["brokerage_per_order_max"], round(buy_turnover * cfg["brokerage_pct"], 2))
    
    total_brokerage = round(brokerage_entry + brokerage_exit, 2)
    
    # 2. STT (Securities Transaction Tax)
    stt_sell = round(sell_turnover * cfg["stt_sell_pct"], 2)
    stt_buy = round(buy_turnover * cfg["stt_buy_pct"], 2)
    total_stt = round(stt_sell + stt_buy, 2)
    
    # 3. Exchange Turnover Charges
    fee_rate = cfg["exchange_bse_pct"] if exch == "BSE" else cfg["exchange_nse_pct"]
    exchange_charges = round(total_turnover * fee_rate, 2)
    
    # 4. SEBI Turnover Charges (₹10 / Crore)
    sebi_charges = round(total_turnover * cfg["sebi_turnover_pct"], 2)
    
    # 5. Stamp Duty (Buy side only)
    stamp_duty = round(buy_turnover * cfg["stamp_duty_buy_pct"], 2)
    
    # 6. GST (18% on Brokerage + Exchange charges + SEBI charges)
    gst = round((total_brokerage + exchange_charges + sebi_charges) * cfg["gst_pct"], 2)
    
    # Total Statutory & Execution Friction
    total_charges = round(total_brokerage + total_stt + exchange_charges + sebi_charges + stamp_duty + gst, 2)
    
    # PnL Computations
    if is_long:
        gross_pnl = round((exit_p - entry_p) * qty, 2)
    else:
        gross_pnl = round((entry_p - exit_p) * qty, 2)
        
    capital_deployed = buy_turnover if is_long else sell_turnover
    gross_pnl_pct = round((gross_pnl / capital_deployed) * 100, 2) if capital_deployed > 0 else 0.0
    
    net_pnl = round(gross_pnl - total_charges, 2)
    net_pnl_pct = round((net_pnl / capital_deployed) * 100, 2) if capital_deployed > 0 else 0.0
    
    # Break-Even Price Calculation
    # At break-even, Net PnL = 0 -> Gross PnL = Total Charges -> Price move = Total Charges / Qty
    points_to_break_even = round(total_charges / qty, 2)
    if is_long:
        break_even_price = round(entry_p + points_to_break_even, 2)
    else:
        break_even_price = round(max(0.01, entry_p - points_to_break_even), 2)
        
    return {
        "symbol": symbol,
        "instrument_type": cat,
        "trade_type": trade_type,
        "exchange": exch,
        "action": action.upper(),
        "qty": qty,
        "entry_price": entry_p,
        "exit_price": exit_p,
        "capital_deployed": capital_deployed,
        "turnover": {
            "buy_turnover": buy_turnover,
            "sell_turnover": sell_turnover,
            "total_turnover": total_turnover
        },
        "gross_pnl": gross_pnl,
        "gross_pnl_pct": gross_pnl_pct,
        "breakdown": {
            "brokerage": total_brokerage,
            "stt": total_stt,
            "exchange_charges": exchange_charges,
            "sebi_charges": sebi_charges,
            "stamp_duty": stamp_duty,
            "gst": gst
        },
        "total_charges": total_charges,
        "net_pnl": net_pnl,
        "net_pnl_pct": net_pnl_pct,
        "status": "WIN" if net_pnl >= 0 else "LOSS",
        "break_even_price": break_even_price,
        "points_to_break_even": points_to_break_even,
        "charges_pct_of_capital": round((total_charges / capital_deployed) * 100, 3) if capital_deployed > 0 else 0.0
    }

def calculate_position_live_charges(pos: Dict[str, Any], live_price: float, exchange: str = "NSE") -> Dict[str, Any]:
    """
    Computes real-time estimated round-trip statutory costs for an active open position.
    Simulates what happens if the position were squared off at live_price right now.
    """
    sym = pos.get("symbol", "")
    action = pos.get("action", "BUY")
    entry_p = float(pos.get("entry_price", live_price))
    qty = int(pos.get("qty", 1))
    is_opt = bool(pos.get("is_option", False))
    inst_type = "OPTIONS" if is_opt else detect_instrument_type(sym)
    
    return calculate_statutory_charges(
        symbol=sym,
        action=action,
        entry_price=entry_p,
        exit_price=live_price,
        qty=qty,
        instrument_type=inst_type,
        exchange=exchange
    )

if __name__ == "__main__":
    # Quick sanity test
    test_opt = calculate_statutory_charges("NIFTY 25500 CE", "BUY", 120.0, 145.0, 75, "OPTIONS")
    print("Option Trade Test:")
    print("  Gross PnL:", test_opt["gross_pnl"])
    print("  Total Charges:", test_opt["total_charges"])
    print("  Net PnL:", test_opt["net_pnl"])
    print("  Break Even:", test_opt["break_even_price"])
    print("  Charges Breakdown:", test_opt["breakdown"])
    
    test_eq = calculate_statutory_charges("RELIANCE", "BUY", 1360.0, 1375.0, 100, "EQUITY_INTRADAY")
    print("\nEquity Intraday Test:")
    print("  Gross PnL:", test_eq["gross_pnl"])
    print("  Total Charges:", test_eq["total_charges"])
    print("  Net PnL:", test_eq["net_pnl"])
    print("  Break Even:", test_eq["break_even_price"])
    print("  Charges Breakdown:", test_eq["breakdown"])
