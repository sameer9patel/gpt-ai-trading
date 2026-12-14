import json
from pathlib import Path

root = Path('AI_Trading_Agent_Localhost_v1')
paper_path = root / 'paper_state.json'
journal_path = root / 'data' / 'journal_trades.json'

paper = json.loads(paper_path.read_text(encoding='utf-8')) if paper_path.exists() else {}
journal = json.loads(journal_path.read_text(encoding='utf-8')) if journal_path.exists() else []

# Strategy Metadata Definitions
STRATEGY_DEFS = {
    'RAGHAV_NIFTY_OPTIONS': {
        'id': 'RAGHAV_NIFTY_OPTIONS',
        'name': 'CA Raghav — Nifty Heavyweight & VIX-Adaptive Options',
        'engine': 'Systematic Options Selling (Spreads & Strangles)',
        'capital_allocated': 2000000.0,
        'status': 'ACTIVE (AUTO-PILOT ON)',
        'status_color': '#34d399',
        'icon': '🎯'
    },
    'NSE_BSE_ARBITRAGE': {
        'id': 'NSE_BSE_ARBITRAGE',
        'name': 'NSE — BSE Quantitative Dual-Exchange Arbitrage',
        'engine': 'Market-Neutral Equity Arbitrage',
        'capital_allocated': 1000000.0,
        'status': 'ACTIVE (SENTINEL BOT ON)',
        'status_color': '#38bdf8',
        'icon': '⚡'
    },
    'AI_OPTION_FLOW': {
        'id': 'AI_OPTION_FLOW',
        'name': 'AI Option Scalper & Institutional Flow Engine',
        'engine': 'Intraday Options Buying (Momentum & Gamma)',
        'capital_allocated': 500000.0,
        'status': 'ACTIVE (AUTO-RUN)',
        'status_color': '#a855f7',
        'icon': '🔥'
    },
    'AI_TIME_MACHINE': {
        'id': 'AI_TIME_MACHINE',
        'name': 'AI Time Machine — Index Futures Trend Engine',
        'engine': 'Multi-Timeframe Futures Momentum',
        'capital_allocated': 1000000.0,
        'status': 'ACTIVE',
        'status_color': '#f59e0b',
        'icon': '⏳'
    },
    'OPPORTUNITY_FINDER': {
        'id': 'OPPORTUNITY_FINDER',
        'name': 'Long-Term AI Opportunity Finder & Swing Scanner',
        'engine': 'Fundamental & Technical Swing Setups',
        'capital_allocated': 500000.0,
        'status': 'ACTIVE (SCANNING)',
        'status_color': '#10b981',
        'icon': '🔭'
    },
    'CORE_MOMENTUM': {
        'id': 'CORE_MOMENTUM',
        'name': 'Core Equity Momentum & Breakout Strategy',
        'engine': 'Systematic Trend-Following',
        'capital_allocated': 500000.0,
        'status': 'READY',
        'status_color': '#94a3b8',
        'icon': '📈'
    }
}

def classify_strategy(item):
    strat = str(item.get('strategy', '')).upper()
    notes = str(item.get('notes', ''))
    sym = str(item.get('symbol', ''))
    item_id = str(item.get('id', ''))
    
    if strat == 'RAGHAV_NIFTY_OPTIONS' or 'Raghav' in notes:
        return 'RAGHAV_NIFTY_OPTIONS'
    elif 'ARB-' in item_id or strat == 'NSE_BSE_ARBITRAGE' or '(BSE)' in sym or '(NSE)' in sym:
        return 'NSE_BSE_ARBITRAGE'
    elif strat == 'AI_TIME_MACHINE' or 'Time Machine' in notes or ('NIFTY' in sym and 'FUT' in sym and strat == 'AI_TIME_MACHINE'):
        return 'AI_TIME_MACHINE'
    elif 'OPPORTUNITY' in strat or 'Opportunity' in notes:
        return 'OPPORTUNITY_FINDER'
    elif 'BANKNIFTY' in sym or ('NIFTY' in sym and ('CE' in sym or 'PE' in sym) and 'Raghav' not in notes and float(item.get('entry_price', 0)) > 5.0):
        return 'AI_OPTION_FLOW'
    elif ('CE' in sym or 'PE' in sym) and float(item.get('entry_price', 0)) <= 2.0 and item.get('qty', 0) >= 260:
        return 'RAGHAV_NIFTY_OPTIONS'
    elif 'CE' in sym or 'PE' in sym or 'Option' in notes:
        return 'AI_OPTION_FLOW'
    else:
        return 'CORE_MOMENTUM'

report = {}
for sid, sinfo in STRATEGY_DEFS.items():
    report[sid] = {
        'id': sid,
        'name': sinfo['name'],
        'engine': sinfo['engine'],
        'status': sinfo['status'],
        'status_color': sinfo['status_color'],
        'icon': sinfo['icon'],
        'capital_allocated': sinfo['capital_allocated'],
        'fund_utilized': 0.0,
        'open_positions_count': 0,
        'open_positions': [],
        'unrealized_mtm': 0.0,
        'closed_trades_count': 0,
        'winning_trades': 0,
        'losing_trades': 0,
        'gross_profit': 0.0,
        'gross_loss': 0.0,
        'charges': {
            'brokerage': 0.0,
            'stt': 0.0,
            'exchange_charges': 0.0,
            'gst': 0.0,
            'stamp_duty': 0.0,
            'sebi_charges': 0.0,
            'total': 0.0
        },
        'realized_net_pnl': 0.0,
        'total_net_pnl': 0.0,
        'win_rate_pct': 0.0,
        'profit_factor': 0.0,
        'fund_utilization_pct': 0.0
    }

