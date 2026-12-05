#!/usr/bin/env python3
"""Export existing SFF/AIR/SND content for the browser; never modify native assets.

KFM-derived animation/collision/audio data retains its noncommercial license.
Only our generated PNG32 SFF subset and the arena's PCX SFF v1 are accepted.
"""
from pathlib import Path
from io import BytesIO
import hashlib
import json
import re
import shutil
import struct
from PIL import Image
from air_geometry import frames

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'web/public/game'
FIGHTERS = ('goku', 'vegeta', 'piccolo', 'frieza')
NORMALS = (200,210,230,240,400,410,430,440,600,610,630,640)


def sprites_v2(path):
    data = path.read_bytes()
    if data[:16] != b'ElecbyteSpr\0'+bytes((0,1,0,2)):
        raise ValueError('Expected generated PNG32 SFF')
    table, count, _, _, start, _, _, _ = struct.unpack_from('<8I', data, 36)
    decoded = []
    for i in range(count):
        g,n,w,h,x,y,link,fmt,depth,offset,length,_,_ = struct.unpack_from('<HHHHhhHBBIIHH',data,table+28*i)
        if length:
            if fmt != 12 or depth != 32: raise ValueError('Expected PNG32')
            image = Image.open(BytesIO(data[start+offset+4:start+offset+length])).convert('RGBA')
        else:
            image = decoded[link]
        decoded.append(image)
        yield f'{g},{n}', x, y, image


def export_fighter(name):
    folder = ROOT/'engine/chars'/name
    result = {}; pages = []; sheet = Image.new('RGBA',(2048,2048))
    x=y=row=0; page=0; dedup={}
    for key, ox, oy, image in sprites_v2(folder/'fighter.sff'):
        bounds=image.getbbox() or (0,0,1,1)
        crop=image.crop(bounds); w,h=crop.size
        identity=(crop.size,hashlib.sha256(crop.tobytes()).hexdigest())
        if identity not in dedup:
            if x+w+2>2048: x=0; y+=row+2; row=0
            if y+h+2>2048:
                sheet.save(OUT/f'{name}-{page}.png'); pages.append(f'{name}-{page}.png')
                sheet=Image.new('RGBA',(2048,2048)); x=y=row=0; page+=1
            sheet.paste(crop,(x,y)); dedup[identity]=(page,x,y,w,h)
            x+=w+2; row=max(row,h)
        result[key]={'rect':dedup[identity], 'origin':[ox-bounds[0],oy-bounds[1]]}
    sheet.save(OUT/f'{name}-{page}.png'); pages.append(f'{name}-{page}.png')
    air=(folder/'kfm.air').read_text(encoding='utf-8-sig')
    actions={}; loops={}; current=None; index=0
    for line in air.splitlines():
        code=line.split(';')[0].strip()
        match=re.match(r'\[Begin Action\s+(\d+)\]',code,re.I)
        if match: current=int(match[1]); index=0
        elif code.lower()=='loopstart': loops[current]=index
        elif re.match(r'-?\d+\s*,\s*-?\d+\s*,',code): index+=1
    for _, action, (g,n,dx,dy,ticks), flags, boxes in frames(air):
        if g>=0 and f'{g},{n}' not in result: raise ValueError(f'Missing {name} sprite {g},{n}')
        actions.setdefault(str(action),{'loop':loops.get(action,0),'frames':[]})['frames'].append({
            'sprite':f'{g},{n}', 'offset':[dx,dy], 'ticks':ticks,
            'flipX':'H' in flags.upper(),'flipY':'V' in flags.upper(),
            'hit':boxes[1], 'hurt':boxes[2]})
    cns=(folder/'kfm.cns').read_text(encoding='utf-8-sig')
    moves={}
    for action in NORMALS:
        block=re.search(rf'\[Statedef {action}\](.*?)(?=\[Statedef |\Z)',cns,re.S)[1]
        def scalar(key, fallback):
            m=re.search(rf'^\s*{re.escape(key)}\s*=\s*(-?[\d.]+)',block,re.M|re.I)
            return float(m[1]) if m else fallback
        guard=re.search(r'^guardflag\s*=\s*(\w+)',block,re.M|re.I)
        moves[str(action)]={'damage':scalar('damage',30),'stun':scalar('ground.hittime',14),
            'push':abs(scalar('ground.velocity',-4)), 'pause':scalar('pausetime',8),
            'guard':guard[1] if guard else 'MA'}
    return {'pages':pages,'sprites':result,'actions':actions,'moves':moves,
        'source':{'sff':hashlib.sha256((folder/'fighter.sff').read_bytes()).hexdigest(),
                  'air':hashlib.sha256((folder/'kfm.air').read_bytes()).hexdigest()}}


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'version':1,'fighters':{},'combat':json.loads((ROOT/'assets-source/combat.json').read_text()),
        'catalog':json.loads((ROOT/'assets-source/arcade/catalog.json').read_text()),
        'opponents':{'goku':'vegeta','vegeta':'goku','piccolo':'frieza','frieza':'piccolo'},
        'license':'KFM-derived animations, collisions and audio: noncommercial. See licenses/.'}
    for name in FIGHTERS:
        manifest['fighters'][name]=export_fighter(name)
        print('Exported',name)
    # Preserve the exact original arena pixels by decoding the generated PCX SFF.
    data=(ROOT/'engine/stages/obsidian.sff').read_bytes(); offset=512
    for i in range(2):
        nxt,size,ox,oy,g,n,_,_=struct.unpack_from('<IIhhHHHB',data,offset)
        with Image.open(BytesIO(data[offset+32:offset+32+size])) as image:
            image.convert('RGB').save(OUT/f'arena-{n}.png')
        offset=nxt
    snd=(ROOT/'engine/chars/goku/kfm.snd').read_bytes()
    count,offset=struct.unpack_from('<II',snd,16); sounds={}
    for _ in range(count):
        nxt,length,group,number=struct.unpack_from('<IIII',snd,offset)
        audio=snd[offset+16:offset+16+length]
        if audio[:4]!=b'RIFF': raise ValueError('Expected WAV in SND')
        filename=f'sound-{group}-{number}.wav'; (OUT/filename).write_bytes(audio)
        sounds[f'{group},{number}']=filename; offset=nxt
    manifest['sounds']=sounds
    licenses=OUT/'licenses'; licenses.mkdir(exist_ok=True)
    for source,name in [('LICENSE','PROJECT-LICENSE.txt'),('engine/LICENSES.txt','IKEMEN-LICENSES.txt'),
                        ('engine/chars/goku/readme.txt','KFM-readme.txt'),('docs/ASSETS.md','ASSETS.md'),
                        ('docs/ART_PROVENANCE.md','ART_PROVENANCE.md')]:
        shutil.copy2(ROOT/source,licenses/name)
    (OUT/'manifest.json').write_text(json.dumps(manifest,separators=(',',':')))
    print('Browser assets ready:',OUT)

if __name__=='__main__': main()
