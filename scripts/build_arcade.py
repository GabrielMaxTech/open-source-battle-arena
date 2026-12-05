#!/usr/bin/env python3
"""Build original arcade placeholders/SFF and Lua catalog from declarative JSON."""
import json
import random
import hashlib
import struct
from pathlib import Path
from PIL import Image, ImageDraw
from build_characters import pcx
ROOT = Path(__file__).resolve().parents[1]

def build():
    catalog = json.loads((ROOT/'assets-source/arcade/catalog.json').read_text())
    ids = [c['id'] for c in catalog]
    identities = [(c['character'], c['variant']) for c in catalog]
    if len(set(ids)) != len(ids) or len(set(identities)) != len(ids):
        raise ValueError('Duplicate catalog identity')
    if [c['order'] for c in catalog] != list(range(1, len(catalog)+1)):
        raise ValueError('Catalog order must be contiguous')
    if sorted(c['fighter'] for c in catalog if c['available']) != ['frieza', 'goku', 'piccolo', 'vegeta']:
        raise ValueError('Expected four implemented fighters')
    playable = {(c['character'], c['version'], c['form']): c['fighter'] for c in catalog if c['available']}
    if playable != {('Goku','End','Base'):'goku', ('Vegeta','End','Base'):'vegeta',
                    ('Piccolo','Early','Base'):'piccolo', ('Frieza','Z','Final Form'):'frieza'}:
        raise ValueError('Playable slot does not match implemented version')
    if any(c['fighter'] for c in catalog if not c['available']):
        raise ValueError('Locked entries must not reference combat definitions')
    if any(c['portrait'] != c['order'] for c in catalog):
        raise ValueError('Portrait index must match generated catalog order')
    reference = json.loads((ROOT/'assets-source/arcade/bt3-reference.json').read_text())
    expected = {(r['character'], r['version'], f) for r in reference for f in r['forms']}
    actual = {(c['character'], c['version'], c['form']) for c in catalog}
    if actual != expected or len(actual) != len(catalog):
        raise ValueError('Catalog differs from audited BT3 reference')
    lookup = {c['id']: c for c in catalog}
    for c in catalog:
        if c['parent'] and (c['parent'] not in lookup or lookup[c['parent']]['family'] != c['family']):
            raise ValueError('Transformation belongs to a different version')
    opponents = json.loads((ROOT/'assets-source/arcade/opponents.json').read_text())
    enabled = {c['fighter'] for c in catalog if c['available']}
    if set(opponents) != enabled or any(v not in enabled for v in opponents.values()):
        raise ValueError('Every playable fighter needs an implemented CPU opponent')
    from import_audiovisual import portraits, portrait_variants
    manifest = ROOT/"assets-source/arcade/portraits/manifest.json"
    external = portraits(manifest, catalog) if manifest.exists() else {}
    images = []
    rng = random.Random(8)
    stone = Image.new('RGB', (320,240))
    draw = ImageDraw.Draw(stone)
    for y in range(240):
        for x in range(320):
            n = rng.randrange(9)
            stone.putpixel((x,y),(18+n,19+n,24+n))
    for y in range(0,240,24):
        draw.line((0,y,319,y), fill=(7,8,11))
        draw.line((0,y+1,319,y+1),fill=(46,43,44))
        for x in range(-40 if y%48 else 0,320,80):
            draw.line((x,y,x,y+23),fill=(9,10,14))
    for x in (4,308):
        draw.rectangle((x,0,x+7,239),fill=(52,45,38))
        draw.line((x,0,x,239),fill=(137,106,59))
    images.append(stone)
    for c in catalog:
        im = Image.new('RGB',(48,48),(17,18,23)); d=ImageDraw.Draw(im)
        enabled=c['available']; goku=c['fighter']=='goku'
        cloth=(207,105,37) if goku else (55,82,148)
        skin=(225,169,117) if enabled else (63,66,72)
        if not enabled: cloth=(35,38,45)
        d.rectangle((2,2,45,45), outline=(68,58,45) if enabled else (34,35,40))
        d.polygon([(4,47),(8,35),(18,31),(29,31),(40,35),(44,47)],fill=cloth)
        d.rectangle((20,26,27,35),fill=skin)
        d.polygon([(16,12),(31,12),(33,24),(28,30),(20,30),(15,23)],fill=skin)
        hair=(8,9,15) if enabled else (41,44,50)
        points=([(13,20),(8,15),(15,15),(11,8),(20,11),(24,2),(27,10),(36,6),(32,14),(39,15),(32,20),(28,15),(24,20),(20,15)] if goku else
                [(15,20),(13,10),(17,12),(18,2),(22,8),(25,1),(28,8),(32,3),(34,13),(32,20),(27,15),(24,21),(21,15)])
        d.polygon(points,fill=hair)
        if enabled:
            d.line((17,21,21,22),fill=(16,17,24));d.line((27,22,31,21),fill=(16,17,24))
            d.line((21,27,27,27),fill=(102,65,52))
            d.polygon([(15,33),(24,42),(33,33),(29,46),(19,46)],fill=(24,30,58))
            d.line((8,40,17,44),fill=(245,164,60) if goku else (180,183,166))
        # All placeholders carry a family color and a compact unique slot label.
        # These are deliberately schematic, not extracted BT3 portraits.
        family_color = tuple(70 + b % 100 for b in hashlib.sha256(c['character'].encode()).digest()[:3])
        if not enabled:
            d.rectangle((6,36,41,46), fill=family_color)
        if c['character'] in ('Piccolo', 'Frieza'):
            # Replace the placeholder entirely before compositing this family.
            im = Image.new('RGB',(48,48),(17,18,23)); d=ImageDraw.Draw(im)
            from roster_art import drawing
            body=drawing('piccolo' if c['character']=='Piccolo' else 'frieza',0,0)
            body=body.crop(body.getbbox()).resize((34,41),Image.NEAREST)
            im.paste(body,(7,3),body)
        # Slot numbers belong to interface chrome, never to portrait pixels.
        if c["id"] in external:
            source = portrait_variants(external[c["id"]])["grid"]
            im = Image.new("RGB", (48,48), (17,18,23))
            im.paste(source, (0,0), source)
        images.append(im)
    numbers = list(range(len(images)))
    for c in catalog:
        if c['id'] in external:
            c['portrait_large'] = 1000+c['portrait']
            picture = portrait_variants(external[c['id']])['large']
            im = Image.new('RGB', (96,96), (17,18,23)); im.paste(picture,(0,0),picture)
            images.append(im); numbers.append(c['portrait_large'])
    out=ROOT/'engine/data/arcade';out.mkdir(exist_ok=True)
    chunks=[]; offset=512
    for i,im in enumerate(images):
        indexed=im.quantize(colors=254,dither=Image.NONE)
        # Reserve transparency index 0; the pictures themselves are opaque.
        palette=[(0,0,0)]+list(zip(*[iter(indexed.getpalette()[:762])]*3))
        data=pcx(bytes(v+1 for v in indexed.getdata()),palette,im.width,im.height)
        nxt=offset+32+len(data) if i<len(images)-1 else 0
        chunks.append(struct.pack('<IIhhHHHB',nxt,len(data),0,0,0,numbers[i],0,0)+bytes(13)+data)
        offset+=32+len(data)
    header=b'ElecbyteSpr\0'+bytes((0,1,0,1))+struct.pack('<IIII',1,len(images),512,32)+bytes(480)
    (out/'arcade.sff').write_bytes(header+b''.join(chunks))
    lines=['-- Generated by scripts/build_arcade.py; edit assets-source/arcade/catalog.json.', 'return {']
    for c in catalog:
        fields=[]
        for k,v in c.items():
            val=('true' if v else 'false') if isinstance(v,bool) else str(v) if isinstance(v,int) else json.dumps(v)
            fields.append(k+' = '+val)
        lines.append('  {'+', '.join(fields)+'},')
    (out/'catalog.lua').write_text('\n'.join(lines)+'\n}\n')
    (out/'opponents.lua').write_text('-- Generated from assets-source/arcade/opponents.json\nreturn {\n'+
        ''.join(f'  {k} = "{v}",\n' for k,v in opponents.items())+'}\n')
    print(f'Built {len(catalog)} catalog portraits and original stone background')

if __name__=='__main__': build()
