with open("AI_Trading_Agent_Localhost_v1/institutional_chart_engine.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("class InstitutionalChartEngine:")
print(text[idx:idx+800])
