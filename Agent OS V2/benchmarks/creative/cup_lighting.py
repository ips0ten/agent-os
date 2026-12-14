"""اختبار موضعي لإضاءة كوب أصلي في Blender 4.5، بعد الموافقة فقط."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(exist_ok=False)
scene = bpy.data.scenes.new('Ceramic')
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (0.04, 0.04, 0.04)


def add(name, data, position):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = position
    return obj


def aim(obj):
    obj.rotation_euler = (Vector((0, 0, 0.85)) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def surface(name, vertices, faces, rgb):
    mesh = bpy.data.meshes.new(name)
    edges = [] if faces else [(i, i+1) for i in range(len(vertices)-1)]
    mesh.from_pydata(vertices, edges, faces)
    mesh.update()
    obj = add(name, mesh, (0, 0, 0))
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = 0.28
    mesh.materials.append(mat)
    return obj


cup = surface('Cup', [(0,0,0),(.74,0,0),(.81,0,.09),(.9,0,1.75),(.87,0,1.8),
                      (.8,0,1.8),(.77,0,1.74),(.69,0,.19),(0,0,.19)], [], (.07,.28,.31))
lathe = cup.modifiers.new('Profile', 'SCREW')
lathe.axis = 'Z'
lathe.steps = lathe.render_steps = 96
lathe.use_merge_vertices = True
lathe.use_normal_calculate = True
handle = bpy.data.curves.new('Handle', 'CURVE')
handle.dimensions = '3D'
handle.bevel_depth = 0.105
handle.bevel_resolution = 5
spline = handle.splines.new('BEZIER')
spline.bezier_points.add(2)
for p, xyz in zip(spline.bezier_points, [(0.8,0,1.47),(1.53,0,1.03),(.78,0,.36)]):
    p.co = xyz
    p.handle_left_type = p.handle_right_type = 'AUTO'
handle.materials.append(cup.data.materials[0])
add('Handle', handle, (0,0,0))
surface('Table', [(-50,-50,0),(50,-50,0),(50,50,0),(-50,50,0)], [(0,1,2,3)], (.18,.12,.08))
scene.camera = add('Camera', bpy.data.cameras.new('Camera'), (3,-8,4))
scene.camera.data.lens = 62
aim(scene.camera)
light = add('Softbox', bpy.data.lights.new('Key', 'AREA'), (-3,-4,5))
light.data.energy = 820
light.data.size = 3.2
for name, position in [('front',(-3,-4,5)), ('rim',(-3,2,5))]:
    light.location = position
    aim(light)
    for fmt, ext in [('OPEN_EXR','exr'), ('PNG','png')]:
        scene.render.image_settings.file_format = fmt
        scene.render.filepath = str(out / f'{name}.{ext}')
        bpy.ops.render.render(scene=scene.name, write_still=True)
