import json, sys, os, urllib.request
src = sys.argv[1]
d = json.load(open(src)) if os.path.exists(src) else json.loads(src)
d['image_urls'] = [u for u in d['image_urls'] if u][:6]
os.makedirs('template/img', exist_ok=True)
imgs = []
for i, u in enumerate(d['image_urls']):
    ext = u.split('?')[0].rsplit('.', 1)[-1].lower()
    if ext not in ('jpg', 'jpeg', 'png', 'webp', 'avif'): ext = 'jpg'
    p = f'img/p{i}.{ext}'
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        open('template/' + p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
        imgs.append(p)
    except Exception as e:
        print('image failed', u, e, file=sys.stderr)
if not imgs: sys.exit('no images')
d['images'] = imgs
json.dump(d, open('data.json', 'w'), ensure_ascii=False)
print(d.get('id', 'video'))
