"""Cuts the recorded takes into lines, evens out how loud they are, and writes one small sound file per line plus a list of lengths. What the lips do is added to that list by lips.py: run it afterwards.
takes.json says what was recorded in each take, line by line and in the order it was spoken: the line's id and its words at the time. No id: spoken only so that the lines beside it sound right. A line recorded more than once comes from the take furthest down the list.
cuts.txt says roughly when each of them starts and ends (from speech recognition); the exact cut goes in the quietest moment nearby. Lines whose words have changed since, or that nobody has recorded, are listed at the end. Usage: python3 tools/voices/cut.py"""
import json,os,subprocess,sys,tempfile,warnings,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
warnings.filterwarnings('ignore'); R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); S=R+'/sources/voices/'; O=R+'/public/house/voices/'; os.makedirs(O,exist_ok=True); takes=json.load(open(S+'takes.json')); now={l['id']:l for L in json.load(open(S+'lines.json')).values() for l in L}; T=tempfile.mkdtemp(); HOP=.01; notes={}; laid=json.load(open(O+'voices.json')) if os.path.exists(O+'voices.json') else {}; jobs=[]
QUIET={'night','knock','unbar','scene-price','scene-shutter'}
quiet=lambda l: l['when'] in QUIET or l['id'].rsplit('-',1)[0] in QUIET
rows={r.split()[0]:[tuple(map(float,s.split(','))) for s in r.split()[1:]] for r in open(S+'cuts.txt').read().strip().split('\n')}
if set(rows)!=set(takes): print('only in takes.json:',sorted(set(takes)-set(rows)),'only in cuts.txt:',sorted(set(rows)-set(takes))); sys.exit(1)
best={l['id']:take for take,L in takes.items() for l in L if l['id'] in now}
for take,L in takes.items():
    spans=rows[take]
    if len(L)!=len(spans): print(take,'has',len(L),'lines but',len(spans),'cuts'); sys.exit(1)
    if not any(best.get(l['id'])==take for l in L): continue
    w=f'{T}/{take}.wav'; subprocess.run(['afconvert','-f','WAVE','-d','LEI16@44100','-c','1',S+f'takes/{take}.mp3',w],check=True); r,x=wavfile.read(w); x=x.astype(np.float32)/32768; n=int(r*HOP); m=len(x)//n; e=20*np.log10(np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-6); floor=np.percentile(e,95)-34; hush=e<floor; total=m*HOP
    def pause(a,b):
        """the longest quiet stretch touching a..b, in seconds"""
        i,j=max(0,int(a/HOP)),min(m,int(b/HOP)); best=(0,0); k=i
        while k<j:
            if hush[k]:
                q=k
                while q<m and hush[q]: q+=1
                p=k
                while p>0 and hush[p-1]: p-=1
                if min(q,j+15)-max(p,i-15)>best[1]-best[0]: best=(p,q)
                k=q
            else: k+=1
        if best[1]==0: k=i+int(np.argmin(e[i:j])); best=(k,k+1)
        return best[0]*HOP,best[1]*HOP
    first=next(k for k in range(m) if not hush[k])*HOP; last=(m-next(k for k in range(m) if not hush[m-1-k]))*HOP; gaps=[(0,first)]
    for (a0,a1),(b0,b1) in zip(spans,spans[1:]): gaps.append(pause(max(a0+.2,a1-.3),min(b1-.2,b0+.3)))
    gaps.append((last,total))
    for i,said in enumerate(L):
        if best.get(said['id'])!=take: continue
        l=now[said['id']]; a=max(0,gaps[i][1]-.04,(gaps[i][0]+gaps[i][1])/2 if i else 0); b=min(total,gaps[i+1][0]+.09,(gaps[i+1][0]+gaps[i+1][1])/2+.02 if i<len(L)-1 else total); s=x[int(a*r):int(b*r)].copy(); short=gaps[i+1][1]-gaps[i+1][0]
        s=sosfiltfilt(butter(2,70/(r/2),'high',output='sos'),s); k=len(s)//n; f=np.sqrt((s[:k*n].reshape(k,n)**2).mean(1)); loud=f[f>f.max()*.12]; rms=np.sqrt((loud**2).mean()); goal=10**((-25 if quiet(l) else -20)/20); g=min(goal/rms,.89/np.abs(s).max()*1.5); s=np.tanh(s*g/.95)*.95
        fade=min(int(.012*r),len(s)//4); s[:fade]*=np.linspace(0,1,fade); s[-fade*3:]*=np.linspace(1,0,fade*3); p=f'{T}/{l["id"]}'; wavfile.write(p+'.wav',r,(s*32767).astype(np.int16)); jobs.append((p+'.wav',p+'.m4a',O+l['id']+'.m4a'))
        notes[l['id']]={'s':round(len(s)/r,2),**({'l':laid[l['id']]['l']} if 'l' in laid.get(l['id'],{}) else {})}
        rate=len(said['text'])/(b-a)
        if rate>25 or rate<7 or short<.12: print(f"look at {l['id']}: {b-a:.2f} s for {len(said['text'])} letters, pause after it {short:.2f} s, gain {20*np.log10(g):.0f} dB")
def wave(p): subprocess.run(['afconvert','-f','WAVE','-d','LEI16',p,p+'.wav'],check=True); return wavfile.read(p+'.wav')[1].astype(np.float32)
def same(p,q):
    """whether two files sound the same: the encoder never writes quite the same bytes twice"""
    if not os.path.exists(q): return False
    k=T+'/old_'+os.path.basename(q); open(k,'wb').write(open(q,'rb').read()); a,b=wave(p),wave(k); return len(a)==len(b) and np.sqrt(((a-b)**2).mean())<.02*np.sqrt((b**2).mean())
def enc(j):
    """leaves a file alone if it would sound the same"""
    subprocess.run(['afconvert','-f','m4af','-d','aac','-b','56000','-q','127',*j[:2]],check=True)
    if same(*j[1:]): return 0
    open(j[2],'wb').write(open(j[1],'rb').read()); return 1
with ThreadPoolExecutor(6) as ex: fresh=sum(ex.map(enc,jobs))
old=[f for f in os.listdir(O) if f.endswith('.m4a') and f[:-4] not in notes]
for f in old: os.remove(O+f)
json.dump({i:notes[i] for i in now if i in notes},open(O+'voices.json','w'),separators=(',',':')); size=sum(os.path.getsize(j[2]) for j in jobs); print(len(notes),'lines',round(sum(v['s'] for v in notes.values())/60,1),'minutes',round(size/1e6,1),'MB, list',round(os.path.getsize(O+'voices.json')/1e3),'KB;',fresh,'files written,',len(old),'removed')
words={l['id']:l['text'] for take,L in takes.items() for l in L if best.get(l['id'])==take}; wrong=[l for i,l in now.items() if words.get(i)!=l['text']]
for l in wrong: print('to record:',l['id'],'|',l['text'],'| recorded as:' if l['id'] in words else '| never recorded',words.get(l['id'],''))
if not wrong: print('every line is recorded as it is written')
