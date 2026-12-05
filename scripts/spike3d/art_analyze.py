"""Reuse analytical support metric; validate every art PNG and AIR binding."""
from pathlib import Path
base=Path(__file__).with_name('analyze.py')
code=base.read_text().split('# Samples from real engine video')[0]
code=code.replace("evidence/spike3d'","evidence/spike3d-art'").replace("assets-source/spike3d'","assets-source/spike3d-art'").replace("engine/chars/spike3d/","engine/chars/spike3dart/").replace("name=='spike3d'","name=='spike3dart'")
code=code.replace("    with (OUT/label/'trace.csv').open()", "    location=ROOT/'evidence/spike3d/baseline' if label=='baseline' else OUT/label\n    with (location/'trace.csv').open()")
code=code.replace("(OUT/label/'result.json')", "(location/'result.json')")
exec(compile(code,str(base),'exec'))
import sys
sys.path.insert(0,str(ROOT/'scripts'))
from sff_rgba import read_sff
from air_geometry import frames
hashes={};entries=read_sff((ROOT/'engine/chars/spike3dart/fighter.sff').read_bytes(),hashes)
report={}
for action,count in [(0,48),(20,32),(21,32),(200,24)]:
    bounds=[];pixels=[]
    for i in range(count):
        im=Image.open(ROOT/f'assets-source/spike3d-art/{action}/{i:03}.png').convert('RGBA')
        assert im.size==(320,320)
        assert hashes[action,i]==hashlib.sha256(im.tobytes()).hexdigest()
        box=im.getchannel('A').point(lambda a:255 if a>=32 else 0).getbbox()
        assert box and box[0]>0 and box[1]>0 and box[2]<320 and box[3]<320
        bounds.append(box);pixels.append(hashes[action,i])
    report[action]=dict(frames=count,distinct=len(set(pixels)),height_range=[min(b[3]-b[1] for b in bounds),max(b[3]-b[1] for b in bounds)],bottom_range=[min(b[3] for b in bounds),max(b[3] for b in bounds)])
    assert len(set(pixels))>count//3
for _,action,(g,n,x,y,t),flags,boxes in frames((ROOT/'engine/chars/spike3dart/walk.air').read_text()):
    assert (g,n) in entries and (x,y)==(0,0) and not flags
(OUT/'validation.json').write_text(json.dumps(dict(rgba_air='PASS',families=report),indent=2)+'\n')
print(json.dumps(report,indent=2))
# Six representative real-window frames in one sheet, no capture-file sprawl.
import io
import subprocess
sheet=Image.new('RGB',(1440,720),'#242a33')
for row,label in enumerate(('comparison','reversed')):
    for col,sec in enumerate((.35,1.07,2.85 if row==0 else 4.80)):
        data=subprocess.check_output(['ffmpeg','-loglevel','error','-ss',str(sec),'-i',str(OUT/label/'walk.mp4'),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
        im=Image.open(io.BytesIO(data)).convert('RGB');im.thumbnail((480,360))
        sheet.paste(im,(col*480,row*360))
        ImageDraw.Draw(sheet).text((col*480+5,row*360+5),f'{label}: {sec}s',fill='white')
sheet.save(OUT/'engine-samples.png')
