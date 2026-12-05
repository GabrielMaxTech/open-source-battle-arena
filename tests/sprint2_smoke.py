#!/usr/bin/env python3
"""Real CMD/input and state/result checks. Requires unlocked X11. Focuses Ikemen."""
import ctypes as C
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]

def require(ok, message):
    if not ok: raise RuntimeError(message)

def verify(rows):
    require(rows, 'No fresh telemetry')
    for p in (1,2):
        samples=[r for r in rows if r[1]==p]
        require(samples, f'Missing P{p}')
        require(all(0<=r[6]<=3000 for r in samples), 'Ki outside bounds')
        require(any(r[6]==3000 for r in samples), f'P{p} never reached cap')
        require(any(r[4]==7000 for r in samples), f'P{p} never charged')
        beams=[r for r in samples if r[4]==7100]
        require(beams, f'P{p} never cast')
        require(any(r[7]>0 for r in samples), f'P{p} missing projectile')
        require(any(r[8]>=0 for r in samples), f'P{p} projectile never hit')
        require(any(r[9]>=0 for r in samples), f'P{p} projectile never guarded')
        entries=[(a,b) for a,b in zip(samples,samples[1:]) if a[4]!=7100 and b[4]==7100]
        require(entries and all(a[6]-b[6]==1000 for a,b in entries), f'P{p} incorrect cost')
        require(all(r[10]==1 for r in samples if r[3]==2), f'P{p} missing meter')
        require(any(r[2]>=2 and r[3]==2 and r[6]==0 for r in samples), f'P{p} round reset missing')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', type=Path, help='Record the actual X11 game window to MP4')
    parser.add_argument('--reverse-fighters', action='store_true', help='Vegeta faces right and Goku left')
    parser.add_argument('--output', type=Path, help='Keep fresh evidence separate from historical sprints')
    parser.add_argument('--fighters', nargs=2, choices=('goku','vegeta','piccolo','frieza'))
    parser.add_argument('--ko-finish', action='store_true', help='Finish round two with normal attacks and verify KO')
    args=parser.parse_args()
    evidence = args.output or ROOT/'tests'
    evidence.mkdir(parents=True, exist_ok=True)
    fighters = tuple(args.fighters) if args.fighters else ('vegeta','goku') if args.reverse_fighters else ('goku','vegeta')
    x=C.CDLL('libX11.so.6'); xt=C.CDLL('libXtst.so.6')
    x.XOpenDisplay.restype=C.c_void_p; x.XOpenDisplay.argtypes=[C.c_char_p]
    x.XStringToKeysym.argtypes=[C.c_char_p]; x.XStringToKeysym.restype=C.c_ulong
    x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong]
    x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong]
    x.XFlush.argtypes=[C.c_void_p]
    xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
    display=x.XOpenDisplay(None); require(display, 'No X11 display')
    pressed=set()
    def key(k,down):
        code=x.XKeysymToKeycode(display,x.XStringToKeysym(k.encode()))
        xt.XTestFakeKeyEvent(display,code,int(down),0); x.XFlush(display)
        (pressed.add if down else pressed.discard)(k)
    def hold(keys,seconds):
        for k in keys: key(k,True)
        time.sleep(seconds)
        for k in keys: key(k,False)
    def beam(p):
        x.XSetInputFocus(display,int(window[1],16),1,0); x.XFlush(display)
        down,forward,punch=('Down','Right','s') if p==1 else ('k','j','t')
        hold([down],.08)
        hold([down,forward],.08)
        hold([forward,punch],.08)
    original_config=(ROOT/'engine/save/config.ini').read_bytes()
    with tempfile.TemporaryDirectory(prefix='dbz-sprint2-') as td:
        trace=Path(td)/'trace.csv'; config=Path(td)/'config.ini'
        config.write_text(re.sub(r'^Lua\s*=.*$', "Lua = dofile('external/mods/-dbz-probe.lua')", original_config.decode(), flags=re.M))
        env=dict(os.environ, DBZ_TRACE=str(trace))
        output=open(Path(td)/'output.log','w+')
        proc=subprocess.Popen([str(ROOT/'scripts/play.sh'),'--quick-match','-p1',fighters[0],'-p2',fighters[1],'-config',str(config),'-nosound','-time','25','-rounds','2'],cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT)
        def rows():
            return [list(map(int,line.split(','))) for line in trace.read_text().splitlines() if line.count(',')==10]
        def snap(p): return [r for r in rows() if r[1]==p][-1]
        recorder=None
        try:
            deadline=time.monotonic()+20
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    output.seek(0); raise RuntimeError(output.read())
                tree=subprocess.check_output(['xwininfo','-root','-tree'],text=True)
                window=re.search(r'(0x[0-9a-f]+) "Ikemen GO"',tree)
                if window:
                    info=subprocess.run(['xwininfo','-id',window[1]],capture_output=True,text=True)
                    if info.returncode==0 and 'Map State: IsViewable' in info.stdout:
                        x.XSetInputFocus(display,int(window[1],16),1,0); x.XFlush(display)
                    else: window=None
                if window and trace.exists() and rows() and snap(1)[3]==2: break
                time.sleep(.2)
            require(window and trace.exists() and snap(1)[3]==2, 'Fight did not start in a viewable window')
            if args.record:
                args.record.parent.mkdir(parents=True,exist_ok=True)
                recorder=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','30',
                    '-window_id',window[1],'-i',os.environ['DISPLAY'],'-c:v','libx264','-preset','ultrafast',
                    '-crf','23','-pix_fmt','yuv420p',str(args.record)],stdin=subprocess.PIPE)
            if args.ko_finish:
                start=len(rows());hold(['Up','i'],.12);time.sleep(.8)
                for p in (1,2):
                    require(any(r[1]==p and r[4] in (40,45,50,51,52) for r in rows()[start:]),f'P{p} did not jump')
                start=len(rows());hold(['Down','k'],.4);time.sleep(.2)
                for p in (1,2):
                    require(any(r[1]==p and r[4] in (10,11,12) for r in rows()[start:]),f'P{p} did not crouch')
            # No Ki: actual quarter-circle must not dispatch to beam or Palm 1010.
            for p in (1,2):
                start=len(rows()); beam(p); time.sleep(.8)
                require(not any(r[1]==p and r[4] in (7100,1010) for r in rows()[start:]), 'Cast without Ki / KFM conflict')
            for k in ('z','x','f','g'): key(k,True)
            time.sleep(2.7)
            subprocess.run(['ffmpeg','-y','-loglevel','error','-f','x11grab','-window_id',window[1],'-i',os.environ['DISPLAY'],'-frames:v','1',str(evidence/'sprint2-effects.png')],check=True)
            for k in ('z','x','f','g'): key(k,False)
            time.sleep(.3)
            require(snap(1)[6]==snap(2)[6]==3000, 'Charge failed to saturate')
            # Hit idle opponent, then repeat into directional guard.
            for p,guard in ((1,'l'),(2,'Left')):
                before=snap(3-p)[5]
                beam(p); time.sleep(1.5)
                nominal=json.loads((ROOT/'assets-source/combat.json').read_text())[fighters[p-1]]['damage']
                require(before-snap(3-p)[5]==nominal, f'P{p} unexpected beam damage')
                before=snap(3-p)[5]; key(guard,True)
                beam(p); time.sleep(1.5); key(guard,False)
                require(snap(3-p)[5]==before, f'P{p} guard failed')
            # Charging opponent must be hittable and stop gaining Ki on impact.
            x.XSetInputFocus(display,int(window[1],16),1,0); x.XFlush(display)
            key('f',True); key('g',True)
            deadline=time.monotonic()+2
            while time.monotonic()<deadline and snap(2)[4]!=7000: time.sleep(.02)
            require(snap(2)[4]==7000, 'Target did not enter charge before interruption probe')
            beam(1); time.sleep(1.5); key('f',False); key('g',False)
            samples=[r for r in rows() if r[1]==2]
            require(any(a[4]==7000 and b[4]>=5000 and b[4]<6000 for a,b in zip(samples,samples[1:])), 'Charge not interrupted by hit')
            # Natural timeout with unequal life ends a real round (no debug reset).
            deadline=time.monotonic()+25
            while time.monotonic()<deadline and not (snap(1)[2]>=2 and snap(1)[3]==2): time.sleep(.2)
            verify(rows())
            if args.ko_finish:
                # Normal attacks must still work with the new body bindings.
                # Round one was won by P1's extra beam; finish round two naturally.
                before=snap(2)[5]
                hold(['Right'],.9)
                deadline=time.monotonic()+18
                while time.monotonic()<deadline and snap(2)[5]>0:
                    hold(['Right'],.35)
                    hold(['s'],.10);time.sleep(.25)
                require(snap(2)[5]==0 and before>0, 'Normal attacks did not produce a KO')
                require(any(r[1]==1 and r[4] in (200,210) for r in rows()), 'No normal attack state')
                proc.wait(timeout=15)
                require(proc.returncode==0,'KO did not end the match normally')
            if recorder:
                recorder.communicate(b'q',timeout=15)
                require(recorder.returncode==0 and args.record.stat().st_size>1000,'Gameplay recording failed')
            if proc.poll() is None:
                x.XSetInputFocus(display,int(window[1],16),1,0); x.XFlush(display)
                time.sleep(.1)
                hold(['Escape'],.2); proc.wait(timeout=10)
            require(proc.returncode==0, 'Engine exited with error')
            (evidence/'sprint2-trace.csv').write_text(trace.read_text())
            (evidence/'sprint2-failed.csv').unlink(missing_ok=True)
            require((ROOT/'engine/save/config.ini').read_bytes()==original_config,'Persistent controls changed')
            (evidence/'result.json').write_text(json.dumps({'status':'PASS','fighters':fighters,'normal_attack_ko':args.ko_finish,'human_playtest':False},indent=2)+'\n')
            print('PASS real motor: charge/cap/cost/projectiles/hit/guard/meters/round reset, both fighters')
        except Exception:
            if trace.exists(): (evidence/'sprint2-failed.csv').write_text(trace.read_text())
            output.flush(); output.seek(0)
            print(output.read())
            raise
        finally:
            if recorder and recorder.poll() is None:
                recorder.terminate()
                try: recorder.wait(timeout=5)
                except subprocess.TimeoutExpired: recorder.kill(); recorder.wait()
            for k in list(pressed): key(k,False)
            if proc.poll() is None:
                proc.terminate()
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait()
            output.close()

if __name__=='__main__': main()
