"""BT3 coverage, family boundaries and distinct generated combat implementations."""
import json
from pathlib import Path
import struct
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from sff_rgba import read_sff


class RosterExpansionTests(unittest.TestCase):
    def test_exact_reference_and_playable_versions(self):
        catalog=json.loads((ROOT/'assets-source/arcade/catalog.json').read_text())
        reference=json.loads((ROOT/'assets-source/arcade/bt3-reference.json').read_text())
        expected={(r['character'],r['version'],f) for r in reference for f in r['forms']}
        actual={(c['character'],c['version'],c['form']) for c in catalog}
        self.assertEqual(actual,expected)
        self.assertEqual(len(catalog),len(actual))
        self.assertEqual(len(actual),161)
        playable={(c['character'],c['version'],c['form']):c['fighter'] for c in catalog if c['available']}
        self.assertEqual(playable,{('Goku','End','Base'):'goku',('Vegeta','End','Base'):'vegeta',
            ('Piccolo','Early','Base'):'piccolo',('Frieza','Z','Final Form'):'frieza'})
        lookup={c['id']:c for c in catalog}
        self.assertEqual(len(lookup),161)
        for c in catalog:
            if c['parent']:
                parent=lookup[c['parent']]
                self.assertEqual((parent['character'],parent['version'],parent['family']),
                                 (c['character'],c['version'],c['family']))
                self.assertFalse(parent['parent'])
            if not c['available']:self.assertFalse(c['fighter'])
        data=(ROOT/'engine/data/arcade/arcade.sff').read_bytes()
        count,offset=struct.unpack_from('<II',data,20)
        portraits=[]
        for _ in range(count):
            nxt,length,x,y,g,n,link,pal=struct.unpack_from('<IIhhHHHB',data,offset)
            portraits.append(n);self.assertGreater(length,897);offset=nxt
        self.assertEqual(portraits,list(range(162)))

    def test_new_fighters_have_independent_art_and_shared_combat_contract(self):
        data={n:(ROOT/f'engine/chars/{n}/fighter.sff').read_bytes() for n in ('goku','vegeta','piccolo','frieza')}
        self.assertEqual(len(set(data.values())),4)
        config=json.loads((ROOT/'assets-source/combat.json').read_text())
        for name in ('piccolo','frieza'):
            folder=ROOT/'engine/chars'/name
            definition=(folder/f'{name}.def').read_text()
            self.assertIn('sprite  = fighter.sff',definition)
            self.assertIn('Elecbyte',definition)
            self.assertTrue((folder/'readme.txt').is_file())
            cns=(folder/'kfm.cns').read_text()
            self.assertIn('value = -1000',cns)
            self.assertIn(f"trigger1 = time = {config[name]['startup']}",cns)
            self.assertIn(f"damage = {config[name]['damage']}, 0",cns)
            self.assertNotIn('HitOverride',cns.split('[Statedef 7100]')[1])
            sprites=read_sff(data[name])
            self.assertIn((7100,0),sprites);self.assertIn((7110,0),sprites)
        # Beams differ in both startup/recovery and actual RGBA artwork.
        self.assertNotEqual(config['piccolo'],config['frieza'])
        hashes=[]
        for name in ('piccolo','frieza'):
            rgba={};read_sff(data[name],rgba);hashes.append(rgba[(7110,0)])
        self.assertNotEqual(*hashes)

if __name__=='__main__':unittest.main()
