"""Measure engine-space support targets, retention drift and asset footprint.

Rig targets are independent of raster alpha: do not label them human foot
tracking or artistic approval. Exclude push/wall/entry frames explicitly.
"""
import csv
import hashlib
import json
from pathlib import Path
import statistics
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'evidence/spike3d'
targets=json.loads((ROOT/'assets-source/spike3d/feet.json').read_text())
feet={(r['action'],r['frame'],r['foot']):r for r in targets}
results={}
for label in ('comparison','reversed','baseline'):
    with (OUT/label/'trace.csv').open() as f: rows=list(csv.DictReader(f))
    report=json.loads((OUT/label/'result.json').read_text())
    stats={}
    for player,name in enumerate(report['fighters'],1):
        own=[r for r in rows if int(r['player'])==player and r['roundstate']=='2']
        residual=[]; excluded=0; holds=[]; run=0; maxrun=0
        for a,b in zip(own,own[1:]):
            action=int(a['action']); next_action=int(b['action'])
            if action not in (20,21) or next_action!=action or int(b['tick'])!=int(a['tick'])+1:
                maxrun=max(maxrun,run); run=0; continue
            speed=2.8 if action==20 else -2.5
            face=int(a['facing']); dx=float(b['x'])-float(a['x'])
            if int(b['facing'])!=face or abs(dx-face*speed)>.001:
                excluded+=1; maxrun=max(maxrun,run); run=0; continue
            if name=='spike3d':
                i,j=int(a['image']),int(b['image'])
                if j!=(i+1)%32:
                    excluded+=1; continue
                for side in ('near','far'):
                    f0,f1=feet[action,i,side],feet[action,j,side]
                    if f0['support'] and f1['support']:
                        residual.append(abs(dx+face*(f1['x_px']-f0['x_px'])))
            else:
                start=20 if action==20 else 36
                i,j=(int(a['image'])-start)//4,(int(b['image'])-start)//4
                if i==j:
                    holds.append(abs(dx)); run+=abs(dx)
                else:
                    maxrun=max(maxrun,run); run=0
        maxrun=max(maxrun,run)
        stats[f'{player}:{name}']=dict(support_target_pairs=len(residual),
            support_target_max_drift_px=max(residual,default=None),
            support_target_mean_drift_px=statistics.mean(residual) if residual else None,
            excluded_transition_push_or_wall_pairs=excluded,
            same_pose_pairs=len(holds),max_same_pose_translation_px=maxrun)
    results[label]=dict(engine=report,feet=stats)

bounds=[]; distinct={}
for action in (20,21):
    hashes=set()
    for path in sorted((ROOT/'assets-source/spike3d'/str(action)).glob('*.png')):
        im=Image.open(path).convert('RGBA')
        opaque=im.getchannel('A').point(lambda a:255 if a>=32 else 0).getbbox()
        bounds.append(dict(action=action,frame=path.stem,opaque_bounds=opaque))
        hashes.add(hashlib.sha256(im.tobytes()).hexdigest())
    distinct[action]=len(hashes)
results['assets']=dict(distinct_rgba_frames=distinct,opaque_bottom_range=[min(r['opaque_bounds'][3] for r in bounds),max(r['opaque_bounds'][3] for r in bounds)],
    opaque_height_range=[min(r['opaque_bounds'][3]-r['opaque_bounds'][1] for r in bounds),max(r['opaque_bounds'][3]-r['opaque_bounds'][1] for r in bounds)],
    sff_bytes=(ROOT/'engine/chars/spike3d/fighter.sff').stat().st_size,
    source_bounds=bounds)
results['method_limit']='Foot drift uses analytical rig support targets + recorded engine world position/facing, not raster foot tracking. Excludes entry, direction changes and push/wall clipping. Held-pose drift measures image features, not identified support feet.'
(OUT/'analysis.json').write_text(json.dumps(results,indent=2)+'\n')
# Samples from real engine video, not composed sprites on a stage.
import subprocess
sheet=Image.new('RGB',(4*480,2*360))
for row,label in enumerate(('comparison','reversed')):
    for col,sec in enumerate((.15,.30,.45,.58)):
        if label=='reversed':
            sec += .85+.952+.15  # P2 walks after P1's forward/back pair.
        path=OUT/label/f'sample-{col}.png'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(OUT/label/'walk.mp4'),'-ss',str(sec),'-frames:v','1',str(path)],check=True)
        im=Image.open(path).convert('RGB')
        im.thumbnail((480,360))
        sheet.paste(im,(col*480,row*360))
        ImageDraw.Draw(sheet).text((col*480+5,row*360+5),f'{label} {sec}s',fill='white')
sheet.save(OUT/'engine-samples.png')
print(json.dumps({label:results[label]['feet'] for label in ('comparison','reversed','baseline')},indent=2))
