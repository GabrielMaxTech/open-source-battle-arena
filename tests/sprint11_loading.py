"""Capture real startup; requires X11. Inspect resulting video/frame manually."""
import subprocess, tempfile, pathlib, time, re, os, hashlib
root=pathlib.Path(__file__).resolve().parents[1]; out=root/'evidence/sprint11';out.mkdir(parents=True,exist_ok=True)
original=(root/'engine/save/config.ini').read_bytes()
with tempfile.TemporaryDirectory() as d:
 cfg=pathlib.Path(d)/'config.ini';cfg.write_bytes(original)
 with (out/'loading-engine.log').open('w') as log:
  p=subprocess.Popen([str(root/'scripts/play.sh'),'-config',str(cfg)],stdout=log,stderr=subprocess.STDOUT)
  try:
   for i in range(100):
    tree=subprocess.check_output(['xwininfo','-root','-tree'],text=True)
    m=re.search(r'(0x[0-9a-f]+) "Ikemen GO"',tree)
    if m:break
    if p.poll() is not None:raise RuntimeError((out/'loading-engine.log').read_text())
    time.sleep(.03)
   if not m:raise RuntimeError('No game window')
   subprocess.run(['ffmpeg','-y','-loglevel','error','-f','x11grab','-framerate','20','-window_id',m[1],'-i',os.environ['DISPLAY'],'-t','4',str(out/'loading.mp4')],check=True)
  finally:
   p.terminate();p.wait(timeout=10)
assert original==(root/'engine/save/config.ini').read_bytes()
print('Controls preserved',hashlib.sha256(original).hexdigest())
