import urllib.request
import json
import time

def verify():
    for ep in ['/api/ticks/stats', '/api/ticks/latest', '/api/market', '/api/ai/auto-run/status']:
        try:
            req = urllib.request.Request('http://127.0.0.1:8000' + ep)
            with urllib.request.urlopen(req, timeout=5) as r:
                data = json.loads(r.read().decode('utf-8'))
                print(f"=== {ep} ===")
                if ep == '/api/ticks/stats':
                    print(f"Status: {data.get('status')}, Total collected: {data.get('total_collected')}, Velocity: {data.get('ticks_per_sec')} /s")
                elif ep == '/api/ticks/latest':
                    latest = data.get('latest', {})
                    print(f"Latest symbols count: {len(latest)}")
                    for sym, t in list(latest.items())[:5]:
                        print(f"  {sym}: ₹{t.get('price')} ({t.get('tick_direction')}) source: {t.get('source')}")
                elif ep == '/api/market':
                    indices = data.get('indices', [])
                    print(f"Indices count: {len(indices)}")
                    for q in indices:
                        print(f"  {q.get('symbol')}: ₹{q.get('price')} status: {q.get('status')}")
                elif ep == '/api/ai/auto-run/status':
                    mkt = data.get('market_hours', {})
                    print(f"Auto-Run status: {data.get('status')}, Active: {mkt.get('active')}, Reason: {mkt.get('reason')}")
        except Exception as e:
            print(f"{ep} -> ERR: {e}")

if __name__ == '__main__':
    verify()
