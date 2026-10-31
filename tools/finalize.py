"""Copy GLBs + textures into repo, write catalog.json and MODELS.md."""
import json, os, shutil, sys, glob, collections

S, REPO = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(S, 'jobs.json')))
stats = {}
for f in glob.glob(os.path.join(S, 'res*.jsonl')):
    for line in open(f):
        r = json.loads(line); stats[r['id']] = r

models = []
for m in d['models']:
    st = stats[m['id']]
    assert st['ok'], st
    dst = os.path.join(REPO, m['file'])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(os.path.join(S, 'out', m['file']), dst)
    m = {k: v for k, v in m.items() if not k.startswith('_')}
    m['triangles'] = st['triangles']; m['fileKB'] = round(st['bytes'] / 1024)
    models.append(m)

textures = []
for t in d['textures']:
    dst = os.path.join(REPO, t['file'])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(t['_src'], dst)
    textures.append({k: v for k, v in t.items() if not k.startswith('_')})

catalog = {
    'conventions': {
        'format': 'glTF 2.0 binary (.glb), textures embedded',
        'units': 'meters',
        'upAxis': '+Y', 'front': '+Z',
        'origin': 'bounding box center on X/Z, bottom at Y=0 (place directly on floor)',
        'size': 'mesh already scaled to sizeCm (width=X, height=Y, depth=Z)',
        'sizeCmAndOtherCmFields': 'all *Cm / elevation / lightSource* / doorOrWindow* values are in centimeters, Sweet Home 3D semantics',
    },
    'models': models, 'textures': textures,
}
json.dump(catalog, open(os.path.join(REPO, 'catalog.json'), 'w'), indent=1, ensure_ascii=False)

# Compact human/agent-greppable list
L = ['# Model list', '',
     'Generated from `catalog.json` (full metadata there). %d models, %d textures.' % (len(models), len(textures)),
     'Columns: name | file | W x D x H cm | triangles | license | tags', '']
by = collections.defaultdict(list)
for m in models: by[m['category']].append(m)
for cat in sorted(by):
    L += ['## %s (%d)' % (cat, len(by[cat])), '']
    for m in sorted(by[cat], key=lambda m: m['name'].lower()):
        s = m['sizeCm']
        flags = [k for k in ('doorOrWindow',) if m.get(k)] + (['light'] if 'lightSourceX' in m else [])
        L.append('- %s | `%s` | %g x %g x %g | %d | %s | %s%s' % (
            m['name'], m['file'], s['width'], s['depth'], s['height'], m['triangles'],
            m['license'], ', '.join(m['tags']), (' | ' + ', '.join(flags)) if flags else ''))
    L.append('')
byt = collections.defaultdict(list)
for t in textures: byt[t['category']].append(t)
L += ['# Textures (tileable, for floors/walls/surfaces)', '', 'Columns: name | file | tile W x H cm', '']
for cat in sorted(byt):
    L += ['## %s (%d)' % (cat, len(byt[cat])), '']
    for t in sorted(byt[cat], key=lambda t: t['name'].lower()):
        L.append('- %s | `%s` | %g x %g' % (t['name'], t['file'], t['tileSizeCm']['width'], t['tileSizeCm']['height']))
    L.append('')
open(os.path.join(REPO, 'MODELS.md'), 'w').write('\n'.join(L))
print(len(models), len(textures))
