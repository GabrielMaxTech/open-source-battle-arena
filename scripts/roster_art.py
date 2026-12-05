"""Original geometric Piccolo/Freeza placeholders, driven by inherited AIR poses.

No external artwork. PNG sources and manifests are rebuilt with the characters.
KFM supplies collision/timing semantics; artwork has independent silhouettes.
"""
import hashlib
import json
import math
from PIL import Image, ImageDraw
from prepare_character_art import compensate


def drawing(name, action, frame):
    im = Image.new('RGBA', (120, 120))
    d = ImageDraw.Draw(im)
    green = (95, 173, 69, 255); purple = (99, 49, 137, 255)
    white = (226, 225, 234, 255); pink = (208, 117, 159, 255)
    ink = (33, 27, 48, 255)
    piccolo = name == 'piccolo'
    skin = green if piccolo else white
    cloth = purple if piccolo else white
    def limb(a, b, width, color):
        d.line((*a, *b), fill=ink, width=width+2)
        d.line((*a, *b), fill=color, width=width)
        r=width//2;d.ellipse((b[0]-r,b[1]-r,b[0]+r,b[1]+r),fill=color)
    crouch = action in (11,400,410,430,440)
    bob = (frame % 3) if action in (0,20,21) else 0
    y = 21 + bob + (17 if crouch else 0)
    walk = (7 if frame % 2 else -5) if action in (20,21,100) else 0
    punch = action in (200,210,400,410,600,610,1000,1010,1020,7100) and frame > 0
    kick = action in (230,240,430,440,630,640) and frame > 0
    guard = 120 <= action <= 152
    if not piccolo:
        # Curled tail stays behind the body and survives every inherited pose.
        d.line([(51,y+46),(31,y+58),(18,y+52),(13,y+37),(20,y+31)],fill=ink,width=9)
        d.line([(51,y+46),(31,y+58),(18,y+52),(13,y+37),(20,y+31)],fill=white,width=6)
        d.ellipse((16,y+27,24,y+35),fill=purple)
    limb((50,y+53),(41-walk,106),9 if piccolo else 7,cloth)
    limb((63,y+53),(94,y+61) if kick else (70+walk,106),9 if piccolo else 7,cloth)
    d.polygon([(43,y+20),(66,y+20),(69,y+54),(45,y+54)],fill=ink)
    d.polygon([(46,y+21),(64,y+21),(66,y+52),(47,y+52)],fill=cloth)
    if piccolo:
        d.polygon([(45,y+21),(55,y+32),(64,y+21)],fill=green)
        d.rectangle((44,y+47,67,y+52),fill=(64,136,188,255))
    else:
        d.ellipse((47,y+24,64,y+38),fill=purple)
        d.ellipse((47,y+49,54,y+58),fill=purple)
        d.ellipse((60,y+49,67,y+58),fill=purple)
    limb((44,y+24),(36,y+44),7,skin)
    hand=(91,y+26) if punch else (77,y+9) if guard else (73,y+40)
    if action==7100 and frame==0:hand=(66,y+3)
    limb((66,y+24),hand,7,skin)
    d.ellipse((45,y-2,68,y+21),fill=ink)
    d.ellipse((47,y,67,y+19),fill=skin)
    if piccolo:
        d.polygon([(47,y+5),(35,y),(45,y+14)],fill=green)
        d.polygon([(66,y+5),(78,y),(68,y+14)],fill=green)
        d.line([(51,y+1),(48,y-9),(42,y-12)],fill=green,width=2)
        d.line([(61,y+1),(64,y-9),(69,y-12)],fill=green,width=2)
        for offset in (0,4,8):d.line((38,y+29+offset,42,y+30+offset),fill=pink,width=2)
    else:
        d.ellipse((50,y,65,y+9),fill=purple)
        d.line((48,y+9,48,y+17),fill=purple,width=2)
    d.line((57,y+11,64,y+10),fill=ink,width=2)
    d.point((63,y+11),fill=(220,56,75,255))
    d.line((59,y+16,65,y+16),fill=ink)
    d.line((35-walk,109,48-walk,109),fill=(145,100,57,255) if piccolo else white,width=5)
    if not kick:d.line((66+walk,109,80+walk,109),fill=(145,100,57,255) if piccolo else white,width=5)
    if action in (5100,5110,5120,5170):
        im=im.rotate(90,expand=False)
    return im


