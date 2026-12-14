import re

with open("AI_Trading_Agent_Localhost_v1/app.py", "r", encoding="utf-8") as f:
    text = f.read()

routes = re.findall(r'@app\.(?:get|post|websocket)\(["\']([^"\']+)["\']', text)
print(f"Total routes in app.py: {len(routes)}")
print("Sample routes:")
for r in routes:
    if any(k in r.lower() for k in ["option", "chain", "oi", "pcr", "dhan", "market", "fii", "chart"]):
        print("  -", r)
