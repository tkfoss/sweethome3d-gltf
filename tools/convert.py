"""Blender batch: OBJ -> GLB, normalized like Sweet Home 3D places it.

Output space (glTF, Y-up, meters): bbox centered on X/Z, bottom at Y=0,
scaled to catalog width(X) x height(Y) x depth(Z), front facing +Z.
Usage: blender -b --factory-startup -P convert.py -- jobs.json outdir start end results.jsonl
"""
import bpy, json, os, sys, traceback
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
jobs_path, outdir, start, end, results = argv[0], argv[1], int(argv[2]), int(argv[3]), argv[4]
models = json.load(open(jobs_path))['models'][start:end]
res = open(results, 'a')

for m in models:
    out = os.path.join(outdir, m['file'])
    rec = {'id': m['id'], 'file': m['file']}
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # identity axes: Blender coords == OBJ coords (OBJ/SH3D is Y-up, same as glTF)
        bpy.ops.wm.obj_import(filepath=m['_src'], forward_axis='Y', up_axis='Z')
        objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        if not objs:
            raise RuntimeError('no meshes imported')
        R = Matrix.Identity(4)
        if m['_rot']:
            r = m['_rot']
            R = Matrix(((r[0], r[1], r[2], 0), (r[3], r[4], r[5], 0), (r[6], r[7], r[8], 0), (0, 0, 0, 1)))
        for o in objs:
            o.data.transform(R @ o.matrix_world)
            o.matrix_world = Matrix.Identity(4)
        lo = Vector((1e30,) * 3); hi = Vector((-1e30,) * 3)
        for o in objs:
            for v in o.data.vertices:
                for i in range(3):
                    lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
        ext = hi - lo
        s = m['sizeCm']
        tgt = (s['width'] / 100, s['height'] / 100, s['depth'] / 100)
        sc = [tgt[i] / ext[i] if ext[i] > 1e-9 else 1.0 for i in range(3)]
        T = (Matrix.Diagonal((*sc, 1)) @
             Matrix.Translation((-(lo.x + hi.x) / 2, -lo.y, -(lo.z + hi.z) / 2)))
        for o in objs:
            o.data.transform(T)
            o.data.update()
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=False,
                                  export_apply=True, export_cameras=False, export_lights=False,
                                  export_extras=False)
        rec.update(ok=True, bytes=os.path.getsize(out),
                   triangles=sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs),
                   meshes=len(objs),
                   images=len([i for i in bpy.data.images if i.source == 'FILE']),
                   scale=[round(x, 5) for x in sc])
    except Exception as e:
        rec.update(ok=False, error=repr(e), tb=traceback.format_exc()[-800:])
    res.write(json.dumps(rec) + '\n'); res.flush()
