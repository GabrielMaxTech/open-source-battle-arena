"""Reuse spike SFF builder, then add isolated idle and punch integration."""
from pathlib import Path
base=Path(__file__).with_name('build.py')
sourcecode=base.read_text().replace("assets-source/spike3d'","assets-source/spike3d-art'").replace("engine/chars/spike3d'","engine/chars/spike3dart'").replace("evidence/spike3d'","evidence/spike3d-art'")
sourcecode=sourcecode.replace('PASS: 64 sprites, exact PNG32 RGBA roundtrip, isolated walk-only character','PASS: art sprites, exact PNG32 RGBA roundtrip')
sourcecode=sourcecode.replace('for action in (20, 21):','for action in (0, 20, 21, 200):').replace('for i in range(32):','for i in range({0:48,20:32,21:32,200:24}[action]):')
sourcecode=sourcecode.replace("dest/'spike3d.def'","dest/'spike3dart.def'").replace('CC0 3D Walk Spike','CC0 Art Validation').replace('3D WALK TEST','ART TEST').replace('original CC0 mannequin','original CC0 fighter')
exec(compile(sourcecode,str(base),'exec'))
# Keep KFM constants and locomotion, add exactly one isolated visual test attack.
cmd=''.join(f'[Command]\nname = "{name}"\ncommand = /${key}\ntime = 1\n' for name,key in [('holdfwd','F'),('holdback','B')])
cmd+='''[Command]
name = "punch"
command = x
time = 1
[Statedef -1]
[State -1, punch]
type = ChangeState
triggerall = command = "punch"
triggerall = statetype = S
trigger1 = ctrl
value = 200
'''
(dest/'walk.cmd').write_text(cmd)
cns=(dest/'walk.cns').read_text()+'''\n[Statedef 200]
type = S
movetype = A
physics = S
anim = 200
ctrl = 0
velset = 0,0
[State 200, recover]
type = ChangeState
trigger1 = AnimTime = 0
value = 0
ctrl = 1
'''
(dest/'walk.cns').write_text(cns)
air=''
for action in (0,5,170,175,180,181,190,20,21,200):
    group=action if action in (0,20,21,200) else 0
    count={0:48,20:32,21:32,200:24}.get(action,1)
    air+=f'[Begin Action {action}]\nClsn2Default: 1\nClsn2[0] = -16,-96,22,0\n'
    air+=''.join(f'{group},{i},0,0,{3 if action==5 else 1}\n' for i in range(count))+'\n'
(dest/'walk.air').write_text(air.rstrip()+'\n')
# Representative source contact sheet: native size + nearest-neighbor enlargement.
sheet=Image.new('RGB',(960,600),'#242a33');draw=ImageDraw.Draw(sheet)
rows=[('ART idle / walk / anticipation / extension / recovery',[(source/'0/000.png'),source/'20/008.png',source/'200/006.png',source/'200/010.png',source/'200/019.png']),('Sprint 7 Goku / Vegeta', [ROOT/'assets-source/sprites/goku/idle/000.png',ROOT/'assets-source/sprites/vegeta/idle/000.png'])]
for row,(label,paths) in enumerate(rows):
    draw.text((8,row*300+8),label,fill='white')
    for i,path in enumerate(paths):
        im=Image.open(path).convert('RGBA').crop((105,135,225,245))
        sheet.paste(im,(i*190,row*300+30),im)
        big=im.resize((180,165),Image.NEAREST);sheet.paste(big,(i*190,row*300+135),big)
sheet.save(evidence/'art-comparison.png')
manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.glob('*'))}
(evidence/'build.json').write_text(json.dumps(dict(sprites=len(sprites),rgba_roundtrip='PASS',files=manifest),indent=2)+'\n')
print('PASS art: 136 sprites; idle, forward/back walk, visual punch; no HitDef')