for p in paper.get('positions', []):
    sid = classify_strategy(p)
    r = report[sid]
    r['open_positions_count'] += 1
    fund = p.get('fund_utilized')
    if fund is None or fund == 0.0:
        fund = float(p.get('entry_price', 0.0)) * float(p.get('qty', 1))
    r['fund_utilized'] += fund
    
    curr_px = float(p.get('current_price', p.get('entry_price', 0.0)))
    entry_px = float(p.get('entry_price', 0.0))
    qty = float(p.get('qty', 1))
    if p.get('action') == 'SELL':
        pnl = (entry_px - curr_px) * qty
    else:
        pnl = (curr_px - entry_px) * qty
    r['unrealized_mtm'] += pnl
    r['open_positions'].append({
        'symbol': p.get('symbol'),
        'action': p.get('action'),
        'qty': qty,
        'entry_price': entry_px,
        'current_price': curr_px,
        'fund_utilized': fund,
        'mtm': pnl
    })

for j in journal:
    sid = classify_strategy(j)
    r = report[sid]
    r['closed_trades_count'] += 1
    gp = float(j.get('gross_pnl', 0.0))
    np = float(j.get('net_pnl', 0.0))
    
    if gp > 0:
        r['gross_profit'] += gp
        r['winning_trades'] += 1
    elif gp < 0:
        r['gross_loss'] += abs(gp)
        r['losing_trades'] += 1
    else:
        if np >= 0:
            r['winning_trades'] += 1
        else:
            r['losing_trades'] += 1
            
    # Charges breakdown
    ch_dict = j.get('charges', {})
    if isinstance(ch_dict, dict):
        r['charges']['brokerage'] += float(ch_dict.get('brokerage', 0.0))
        r['charges']['stt'] += float(ch_dict.get('stt', 0.0))
        r['charges']['exchange_charges'] += float(ch_dict.get('exchange_charges', 0.0))
        r['charges']['gst'] += float(ch_dict.get('gst', 0.0))
        r['charges']['stamp_duty'] += float(ch_dict.get('stamp_duty', 0.0))
        r['charges']['sebi_charges'] += float(ch_dict.get('sebi_charges', 0.0))
        
    tot_ch = float(j.get('total_charges', 0.0))
    if tot_ch == 0.0 and isinstance(ch_dict, dict):
        tot_ch = sum(float(v) for v in ch_dict.values())
    r['charges']['total'] += tot_ch
    r['realized_net_pnl'] += np

# Calculate ratios and round
total_portfolio_cap = sum(r['capital_allocated'] for r in report.values())
total_utilized = sum(r['fund_utilized'] for r in report.values())
total_unrealized = sum(r['unrealized_mtm'] for r in report.values())
total_gross_profit = sum(r['gross_profit'] for r in report.values())
total_gross_loss = sum(r['gross_loss'] for r in report.values())
total_charges = sum(r['charges']['total'] for r in report.values())
total_realized_net = sum(r['realized_net_pnl'] for r in report.values())
total_wins = sum(r['winning_trades'] for r in report.values())
total_closed = sum(r['closed_trades_count'] for r in report.values())

for sid, r in report.items():
    if r['capital_allocated'] > 0:
        r['fund_utilization_pct'] = round((r['fund_utilized'] / r['capital_allocated']) * 100, 2)
    if r['closed_trades_count'] > 0:
        r['win_rate_pct'] = round((r['winning_trades'] / r['closed_trades_count']) * 100, 2)
    if r['gross_loss'] > 0:
        r['profit_factor'] = round(r['gross_profit'] / r['gross_loss'], 2)
    elif r['gross_profit'] > 0:
        r['profit_factor'] = 99.99
    r['total_net_pnl'] = round(r['unrealized_mtm'] + r['realized_net_pnl'], 2)
    r['fund_utilized'] = round(r['fund_utilized'], 2)
    r['unrealized_mtm'] = round(r['unrealized_mtm'], 2)
    r['gross_profit'] = round(r['gross_profit'], 2)
    r['gross_loss'] = round(r['gross_loss'], 2)
    r['charges']['total'] = round(r['charges']['total'], 2)
    r['realized_net_pnl'] = round(r['realized_net_pnl'], 2)

summary = {
    'total_portfolio_capital': round(total_portfolio_cap, 2),
    'total_fund_utilized': round(total_utilized, 2),
    'total_unrealized_mtm': round(total_unrealized, 2),
    'total_realized_gross_profit': round(total_gross_profit, 2),
    'total_realized_gross_loss': round(total_gross_loss, 2),
    'total_statutory_charges': round(total_charges, 2),
    'total_net_pnl': round(total_unrealized + total_realized_net, 2),
    'overall_win_rate_pct': round((total_wins / total_closed * 100), 2) if total_closed > 0 else 0.0,
    'overall_profit_factor': round(total_gross_profit / total_gross_loss, 2) if total_gross_loss > 0 else 99.99,
    'active_strategies_count': len([r for r in report.values() if r['open_positions_count'] > 0 or r['closed_trades_count'] > 0])
}

output = {
    'summary': summary,
    'strategies': list(report.values())
}

print(json.dumps(output, indent=2))
