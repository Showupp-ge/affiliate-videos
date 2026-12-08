import json, sys, os, shutil, urllib.request
src = sys.argv[1]
d = json.load(open(src)) if os.path.exists(src) else json.loads(src)
urls = [u for u in d.get('image_urls', []) if u][:6]
crops = d.get('crops') or []
os.makedirs('template/img', exist_ok=True)
imgs = []
for i, u in enumerate(urls):
    if u.startswith('repo:'):
        local = u[5:]
        ext = local.rsplit('.', 1)[-1].lower()
    else:
        local = None
        ext = u.split('?')[0].rsplit('.', 1)[-1].lower()
    if ext not in ('jpg', 'jpeg', 'png', 'webp', 'avif'): ext = 'jpg'
    p = f'img/p{i}.{ext}'
    try:
        if local:
            shutil.copy(local, 'template/' + p)
        else:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            open('template/' + p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
        box = crops[i] if i < len(crops) else None
        if box and len(box) == 4:
            from PIL import Image
            im = Image.open('template/' + p).convert('RGB')
            W, H = im.size
            y0, x0, y1, x1 = [max(0, min(1000, float(v))) for v in box]
            if (y1 - y0) > 150 and (x1 - x0) > 150:
                im = im.crop((int(x0 / 1000 * W), int(y0 / 1000 * H), int(x1 / 1000 * W), int(y1 / 1000 * H)))
            p = f'img/p{i}.jpg'
            im.save('template/' + p, quality=92)
        imgs.append(p)
    except Exception as e:
        print('image failed', u, e, file=sys.stderr)
if not imgs: sys.exit('no images')
d['images'] = imgs
json.dump(d, open('data.json', 'w'), ensure_ascii=False)
print(d.get('id', 'video'))
