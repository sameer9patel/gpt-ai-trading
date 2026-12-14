import os

with open("AI_Trading_Agent_Localhost_v1/institutional_chart_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

print("Current length of institutional_chart_engine.py:", len(text))
print("Dhan references count:", text.count("dhan"))
