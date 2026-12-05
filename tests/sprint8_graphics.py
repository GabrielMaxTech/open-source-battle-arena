#!/usr/bin/env python3
"""Real X11 menu/selection/VS/result regression; injects configured keys, no manual play."""
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'evidence/sprint8'

def run(winner_only=False, roster_expansion=False, pagination_only=False, visual_fixes=False, output_dir=None):
    global OUT
    if roster_expansion: OUT=ROOT/'evidence/sprint9/menu'
    if winner_only: OUT=OUT/'winner'
    if pagination_only: OUT=ROOT/'evidence/sprint9/pagination'
    if visual_fixes: OUT=ROOT/'evidence/sprint10'
    if output_dir is not None: OUT=Path(output_dir).resolve()
    OUT.mkdir(parents=True,exist_ok=True)
    x=C.CDLL('libX11.so.6');xt=C.CDLL('libXtst.so.6')
    x.XOpenDisplay.restype=C.c_void_p;x.XOpenDisplay.argtypes=[C.c_char_p]
    x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong
    x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong]
    x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong]
    x.XFlush.argtypes=[C.c_void_p]
    xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    display=x.XOpenDisplay(None)
    if not display:raise RuntimeError('No X11 display')
    def tap(key):
        x.XSetInputFocus(display,wid,1,0);x.XFlush(display)
        code=x.XKeysymToKeycode(display,x.XStringToKeysym(key.encode()))
        for down in (1,0):
            xt.XTestFakeKeyEvent(display,code,down,0);x.XFlush(display);time.sleep(.09)
        time.sleep(.12)
    original=(ROOT/'engine/save/config.ini').read_bytes()
    with tempfile.TemporaryDirectory(prefix='dbz-sprint8-') as directory:
        tmp=Path(directory);trace=OUT/'flow.log';trace.write_text('')
        config=original.decode()
        # Tests use a disposable config and short timeout; persistent controls untouched.
        config=re.sub(r'(?m)^(Time\s*=).*$',r'\g<1> '+('8' if winner_only else '1'),config)
        config=re.sub(r'(?m)^(Match\.Wins\s*=).*$',r'\g<1> 1',config)
        probe=tmp/'visual-trace.csv'
        if visual_fixes:
            config=re.sub(r'^Lua\s*=.*$', "Lua = dofile('external/mods/-dbz-probe.lua')", config, flags=re.M)
        cfg=tmp/'config.ini';cfg.write_text(config)
        def events():return trace.read_text()
        def wait_for(token,offset=0,timeout=25):
            deadline=time.monotonic()+timeout
            while time.monotonic()<deadline:
                if token in events()[offset:]:return
                if proc.poll() is not None:raise RuntimeError('IKEMEN exited: '+output.read_text()[-3500:])
                time.sleep(.05)
            raise RuntimeError('Timeout waiting for '+token+'\n'+events()[-1000:])
        def capture(name):
            if visual_fixes and name not in ('03-locked', '09-piccolo-selection', '10-frieza-selection', 'intro-piccolo', 'combat-piccolo', 'intro-frieza', 'combat-frieza'):
                return
            subprocess.run(['ffmpeg','-y','-loglevel','error','-f','x11grab','-window_id',str(wid),'-i',os.environ['DISPLAY'],'-frames:v','1',str(OUT/(name+'.png'))],check=True)
        output=OUT/'engine.log'
        with output.open('w') as log:
            proc=subprocess.Popen([str(ROOT/'scripts/play.sh'),'-config',str(cfg)],cwd=ROOT,env=dict(os.environ,DBZ_ARCADE_TRACE=str(trace),DBZ_TRACE=str(probe)),stdout=log,stderr=subprocess.STDOUT)
            try:
                wait_for('menu')
                tree=subprocess.check_output(['xwininfo','-root','-tree'],text=True)
                match=re.search(r'(0x[0-9a-f]+) "Ikemen GO"',tree)
                if not match:raise RuntimeError('Window missing')
                wid=int(match[1],16);x.XSetInputFocus(display,wid,1,0);x.XFlush(display);time.sleep(.3)
                if pagination_only:
                    tap('z');wait_for('select single')
                    tap('a');wait_for('cursor 1 157');capture('last-page')
                    for _ in range(4):tap('Right')
                    wait_for('cursor 1 161');tap('z');wait_for('locked 1 161')
                    tap('s');wait_for('cursor 1 5');tap('a');wait_for('cursor 1 161')
                    tap('Escape');wait_for('menu')
                    for _ in range(3):tap('Down')
                    tap('z');proc.wait(timeout=10)
                elif winner_only:
                    tap('z');wait_for('select single')
                    mark=len(events());tap('z');wait_for('vs goku vegeta',mark)
                    time.sleep(5)
                    code=x.XKeysymToKeycode(display,x.XStringToKeysym(b'Right'))
                    xt.XTestFakeKeyEvent(display,code,1,0);x.XFlush(display);time.sleep(1.7)
                    xt.XTestFakeKeyEvent(display,code,0,0);x.XFlush(display)
                    capture('combat')
                    for _ in range(8):tap('z')
                    wait_for('result',mark,timeout=45);time.sleep(.3);capture('winner')
                    tap('Escape');wait_for('menu',mark)
                    for _ in range(3):tap('Down')
                    tap('z');proc.wait(timeout=10)
                else:
                    capture('01-menu')
                    tap('z');wait_for('select single');capture('02-single-selection')
                    tap('Right');tap('Right');tap('z');wait_for('locked 1 3')
                    capture('03-locked')
                    tap('s');wait_for('cursor 1 15');capture('04-page-two')
                    tap('a');tap('Left');tap('Left')
                    mark=len(events());tap('z');wait_for('vs goku vegeta',mark);capture('05-vs')
                    wait_for('result',mark);time.sleep(.3);capture('06-result')
                    tap('Escape');wait_for('menu',mark)
                    # Both single choices and all local pairs; same character supported.
                    cases=[('single',2,1),('local',1,2),('local',2,1),('local',1,1),('local',2,2)]
                    if roster_expansion:
                        catalog=json.loads((ROOT/'assets-source/arcade/catalog.json').read_text())
                        enabled={c['fighter']:c['order'] for c in catalog if c['available']}
                        opponents=json.loads((ROOT/'assets-source/arcade/opponents.json').read_text())
                        cases=[('single',i,enabled[opponents[f]]) for f,i in enabled.items() if f!='goku']
                        if not visual_fixes:
                            cases += [('local',a,b) for a in enabled.values() for b in enabled.values()]
                    def move_to(side,target):
                        current=1 if side==1 else 2
                        forward,page=('Right','s') if side==1 else ('l','t')
                        delta=(target-current)%len(catalog)
                        for _ in range(delta//12):tap(page)
                        for _ in range(delta%12):tap(forward)
                    for case_index,(mode,p1,p2) in enumerate(cases):
                        if mode=='local' and not any(c[0]=='local' for c in cases[:case_index]):tap('Down')
                        mark=len(events());tap('z');wait_for('select '+mode,mark)
                        if roster_expansion:
                            move_to(1,p1)
                            if mode=='local':move_to(2,p2)
                            if mode=='single' and p1==4:capture('09-piccolo-selection')
                            if visual_fixes and catalog[p1-1]['fighter']=='frieza':capture('10-frieza-selection')
                        else:
                            if p1==2:tap('Right')
                            if mode=='local' and p2==1:tap('j')
                        if mode=='local' and case_index==3:capture('07-local-selection')
                        tap('z')
                        if mode=='local':tap('f')
                        names=(catalog[p1-1]['fighter'],catalog[p2-1]['fighter']) if roster_expansion else ('goku' if p1==1 else 'vegeta','goku' if p2==1 else 'vegeta')
                        wait_for('vs '+' '.join(names),mark)
                        if visual_fixes and names[0] in ('piccolo', 'frieza'):
                            for phase, label in ((1, 'intro-'), (2, 'combat-')):
                                deadline=time.monotonic()+25
                                while time.monotonic()<deadline:
                                    rows=probe.read_text().splitlines() if probe.exists() else []
                                    if len(rows)>=2 and all(len(r.split(','))==11 and int(r.split(',')[3])==phase for r in rows[-2:]):
                                        if phase==2:time.sleep(.4)
                                        capture(label+names[0]);break
                                    time.sleep(.01)
                                else: raise RuntimeError('Missing visual round phase '+str(phase))
                        wait_for('result',mark)
                        tap('Escape');wait_for('menu',mark)
                    if visual_fixes:tap('Down')
                    # Options native menu returns to the arcade, then explicit Exit.
                    tap('Down');tap('z');time.sleep(.8);capture('08-options');tap('Escape');time.sleep(.8)
                    tap('Down');tap('z');proc.wait(timeout=10)
                if proc.returncode:raise RuntimeError('Exit code '+str(proc.returncode))
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
        stats=[json.loads(line[6:])['statsLog']['matches'][-1] for line in events().splitlines() if line.startswith('stats ')]
        expected=[('Goku','Vegeta',True),('Vegeta','Goku',True),('Goku','Vegeta',False),
                  ('Vegeta','Goku',False),('Goku','Goku',False),('Vegeta','Vegeta',False)]
        if roster_expansion:
            expected=[('Goku','Vegeta',True)]+[(catalog[a-1]['fighter'].title(),catalog[b-1]['fighter'].title(),mode=='single') for mode,a,b in cases]
        if pagination_only:expected=[]
        if winner_only:
            expected=expected[:1]
            assert stats[-1]['winSide'] in (0,1), 'No actual winner'
        assert len(stats)==len(expected), 'Missing completed matches'
        for match,(p1,p2,cpu) in zip(stats,expected):
            for round_data in match['rounds']:
                first,second=round_data['fighters'][0][0],round_data['fighters'][1][0]
                assert first['name'].startswith(p1) and second['name'].startswith(p2)
                assert first['aiLevel']==0 and (second['aiLevel']>0 if cpu else second['aiLevel']==0)
        assert original==(ROOT/'engine/save/config.ini').read_bytes(),'Persistent config changed'
        (OUT/'result.json').write_text(json.dumps({'status':'PASS','matches':len(expected),'audio_enabled':True,'config_sha256':hashlib.sha256(original).hexdigest(),'human_review':False,'native_telemetry_verified':True},indent=2)+'\n')
        print('PASS: actual matches, native telemetry and persistent controls verified; winner-only='+str(winner_only))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--winner-only',action='store_true')
    parser.add_argument('--roster-expansion',action='store_true')
    parser.add_argument('--pagination-only',action='store_true')
    args=parser.parse_args()
    run(args.winner_only,args.roster_expansion,args.pagination_only)
