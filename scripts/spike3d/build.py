"""Build isolated walk-only character using the project's PNG32 SFF encoder."""
import hashlib
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from sff_rgba import write_sff, read_sff

source = ROOT/'assets-source/spike3d'
dest = ROOT/'engine/chars/spike3d'
dest.mkdir(parents=True, exist_ok=True)
sprites = []
for action in (20, 21):
    for i in range(32):
        im = Image.open(source/str(action)/f'{i:03}.png').convert('RGBA')
        assert im.size == (320,320) and im.getextrema()[3][0] == 0
        sprites.append(((action, i), (160,240), im))
write_sff(dest/'fighter.sff', sprites)
decoded = {}
read_sff((dest/'fighter.sff').read_bytes(), decoded)
assert all(decoded[key] == hashlib.sha256(im.tobytes()).hexdigest() for key, _, im in sprites)
(dest/'spike3d.def').write_text('''[Info]
name = "CC0 3D Walk Spike"
displayname = "3D WALK TEST"
author = "DBZ-MK spike; original CC0 mannequin"
mugenversion = 1.0
localcoord = 320,240
[Files]
cmd = walk.cmd
cns = constants.cns
st = walk.cns
stcommon = common1.cns
sprite = fighter.sff
anim = walk.air
''')
# Reuse only constants, with attribution; no combat states or new attacks.
constants = (ROOT/'engine/chars/goku/kfm.cns').read_text().split('[Statedef 170]')[0]
(dest/'constants.cns').write_text(constants)
(dest/'KFM-NOTICE.txt').write_bytes((ROOT/'engine/chars/goku/readme.txt').read_bytes())
(dest/'walk.cmd').write_text(''.join(f'[Command]\nname = "{name}"\ncommand = /${key}\ntime = 1\n' for name,key in [('holdfwd','F'),('holdback','B'),('holdup','U'),('holddown','D')])+'''
[Statedef -1]
[State -1, no attacks in this experiment]
type = Null
trigger1 = 1
''')
(dest/'walk.cns').write_text('''; Walk-only test; all other states come from engine common states.
[Statedef 190]
type = S
ctrl = 0
anim = 0
[State 190, finish intro]
type = ChangeState
trigger1 = 1
value = 0
''')
air = ''
for action in (0,5,170,175,180,181,190):
    # A finite turn is required by common state's animTime=0 transition.
    duration=3 if action==5 else -1
    air += f'[Begin Action {action}]\nClsn2Default: 1\nClsn2[0] = -12,-94,12,0\n20,0,0,0,{duration}\n\n'
for action in (20,21):
    air += f'[Begin Action {action}]\nClsn2Default: 1\nClsn2[0] = -12,-94,12,0\n'
    air += ''.join(f'{action},{i},0,0,1\n' for i in range(32))+'\n'
(dest/'walk.air').write_text(air)
evidence = ROOT/'evidence/spike3d'
evidence.mkdir(exist_ok=True)
sheet = Image.new('RGB', (8*160, 3*220), '#242a33')
draw = ImageDraw.Draw(sheet)
for row,(name,images) in enumerate([
    ('3D / 32 unique frames / 32 ticks', [source/'20'/f'{i:03}.png' for i in range(0,32,4)]),
    ('Sprint 7 Goku / 4 poses / 48 ticks', sorted((ROOT/'assets-source/sprites/goku/walk_sprint7').glob('*.png'))),
    ('Sprint 7 Vegeta / 4 poses / 48 ticks', sorted((ROOT/'assets-source/sprites/vegeta/walk_sprint7').glob('*.png'))),
]):
    draw.text((5,row*220+3),name,fill='white')
    for col,path in enumerate(images):
        im=Image.open(path).convert('RGBA').crop((120,120,200,245)).resize((120, 187))
        sheet.paste(im,(col*160,row*220+25),im)
        draw.line((col*160,row*220+205,col*160+150,row*220+205),fill='#80c080')
sheet.save(evidence/'comparison.png')
for action in (20,21):
    images=[]
    for _,_,im in [s for s in sprites if s[0][0]==action]:
        bg=Image.new('RGB',im.size,'#242a33'); bg.paste(im,mask=im.getchannel('A'))
        images.append(bg.crop((100,130,220,250)).resize((360,360)))
    images[0].save(evidence/f'asset-{action}.gif',save_all=True,append_images=images[1:],duration=[20,10,20]*10+[20,10],loop=0)
manifest = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.glob('*'))}
(evidence/'build.json').write_text(json.dumps(dict(sprites=len(sprites), rgba_roundtrip='PASS', files=manifest),indent=2)+'\n')
print('PASS: 64 sprites, exact PNG32 RGBA roundtrip, isolated walk-only character')
