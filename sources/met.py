import json,os,urllib.request,csv,datetime
UA={'User-Agent':'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read()
ids=[247017,250945,247009,247010,247013,247014,247015,247016,247018]
rows=[]
for i in ids:
    try: o=json.loads(get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}'))
    except Exception as e: print(i,repr(e)); continue
    print(i,o.get('isPublicDomain'),o.get('title'),'|',o.get('objectDate'),'|',o.get('dimensions','')[:80],'| extra',len(o.get('additionalImages',[])))
    if not o.get('isPublicDomain'): continue
    urls=[o['primaryImage']]+(o.get('additionalImages',[])[:5] if i==247017 else [])
    for n,u in enumerate(u for u in urls if u):
        p=f'met/{i}_{n}.jpg'
        if not os.path.exists(p): open(p,'wb').write(get(u.replace(' ','%20')))
        rows.append([p,'The Metropolitan Museum of Art','CC0 (Open Access)',o['objectURL'],datetime.date.today().isoformat(),os.path.getsize(p)])
csv.writer(open('met/licences.csv','w',newline='')).writerows(rows); print(sum(r[5] for r in rows)/1e6,'MB')
