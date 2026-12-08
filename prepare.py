import json, sys, os, urllib.request
src = sys.argv[1]
d = json.load(open(src)) if os.path.exists(src) else json.loads(src)
os.makedirs('template/img', exist_ok=True)
imgs = []
for i, u in enumerate(d['image_urls']):
    ext = u.split('?')[0].rsplit('.', 1)[-1][:4]
    p = f'img/p{i}.{ext}'
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    open('template/' + p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
    imgs.append(p)
d['images'] = imgs
json.dump(d, open('data.json', 'w'), ensure_ascii=False)
print(d.get('id', 'video'))
