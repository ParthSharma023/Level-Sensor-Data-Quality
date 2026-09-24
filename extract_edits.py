import json, pathlib

path = pathlib.Path(r'C:\Users\C24384\.claude\projects\C--Users-C24384-Documents-projects-Unified-Wastewater-Level-Sensor-Dashboard-dashboard\a8bc1422-3493-4a86-85f8-84b8198f4d20.jsonl')
lines = path.read_text(encoding='utf-8').splitlines()

PREFIX = r'C:\Users\C24384\Documents\projects\Unified Wastewater Level Sensor Dashboard' + '\\'

out = []
for line in lines:
    try:
        obj = json.loads(line)
    except:
        continue
    msg = obj.get('message', {})
    content = msg.get('content', [])
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get('type') == 'tool_use' and block.get('name') in ('Edit', 'Write'):
                inp = block.get('input', {})
                fp  = inp.get('file_path', '')
                if 'Unified Wastewater' in fp:
                    out.append({'name': block['name'], 'file': fp, 'input': inp})

print(f'Relevant edits: {len(out)}')
for i, e in enumerate(out):
    fname = e['file'].replace(PREFIX, '')
    print(f'{i:02d}. {e["name"]:5s} {fname}')

# Write full detail to recovery file
recovery = []
for i, e in enumerate(out):
    fname = e['file'].replace(PREFIX, '')
    recovery.append(f'\n\n{"="*70}')
    recovery.append(f'{i:02d}. {e["name"]} -> {fname}')
    recovery.append('='*70)
    if e['name'] == 'Edit':
        recovery.append('--- OLD ---')
        recovery.append(e['input'].get('old_string', ''))
        recovery.append('--- NEW ---')
        recovery.append(e['input'].get('new_string', ''))
    elif e['name'] == 'Write':
        recovery.append(e['input'].get('content', '')[:2000])

out_path = pathlib.Path(r'C:\Users\C24384\Documents\projects\Unified Wastewater Level Sensor Dashboard\session_recovery.md')
out_path.write_text('\n'.join(recovery), encoding='utf-8')
print(f'\nFull recovery written to {out_path}')
