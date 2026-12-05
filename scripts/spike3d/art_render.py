"""Original CC0 fighter: reuse spike camera, rig, analytic IK and export contract.
Blender 3.6: blender -b --factory-startup -t 2 --python scripts/spike3d/art_render.py
"""
import os
from pathlib import Path
# Execute the existing scene/rig setup, without its mannequin animation/render loop.
base = Path(__file__).with_name('render.py')
exec(compile(base.read_text().split('telemetry = []')[0], str(base), 'exec'))
OUT = ROOT/'assets-source/spike3d-art'
OUT.mkdir(exist_ok=True)
for obj in list(bpy.data.objects):
    if obj.type == 'MESH':
        bpy.data.objects.remove(obj, do_unlink=True)

# Three discrete diffuse values; neutral highlights tolerate facing mirroring.
def toon(name, color):
    m = mat(name, color)
    m.use_nodes = True
    n=m.node_tree.nodes; n.clear(); links=m.node_tree.links
    diffuse=n.new('ShaderNodeBsdfDiffuse')
    rgb=n.new('ShaderNodeShaderToRGB')
    ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation='CONSTANT'
    for elem in list(ramp.color_ramp.elements)[2:]: ramp.color_ramp.elements.remove(elem)
    ramp.color_ramp.elements[0].position=.0
    ramp.color_ramp.elements[0].color=tuple(c*.36 for c in color)+(1,)
    ramp.color_ramp.elements[1].position=.55
    ramp.color_ramp.elements[1].color=tuple(color)+(1,)
    e=ramp.color_ramp.elements.new(.82); e.color=tuple(min(1,c*1.18) for c in color)+(1,)
    emission=n.new('ShaderNodeEmission'); output=n.new('ShaderNodeOutputMaterial')
    links.new(diffuse.outputs[0],rgb.inputs[0]); links.new(rgb.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],emission.inputs[0]); links.new(emission.outputs[0],output.inputs[0])
    return m
skinmat=toon('warm skin',(.72,.39,.22)); cloth=toon('plum martial jacket',(.30,.09,.26))
pants=toon('slate trousers',(.12,.20,.27)); ink=toon('ink hair soles',(.025,.03,.045))
wrap=toon('ivory wraps',(.82,.76,.59)); belt=toon('teal sash',(.04,.56,.48))
# Mesh outline via inverted hull; no raster postprocessing or rescaling per frame.
def outline(obj):
    dark=bpy.data.materials.get('outline')
    if not dark:
        dark=bpy.data.materials.new('outline'); dark.diffuse_color=(.012,.014,.023,1)
        dark.use_backface_culling=True
    obj.data.materials.append(dark)
    mod=obj.modifiers.new('outline 0.6px hull','SOLIDIFY'); mod.thickness=.012
    mod.offset=1; mod.use_flip_normals=True; mod.material_offset=1

def part(b, center, scale, material):
    ellipsoid(b,center,scale,material)
    obj=bpy.context.object; outline(obj)
    return obj

# Continuous rings span each elbow/knee; blended influences around the hinge.
# Preserve volume dual quaternion skinning avoids collapsing bend silhouettes.
def limb(upper,lower,radii,material):
    a,j=rest[upper]; _,b=rest[lower]
    verts=[]; weights=[]; faces=[]
    for i in range(17):
        t=i/16; p=a.lerp(b,t)
        r=radii[0]*(1-t)+radii[1]*t
        r*=1+.10*math.sin(t*math.pi*2)
        w=max(0,min(1,(t-.35)/.30))
        for k in range(12):
            angle=2*math.pi*k/12
            verts.append((p.x+r*math.cos(angle),p.y+r*math.sin(angle),p.z))
            weights.append(w)
        if i:
            for k in range(12):
                q=i*12+k; prev=(i-1)*12+k; kn=(k+1)%12
                faces.append((prev,(i-1)*12+kn,i*12+kn,q))
    faces.extend([tuple(reversed(range(12))),tuple(range(16*12,17*12))])
    mesh=bpy.data.meshes.new(upper+' continuous skin'); mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(upper+' continuous skin',mesh); scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    for name, inverse in [(upper,True),(lower,False)]:
        group=obj.vertex_groups.new(name=name)
        for idx,w in enumerate(weights):
            weight=1-w if inverse else w
            if weight: group.add([idx],weight,'REPLACE')
    modifier=obj.modifiers.new('organic blended skin','ARMATURE'); modifier.object=rig; modifier.use_deform_preserve_volume=True
    for f in mesh.polygons:f.use_smooth=True
    outline(obj)

