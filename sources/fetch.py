import json,os,sys,urllib.request,concurrent.futures as cf,hashlib,csv,datetime
UA={'User-Agent':'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def save(u,p,md5=None):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u)
        if md5 and hashlib.md5(b).hexdigest()!=md5: raise SystemExit('bad checksum '+p)
        open(p+'.part','wb').write(b); os.rename(p+'.part',p)
    return p,u,os.path.getsize(p)
T='beige_wall_001 painted_plaster_wall white_plaster_02 white_stucco marble_01 old_mosaic_floor marble_mosaic_tiles dark_wood wood_table_worn weathered_brown_planks clay_roof_tiles_02 roof_09 gravel_embedded_concrete granular_concrete brown_mud_dry leafy_grass forrest_ground_01 terracotta_floor_tiles'.split()
M='shrub_01 shrub_02 shrub_03 shrub_04 fern_02 periwinkle_plant grass_medium_01 moss_01'.split()
jobs=[];lic={}
with cf.ThreadPoolExecutor(12) as x:
    info=dict(zip(T+M,x.map(lambda t:json.loads(get('https://api.polyhaven.com/files/'+t)),T+M)))
    for t in T:
        for m,e in (('Diffuse','jpg'),('nor_gl','jpg'),('arm','jpg'),('Displacement','png')):
            f=info[t][m]['2k'][e]; jobs.append((f['url'],f'polyhaven/{t}/{m.lower()}.{e}',f['md5'],'Poly Haven','CC0 1.0','https://polyhaven.com/a/'+t))
    for t in M:
        g=info[t]['gltf']['1k']['gltf']; jobs.append((g['url'],f'polyhaven/{t}/{t}.gltf',g['md5'],'Poly Haven','CC0 1.0','https://polyhaven.com/a/'+t))
        for n,f in g.get('include',{}).items():
            assert '..' not in n and not n.startswith('/'); jobs.append((f['url'],f'polyhaven/{t}/{n}',f['md5'],'Poly Haven','CC0 1.0','https://polyhaven.com/a/'+t))
    B='https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/'
    for s in ('data/007/07_01.bvh','data/007/07_02.bvh','data/008/08_01.bvh','data/016/16_17.bvh','READMEFIRST.txt'): jobs.append((B+s,'cmu-mocap/'+s.split('/')[-1],None,'Carnegie Mellon Graphics Lab, BVH by B. Hahne','Free for any use','https://github.com/una-dinosauria/cmu-mocap'))
    def run(j):
        try: return j,save(*j[:3]),None
        except Exception as e: return j,None,repr(e)
    R=list(x.map(run,jobs))
bad=[(j[1],e) for j,r,e in R if e]; ok=[(j,r) for j,r,e in R if r]
with open('ASSET_LICENCES.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['file','author or source','licence','page','downloaded','bytes'])
    for j,r in ok: w.writerow([j[1],j[3],j[4],j[5],datetime.date.today().isoformat(),r[2]])
print(len(ok),'files',round(sum(r[2] for _,r in ok)/1e6,1),'MB; failed:',bad)
