"""
Institutional-Grade Smart Trade Notification & Alert Management System
Centralized Notification Engine for AI Research Desk Trading Application.
Handles:
  - Real-time Trade Entry & Exit Alerts
  - Order Status Lifecycle & Broker Events
  - AI Intelligence & Research Alerts
  - System Errors & Broker Connection Status
  - In-App Toast & Audio Alert Dispatch
  - Persistent SQLite Storage & Idempotency Controls
"""

import json
import sqlite3
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable

IST = timezone(timedelta(hours=5, minutes=30))
DATA_DIR = Path(__file__).parent / "data"
DB_PATH = DATA_DIR / "notifications.db"

# Centralized WebSocket Broadcaster Callback
_broadcaster_callback: Optional[Callable[[Dict[str, Any]], Any]] = None

def register_notification_broadcaster(cb: Callable[[Dict[str, Any]], Any]):
    """Registers the WebSocket broadcast function from app.py"""
    global _broadcaster_callback
    _broadcaster_callback = cb

def init_notification_db():
    """Initializes SQLite database and creates notification tables if not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id TEXT PRIMARY KEY,
                event_id TEXT UNIQUE,
                category TEXT NOT NULL,       -- TRADE, AI_INTELLIGENCE, SYSTEM
                priority TEXT NOT NULL,       -- CRITICAL, HIGH, MEDIUM, LOW
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                instrument TEXT,
                contract TEXT,
                action TEXT,                  -- BUY, SELL, EXIT
                entry_price REAL,
                exit_price REAL,
                quantity INTEGER,
                gross_pnl REAL,
                charges REAL,
                net_pnl REAL,
                exit_reason TEXT,
                holding_duration TEXT,
                stop_loss REAL,
                target_price REAL,
                ai_confidence REAL,
                strategy_name TEXT,
                timestamp TEXT NOT NULL,
                is_read INTEGER DEFAULT 0,
                sound_effect TEXT,            -- ENTRY, TARGET, STOP_LOSS, REJECTED, SYSTEM
                metadata_json TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_notif_cat ON notifications(category)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_notif_prio ON notifications(priority)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_notif_read ON notifications(is_read)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_notif_time ON notifications(timestamp DESC)")

        # Notification Settings table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notification_settings (
                id INTEGER PRIMARY KEY,
                desktop_enabled INTEGER DEFAULT 1,
                sound_enabled INTEGER DEFAULT 1,
                volume REAL DEFAULT 0.75,
                trade_alerts INTEGER DEFAULT 1,
                ai_alerts INTEGER DEFAULT 1,
                system_alerts INTEGER DEFAULT 1,
                quiet_hours_enabled INTEGER DEFAULT 0,
                quiet_hours_start TEXT DEFAULT '23:00',
                quiet_hours_end TEXT DEFAULT '08:00',
                updated_at TEXT
            )
        """)

        # Insert default settings if empty
        cur = conn.execute("SELECT COUNT(*) FROM notification_settings")
        if cur.fetchone()[0] == 0:
            conn.execute("""
                INSERT INTO notification_settings (
                    id, desktop_enabled, sound_enabled, volume, 
                    trade_alerts, ai_alerts, system_alerts, 
                    quiet_hours_enabled, quiet_hours_start, quiet_hours_end, updated_at
                ) VALUES (1, 1, 1, 0.75, 1, 1, 1, 0, '23:00', '08:00', datetime('now'))
            """)
        conn.commit()

        # Ensure notifications_enabled column exists (migration)
        try:
            conn.execute("ALTER TABLE notification_settings ADD COLUMN notifications_enabled INTEGER DEFAULT 1")
            conn.commit()
        except Exception:
            pass

init_notification_db()

# =========================================================================
# CORE NOTIFICATION ENGINE
# =========================================================================