def prepare(root, name, poses, entries, unboxed_body=()):
    folder=root/'assets-source/sprites'/name
    folder.mkdir(parents=True,exist_ok=True)
    records=[]
    # All generated body bindings use the established 320x320 normalized canvas.
    for key in entries:
        g,i=key; pose=poses.get(key)
        if g not in (30000,7000,7100) and key not in ((9000,0),(9000,1)) and key not in unboxed_body:
            continue
        boxes,dx,dy,flags,action,frame = pose if pose else ({1:[],2:[(-12,-80,12,0)]},0,0,'',g,i)
        image=drawing(name,action,frame)
        bbox=image.getbbox();image=image.crop(bbox)
        body=boxes[2]
        left=min(b[0] for b in body);top=min(b[1] for b in body)
        right=max(b[2] for b in body);bottom=max(b[3] for b in body)
        # Slightly taller/slimmer Piccolo; Freeza's tail gives a wider silhouette.
        width=max(26,right-left+1)+(4 if name=='frieza' else 0)
        height=max(24,bottom-top+1)+(5 if name=='piccolo' else 0)
        image=image.resize((width,height),Image.NEAREST)
        canvas=Image.new('RGBA',(320,320));d=ImageDraw.Draw(canvas)
        canvas.paste(image,(160+(left+right-width)//2,240+bottom-height+1),image)
        # Hands/feet extend to actual hit reach; AIR collision ownership unchanged.
        color=(95,173,69,255) if name=='piccolo' else (226,225,234,255)
        for l,t,r,b in boxes[1]:
            cy=(t+b)//2;d.line((160+right,240+cy,160+r,240+cy),fill=color,width=6)
        # Inherited attack/recoil poses include outlying limbs. Extend the closest
        # visible body part to each uncovered limb envelope rather than stretching
        # the entire torso across the attack reach.
        for l,t,r,b in boxes[2]:
            region=canvas.getchannel('A').crop((160+l,240+t,161+r,241+b))
            if region.getbbox() is None:
                tx,ty=160+(l+r)//2,240+(t+b)//2
                occupied=[(x,y) for y in range(240+top-6,241+bottom)
                          for x in range(160+left-6,167+right) if canvas.getpixel((x,y))[3]]
                ax,ay=min(occupied,key=lambda p:(p[0]-tx)**2+(p[1]-ty)**2)
                d.line((ax,ay,tx,ty),fill=color,width=6)
                d.ellipse((tx-3,ty-3,tx+3,ty+3),fill=color)
        canvas=compensate(canvas,dx,dy,flags)
        path=folder/f'{g}-{i}.png';canvas.save(path)
        bounds=canvas.getbbox()
        records.append(dict(sprite=list(key),file=path.name,origin=[160,240],organic=True,
                            normalized_bounds=[bounds[0]-160,bounds[1]-240,bounds[2]-160,bounds[3]-240],
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (folder/'manifest.json').write_text(json.dumps(dict(version=1,facing='right',generator='scripts/roster_art.py',frames=records),indent=2)+'\n')


def effect(name,g,i):
    """Beam artwork keeps the shared collision envelope; no commercial sprites."""
    im=Image.new('RGBA',(160,160));d=ImageDraw.Draw(im)
    if g==7110:
        color=(247,203,79,255) if name=='piccolo' else (239,77,172,255)
        d.line((55,110,105,110),fill=color,width=7 if name=='piccolo' else 3)
        d.line((59,110,105,110),fill=(255,250,224,255),width=2)
        if name=='piccolo':
            pts=[(x,110+round(7*math.sin((x+i*6)/4))) for x in range(55,106)]
            d.line(pts,fill=(191,113,243,255),width=2)
        else:d.polygon([(98,103),(108,110),(98,117),(102,110)],fill=color)
    elif g in (7120,7020):
        color=(247,203,79,255) if name=='piccolo' else (239,77,172,255)
        if g==7120:
            r=9+i*7;d.ellipse((80-r,110-r,80+r,110+r),outline=color,width=3)
        else:d.ellipse((56-i*3,24-i*2,104+i*3,110),outline=color,width=2)
    else:return None
    return im
