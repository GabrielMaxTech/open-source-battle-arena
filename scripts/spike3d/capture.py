"""Capture live IKEMEN window + per-tick telemetry. Requires unlocked X11.

Automated inputs, never a claim of human play. Uses a temporary config.
"""
import argparse
import ctypes as C
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--reverse',action='store_true')
p.add_argument('--baseline',action='store_true')
args=p.parse_args()
label='baseline' if args.baseline else ('reversed' if args.reverse else 'comparison')
out=ROOT/'evidence/spike3d'/label
out.mkdir(parents=True,exist_ok=True)
fighters=('goku','vegeta') if args.baseline else (('goku','spike3d') if args.reverse else ('spike3d','goku'))
config_path=ROOT/'engine/save/config.ini'
before=hashlib.sha256(config_path.read_bytes()).hexdigest()
x=C.CDLL('libX11.so.6'); xt=C.CDLL('libXtst.so.6')
x.XOpenDisplay.restype=C.c_void_p; x.XOpenDisplay.argtypes=[C.c_char_p]
x.XStringToKeysym.argtypes=[C.c_char_p]; x.XStringToKeysym.restype=C.c_ulong
x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong]
x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong]
x.XFlush.argtypes=[C.c_void_p]
xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
d=x.XOpenDisplay(None)
if not d:
    raise RuntimeError('X11 inaccessible: no engine capture claimed')
pressed=set()
def key(k,down):
    code=x.XKeysymToKeycode(d,x.XStringToKeysym(k.encode()))
    xt.XTestFakeKeyEvent(d,code,int(down),0); x.XFlush(d)
    (pressed.add if down else pressed.discard)(k)
def hold(k,seconds):
    key(k,True)
    try: time.sleep(seconds)
    finally: key(k,False)

with tempfile.TemporaryDirectory(prefix='dbz-3d-') as temp:
    temp=Path(temp)
    probe=temp/'probe.lua'; trace=out/'trace.csv'; cfg=temp/'config.ini'
    trace.write_text('')
    (out/'result.json').unlink(missing_ok=True)
    probe.write_text('''
if not spikeFile then
 spikeFile=assert(io.open(assert(os.getenv('DBZ_SPIKE_TRACE')),'w'))
 spikeFile:write('tick,player,roundstate,action,group,image,x,y,facing,fps\\n')
 spikeTick=0
end
local old=id()
spikeTick=spikeTick+1
for p=1,2 do
 if player(p) then
  spikeFile:write(string.format('%d,%d,%d,%d,%d,%d,%.6f,%.6f,%d,%.3f\\n',spikeTick,p,roundState(),anim(),spriteVar('group'),spriteVar('image'),posX(),posY(),facing(),getGameFPS()))
 end
end
spikeFile:flush()
playerId(old)
loop()
''')
    cfg.write_text(re.sub(r'^Lua\s*=.*$',f"Lua = dofile('{probe}')",config_path.read_text(),flags=re.M))
    def rows():
        if not trace.exists(): return []
        with trace.open() as f: return list(csv.DictReader(f))
    with (out/'engine.log').open('w+') as log:
        proc=subprocess.Popen([str(ROOT/'scripts/play.sh'),'--quick-match','-p1',fighters[0],'-p2',fighters[1],'-config',str(cfg),'-nosound','-time','99'],cwd=ROOT,env=dict(os.environ,DBZ_SPIKE_TRACE=str(trace)),stdout=log,stderr=subprocess.STDOUT)
        rec=None
        try:
            deadline=time.monotonic()+25
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    log.seek(0); raise RuntimeError(log.read())
                tree=subprocess.check_output(['xwininfo','-root','-tree'],text=True)
                win=re.search(r'(0x[0-9a-f]+) "Ikemen GO"',tree)
                data=rows()
                if win and data and data[-1]['roundstate']=='2': break
                time.sleep(.2)
            else: raise RuntimeError('No live fighting window')
            x.XSetInputFocus(d,int(win[1],16),1,0); x.XFlush(d)
            rec=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','60','-window_id',win[1],'-i',os.environ['DISPLAY'],'-c:v','libx264','-preset','ultrafast','-crf','18','-pix_fmt','yuv420p',str(out/'walk.mp4')],stdin=subprocess.PIPE)
            start_tick=int(data[-1]['tick']); started=time.monotonic()
            for repeat in range(3):
                for forward,back in [('Right','Left'),('j','l')]:
                    # >=48 ticks covers the entire Sprint 7 cycle too.
                    # Push/wall intervals are excluded from foot-slip metrics.
                    hold(forward,.85); hold(back,.952); time.sleep(.15)
            elapsed=time.monotonic()-started
            data=rows(); end_tick=int(data[-1]['tick'])
            status=Path(f'/proc/{proc.pid}/status').read_text()
            memory=re.search(r'VmHWM:\s+(\d+)',status)
            rec.communicate(b'q',timeout=15)
            if rec.returncode: raise RuntimeError('Recording failed')
            sample_time='2.3' if args.reverse else '0.35'
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(out/'walk.mp4'),'-ss',sample_time,'-frames:v','1',str(out/'sample.png')],check=True)
            coverage={}
            for player,name in enumerate(fighters,1):
                for action in (20,21):
                    seen={int(r['image']) for r in data if int(r['player'])==player and int(r['action'])==action}
                    coverage[f'{player}:{name}:{action}']=sorted(seen)
                    if name=='spike3d' and seen != set(range(32)):
                        raise RuntimeError(f'Incomplete 3D frame coverage {coverage}')
                    if name!='spike3d' and seen != set(range(20 if action==20 else 36,36 if action==20 else 52)):
                        raise RuntimeError(f'Incomplete Sprint 7 frame coverage {coverage}')
            assert all(float(r['y'])==0 for r in data if r['roundstate']=='2')
            fps=[float(r['fps']) for r in data if int(r['tick'])>start_tick]
            report=dict(fighters=fighters,automated=True,audio=False,coverage=coverage,
                wall_seconds=elapsed,ticks=end_tick-start_tick,ticks_per_wall_second=(end_tick-start_tick)/elapsed,
                engine_fps_min=min(fps),engine_fps_mean=sum(fps)/len(fps),peak_rss_kib=int(memory[1]) if memory else None,
                config_preserved=hashlib.sha256(config_path.read_bytes()).hexdigest()==before)
            (out/'result.json').write_text(json.dumps(report,indent=2)+'\n')
            hold('Escape',.2); proc.wait(timeout=10)
            assert proc.returncode==0
            print(json.dumps(report))
        finally:
            if rec and rec.poll() is None:
                rec.terminate(); rec.wait(timeout=5)
            for k in list(pressed): key(k,False)
            if proc.poll() is None:
                proc.terminate(); proc.wait(timeout=10)
