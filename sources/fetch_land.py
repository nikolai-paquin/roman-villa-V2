"""Fetches the free scans and ready-made objects of the land (stage 5) from Poly Haven and logs each file. Run in sources/: python3 fetch_land.py"""
import json,os,urllib.request,concurrent.futures as cf,hashlib,csv,datetime
UA={'User-Agent':'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
def save(u,p,md5):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u)
        if hashlib.md5(b).hexdigest()!=md5: raise SystemExit('bad checksum '+p)
        open(p+'.part','wb').write(b); os.rename(p+'.part',p)
    return os.path.getsize(p)
T='withered_grass sparse_grass farm_soil raked_dirt dry_decay_leaves gravel_floor_02 aerial_grass_rock pine_bark bark_willow_02 chinese_cedar_bark'.split()
M='grass_medium_02 grass_bermuda_01 dandelion_01 weed_plant_02 celandine_01 dry_branches_medium_01'.split()
jobs=[]
with cf.ThreadPoolExecutor(12) as x:
    info=dict(zip(T+M,x.map(lambda t:json.loads(get('https://api.polyhaven.com/files/'+t)),T+M)))
    for t in T:
        for m,e in (('Diffuse','jpg'),('nor_gl','jpg'),('arm','jpg'),('Displacement','png')):
            f=info[t][m]['2k'][e]; jobs.append((f['url'],f'polyhaven/{t}/{m.lower()}.{e}',f['md5'],t))
    for t in M:
        g=info[t]['gltf']['1k']['gltf']; jobs.append((g['url'],f'polyhaven/{t}/{t}.gltf',g['md5'],t))
        for n,f in g.get('include',{}).items():
            assert '..' not in n and not n.startswith('/'); jobs.append((f['url'],f'polyhaven/{t}/{n}',f['md5'],t))
    size=list(x.map(lambda j:save(*j[:3]),jobs))
had={r[0] for r in csv.reader(open('ASSET_LICENCES.csv'))}
with open('ASSET_LICENCES.csv','a',newline='') as f:
    w=csv.writer(f)
    for j,n in zip(jobs,size):
        if j[1] not in had: w.writerow([j[1],'Poly Haven','CC0 1.0','https://polyhaven.com/a/'+j[3],datetime.date.today().isoformat(),n])
print(len(jobs),'files',round(sum(size)/1e6,1),'MB')
