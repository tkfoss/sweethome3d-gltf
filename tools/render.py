"""Render GLBs from front-ish 3/4 view to PNG. blender -b -P render.py -- outpng glb..."""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
outpat, files = argv[0], argv[1:]
for n, f in enumerate(files):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    sc = bpy.context.scene
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == 'MESH' for c in o.bound_box]
    lo = Vector((min(p[i] for p in pts) for i in range(3)))
    hi = Vector((max(p[i] for p in pts) for i in range(3)))
    c = (lo + hi) / 2; r = (hi - lo).length
    # glTF +Z (front) == Blender -Y. Camera in front (-Y), slightly right and above.
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.location = c + Vector((0.5, -1.6, 0.7)).normalized() * r * 1.6
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    # floor grid marker: small cube at +Z(front) side = Blender -Y
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.color_type = 'TEXTURE'
    sc.display.shading.light = 'STUDIO'
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.filepath = outpat % n
    bpy.ops.render.render(write_still=True)
