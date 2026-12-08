import json, subprocess, sys, os
from playwright.sync_api import sync_playwright
FPS=30
data = json.load(open(sys.argv[1])) if len(sys.argv)>1 and sys.argv[1] else None
out = sys.argv[2] if len(sys.argv)>2 else 'out/video.mp4'
os.makedirs(os.path.dirname(out), exist_ok=True)
tmp = out + '.tmp.mp4'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width':1080,'height':1920})
    if data: pg.add_init_script('window.DATA='+json.dumps(data, ensure_ascii=False)+';')
    pg.goto('file://'+os.path.abspath('template/index.html'))
    pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready')
    dur = pg.evaluate('window.DUR'); n = int(dur*FPS)
    ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-',
        '-i','out/music.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',tmp], stdin=subprocess.PIPE)
    for i in range(n):
        pg.evaluate(f'window.setT({i/FPS})')
        ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
    ff.stdin.close(); rc = ff.wait(); b.close()
if rc==0: os.replace(tmp, out); print('ok', out)
else: sys.exit(rc)
