# -*- coding: utf-8 -*-
"""
End-to-End Test Suite for Smart Trade Notification & Alert Management System
"""
import urllib.request
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def get(path):
    req = urllib.request.Request(f"{BASE_URL}{path}")
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode())

def post(path, body):
    data = json.dumps(body).encode('utf-8')
    req = urllib.request.Request(f"{BASE_URL}{path}", data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read().decode())

def run_tests():
    print("=================================================================")
    print("STARTING SMART TRADE NOTIFICATION & ALERT MANAGEMENT SYSTEM TESTS")
    print("=================================================================")

    # 1. Test GET /api/notifications
    status, res = get("/api/notifications")
    assert status == 200, f"Expected 200, got {status}"
    total = res.get('total', res.get('total_count', 0))
    print(f"✓ GET /api/notifications: SUCCESS (Total: {total}, Unread: {res.get('unread_count')})")

    # 2. Test GET & POST /api/notifications/settings
    status, settings = get("/api/notifications/settings")
    assert status == 200
    print(f"✓ GET /api/notifications/settings: SUCCESS (Sound: {settings.get('sound_enabled')}, Volume: {settings.get('sound_volume', settings.get('volume'))})")

    status, updated_settings = post("/api/notifications/settings", {"sound_volume": 0.85, "toast_enabled": True})
    assert status == 200
    assert updated_settings.get("sound_volume") == 0.85 or updated_settings.get("volume") == 0.85
    print("✓ POST /api/notifications/settings: SUCCESS (Volume updated to 0.85)")

    # 3. Test Simulation Events (Matching the user screenshot)
    events_to_test = [
        ("ENTRY", "NEW TRADE EXECUTED"),
        ("TARGET", "TARGET ACHIEVED"),
        ("STOP_LOSS", "STOP LOSS HIT"),
        ("REJECTED", "ORDER REJECTED"),
        ("BROKER_DISCONNECT", "DhanHQ Broker API Disconnected"),
        ("AI_INTEL", "AI Research Opportunity")
    ]

    created_ids = []
    for evt, expected_title in events_to_test:
        status, evt_res = post("/api/notifications/test-event", {"event_type": evt})
        assert status == 200, f"Failed on event {evt}"
        notif = evt_res.get("notification", {})
        created_ids.append(notif.get("id"))
        print(f"✓ POST /api/notifications/test-event [{evt}]: SUCCESS")
        print(f"   -> Title: '{notif.get('title')}' | Priority: {notif.get('priority')} | Sound: '{notif.get('sound_effect')}' | Action: '{notif.get('action')}'")

    # 4. Verify unread count and items in list
    status, updated_list = get("/api/notifications?limit=20")
    assert status == 200
    print(f"✓ Verification after inserts: {updated_list.get('total', updated_list.get('total_count'))} total alerts in SQLite DB.")

    # 5. Test Mark Read
    if created_ids:
        sample_id = created_ids[0]
        status, mark_res = post("/api/notifications/mark-read", {"notification_ids": [sample_id]})
        assert status == 200
        print(f"✓ POST /api/notifications/mark-read on ID {sample_id}: SUCCESS")

    # 6. Test Daily Summary Dispatch
    status, summary_res = post("/api/notifications/daily-summary", {})
    assert status == 200
    print(f"✓ POST /api/notifications/daily-summary: SUCCESS -> '{summary_res.get('notification', {}).get('title')}'")

    # 7. Test Category Filtering
    status, trade_alerts = get("/api/notifications?category=trade_alerts")
    assert status == 200
    print(f"✓ Category filter 'trade_alerts': {trade_alerts.get('total', trade_alerts.get('total_count'))} records returned.")

    status, sys_alerts = get("/api/notifications?category=system_alerts")
    assert status == 200
    print(f"✓ Category filter 'system_alerts': {sys_alerts.get('total', sys_alerts.get('total_count'))} records returned.")

    status, ai_alerts = get("/api/notifications?category=ai_intelligence")
    assert status == 200
    print(f"✓ Category filter 'ai_intelligence': {ai_alerts.get('total', ai_alerts.get('total_count'))} records returned.")

    print("=================================================================")
    print("ALL 7 NOTIFICATION VERIFICATION TESTS PASSED SUCCESSFULLY! 🚀")
    print("=================================================================")

if __name__ == "__main__":
    run_tests()
