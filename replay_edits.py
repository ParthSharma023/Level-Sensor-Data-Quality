"""
Replay all Edit/Write tool calls from the session transcript onto the root source files.
Dashboard-prefixed paths (dashboard\ADS\...) are mapped to root (ADS\...).
Root-level edits (gen_fleet_data.py, index.html, ADS\gen_data.py) are skipped
because they were applied directly to root files and are already current.
"""
import json, pathlib, sys

TRANSCRIPT = pathlib.Path(r'C:\Users\C24384\.claude\projects\C--Users-C24384-Documents-projects-Unified-Wastewater-Level-Sensor-Dashboard-dashboard\a8bc1422-3493-4a86-85f8-84b8198f4d20.jsonl')
ROOT = pathlib.Path(r'C:\Users\C24384\Documents\projects\Unified Wastewater Level Sensor Dashboard')

# These root-level files were already edited directly — skip them
ALREADY_APPLIED = {
    'gen_fleet_data.py',
    'index.html',
    r'ADS\gen_data.py',
    r'ADS\review-manhole-depth.md',
    r'ADS\review-WeekLevelTrend.md',
    'extract_edits.py',
    'replay_edits.py',
}

lines = TRANSCRIPT.read_text(encoding='utf-8').splitlines()

edits = []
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
                    edits.append({'name': block['name'], 'file': fp, 'input': inp})

PREFIX_DASH = str(ROOT / 'dashboard') + '\\'
PREFIX_ROOT = str(ROOT) + '\\'

ok = err = skip = 0

for i, e in enumerate(edits):
    fp = e['file']

    # Map dashboard\ path → root path
    if fp.startswith(PREFIX_DASH):
        rel = fp[len(PREFIX_DASH):]
        target = ROOT / rel
    elif fp.startswith(PREFIX_ROOT):
        rel = fp[len(PREFIX_ROOT):]
        if rel in ALREADY_APPLIED:
            print(f'  {i:02d} SKIP  (already applied) {rel}')
            skip += 1
            continue
        target = ROOT / rel
    else:
        print(f'  {i:02d} SKIP  (unknown path) {fp}')
        skip += 1
        continue

    if e['name'] == 'Write':
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(e['input'].get('content', ''), encoding='utf-8')
        print(f'  {i:02d} WRITE {target.relative_to(ROOT)}')
        ok += 1

    elif e['name'] == 'Edit':
        if not target.exists():
            print(f'  {i:02d} ERR   file not found: {target.relative_to(ROOT)}')
            err += 1
            continue
        old = e['input'].get('old_string', '')
        new = e['input'].get('new_string', '')
        replace_all = e['input'].get('replace_all', False)
        text = target.read_text(encoding='utf-8')
        if old not in text:
            print(f'  {i:02d} MISS  old_string not found in {target.relative_to(ROOT)}')
            print(f'        first 80 chars: {repr(old[:80])}')
            err += 1
            continue
        if replace_all:
            text = text.replace(old, new)
        else:
            text = text.replace(old, new, 1)
        target.write_text(text, encoding='utf-8')
        print(f'  {i:02d} EDIT  {target.relative_to(ROOT)}')
        ok += 1

print(f'\nDone: {ok} applied, {skip} skipped, {err} missed')
if err:
    print('  Some edits were missed — check MISS lines above and apply manually.')
