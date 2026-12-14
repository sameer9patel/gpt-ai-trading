with open('AI_Trading_Agent_Localhost_v1/static/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_line = None
end_line = None
for i, line in enumerate(lines):
    if 'id="tab-chart"' in line:
        start_line = i
    if start_line is not None and i > start_line:
        if 'id="tab-institutional-chart"' in line or 'TAB 4' in line or 'TAB: INSTITUTIONAL' in line:
            end_line = i - 1
            break

print(f'tab-chart starts at line {start_line+1} and ends at line {end_line+1}')
for j in range(max(0, start_line-2), min(len(lines), start_line+5)):
    print(f'{j+1}: {lines[j].strip()}')
print('---')
for j in range(max(0, end_line-5), min(len(lines), end_line+5)):
    print(f'{j+1}: {lines[j].strip()}')
