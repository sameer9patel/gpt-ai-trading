with open("AI_Trading_Agent_Localhost_v1/app.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find('/api/options/chain/{symbol}')
print(text[idx:idx+2000])
