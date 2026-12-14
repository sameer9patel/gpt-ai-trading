"""
CA Raghav Heavyweight Confluence & VIX-Adaptive Nifty Options Strategy
Inspired by Big Bull Series Ep-95

Core Pillars:
1. India VIX Regime Filter (15m timeframe): Determines strike distance and sizing.
2. Heavyweight Basket Synchronicity: Monitors Nifty 50 top movers (HDFC Bank, Reliance, L&T).
   - If heavyweights diverge: Market is range-bound -> Execute Short Strangle / Iron Condor.
   - If heavyweights align unidirectionally: Market is trending -> Execute Directional Credit Spread.
3. Delta-Adaptive Strike Selection: 0.10 - 0.20 Delta strikes.
4. Active Leg Rebalancing: Roll untested side when tested side delta doubles; hard risk stop at 1% capital.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from datetime import datetime, time

@dataclass
class MarketSnapshot:
    nifty_spot: float
    india_vix: float
    hdfc_bank_trend: str     # "BULLISH", "BEARISH", "SIDEWAYS"
    reliance_trend: str      # "BULLISH", "BEARISH", "SIDEWAYS"
    lt_trend: str            # "BULLISH", "BEARISH", "SIDEWAYS"
    nifty_ema_trend: str     # "ABOVE_EMA", "BELOW_EMA", "CONSOLIDATING"
    current_time: time

class RaghavNiftyOptionsEngine:
    def __init__(self, total_capital: float = 2000000.0): # Default 20 Lakhs base
        self.total_capital = total_capital
        self.max_daily_risk_pct = 1.0  # Max 1% portfolio risk per day (₹20,000)
        self.target_monthly_pct = 3.5  # 3.5% monthly (~42% annualized)

    def analyze_vix_regime(self, vix: float) -> Dict[str, Any]:
        """Pillar 1: India VIX Regime Analysis"""
        if vix < 12.0:
            return {
                "regime": "ULTRA_LOW_VOL",
                "recommended_delta": 0.20,
                "distance_pct": 0.8,
                "strategy_bias": "CLOSE_STRANGLE",
                "sizing_pct": 80.0
            }
        elif 12.0 <= vix <= 15.0:
            return {
                "regime": "NORMAL_VOL_SWEET_SPOT",
                "recommended_delta": 0.15,
                "distance_pct": 1.2,
                "strategy_bias": "STANDARD_STRANGLE_CONDOR",
                "sizing_pct": 100.0
            }
        elif 15.0 < vix <= 19.0:
            return {
                "regime": "ELEVATED_VOL",
                "recommended_delta": 0.10,
                "distance_pct": 1.8,
                "strategy_bias": "WIDE_IRON_CONDOR_DEFINED_RISK",
                "sizing_pct": 60.0
            }
        else:
            return {
                "regime": "EXTREME_VOL_EVENT_DAY",
                "recommended_delta": 0.05,
                "distance_pct": 2.5,
                "strategy_bias": "SIT_OUT_OR_MINIMAL_HEDGED",
                "sizing_pct": 25.0
            }

    def evaluate_heavyweight_confluence(self, snapshot: MarketSnapshot) -> Dict[str, Any]:
        """Pillar 2: Synchronized Basket Correlation (HDFCBANK + RELIANCE + LT)"""
        trends = [snapshot.hdfc_bank_trend, snapshot.reliance_trend, snapshot.lt_trend]
        bullish_count = trends.count("BULLISH")
        bearish_count = trends.count("BEARISH")
        
        if bullish_count == 3:
            alignment = "STRONG_BULLISH_TREND"
            recommended_play = "BULL_PUT_SPREAD"  # Sell OTM Puts, Buy deep OTM hedge
        elif bearish_count == 3:
            alignment = "STRONG_BEARISH_TREND"
            recommended_play = "BEAR_CALL_SPREAD"  # Sell OTM Calls, Buy deep OTM hedge
        elif bullish_count >= 2 and snapshot.nifty_ema_trend == "ABOVE_EMA":
            alignment = "MODERATE_BULLISH_BIAS"
            recommended_play = "SKEWED_PUT_STRANGLE"
        elif bearish_count >= 2 and snapshot.nifty_ema_trend == "BELOW_EMA":
            alignment = "MODERATE_BEARISH_BIAS"
            recommended_play = "SKEWED_CALL_STRANGLE"
        else:
            # Divergence among heavyweights = Range-Bound Market
            alignment = "CHOPPY_SIDEWAYS_DIVERGENCE"
            recommended_play = "DELTA_NEUTRAL_STRANGLE"

        return {
            "alignment": alignment,
            "bullish_components": bullish_count,
            "bearish_components": bearish_count,
            "recommended_play": recommended_play
        }

    def generate_trade_setup(self, snapshot: MarketSnapshot) -> Dict[str, Any]:
        """Combines VIX and Heavyweight signals to output strike selections and risk params."""
        # 1. Check entry window (Avoid initial 15-minute wild volatility)
        entry_allowed = time(9, 30) <= snapshot.current_time <= time(14, 30)
        if not entry_allowed:
            return {
                "status": "WAITING_FOR_MARKET_WINDOW",
                "reason": "Trades only initiated between 09:30 AM and 02:30 PM after opening range settles."
            }

        vix_info = self.analyze_vix_regime(snapshot.india_vix)
        confluence = self.evaluate_heavyweight_confluence(snapshot)
        
        spot = snapshot.nifty_spot
        dist_pct = vix_info["distance_pct"]
        
        # Strike calculations rounded to nearest 50 strike
        call_strike = round((spot * (1 + dist_pct / 100)) / 50) * 50
        put_strike = round((spot * (1 - dist_pct / 100)) / 50) * 50

        # Allocation calculation
        alloc_capital = (self.total_capital * (vix_info["sizing_pct"] / 100.0))
        max_daily_loss = self.total_capital * (self.max_daily_risk_pct / 100.0)

        return {
            "status": "VALID_SETUP_FOUND",
            "strategy": confluence["recommended_play"],
            "vix_regime": vix_info["regime"],
            "heavyweight_state": confluence["alignment"],
            "nifty_spot": spot,
            "recommended_strikes": {
                "sell_call_strike": call_strike,
                "sell_put_strike": put_strike,
                "call_cushion_pts": call_strike - spot,
                "put_cushion_pts": spot - put_strike
            },
            "capital_management": {
                "deployed_capital": alloc_capital,
                "capital_reserve": self.total_capital - alloc_capital,
                "max_risk_stop_inr": max_daily_loss,
                "daily_profit_target_inr": max_daily_loss * 0.7  # ~0.7% daily gain target
            },
            "adjustment_rule": (
                "If either Call or Put premium doubles (100% expansion), roll the untested leg "
                "closer towards ATM to collect additional delta buffer. "
                "If Spot breaches 200 EMA with 3/3 heavyweight alignment, exit the challenged wing immediately."
            )
        }

if __name__ == "__main__":
    engine = RaghavNiftyOptionsEngine(total_capital=2000000) # ₹20 Lakh
    
    # Test Scenario: Nifty at 24,000, VIX at 12.8, Sideways Heavyweights
    sample_snapshot = MarketSnapshot(
        nifty_spot=24150.0,
        india_vix=12.8,
        hdfc_bank_trend="BULLISH",
        reliance_trend="BEARISH",
        lt_trend="SIDEWAYS",
        nifty_ema_trend="CONSOLIDATING",
        current_time=time(9, 45)
    )
    
    plan = engine.generate_trade_setup(sample_snapshot)
    import json
    print(json.dumps(plan, indent=2))
