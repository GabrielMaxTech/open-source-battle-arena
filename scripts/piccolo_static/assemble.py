"""Static atlas inspection only. No rig, animation, active asset or generated drawing."""
from pathlib import Path
from collections import deque, Counter
import hashlib
import json
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'assets-source/sprites/piccolo/reference/Folha de Sprites do Guerreiro Namekuseijin.png'
OUT = ROOT / 'evidence/piccolo-static'
OUT.mkdir(exist_ok=True)
(OUT / 'parts').mkdir(exist_ok=True)
im = Image.open(SRC).convert('RGBA')
w, h = im.size
alpha = im.getchannel('A')
remaining = bytearray(v >= 128 for v in alpha.getdata())
components = []
for start in range(w*h):
    if not remaining[start]:
        continue
    remaining[start] = 0
    queue = deque([start])
    pixels = []
    while queue:
        p = queue.popleft()
        pixels.append(p)
        x, y = p % w, p // w
        neighbors = ([p-1] if x else []) + ([p+1] if x < w-1 else []) + ([p-w] if y else []) + ([p+w] if y < h-1 else [])
        for n in neighbors:
            if remaining[n]:
                remaining[n] = 0
                queue.append(n)
    if len(pixels) > 250:
        xs, ys = [p % w for p in pixels], [p // w for p in pixels]
        components.append(([min(xs), min(ys), max(xs)+1, max(ys)+1], pixels))
components.sort(key=lambda c: (c[0][1]//160, c[0][0]))
catalog = Image.new('RGBA', im.size, (55,55,55,255))
catalog.alpha_composite(im)
draw = ImageDraw.Draw(catalog)
records, pieces = [], {}
for idx, (box, pixels) in enumerate(components):
    # Expand by two pixels to retain the source's antialiased alpha edge.
    box = [max(0,box[0]-2), max(0,box[1]-2), min(w,box[2]+2), min(h,box[3]+2)]
    crop = im.crop(box)
    mask = Image.new('L', crop.size)
    for p in pixels:
        mask.putpixel((p%w-box[0],p//w-box[1]),255)
    mask = mask.filter(ImageFilter.MaxFilter(5))
    # Retain original RGBA inside the isolated component; zero alpha elsewhere.
    ca = crop.getchannel('A')
    ca.putdata([a if m else 0 for a,m in zip(ca.getdata(),mask.getdata())])
    crop.putalpha(ca)
    crop.save(OUT / 'parts' / f'{idx:02}.png')
    pieces[idx] = crop
    records.append({'id':idx,'box_xyxy':box,'file':f'parts/{idx:02}.png'})
    draw.rectangle(box, outline='cyan', width=2)
    draw.text((box[0]+3,box[1]+3),str(idx),fill='white',stroke_width=2,stroke_fill='black')
catalog.convert('RGB').save(OUT/'catalog.png')
# Native resolution pieces, translation only. Near/far refer to camera depth.
placements = [
    (33,'far_leg_and_boot',330,365),
    (21,'far_arm_and_fist',410,205),
    (28,'near_leg_and_boot',210,365),
    (14,'torso',290,170),
    (19,'near_arm_and_fist',225,205),
    (1,'head',298,75),
]
canvas = Image.new('RGBA',(800,820))
for idx,name,x,y in placements:
    canvas.alpha_composite(pieces[idx],(x,y))
canvas.save(OUT/'idle-static-native.png')
bounds = canvas.getbbox()
body = canvas.crop(bounds)
game = Image.new('RGBA',(320,320))
small = body.resize((round(body.width*80/body.height),80),Image.LANCZOS)
game.alpha_composite(small,(160-small.width//2,160))
game.save(OUT/'idle-static-game.png')
def backed(img):
    bg = Image.new('RGBA',img.size,(65,68,75,255));bg.alpha_composite(img);return bg.convert('RGB')
backed(canvas).save(OUT/'preview-native.png')
backed(game).save(OUT/'preview-game.png')
ref=Image.open(ROOT/'assets-source/sprites/piccolo/reference/idle-external-original.png').convert('RGBA')
comparison=Image.new('RGB',(1600,850),(65,68,75))
for source,x in [(ref,0),(body,800)]:
    source=source.crop(source.getbbox());source=source.resize((round(source.width*720/source.height),720),Image.LANCZOS)
    comparison.paste(source,(x+(800-source.width)//2,820-source.height),source)
d=ImageDraw.Draw(comparison);d.text((20,20),'Original reference',fill='white');d.text((820,20),'Static assembly - approval pending',fill='white')
comparison.save(OUT/'comparison.png')
json.dump({'source':str(SRC.relative_to(ROOT)),'sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'size':[w,h],'alpha_histogram':dict(Counter(alpha.getdata())),'extraction':'alpha>=128 components; 2px edge margin; source alpha retained inside mask; no resampling','parts':records,'placements_back_to_front':[dict(id=i,name=n,xy=[x,y]) for i,n,x,y in placements],'native_bounds':bounds,'game':{'canvas':[320,320],'origin':[160,240],'height':80},'status':'STATIC_ONLY_PENDING_APPROVAL'},open(OUT/'inspection.json','w'),indent=2)