part('body',(0,0,1.25),(.18,.28,.30),cloth)
part('body',(0,0,1.01),(.18,.23,.12),pants)
part('body',(0,0,1.06),(.195,.25,.045),belt)
# Visible front opening and raised collar.
part('body',(.16,0,1.35),(.045,.12,.18),wrap)
part('head',(0,0,1.68),(.135,.145,.175),skinmat)
part('head',(.125,-.02,1.68),(.065,.115,.10),skinmat)
part('head',(.184,-.025,1.70),(.043,.065,.036),skinmat)
part('head',(.015,-.145,1.68),(.045,.025,.06),skinmat)
part('head',(.12,-.107,1.73),(.052,.018,.023),wrap)
part('head',(.152,-.124,1.73),(.016,.009,.016),ink)
part('head',(.12,-.12,1.76),(.06,.018,.012),ink)
part('head',(.167,-.079,1.635),(.034,.013,.008),ink)
part('head',(-.025,.0,1.80),(.15,.15,.085),ink)
# Sculpted cone tufts, original silhouette rather than a DBZ likeness.
for cx,cy,cz,dx in [(-.12,0,1.87,-.11),(-.04,.01,1.91,-.03),(.04,0,1.88,.06),(.10,-.09,1.80,.10)]:
    bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.085,radius2=0,depth=.18,location=(cx,cy,cz))
    obj=bpy.context.object; obj.rotation_euler[1]=dx*5
    skin(obj,'head',ink); outline(obj)
for side,y in [('near',-.13),('far',.13)]:
    limb(side+' thigh',side+' shin',(.115,.065),pants)
    limb(side+' arm',side+' forearm',(.086,.057),skinmat)
    part(side+' arm',(0,y*1.9,1.44),(.115,.115,.115),cloth)
    part(side+' forearm',(.045,y*1.9,.94),(.071,.075,.07),wrap)
    part(side+' forearm',(.07,y*1.9,.84),(.09,.073,.08),skinmat)
    part(side+' forearm',(.10,y*1.9-.05,.87),(.045,.035,.045),skinmat)
    part(side+' foot',(.07,y,.065),(.17,.095,.065),wrap)
    part(side+' foot',(.07,y,.016),(.18,.10,.017),ink)

# Structural checks inspect mesh weights; they cannot approve deformation aesthetics.
mesh_report=[]
for obj in scene.objects:
    if obj.type!='MESH': continue
    for v in obj.data.vertices:
        assert abs(sum(g.weight for g in v.groups)-1)<1e-5, (obj.name,v.index)
    mixed=sum(sum(g.weight>0 for g in v.groups)>1 for v in obj.data.vertices)
    mesh_report.append(dict(name=obj.name,vertices=len(obj.data.vertices),mixed_weight_vertices=mixed))
assert sum(r['mixed_weight_vertices']>0 for r in mesh_report)==4
(OUT/'model-validation.json').write_text(json.dumps(dict(bones=len(rig.data.bones),continuous_limbs=4,weights_normalized=True,meshes=mesh_report),indent=2)+'\n')
for pb in rig.pose.bones:
    pb.rotation_mode='XYZ'
