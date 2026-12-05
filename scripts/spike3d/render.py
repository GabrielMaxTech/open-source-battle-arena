"""Original CC0 articulated mannequin + analytical walk; Blender 3.6 background.

Run: blender -b --factory-startup -t 2 --python scripts/spike3d/render.py
No downloaded model, textures, mocap or character likenesses.
"""
import bpy
import json
import math
import time
from pathlib import Path
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets-source/spike3d'
OUT.mkdir(parents=True, exist_ok=True)
start = time.monotonic()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = scene.render.resolution_y = 320
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.fps = 60
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.world.color = (.2, .2, .2)
# 50 px/metre, sole at (160,240), 1.92m mannequin ~96 pixels.
bpy.ops.object.camera_add(location=(0, -8, 1.6))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, 1.6)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 6.4
scene.camera = camera
for loc, power, size in [((-3, -4, 7), 500, 4), ((3, 2, 4), 180, 3)]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    light = bpy.context.object
    light.data.energy, light.data.size = power, size
    light.rotation_euler = (-light.location).to_track_quat('-Z', 'Y').to_euler()

def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m

near = mat('near turquoise', (.08, .55, .5))
far = mat('far dark turquoise', (.04, .24, .29))
joint = mat('joints', (.07, .09, .12))
gold = mat('face and toe direction', (.9, .52, .12))
bpy.ops.object.armature_add()
rig = bpy.context.object
rig.name = 'Original_CC0_Mannequin'
bpy.ops.object.mode_set(mode='EDIT')
rig.data.edit_bones.remove(rig.data.edit_bones[0])
rest = {}
parents = {}

def bone(name, head, tail, parent=None):
    b = rig.data.edit_bones.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = rig.data.edit_bones[parent]
    rest[name] = (Vector(head), Vector(tail))
    parents[name] = parent

bone('body', (0, 0, .94), (0, 0, 1.53))
bone('head', (0, 0, 1.53), (0, 0, 1.86), 'body')
for side, y in [('near', -.13), ('far', .13)]:
    bone(side+' thigh', (0, y, 1.06), (0, y, .58), 'body')
    bone(side+' shin', (0, y, .58), (0, y, .10), side+' thigh')
    bone(side+' foot', (0, y, .10), (.20, y, .10), side+' shin')
    bone(side+' arm', (0, y*1.9, 1.48), (0, y*1.9, 1.14), 'body')
    bone(side+' forearm', (0, y*1.9, 1.14), (.07, y*1.9, .84), side+' arm')
bpy.ops.object.mode_set(mode='OBJECT')

def skin(obj, name, material):
    obj.data.materials.append(material)
    vg = obj.vertex_groups.new(name=name)
    vg.add(list(range(len(obj.data.vertices))), 1, 'REPLACE')
    mod = obj.modifiers.new('rigid skeletal skin', 'ARMATURE')
    mod.object = rig
    for face in obj.data.polygons:
        face.use_smooth = True

def ellipsoid(name, center, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=center)
    obj = bpy.context.object
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    skin(obj, name, material)

ellipsoid('body', (0, 0, 1.25), (.20, .28, .32), near)
ellipsoid('body', (0, 0, .98), (.18, .21, .14), joint)
ellipsoid('head', (0, 0, 1.70), (.15, .16, .21), near)
ellipsoid('head', (.14, -.025, 1.71), (.035, .13, .09), gold)
for name, (a, b) in rest.items():
    if name in ('body', 'head'):
        continue
    material = far if name.startswith('far') else near
    if name.endswith('foot'):
        ellipsoid(name, (a.x+.065, a.y, .055), (.17, .09, .055), gold)
    else:
        delta = b-a
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=(a+b)/2)
        obj = bpy.context.object
        radius = .095 if 'thigh' in name else .065
        obj.scale = (radius, radius, delta.length/2+.025)
        obj.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        skin(obj, name, material)
        ellipsoid(name, a, (.075, .075, .075), joint)

def pose_segment(name, a, b):
    a, b = Vector(a), Vector(b)
    # Bone local Y follows its segment. Rest roll is zero in this planar rig.
    rotation = (b-a).to_track_quat('Y', 'Z').to_matrix().to_4x4()
    rotation.translation = a
    rig.pose.bones[name].matrix = rotation
    bpy.context.view_layer.update()

telemetry = []
for action, speed in [(20, 2.8), (21, -2.5)]:
    folder = OUT / str(action)
    folder.mkdir(exist_ok=True)
    rig.animation_data_clear()
    for frame in range(33):
        scene.frame_set(frame+1)
        phase = frame/32
        hipz = .91 + .018*math.cos(4*math.pi*phase)
        pose_segment('body', (0, 0, hipz), (0, 0, hipz+.59))
        pose_segment('head', (0, 0, hipz+.59), (0, 0, hipz+.92))
        for side, offset, y in [('near', 0, -.13), ('far', .5, .13)]:
            p = (phase+offset) % 1
            stride = speed*32/50
            if p < .5:
                fx, fz = stride*(.25-p), .10
            else:
                t = (p-.5)*2
                fx = stride*(-.25+.5*t)
                fz = .10 + .14*math.sin(math.pi*t)**2
            hip = Vector((0, y, hipz))
            ankle = Vector((fx, y, fz))
            d = ankle-hip
            length = .48
            # Equal-length two-bone IK; knees bend toward facing right.
            bend = math.sqrt(max(0, length**2-d.length_squared/4))
            perp = Vector((-d.z, 0, d.x)).normalized()
            knee = (hip+ankle)/2 + perp*bend
            pose_segment(side+' thigh', hip, knee)
            pose_segment(side+' shin', knee, ankle)
            pose_segment(side+' foot', ankle, ankle+Vector((.2, 0, 0)))
            shoulder = Vector((0, y*1.9, hipz+.54))
            swing = -.4*math.cos(2*math.pi*p)*(1 if speed > 0 else -1)
            elbow = shoulder+Vector((math.sin(swing)*.34, 0, -math.cos(swing)*.34))
            hand = elbow+Vector((math.sin(swing+.25)*.30, 0, -math.cos(swing+.25)*.30))
            pose_segment(side+' arm', shoulder, elbow)
            pose_segment(side+' forearm', elbow, hand)
            if frame < 32:
                telemetry.append(dict(action=action, frame=frame, foot=side,
                    support=p < .5, x_px=fx*50, sole_y_px=(fz-.1)*50))
        for pb in rig.pose.bones:
            pb.keyframe_insert('location', frame=frame+1)
            pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=frame+1)
            pb.keyframe_insert('scale', frame=frame+1)
        if frame < 32:
            scene.render.filepath = str(folder / f'{frame:03}.png')
            bpy.ops.render.render(write_still=True)
    rig.animation_data.action.name = f'walk_{action}_32ticks'
    rig.animation_data.action.use_fake_user = True
scene.frame_start, scene.frame_end = 1, 32
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'mannequin.blend'))
(OUT/'feet.json').write_text(json.dumps(telemetry, indent=2)+'\n')
(OUT/'render.json').write_text(json.dumps(dict(blender=bpy.app.version_string,
    seconds=time.monotonic()-start, frames=64, resolution=[320,320],
    camera='orthographic side', pixels_per_metre=50, origin=[160,240],
    license='CC0-1.0', source='scripts/spike3d/render.py'), indent=2)+'\n')
