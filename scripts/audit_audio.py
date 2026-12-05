#!/usr/bin/env python3
"""Inventory native event routing and hash licensed banks; no asset replacement."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
import wave
ROOT=Path(__file__).resolve().parents[1]


def inventory():
    menu='engine/data/system.snd';fight='engine/data/fight.snd';body='engine/chars/goku/kfm.snd';common='engine/data/common.snd'
    routes=[('menu.move',menu,[100,0],'title_info.cursor.move.snd'),
            ('menu.confirm',menu,[100,1],'title_info.cursor.done.snd'),
            ('menu.cancel',menu,[100,2],'title_info.cancel.snd'),
            ('character.select',menu,[100,1],'arcade sound(done)'),
            ('screen.vs',None,None,'No dedicated sound in arcade versus()'),
            ('round.start',fight,[0,1],'round1.snd; numbered rounds 0,1..9'),
            ('round.fight',fight,[1,0],'fight.snd'),
            ('combat.punch',body,[0,0],'CNS PlaySnd, light punch'),
            ('combat.kick',body,[0,1],'CNS PlaySnd, light kick'),
            ('combat.impact',common,[5,0],'CNS HitDef hitsound (common bank)'),
            ('combat.guard',common,[6,0],'CNS HitDef guardsound (common bank)'),
            ('ki.charge',None,None,'State 7000 has no PlaySnd'),
            ('special.fire',None,None,'State 7100 has no PlaySnd'),
            ('round.ko',fight,[2,0],'KO.snd'),
            ('round.victory',fight,[2,3],'p1/p2.win.snd'),
            ('round.defeat',fight,[2,4],'ai.win.snd; arcade result has no dedicated sound')]
    result=[]
    for event,bank,key,binding in routes:
        e=dict(event=event,file=bank,format='snd/wav' if bank else None,volume=100,slot=key,binding=binding,
               status='native' if bank else 'unmapped',author=('SuperFromND' if bank == menu else 'Miguel Young / bundled lifebar contributors' if bank == fight else 'Elecbyte'),license=('CC BY 3.0; engine/LICENSES.txt' if bank in (menu, fight) else 'Elecbyte noncommercial; engine/chars/kfm/readme.txt'),source='IKEMEN GO distribution / existing project',sha256=None)
        if bank:
            data=(ROOT/bank).read_bytes();e['sha256']=hashlib.sha256(data).hexdigest()
            count,offset=struct.unpack_from('<II',data,16)
            for _ in range(count):
                nxt,length,g,n=struct.unpack_from('<4I',data,offset)
                if [g,n]==key:
                    blob=data[offset+16:offset+16+length]
                    e['sample_sha256']=hashlib.sha256(blob).hexdigest()
                    pos = blob.index(b'fmt ')+8
                    tag, channels, rate, byte_rate, align, bits = struct.unpack_from('<HHIIHH',blob,pos)
                    e['pcm']=dict(channels=channels,bits=bits,rate=rate,format_tag=tag)
                    break
                offset=nxt
            else:raise ValueError(f'Missing native sound {event}: {key}')
        result.append(e)
    return dict(version=1,events=result,notes='Inventory only. Null events remain silent; external banks require explicit binding review. Existing native per-controller volumes are preserved.')


if __name__=='__main__':
    print(json.dumps(inventory(),indent=2))
