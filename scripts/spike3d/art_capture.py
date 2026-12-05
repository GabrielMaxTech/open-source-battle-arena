"""Reuse X11 capture harness; exercise all three art families, both facings.
Temporary key bindings make automated evidence independent of custom controls.
"""
from pathlib import Path
base=Path(__file__).with_name('capture.py')
code=base.read_text().replace("evidence/spike3d'","evidence/spike3d-art'").replace("'spike3d'","'spike3dart'")
code=code.replace("for repeat in range(3):", "time.sleep(.9)\n            for _ in range(3):\n                hold('r' if args.reverse else 'a', .05); time.sleep(.5)\n            for repeat in range(3):")
# Rebind the TEMPORARY config only; saved user controls are hash-checked.
needle="    def rows():"
code=code.replace(needle,"""    text=cfg.read_text()
    keys={'Keys_P1':{'left':'LEFT','right':'RIGHT','x':'a'},'Keys_P2':{'left':'j','right':'l','x':'r'}}
    for section,bindings in keys.items():
        pattern=r'(\\['+section+r'\\]\\n)(.*?)(?=\\n\\[|\\Z)'
        def bind(match):
            body=match[2]
            for key,value in bindings.items():
                body=re.sub(r'^'+key+r'\\s*=.*$',key+' = '+value,body,flags=re.M)
            return match[1]+body
        text=re.sub(pattern,bind,text,flags=re.S)
    cfg.write_text(text)
"""+needle)
code=code.replace("            assert all(float", """            if not args.baseline:
                player=2 if args.reverse else 1
                for action,count in [(0,48),(200,24)]:
                    seen={int(r['image']) for r in data if int(r['player'])==player and int(r['action'])==action}
                    coverage[f'{player}:spike3dart:{action}']=sorted(seen)
                    assert seen==set(range(count)), (action,seen)
                faces={int(r['facing']) for r in data if int(r['player'])==player and r['roundstate']=='2'}
                assert (-1 if args.reverse else 1) in faces
            assert all(float""")
exec(compile(code,str(base),'exec'))
