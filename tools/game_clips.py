"""Second step of the Rootzoll process for a council rider: Pecking Order's clips on Stampede's seated rig.

blender -b --python-exit-code 1 -P game_clips.py -- <ride_nostrich output.glb> <rider.glb>

The input comes from Stampede's `tools/nostrich/rider/ride_nostrich.py` (auto-rig, 10k triangles,
base colour at 1024 px). This adds Run and Buck and replaces Ride with the Pecking Order seat,
exactly as `jockey_actions.py` does for the council-jockey (Rootzoll) rig.
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
rig = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
if rig.animation_data is None:
    rig.animation_data_create()
for action in list(bpy.data.actions):
    if action.name.lower().startswith('ride'):
        bpy.data.actions.remove(action, do_unlink=True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
for name in ['Run', 'Buck']:
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data.action = action
    for frame in [1, 4, 7, 10, 13, 16, 19, 22, 25]:
        phi = (frame - 1) / 24 * math.tau
        beat = math.sin(phi)
        for bone in rig.pose.bones:
            bone.rotation_mode = 'XYZ'
            bone.rotation_euler = (0, 0, 0)
            bone.location = (0, 0, 0)
            side = 1 if bone.name.endswith('.L') else -1
            if name == 'Run':
                if bone.name.startswith(('upper_arm', 'arm.')):
                    bone.rotation_euler.x = -side * beat * .64
                if bone.name.startswith('thigh'):
                    bone.rotation_euler.x = side * beat * .78
                if bone.name.startswith('shin'):
                    bone.rotation_euler.x = max(0, -side * beat) * .8
                if bone.name == 'hips':
                    bone.location.y = .023 * abs(beat)
                if bone.name == 'chest':
                    bone.rotation_euler.z = .08 * beat
            else:
                impulse = math.sin((frame - 1) / 24 * math.pi)
                if bone.name.startswith(('upper_arm', 'arm.')):
                    bone.rotation_euler.z = side * (.55 + .84 * impulse)
                if bone.name.startswith('thigh'):
                    bone.rotation_euler.x = side * .75 * impulse
                if bone.name == 'chest':
                    bone.rotation_euler.x = -.38 * impulse
            bone.keyframe_insert('rotation_euler', frame=frame)
            bone.keyframe_insert('location', frame=frame)
# The racing seat in armature space. This rig faces -Y. Aim the femurs forward and apart,
# drop the heels and brace the forearms on the reins.
ride = bpy.data.actions.new('Ride')
ride.use_fake_user = True
rig.animation_data.action = ride
for frame in (1, 7, 13, 19, 25):
    bounce = .028 * math.sin((frame - 1) * math.tau / 24)
    for joint in rig.pose.bones:
        joint.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    for joint in rig.pose.bones:
        stem = joint.name.split('.')[0]
        k = 1 if joint.name.endswith('.L') else -1
        target = {'spine': (0, -.55 - .8 * bounce, .84), 'chest': (0, -.57, .83), 'neck': (0, -.30, .96),
                  'head': (0, -.13, 1.), 'thigh': (.83 * k, -.56, -.49), 'shin': (.24 * k, .46, -.91),
                  'foot': (.05 * k, -1., -.13), 'upper_arm': (.17 * k, -.34, -.78),
                  'forearm': (-.15 * k, -.9, .15), 'hand': (-.07 * k, -.87, -.16)}.get(stem)
        if target:
            basis = joint.bone.matrix_local.to_3x3()
            rest = (joint.bone.tail_local - joint.bone.head_local).normalized()
            turn = rest.rotation_difference(Vector(target).normalized())
            joint.matrix = Matrix.Translation(joint.head) @ (turn.to_matrix() @ basis).to_4x4()
            bpy.context.view_layer.update()
        joint.keyframe_insert('rotation_quaternion' if joint.rotation_mode == 'QUATERNION' else 'rotation_euler',
                              frame=frame)
        joint.keyframe_insert('location', frame=frame)
bpy.ops.object.mode_set(mode='OBJECT')
rig.animation_data.action = ride
bpy.context.scene.frame_set(1)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_animations=True, export_skins=True,
                          export_image_format='JPEG', export_jpeg_quality=85)
print('SEAT exported', dst)