class NotificationEngine:
    """Manages creation, query, persistence, and broadcasting of trading alerts."""

    @staticmethod
    def create_notification(
        category: str,
        priority: str,
        title: str,
        message: str,
        event_id: Optional[str] = None,
        instrument: Optional[str] = None,
        contract: Optional[str] = None,
        action: Optional[str] = None,
        entry_price: Optional[float] = None,
        exit_price: Optional[float] = None,
        quantity: Optional[int] = None,
        gross_pnl: Optional[float] = None,
        charges: Optional[float] = None,
        net_pnl: Optional[float] = None,
        exit_reason: Optional[str] = None,
        holding_duration: Optional[str] = None,
        stop_loss: Optional[float] = None,
        target_price: Optional[float] = None,
        ai_confidence: Optional[float] = None,
        strategy_name: Optional[str] = None,
        sound_effect: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Creates and persists a notification with strict idempotency check.
        Broadcasts immediately to all WebSocket clients.
        """
        now_dt = datetime.now(IST)
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
        notif_id = f"NOTIF-{int(time.time() * 1000)}-{category[:3]}"
        ev_id = event_id or f"EV-{notif_id}"

        # Assign default sound effects if not provided
        if not sound_effect:
            if "NEW TRADE" in title or action == "BUY":
                sound_effect = "ENTRY"
            elif "TARGET" in title:
                sound_effect = "TARGET"
            elif "STOP LOSS" in title or priority == "CRITICAL":
                sound_effect = "STOP_LOSS" if "STOP LOSS" in title else "REJECTED"
            elif category == "SYSTEM":
                sound_effect = "SYSTEM"
            else:
                sound_effect = "ENTRY"

        notif_payload = {
            "id": notif_id,
            "event_id": ev_id,
            "category": category,
            "priority": priority,
            "title": title,
            "message": message,
            "instrument": instrument or "",
            "contract": contract or instrument or "",
            "action": action or "",
            "entry_price": entry_price,
            "exit_price": exit_price,
            "quantity": quantity,
            "gross_pnl": gross_pnl,
            "charges": charges,
            "net_pnl": net_pnl,
            "exit_reason": exit_reason or "",
            "holding_duration": holding_duration or "",
            "stop_loss": stop_loss,
            "target_price": target_price,
            "ai_confidence": ai_confidence,
            "strategy_name": strategy_name or "AI Research Desk Model",
            "timestamp": now_str,
            "is_read": 0,
            "sound_effect": sound_effect,
            "metadata": metadata or {}
        }

        try:
            with sqlite3.connect(DB_PATH) as conn:
                # Idempotency check: Ignore duplicate event IDs
                cur = conn.execute("SELECT id FROM notifications WHERE event_id = ?", (ev_id,))
                if cur.fetchone():
                    return None  # Duplicate event prevented

                conn.execute("""
                    INSERT INTO notifications (
                        id, event_id, category, priority, title, message,
                        instrument, contract, action, entry_price, exit_price,
                        quantity, gross_pnl, charges, net_pnl, exit_reason,
                        holding_duration, stop_loss, target_price, ai_confidence,
                        strategy_name, timestamp, is_read, sound_effect, metadata_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    notif_id, ev_id, category, priority, title, message,
                    instrument, contract, action, entry_price, exit_price,
                    quantity, gross_pnl, charges, net_pnl, exit_reason,
                    holding_duration, stop_loss, target_price, ai_confidence,
                    strategy_name, now_str, 0, sound_effect, json.dumps(metadata or {})
                ))
                conn.commit()
        except Exception as e:
            print(f"Error persisting notification: {e}")
            return None

        # Real-time WebSocket Broadcast
        if _broadcaster_callback:
            try:
                _broadcaster_callback({
                    "type": "trade_notification",
                    "data": notif_payload
                })
            except Exception as e:
                print(f"WebSocket broadcast error: {e}")

        return notif_payload

    # ---------------------------------------------------------------------
    # HIGH-LEVEL NOTIFICATION CREATORS
    # ---------------------------------------------------------------------

    @classmethod
    def notify_trade_entry(
        cls,
        instrument: str,
        contract: str,
        action: str,
        entry_price: float,
        quantity: int,
        stop_loss: Optional[float] = None,
        target_price: Optional[float] = None,
        ai_confidence: Optional[float] = 85.0,
        strategy_name: Optional[str] = "AI Option Flow",
        reason: Optional[str] = "High probability setup identified by AI engine",
        order_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Generates a verified NEW TRADE EXECUTED notification."""
        title = "NEW TRADE EXECUTED"
        ev_id = f"ENTRY-{order_id}" if order_id else f"ENTRY-{contract}-{action}-{int(time.time())}"
        
        msg = f"{action} {quantity}x {contract} executed @ ₹{entry_price:,.2f}. SL: ₹{stop_loss or 0:,.2f} | Target: ₹{target_price or 0:,.2f} ({strategy_name})"

        return cls.create_notification(
            category="TRADE",
            priority="HIGH",
            title=title,
            message=msg,
            event_id=ev_id,
            instrument=instrument,
            contract=contract,
            action=action,
            entry_price=entry_price,
            quantity=quantity,
            stop_loss=stop_loss,
            target_price=target_price,
            ai_confidence=ai_confidence,
            strategy_name=strategy_name,
            sound_effect="ENTRY",
            metadata={"reason": reason, "order_id": order_id}
        )

    @classmethod
    def notify_trade_exit(
        cls,
        instrument: str,
        contract: str,
        action: str,
        entry_price: float,
        exit_price: float,
        quantity: int,
        gross_pnl: float,
        charges: float,
        net_pnl: float,
        exit_reason: str,
        holding_duration: Optional[str] = "Intraday",
        order_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Generates TARGET ACHIEVED, STOP LOSS HIT, or POSITION EXITED alert."""
        reason_upper = exit_reason.upper()
        if "TARGET" in reason_upper:
            title = "TARGET ACHIEVED"
            prio = "HIGH"
            snd = "TARGET"
        elif "STOP LOSS" in reason_upper or "SL" in reason_upper:
            title = "STOP LOSS HIT"
            prio = "CRITICAL"
            snd = "STOP_LOSS"
        elif "PARTIAL" in reason_upper:
            title = "PARTIAL PROFIT BOOKED"
            prio = "MEDIUM"
            snd = "TARGET"
        else:
            title = "POSITION EXITED"
            prio = "HIGH" if net_pnl >= 0 else "MEDIUM"
            snd = "TARGET" if net_pnl >= 0 else "STOP_LOSS"

        ev_id = f"EXIT-{order_id}" if order_id else f"EXIT-{contract}-{exit_reason[:8]}-{int(time.time())}"
        sign = "+" if net_pnl >= 0 else ""
        msg = f"{contract} Exited @ ₹{exit_price:,.2f} ({exit_reason}). Net P&L: {sign}₹{net_pnl:,.2f} (Gross: {sign}₹{gross_pnl:,.2f}, Charges: ₹{charges:,.2f})"

        return cls.create_notification(
            category="TRADE",
            priority=prio,
            title=title,
            message=msg,
            event_id=ev_id,
            instrument=instrument,
            contract=contract,
            action="EXIT",
            entry_price=entry_price,
            exit_price=exit_price,
            quantity=quantity,
            gross_pnl=gross_pnl,
            charges=charges,
            net_pnl=net_pnl,
            exit_reason=exit_reason,
            holding_duration=holding_duration,
            sound_effect=snd,
            metadata={"order_id": order_id}
        )

    @classmethod
    def notify_order_status(
        cls,
        status: str,
        instrument: str,
        contract: str,
        action: str,
        quantity: int,
        price: Optional[float] = None,
        reason: Optional[str] = None,
        order_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Tracks Broker Order Lifecycle (REJECTED, CANCELLED, FILLED, SUBMITTED)."""
        status_upper = status.upper()
        if status_upper in ["REJECTED", "FAILED"]:
            title = "ORDER REJECTED"
            prio = "CRITICAL"
            snd = "REJECTED"
            msg = f"Order {action} {quantity}x {contract} was REJECTED by broker. Reason: {reason or 'Margin / Validation check failed'}"
        elif status_upper == "CANCELLED":
            title = "ORDER CANCELLED"
            prio = "MEDIUM"
            snd = "SYSTEM"
            msg = f"Order {action} {quantity}x {contract} was cancelled. {reason or ''}"
        elif status_upper in ["FILLED", "COMPLETE"]:
            title = "ORDER FULLY FILLED"
            prio = "HIGH"
            snd = "ENTRY"
            msg = f"Broker Confirmed: {action} {quantity}x {contract} FILLED @ ₹{price or 0:,.2f}"
        else:
            title = f"ORDER {status_upper}"
            prio = "LOW"
            snd = "SYSTEM"
            msg = f"Order {order_id or ''} ({action} {contract}) status updated to {status_upper}."

        ev_id = f"ORDSTAT-{order_id}-{status_upper}-{int(time.time())}"

        return cls.create_notification(
            category="SYSTEM" if status_upper in ["REJECTED", "FAILED"] else "TRADE",
            priority=prio,
            title=title,
            message=msg,
            event_id=ev_id,
            instrument=instrument,
            contract=contract,
            action=action,
            quantity=quantity,
            entry_price=price,
            sound_effect=snd,
            metadata={"reason": reason, "order_id": order_id, "status": status_upper}
        )

    @classmethod
    def notify_ai_intelligence(
        cls,
        title: str,
        instrument: str,
        message: str,
        opportunity_id: Optional[str] = None,
        confidence: Optional[float] = 88.0,
        strategy: Optional[str] = "AI Market Scanner"
    ) -> Optional[Dict[str, Any]]:
        """Alerts when AI Research team pinpoints high-probability setup."""
        ev_id = f"AI-INTEL-{opportunity_id or instrument}-{int(time.time() // 60)}"
        return cls.create_notification(
            category="AI_INTELLIGENCE",
            priority="MEDIUM",
            title=title,
            message=message,
            event_id=ev_id,
            instrument=instrument,
            contract=instrument,
            ai_confidence=confidence,
            strategy_name=strategy,
            sound_effect="SYSTEM",
            metadata={"opportunity_id": opportunity_id}
        )

    @classmethod
    def notify_system_alert(
        cls,
        title: str,
        message: str,
        priority: str = "CRITICAL",
        alert_type: str = "BROKER_CONNECTION"
    ) -> Optional[Dict[str, Any]]:
        """Alerts on broker disconnections, network restores, and risk breaches."""
        ev_id = f"SYS-{alert_type}-{int(time.time() // 15)}"
        return cls.create_notification(
            category="SYSTEM",
            priority=priority,
            title=title,
            message=message,
            event_id=ev_id,
            sound_effect="REJECTED" if priority == "CRITICAL" else "SYSTEM",
            metadata={"alert_type": alert_type}
        )

    @classmethod
    def notify_daily_summary(
        cls,
        total_trades: int,
        winning_trades: int,
        losing_trades: int,
        gross_profit: float,
        total_charges: float,
        net_pnl: float,
        win_rate: float,
        best_trade: str = "",
        worst_trade: str = "",
        max_drawdown: str = "0.0%"
    ) -> Optional[Dict[str, Any]]:
        """End-of-Session Daily Trading Performance Summary Notification."""
        today_str = datetime.now(IST).strftime("%d %b %Y")
        ev_id = f"DAILY-SUMMARY-{datetime.now(IST).strftime('%Y-%m-%d')}"
        sign = "+" if net_pnl >= 0 else ""

        title = f"DAILY TRADING SUMMARY ({today_str})"
        msg = (
            f"Trades: {total_trades} ({winning_trades}W / {losing_trades}L) · Win Rate: {win_rate}% | "
            f"Net P&L: {sign}₹{net_pnl:,.2f} (Gross: {sign}₹{gross_profit:,.2f}, Charges: ₹{total_charges:,.2f}) · "
            f"Best: {best_trade} · Worst: {worst_trade} · Max DD: {max_drawdown}"
        )

        return cls.create_notification(
            category="TRADE",
            priority="HIGH",
            title=title,
            message=msg,
            event_id=ev_id,
            gross_pnl=gross_profit,
            charges=total_charges,
            net_pnl=net_pnl,
            sound_effect="TARGET" if net_pnl >= 0 else "STOP_LOSS",
            metadata={
                "total_trades": total_trades,
                "win_rate": win_rate,
                "winning_trades": winning_trades,
                "losing_trades": losing_trades
            }
        )

    # ---------------------------------------------------------------------
    # QUERY & MUTATION APIS
    # ---------------------------------------------------------------------

    @staticmethod
    def get_notifications(
        category: Optional[str] = None,
        priority: Optional[str] = None,
        is_read: Optional[int] = None,
        search: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Retrieves paginated notifications with category and priority filtering."""
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            query = "SELECT * FROM notifications WHERE 1=1"
            params: List[Any] = []

            if category and category.upper() != "ALL":
                cat = category.upper()
                if "TRADE" in cat:
                    query += " AND (category = 'TRADE' OR category = 'TRADE_ALERTS')"
                elif "AI" in cat:
                    query += " AND (category = 'AI' OR category = 'AI_INTELLIGENCE')"
                elif "SYS" in cat:
                    query += " AND (category = 'SYSTEM' OR category = 'SYSTEM_ALERTS')"
                else:
                    query += " AND category = ?"
                    params.append(cat)

            if priority and priority.upper() != "ALL":
                query += " AND priority = ?"
                params.append(priority.upper())

            if is_read is not None:
                query += " AND is_read = ?"
                params.append(int(is_read))

            if search:
                s = f"%{search.strip().lower()}%"
                query += " AND (LOWER(title) LIKE ? OR LOWER(message) LIKE ? OR LOWER(contract) LIKE ? OR LOWER(instrument) LIKE ?)"
                params.extend([s, s, s, s])

            # Get total count matching filter
            count_q = query.replace("SELECT *", "SELECT COUNT(*)")
            total_count = conn.execute(count_q, params).fetchone()[0]

            query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            rows = conn.execute(query, params).fetchall()

            results = []
            for r in rows:
                d = dict(r)
                if d.get("metadata_json"):
                    try:
                        d["metadata"] = json.loads(d["metadata_json"])
                    except Exception:
                        d["metadata"] = {}
                else:
                    d["metadata"] = {}
                results.append(d)

            # Unread count
            unread = conn.execute("SELECT COUNT(*) FROM notifications WHERE is_read = 0").fetchone()[0]

            # Category count breakdown
            trade_cnt = conn.execute("SELECT COUNT(*) FROM notifications WHERE category = 'TRADE'").fetchone()[0]
            ai_cnt = conn.execute("SELECT COUNT(*) FROM notifications WHERE category = 'AI_INTELLIGENCE'").fetchone()[0]
            sys_cnt = conn.execute("SELECT COUNT(*) FROM notifications WHERE category = 'SYSTEM'").fetchone()[0]

            return {
                "total": total_count,
                "unread_count": unread,
                "category_counts": {
                    "ALL": conn.execute("SELECT COUNT(*) FROM notifications").fetchone()[0],
                    "TRADE": trade_cnt,
                    "AI_INTELLIGENCE": ai_cnt,
                    "SYSTEM": sys_cnt
                },
                "notifications": results
            }

    @staticmethod
    def mark_as_read(notif_id: str) -> bool:
        """Marks a single notification as read."""
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notif_id,))
            conn.commit()
        return True

    @staticmethod
    def mark_all_as_read(category: Optional[str] = None) -> int:
        """Marks all notifications (or within a category) as read."""
        with sqlite3.connect(DB_PATH) as conn:
            if category and category.upper() != "ALL":
                cur = conn.execute("UPDATE notifications SET is_read = 1 WHERE category = ?", (category.upper(),))
            else:
                cur = conn.execute("UPDATE notifications SET is_read = 1 WHERE is_read = 0")
            conn.commit()
            return cur.rowcount

    @staticmethod
    def clear_notifications(category: Optional[str] = None) -> int:
        """Clears notifications from persistent storage."""
        with sqlite3.connect(DB_PATH) as conn:
            if category and category.upper() != "ALL":
                cur = conn.execute("DELETE FROM notifications WHERE category = ?", (category.upper(),))
            else:
                cur = conn.execute("DELETE FROM notifications")
            conn.commit()
            return cur.rowcount

    @staticmethod
    def get_settings() -> Dict[str, Any]:
        """Loads user notification and sound settings."""
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            r = conn.execute("SELECT * FROM notification_settings WHERE id = 1").fetchone()
            res = dict(r) if r else {
                "notifications_enabled": 1,
                "desktop_enabled": 1,
                "sound_enabled": 1,
                "volume": 0.75,
                "trade_alerts": 1,
                "ai_alerts": 1,
                "system_alerts": 1,
                "quiet_hours_enabled": 0,
                "quiet_hours_start": "23:00",
                "quiet_hours_end": "08:00"
            }
            # Provide friendly aliases for frontend
            res["notifications_enabled"] = bool(res.get("notifications_enabled", 1))
            res["sound_volume"] = res.get("volume", 0.75)
            res["toast_enabled"] = True
            res["desktop_notifications_enabled"] = bool(res.get("desktop_enabled", 1))
            res["trade_alerts_enabled"] = bool(res.get("trade_alerts", 1))
            res["ai_intelligence_enabled"] = bool(res.get("ai_alerts", 1))
            res["system_alerts_enabled"] = bool(res.get("system_alerts", 1))
            return res

    @staticmethod
    def update_settings(cfg: Dict[str, Any]) -> Dict[str, Any]:
        """Saves user notification settings."""
        cur_settings = NotificationEngine.get_settings()
        notif_en = int(cfg.get("notifications_enabled", cur_settings.get("notifications_enabled", 1)))
        vol = float(cfg.get("volume", cfg.get("sound_volume", cur_settings.get("volume", 0.75))))
        snd = int(cfg.get("sound_enabled", cur_settings.get("sound_enabled", 1)))
        desk = int(cfg.get("desktop_enabled", cfg.get("desktop_notifications_enabled", cur_settings.get("desktop_enabled", 1))))
        tra = int(cfg.get("trade_alerts", cfg.get("trade_alerts_enabled", cur_settings.get("trade_alerts", 1))))
        aia = int(cfg.get("ai_alerts", cfg.get("ai_intelligence_enabled", cur_settings.get("ai_alerts", 1))))
        sys_a = int(cfg.get("system_alerts", cfg.get("system_alerts_enabled", cur_settings.get("system_alerts", 1))))
        q_en = int(cfg.get("quiet_hours_enabled", cur_settings.get("quiet_hours_enabled", 0)))
        q_s = str(cfg.get("quiet_hours_start", cur_settings.get("quiet_hours_start", "23:00")))
        q_e = str(cfg.get("quiet_hours_end", cur_settings.get("quiet_hours_end", "08:00")))

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                UPDATE notification_settings SET
                    notifications_enabled = ?,
                    desktop_enabled = ?,
                    sound_enabled = ?,
                    volume = ?,
                    trade_alerts = ?,
                    ai_alerts = ?,
                    system_alerts = ?,
                    quiet_hours_enabled = ?,
                    quiet_hours_start = ?,
                    quiet_hours_end = ?,
                    updated_at = datetime('now')
                WHERE id = 1
            """, (notif_en, desk, snd, vol, tra, aia, sys_a, q_en, q_s, q_e))
            conn.commit()
        return NotificationEngine.get_settings()
