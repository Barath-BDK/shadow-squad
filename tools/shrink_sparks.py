"""One-off: thin value-history sparklines in already exported club files to one point per year (same rule as export_web.spark)."""
import json, glob, os, sys
def thin(s):
    if not s: return s
    by = {}
    for x, v in s: by[int(x)] = [x, v]      # last point of each calendar year
    return list(by.values()) if len(by) >= 3 else s
for f in glob.glob(os.path.join(sys.argv[1], '**', '*.json'), recursive=True):
    if os.path.basename(f) in ('index.json', 'metrics.json'): continue
    j = json.load(open(f, encoding='utf-8'))
    for s in j['squad']: s['spark'] = thin(s.get('spark'))
    for l in j['lists'].values():
        for c in (l['cands'] if isinstance(l, dict) else l): c['spark'] = thin(c.get('spark'))
    json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
