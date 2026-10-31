"""Parse SH3D catalog .properties files -> jobs.json (models + textures)."""
import json, os, re, sys, unicodedata

RAW, OUT = sys.argv[1], sys.argv[2]


def read_props(path):
    data = open(path, 'rb').read().decode('latin-1')
    lines, buf = [], ''
    for line in data.splitlines():
        s = line.lstrip() if buf else line
        if not buf and (s.lstrip().startswith('#') or s.lstrip().startswith('!')):
            continue
        # continuation: odd number of trailing backslashes
        m = re.search(r'(\\+)$', s)
        if m and len(m.group(1)) % 2 == 1:
            buf += s[:-1]
            continue
        lines.append(buf + s)
        buf = ''
    props = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = re.match(r'((?:[^=:\s\\]|\\.)+)\s*[=:\s]\s*(.*)$', line)
        if not m:
            continue
        k, v = m.group(1), m.group(2)
        dec = lambda t: re.sub(r'\\u([0-9a-fA-F]{4})', lambda x: chr(int(x.group(1), 16)),
                               re.sub(r'\\([^u])', r'\1', t))
        props[dec(k)] = dec(v)
    return props


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s or 'item'


def items(props):
    idx = sorted({int(k.split('#')[1]) for k in props if re.match(r'^\w+#\d+$', k)})
    for i in idx:
        yield {k.split('#')[0]: v for k, v in props.items() if k.endswith('#%d' % i) and re.match(r'^\w+#\d+$', k)}


NUM = {'width', 'depth', 'height', 'elevation', 'dropOnTopElevation', 'lightSourceDiameter',
       'doorOrWindowWallThickness', 'doorOrWindowWallDistance'}
BOOL = {'movable', 'doorOrWindow', 'multiPartModel', 'doorOrWindowWidthDepthDeformable'}

models, textures, used = [], [], set()


def unique(path):
    base, ext = os.path.splitext(path)
    n, p = 2, path
    while p in used:
        p = '%s-%d%s' % (base, n, ext); n += 1
    used.add(p)
    return p


for pack in sorted(os.listdir(RAW)):
    root = os.path.join(RAW, pack)
    packname = os.path.splitext(pack)[0]
    fpath = os.path.join(root, 'PluginFurnitureCatalog.properties')
    tpath = os.path.join(root, 'PluginTexturesCatalog.properties')
    if os.path.exists(fpath):
        props = read_props(fpath)
        for it in items(props):
            src = os.path.join(root, it['model'].lstrip('/'))
            cat = it.get('category', 'Misc')
            out = unique('models/%s/%s.glb' % (slug(cat), slug(it['name'])))
            m = {'id': it['id'], 'name': it['name'], 'category': cat,
                 'tags': [t.strip() for t in it.get('tags', '').split(',') if t.strip()],
                 'file': out, 'pack': packname,
                 'creator': it.get('creator'), 'license': it.get('license') or props.get('license'),
                 'sizeCm': {'width': float(it['width']), 'depth': float(it['depth']), 'height': float(it['height'])},
                 }
            extra = {}
            for k, v in it.items():
                if k in ('id', 'name', 'category', 'tags', 'model', 'icon', 'creator', 'license',
                         'width', 'depth', 'height', 'creationDate', 'modelRotation', 'multiPartModel'):
                    continue
                if k in NUM:
                    try: v = float(v)
                    except ValueError: pass
                elif k in BOOL:
                    v = v.strip().lower() == 'true'
                extra[k] = v
            if not extra.get('movable', True):
                pass
            m.update({k: v for k, v in extra.items()})
            m['_src'] = src
            m['_rot'] = [float(x) for x in it['modelRotation'].split()] if 'modelRotation' in it else None
            models.append(m)
    if os.path.exists(tpath):
        props = read_props(tpath)
        for it in items(props):
            src = os.path.join(root, it['image'].lstrip('/'))
            ext = os.path.splitext(src)[1].lower().replace('jpeg', 'jpg')
            out = unique('textures/%s/%s%s' % (slug(it.get('category', 'misc')), slug(it['name']), ext))
            textures.append({'id': it['id'], 'name': it['name'], 'category': it.get('category'),
                             'file': out, 'pack': packname,
                             'tileSizeCm': {'width': float(it['width']), 'height': float(it['height'])},
                             'creator': it.get('creator'), 'license': props.get('license'), '_src': src})

missing = [m['_src'] for m in models + textures if not os.path.exists(m['_src'])]
print('models', len(models), 'textures', len(textures), 'missing', len(missing), missing[:5])
json.dump({'models': models, 'textures': textures}, open(OUT, 'w'), indent=1, ensure_ascii=False)
