with open("AI_Trading_Agent_Localhost_v1/app.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r'[^\n]*dhan[^\n]*websocket[^\n]*', text, re.I)
print("Dhan WebSocket lines in app.py:", matches)
matches2 = re.findall(r'[^\n]*marketfeed[^\n]*', text, re.I)
print("Marketfeed lines in app.py:", len(matches2))
for m in matches2[:8]:
    print("  ", m.strip())
