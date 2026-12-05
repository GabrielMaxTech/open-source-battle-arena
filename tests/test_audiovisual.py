"""Temporary original fixtures exercise imports without activating unfinished art."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import import_audiovisual as av
from png_pipeline import load_overrides
from sff_rgba import read_sff

class AudiovisualTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
        self.im=Image.new('RGBA',(384,384));ImageDraw.Draw(self.im).rectangle((80,30,300,350),fill=(210,80,30,180))
        self.im.save(self.base/'portrait.png')
    def entry(self,file,**extra):
        return dict(file=file,sha256=av.digest(self.base/file),author='DBZ-MK test',license='MIT',source='temporary original test fixture',**extra)
    def manifest(self,name,**values):
        p=self.base/name;p.write_text(json.dumps(dict(version=1,**values)));return p
    def test_portrait_identity_alpha_hash_and_fallback(self):
        catalog=json.loads((ROOT/'assets-source/arcade/catalog.json').read_text())
        e=self.entry('portrait.png',id=catalog[0]['id'],embedded_numbers=False)
        p=self.manifest('portraits.json',portraits=[e])
        result=av.portraits(p,catalog)
        self.assertEqual(list(result),[catalog[0]['id']])
        for name, im in av.portrait_variants(result[catalog[0]['id']]).items():
            self.assertEqual(im.mode,'RGBA');self.assertEqual(im.getpixel((0,0))[3],0)
        self.assertEqual(av.portraits(self.manifest('empty.json',portraits=[]),catalog),{})
        e['sha256']='0'*64;p.write_text(json.dumps(dict(version=1,portraits=[e])))
        with self.assertRaises(ValueError):av.portraits(p,catalog)
        e['id']='../bad'
        with self.assertRaises(ValueError):av.portraits(p,catalog)
    def test_external_portrait_build_keeps_161_slots_and_full_size_variant(self):
        import build_arcade
        import shutil
        from io import BytesIO
        staged=self.base/'repo';source=staged/'assets-source/arcade'
        shutil.copytree(ROOT/'assets-source/arcade',source)
        catalog=json.loads((source/'catalog.json').read_text())
        im=self.im
        im.save(source/'portraits/portrait.png')
        e=self.entry('portrait.png',id=catalog[0]['id'],embedded_numbers=False)
        (source/'portraits/manifest.json').write_text(json.dumps(dict(version=1,portraits=[e])))
        (staged/'engine/data').mkdir(parents=True)
        original=build_arcade.ROOT
        try:
            build_arcade.ROOT=staged;build_arcade.build()
        finally:build_arcade.ROOT=original
        data=(staged/'engine/data/arcade/arcade.sff').read_bytes()
        offset=512;pictures={}
        while offset:
            nxt,size,x,y,g,n=struct.unpack_from('<IIhhHH',data,offset)
            pictures[n]=Image.open(BytesIO(data[offset+32:offset+32+size])).convert('RGB')
            offset=nxt
        self.assertEqual(len(pictures),163)
        self.assertEqual(pictures[1000+catalog[0]['portrait']].size,(96,96))
        self.assertEqual(pictures[catalog[0]['portrait']].getpixel((0,0)),(17,18,23))
        self.assertIn('portrait_large', (staged/'engine/data/arcade/catalog.lua').read_text())
    def test_native_audio_inventory_is_current(self):
        from audit_audio import inventory
        self.assertEqual(inventory(),json.loads((ROOT/'assets-source/audio/native-events.json').read_text()))

    def test_layered_stage_determinism_and_geometry(self):
        p=self.manifest('stage.json',resolution=[320,240],layers=[self.entry('portrait.png',origin=[192,0],start=[0,0],parallax=[.35,.2]),self.entry('portrait.png',origin=[192,0],start=[0,184],parallax=[1,1])])
        for name in ('one','two'):av.stage(p,self.base/name)
        self.assertEqual((self.base/'one/external.sff').read_bytes(),(self.base/'two/external.sff').read_bytes())
        sprites=read_sff((self.base/'one/external.sff').read_bytes());self.assertEqual(len(sprites),2)
        text=(self.base/'one/external.def').read_text();self.assertIn('zoffset = 190',text);self.assertIn('delta = 0.35,0.2',text)
        with self.assertRaises(FileExistsError):av.stage(p,self.base/'one')
    def test_goku_isolated_rebuild_preserves_air_states_and_fallback(self):
        from air_geometry import frames
        air=(ROOT/'engine/chars/goku/kfm.air').read_text()
        targets={0:'idle',20:'walk_forward',21:'walk_back',200:'basic_attack'}
        seen={};entries=[]
        im=Image.new('RGBA',(320,320));ImageDraw.Draw(im).rectangle((140,155,180,239),fill=(210,80,30,255));im.save(self.base/'frame.png')
        for _,act,values,flags,boxes in frames(air):
            if act in targets and act not in seen:
                seen[act]=True;entries.append(self.entry('frame.png',sprite=list(values[:2]),action=targets[act],origin=[160,240],foot_y=240))
        p=self.manifest('goku.json',fighter='goku',facing='right',model_sheet=self.entry('portrait.png'),frames=entries)
        before=av.digest(ROOT/'engine/chars/goku/fighter.sff')
        av.goku(p,self.base/'sources',ROOT)
        overrides=load_overrides(ROOT,'goku',manifest_path=self.base/'sources/manifest.json')
        self.assertGreater(len(overrides),4)
        command=[sys.executable,str(ROOT/'scripts/build_characters.py'),'--fighters','goku','--goku-art-source',str(self.base/'sources'),'--output-root',str(self.base/'chars')]
        subprocess.run(command,check=True,capture_output=True)
        first=av.digest(self.base/'chars/goku/fighter.sff')
        for name in ('kfm.air','kfm.cns','kfm.cmd','kfm.snd'):
            self.assertEqual((self.base/'chars/goku'/name).read_bytes(),(ROOT/'engine/chars/goku'/name).read_bytes())
        subprocess.run(command,check=True,capture_output=True)
        self.assertEqual(first,av.digest(self.base/'chars/goku/fighter.sff'))
        self.assertEqual(before,av.digest(ROOT/'engine/chars/goku/fighter.sff'))
        entries[0]['origin']=[0,0];p.write_text(json.dumps(dict(version=1,fighter='goku',facing='right',model_sheet=self.entry('portrait.png'),frames=entries)))
        with self.assertRaises(ValueError):av.goku(p,self.base/'bad',ROOT)
    def test_native_audio_menu_combat_import_and_existing_fallback(self):
        # Reuse licensed distributed samples in temp, no arbitrary replacement sounds.
        entries=[]
        for event,bank,key in [('menu.move','engine/data/system.snd',(100,0)),('combat.punch','engine/chars/goku/kfm.snd',(0,0))]:
            data=(ROOT/bank).read_bytes();count,offset=struct.unpack_from('<II',data,16)
            for _ in range(count):
                nxt,length,g,n=struct.unpack_from('<4I',data,offset)
                if (g,n)==key:break
                offset=nxt
            else:self.fail('Missing native sample')
            name=event+'.wav';(self.base/name).write_bytes(data[offset+16:offset+16+length])
            entry=self.entry(name,event=event,slot=list(key),format='wav',volume=100)
            entry.update(author='SuperFromND' if event.startswith('menu') else 'Elecbyte', license='CC BY 3.0' if event.startswith('menu') else 'Elecbyte noncommercial', source=bank)
            entries.append(entry)
        p=self.manifest('audio.json',events=entries)
        av.audio(p,self.base/'audio')
        data=(self.base/'audio/external.snd').read_bytes();self.assertEqual(struct.unpack_from('<I',data,16)[0],2)
        offset=24
        for e in entries:
            nxt,length,g,n=struct.unpack_from('<4I',data,offset)
            self.assertEqual([g,n],e['slot']);self.assertEqual(data[offset+16:offset+16+length],(self.base/e['file']).read_bytes());offset=nxt
        with self.assertRaises(FileExistsError):av.audio(p,self.base/'audio')
        entries[0]['volume']=0
        p.write_text(json.dumps(dict(version=1,events=entries)))
        av.audio(p,self.base/'muted')
        muted=(self.base/'muted/external.snd').read_bytes()
        _,length,_,_=struct.unpack_from('<4I',muted,24)
        from io import BytesIO
        with wave.open(BytesIO(muted[40:40+length])) as w:
            self.assertEqual(set(w.readframes(w.getnframes())),{0})
        entries[1]['event']=entries[0]['event']
        p.write_text(json.dumps(dict(version=1,events=entries)))
        with self.assertRaises(ValueError):av.audio(p,self.base/'duplicate')

if __name__=='__main__':unittest.main()
