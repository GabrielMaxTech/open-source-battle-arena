"""Presentation regressions, without changing combat rules."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class VisualFixes(unittest.TestCase):
    def test_intro_uses_current_idle_without_kfm_props(self):
        for name in ('goku', 'vegeta', 'piccolo', 'frieza'):
            cns = (ROOT/'engine/chars'/name/'kfm.cns').read_text()
            intro = re.search(r'\[Statedef 191\](.*?)\[Statedef 195\]', cns, re.S)[1]
            self.assertRegex(intro, r'anim = 0\b')
            self.assertNotRegex(intro, r'type = (Explod|HitDef|PlaySnd)')
            self.assertIn('flag = Intro', intro)
            self.assertIn('value = 0', intro)

    def test_specific_portraits_have_only_their_own_pixels(self):
        import json
        import struct
        import sys
        from io import BytesIO
        from PIL import Image
        sys.path.insert(0, str(ROOT/'scripts'))
        from roster_art import drawing
        data = (ROOT/'engine/data/arcade/arcade.sff').read_bytes()
        offset = 512
        pictures = {}
        while offset:
            nxt, size, x, y, group, number = struct.unpack_from('<IIhhHH', data, offset)
            with Image.open(BytesIO(data[offset+32:offset+32+size])) as picture:
                pictures[number] = picture.convert('RGB')
            offset = nxt
        for c in json.loads((ROOT/'assets-source/arcade/catalog.json').read_text()):
            if c['character'] not in ('Piccolo', 'Frieza'):
                continue
            body = drawing(c['character'].lower(), 0, 0)
            body = body.crop(body.getbbox()).resize((34, 41), Image.NEAREST)
            expected = Image.new('RGB', (48, 48), (17, 18, 23))
            expected.paste(body, (7, 3), body)
            self.assertEqual(pictures[c['portrait']].tobytes(), expected.tobytes(), c['id'])
