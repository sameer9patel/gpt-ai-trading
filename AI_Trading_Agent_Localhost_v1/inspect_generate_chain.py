with open("AI_Trading_Agent_Localhost_v1/app.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find('def generate_option_chain_data')
print(text[idx:idx+1500])