telemetry=[]
rendered_count=0
cached_count=0
for action,count,speed in [(0,48,0),(20,32,2.8),(21,32,-2.5),(200,24,0)]:
    folder=OUT/str(action); folder.mkdir(exist_ok=True)
    rig.animation_data_clear()
    for frame in range(count+1):
        scene.frame_set(frame+1); phase=frame/count
        walking=action in (20,21)
        # Smooth anticipation -> extension -> brief impact -> recovery.
        punch=0
        if action==200:
            points=[(0,0),(.25,-.22),(.42,1),(.50,1),(.75,.12),(1,0)]
            for (ta,va),(tb,vb) in zip(points,points[1:]):
                if ta<=phase<=tb:
                    u=(phase-ta)/(tb-ta); u=u*u*(3-2*u); punch=va+(vb-va)*u;break
        hipz=.91+(.018*math.cos(4*math.pi*phase) if walking else .008*math.sin(2*math.pi*phase))
        lean=.06*punch
        pose_segment('body',(lean,0,hipz),(lean+.025*punch,0,hipz+.59))
        pose_segment('head',(lean+.025*punch,0,hipz+.59),(lean+.025*punch,0,hipz+.92))
        for side,offset,y in [('near',0,-.13),('far',.5,.13)]:
            p=(phase+offset)%1
            if walking:
                stride=speed*32/50
                if p<.5: fx,fz=stride*(.25-p),.10
                else:
                    t=(p-.5)*2; fx=stride*(-.25+.5*t); fz=.10+.14*math.sin(math.pi*t)**2
            else: fx,fz=(.22 if side=='near' else -.24),.10
            hip=Vector((lean,y,hipz)); ankle=Vector((fx,y,fz)); d=ankle-hip
            knee=(hip+ankle)/2+Vector((-d.z,0,d.x)).normalized()*math.sqrt(max(0,.48**2-d.length_squared/4))
            pose_segment(side+' thigh',hip,knee); pose_segment(side+' shin',knee,ankle)
            pose_segment(side+' foot',ankle,ankle+Vector((.2,0,0)))
            shoulder=Vector((lean,y*1.9,hipz+.54))
            # Fight guard, elbow arcs; extend near arm in a distinct punch.
            q=punch if side=='near' else 0
            sway=.025*math.sin(2*math.pi*p) if walking else .008*math.sin(2*math.pi*phase)
            hand=shoulder+Vector((.25+.37*q+sway,0,-.05+.08*q))
            delta=hand-shoulder; length=delta.length
            assert length < .64, 'unreachable fist'
            along=(.34**2-.30**2+length**2)/(2*length)
            elbow=shoulder+delta.normalized()*along+Vector((delta.z,0,-delta.x)).normalized()*math.sqrt(max(0,.34**2-along**2))
            pose_segment(side+' arm',shoulder,elbow);pose_segment(side+' forearm',elbow,hand)
            if frame<count: telemetry.append(dict(action=action,frame=frame,foot=side,support=(p<.5 if walking else True),x_px=fx*50,sole_y_px=(fz-.1)*50))
        for pb in rig.pose.bones:
            pb.keyframe_insert('location',frame=frame+1);pb.keyframe_insert('rotation_euler',frame=frame+1);pb.keyframe_insert('scale',frame=frame+1)
        if frame<count:
            scene.render.filepath=str(folder/f'{frame:03}.png')
            if not (os.environ.get('ART_RESUME')=='1' and action!=200 and Path(scene.render.filepath).exists()):
                bpy.ops.render.render(write_still=True)
                rendered_count+=1
            else:
                cached_count+=1
    rig.animation_data.action.name=f'art_{action}_{count}ticks';rig.animation_data.action.use_fake_user=True
    expected={pb.name:pb.matrix.copy() for pb in rig.pose.bones}
    scene.frame_set(1);scene.frame_set(count+1)
    for pb in rig.pose.bones:
        assert max(abs(pb.matrix[r][c]-expected[pb.name][r][c]) for r in range(4) for c in range(4))<1e-4, pb.name
scene.frame_start=1;scene.frame_end=48
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'fighter.blend'))
(OUT/'feet.json').write_text(json.dumps(telemetry,indent=2)+'\n')
(OUT/'render.json').write_text(json.dumps(dict(blender=bpy.app.version_string,seconds=time.monotonic()-start,rendered_this_run=rendered_count,cached_this_run=cached_count,frames=136,origin=[160,240],source='scripts/spike3d/art_render.py',license='CC0-1.0'),indent=2)+'\n')
