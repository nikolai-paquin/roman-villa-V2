"""Lays the sounds of every spoken line along its recording, so that the lips move with the words.
   python3 tools/voices/lips.py            all lines -> the `l` of each line in public/house/voices/voices.json (run it after cut.py)
   python3 tools/voices/lips.py words      how the words are taken to sound, for a look
Nothing has to be fetched for this: the program learns what each sound is like from the lines themselves. It begins by dealing the sounds out evenly, listens which stretch fits which sound, deals them out anew, and so on until little moves any more.
It learns from a few lines of everyone and then lays all of them. Written for the temple of Kasuga, where the lines are Japanese; here they are English, with some Latin."""
import json, os, re, subprocess, sys, tempfile, warnings; warnings.filterwarnings("ignore")
import numpy as np
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from scipy.fft import dct
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); VOICE = ROOT+'/public/house/voices'
R, HOP = 16000, 80      # five thousandths of a second for each step
KINDS = ['a', 'i', 'u', 'e', 'o', 'N', 'M', 'F', 'S', 'T', 'K', 'Q', '_']      # as in src/engine/speech.ts
# --- from letters to sounds: rough, but a mouth has only a few shapes. @ is the dull e of "the"
KNOWN = dict(x.split('=') for x in """the=dh@ a=@ i=ai of=ov to=tu and=and you=yu your=yo you're=yo yours=yoz yourself=yoself one=wan once=wans ones=wanz one's=wanz said=sed are=a was=woz were=w@ have=hav do=du don't=dount who=hu who's=huz whose=huz whom=hum what=wot there=dhea their=dhea they=dhei they're=dhea there's=dheaz they'd=dheid
some=sam someone=samwan something=samthing somebody=sambodi sometimes=samtaimz come=kam comes=kamz coming=kaming people=pipl work=w@k world=w@ld word=w@d words=w@dz worse=w@s worst=w@st water=wot@ warm=wom warmest=womist war=wo wars=woz walk=wok walks=woks walking=woking walked=wokt talk=tok talking=toking wall=wol walls=wolz hall=hol all=ol ball=bol call=kol called=kold callers=kol@z small=smol always=olweiz almost=olmoust also=olsou already=olredi
two=tu twelve=twelv four=fo fourth=foth fourteen=fotin forty=foti five=faiv nine=nain eight=eit eighth=eitth could=kud would=wud should=shud you'd=yud i'd=aid i'll=ail i'm=aim i've=aiv you've=yuv you'll=yul he=hi she=shi me=mi we=wi be=bi we're=wi@ he's=hiz she's=shiz it's=its my=mai by=bai why=wai fly=flai sky=skai try=trai tried=traid buy=bai cry=krai no=nou so=sou go=gou goes=gouz going=gouing oh=ou does=daz doesn't=dazent done=dan gone=gon none=nan love=lav lovely=lavli doves=davz above=@bav other=adh@ others=adh@z another=@nadh@ mother=madh@ brother=bradh@ brothers=bradh@z nothing=nathing month=manth money=mani honey=hani young=yang country=kantri enough=inaf trouble=trabl cousins=kazinz touch=tach
through=thru though=dhou thought=thot fought=fot bought=bot brought=brot taught=tot laugh=laf daughter=dot@ caught=kot eyes=aiz eye=ai ears=iaz ear=ia hear=hia here=hia near=nia year=yia years=yiaz clear=klia dear=dia heard=h@d early=@li learn=l@n learned=l@nd earth=@th hearing=hiaring weather=wedh@ leather=ledh@ bread=bred head=hed heads=hedz ready=redi heavy=hevi heavier=hevi@ breath=breth breathe=bridh bear=bea wear=wea swear=swea pears=peaz pear=pea great=greit break=breik breaks=breiks steak=steik quiet=kwai@t quietly=kwai@tli lion=lai@n lions=lai@nz science=sai@ns
have=hav give=giv given=givn live=liv lives=livz living=living ever=ev@ every=evri everyone=evriwan everything=evrithing everybody=evribodi never=nev@ seven=sevn eleven=ilevn very=veri many=meni any=eni anyone=eniwan anything=enithing anyway=eniwei says=sez again=@gen against=@genst been=bin women=wimin woman=wum@n put=put pull=pul full=ful push=push good=gud look=luk looks=luks looking=luking book=buk books=buks took=tuk foot=fut wood=wud stood=stud cook=kuk cooking=kuking hook=huk shook=shuk blood=blad flood=flad poor=po door=do doors=doz floor=flo doorkeeper=dokip@ sure=shuo sugar=shug@
olives=olivz island=ail@nd half=haf calf=kaf salve=salwei ave=awei domina=domina domine=domine caesar=siz@ antony=ant@ni cicero=siserou vibius=vibi@s fadius=fadi@s davus=dav@s theon=thi@n chreste=kresti stichus=stik@s calliste=kalisti cluvia=kluvi@ sabidius=sabidi@s philippi=filipai smyrna=sm@na homer=houm@ syrus=sair@s helvius=helvi@s venus=vin@s rome=roum roman=roum@n romans=roum@nz gaul=gol gauls=golz gaulish=golish thapsus=thaps@s delos=dilos pompey=pompi atrium=eitri@m capua=kapyu@ thyme=taim vines=vainz wine=wain juice=jus fruit=frut build=bild built=bilt buried=berid bury=beri busy=bizi minute=minit answer=ans@ sword=sod honour=on@ hour=au@ hours=au@z our=au@ flour=flau@ shower=shau@ tower=tau@ towers=tau@z flower=flau@ flowers=flau@z
know=nou knows=nouz known=noun knew=nyu knife=naif knee=ni knees=niz knock=nok knot=not write=rait writes=raits wrong=rong wrote=rout whole=houl listen=lisen castle=kasl thistle=thisl shoulder=should@ soldiers=soulj@z soldier=soulj@ use=yuz used=yuzd usually=yuzhuali careful=keaful carefully=keafuli care=kea scared=skead square=skwea share=shea where=wea stairs=steaz chair=chea chairs=cheaz hair=hea air=ea fair=fea pair=pea sit=sit their's=dheaz old=ould told=tould cold=kould gold=gould sold=sould hold=hould holds=houldz holding=houlding both=bouth most=moust post=poust only=ounli over=ouv@ open=oup@n opened=oup@nd own=oun owner=oun@ grown=groun low=lou slow=slou slowly=slouli row=rou rows=rouz yellow=yelou pillow=pilou follow=folou window=windou tomorrow=t@morou show=shou shows=shouz snow=snou throw=throu sow=sou now=nau how=hau down=daun town=taun brown=braun crown=kraun cow=kau
saw=so law=lo draw=dro raw=ro dawn=don lawn=lon because=bikoz sauce=sos cause=koz fall=fol tall=tol salt=solt false=fols talks=toks chalk=chok want=wont wanted=wontid wants=wonts watch=woch wash=wosh wasp=wosp wasps=wosps swan=swon quarrel=kworel warm=wom quarter=kwot@ quarters=kwot@z rather=radh@ father=fadh@ father's=fadh@z grandfather=granfadh@ last=last past=past fast=fast ask=ask asked=askt asks=asks path=path bath=bath plant=plant can't=kant won't=wount aunt=ant heart=hat guard=gad guards=gadz guarding=gading garden=gad@n
machine=m@shin police=polis figure=fig@ measure=mezh@ measured=mezh@d treasure=trezh@ pleasure=plezh@ picture=pikch@ nature=neich@ future=fyuch@ creatures=krich@z vat=vat hm=m mmm=m shh=sh ah=a aha=aha whoa=wou hush=hash halt=holt guest=gest guests=gests guess=ges tongue=tang league=lig eaten=itn eat=it ate=eit sea=si tea=ti please=pliz easy=izi easily=izili neither=naidh@ either=aidh@ height=hait weigh=wei weighs=weiz weight=weit neighbour=neib@ neighbours=neib@z neighbour's=neib@z eighteen=eitin friend=frend friends=frendz field=fild fields=fildz thief=thif piece=pis chief=chif lie=lai lies=laiz die=dai died=daid pie=pai ties=taiz science=sai@ns view=vyu new=nyu few=fyu dew=dyu stew=styu screw=skru shoes=shuz shoe=shu lose=luz move=muv moves=muvz prove=pruv whose=huz soup=sup group=grup wound=wund youth=yuth route=rut stomach=stam@k oven=avn govern=gavn front=frant onions=any@nz onion=any@n worry=wari sorry=sori borrow=borou dozen=dazn company=kamp@ni comfort=kamf@t colour=kal@ colours=kal@z""".split())
RULES = [(re.compile(a), b.split()) for a, b in (x.split(' -> ') for x in """tch -> ch
ch -> ch
sh -> sh
th(?=e[rmny]?$|is|at|os|us|an$|ough) -> dh
th -> th
ph -> f
wh -> w
^wr -> r
^kn -> n
gh(?=t) ->
igh -> a i
eigh -> e i
augh -> o
ough -> o
gh ->
ck -> k
qu -> k w
x -> k s
ng(?=$|s$|l|[^aeiouy]) -> N
nk -> N k
tion -> sh @ n
sion -> zh @ n
ture$ -> ch @
ee -> i
ea(?=r) -> i a
ea -> i
ie(?=s$|d$) -> i
ie -> i
ei -> i
oa -> o u
oo -> u
oi -> o i
oy -> o i
ou -> a u
ow$ -> o u
ow -> a u
aw -> o
au -> o
ai(?=r) -> e a
ai -> e i
ay -> e i
ey$ -> i
ew -> u
ue$ -> u
ui -> u
ar(?=[^aeiouy]|$) -> a
or(?=[^aeiouy]|$) -> o
(?:er|ir|ur)(?=[^aeiouy]|$) -> @
ore$ -> o
are$ -> e a
ire$ -> a i @
ure$ -> u @
ere$ -> i a
(?<=[td])ed$ -> i d
(?<=[pkfsxhc])ed$ -> t
(?<=[a-z])ed$ -> d
(?<=[szxc])es$ -> i z
(?<=sh)es$ -> i z
(?<=ch)es$ -> i z
a(?=[bcdfgklmnpstvz]e(?:s|d)?$) -> e i
i(?=[bcdfgklmnpstvz]e(?:s|d)?$) -> a i
o(?=[bcdfgklmnpstvz]e(?:s|d)?$) -> o u
u(?=[bcdfgklmnpstvz]e(?:s|d)?$) -> u
e(?=[bcdfgklmnpstvz]e(?:s|d)?$) -> i
i(?=nd$|ld$) -> a i
(?<=[a-z])le$ -> @ l
(?<=[aeiouy][bcdfgklmnprstvz])es$ -> z
(?<=[a-z][a-z])e$ ->
(?<=[bcdfghklmnprstvz])y$ -> i
^y -> y
y -> i
c(?=[eiy]) -> s
c -> k
g(?=e$|es$|ed$|i[aou]) -> j
dge -> j
(?<=[aeiouy][a-z])s$ -> z
ss -> s
(?<=a|e|i|o|u)s(?=[aeiou]) -> z
s -> s
us$ -> @ s
a$ -> @
a -> a
e -> e
i -> i
o -> o
u -> a
ll -> l
rr -> r
([bdfgklmnprtpz])\\1 -> \\1
([bdfghjklmnprtvwz]) -> \\1
' ->""".replace(' ->\n', ' -> \n').replace("' ->", "' -> ").split('\n'))]
SPELT = re.compile(r'dh|th|sh|ch|zh|ng|[a-z@]')
def said(w):
    if w in KNOWN: return ['N' if s == 'ng' else s for s in SPELT.findall(KNOWN[w])]
    if w.endswith("'s") and w[:-2]: return said(w[:-2])+['z']
    if w.endswith("n't"): return said(w[:-3])+['n', 't']
    out, i = [], 0
    while i < len(w):
        for r, to in RULES:
            m = r.match(w, i)
            if m and m.end() > i: out += [m.group(1)] if to == ['\\1'] else to; i = m.end(); break
        else: i += 1
    return [s for k, s in enumerate(out) if k == 0 or s != out[k-1]]
def sounds(text):
    out = ['_']
    for bit in re.findall(r"[a-z']+|[,.!?;:-]+", text.lower().replace('-', ' ')):
        if bit[0].isalpha(): out += said(bit)
        elif out[-1] != '_': out.append('_')
    return out if out[-1] == '_' else out+['_']
def kind(s): return KINDS.index(s if s in 'aiueo' else 'e' if s == '@' else s if s in ('N', '_') else 'M' if s in 'mbp' else 'F' if s in 'fvw' else 'S' if s in ('s', 'sh', 'z', 'zh', 'j', 'ch') else 'T' if s in ('t', 'd', 'n', 'r', 'l', 'th', 'dh') else 'K')
LINES = [(l['id'], l['text'], l['who']) for q in json.load(open(ROOT+'/sources/voices/lines.json')).values() for l in q if os.path.exists(f"{VOICE}/{l['id']}.m4a")]
# --- from the recording to numbers
def hear(name):
    with tempfile.TemporaryDirectory() as t: subprocess.run(['afconvert', f'{VOICE}/{name}.m4a', t+'/a.wav', '-f', 'WAVE', '-d', f'LEI16@{R}', '-c', '1'], check=True); return wavfile.read(t+'/a.wav')[1].astype(float)/32768
MEL = None
def spectrum(x, win=320):
    n = len(x)//HOP+1; y = np.pad(np.append(x[0], x[1:]-.95*x[:-1]), (win//2, win)); f = np.stack([y[i*HOP:i*HOP+win] for i in range(n)])*np.hamming(win); return np.abs(np.fft.rfft(f, 512))**2+1e-9
def features(x):
    global MEL
    if MEL is None: hz = np.linspace(0, R/2, 257); m = lambda f: 2595*np.log10(1+f/700); e = np.linspace(m(80), m(7600), 28); MEL = np.stack([np.clip(np.minimum((m(hz)-e[i])/(e[i+1]-e[i]), (e[i+2]-m(hz))/(e[i+2]-e[i+1])), 0, None) for i in range(26)], 1)
    c = dct(np.log(spectrum(x)@MEL+1e-7), axis=1, norm='ortho')[:, :14]; pad = lambda a, k: np.pad(a, ((k, k), (0, 0)), 'edge'); d = sum(k*(pad(c, 4)[4+k:len(c)+4+k]-pad(c, 4)[4-k:len(c)+4-k]) for k in (1, 2, 3, 4))/60; dd = sum(k*(pad(d, 4)[4+k:len(c)+4+k]-pad(d, 4)[4-k:len(c)+4-k]) for k in (1, 2, 3, 4))/60; return np.concatenate([c, d*3, dd*6], 1)
# --- three pieces for each sound, one after the other; each knows what it is like as a few round heaps
STATES = 3
def lay(seq, L, starts=None):
    """the best way to lay the sounds along the line. L: how well each step fits each piece, (steps, pieces). Rests may be left out"""
    T, N = L.shape; opt = np.array([s == '_' for s in seq]); n = len(seq); best = np.full((T, N), -1e18); frm = np.zeros((T, N), np.int8); best[0, 0] = L[0, 0]; skip0 = 1 if not opt[0] else 0
    if opt[0]: best[0, STATES] = L[0, STATES]-2
    first = np.arange(N) % STATES == 0; after = np.zeros(N, bool); after[[i*STATES for i in range(1, n) if opt[i-1]]] = True; stay, go, hop = -.45, -1.0, -2.5; rng = np.arange(N)
    for t in range(1, T):
        p = best[t-1]; a = p+stay; b = np.concatenate([[-1e18], p[:-1]+go]); c = np.full(N, -1e18); c[STATES+1:] = np.where(after[STATES+1:], p[:-STATES-1]+hop, -1e18); q = np.stack([a, b, c]); k = q.argmax(0); best[t] = q[k, rng]+L[t]; frm[t] = k
    s = N-1 if best[T-1, N-1] >= best[T-1, N-1-STATES]-1 or not opt[-1] else N-1-STATES; path = np.zeros(T, int)
    for t in range(T-1, -1, -1): path[t] = s; s -= (0, 1, STATES+1)[frm[t, s]] if t else 0
    return path, best[T-1, path[-1]]
def fit(X, m):
    """a few heaps for one piece"""
    if len(X) < m*25: m = max(1, len(X)//25)
    mu, var = X.mean(0), X.var(0)+.02; M, S, W = mu[None], var[None], np.ones(1)
    while len(M) < m:
        M = np.concatenate([M-.2*np.sqrt(S), M+.2*np.sqrt(S)])[:m]; S = np.concatenate([S, S])[:m]; W = np.full(len(M), 1/len(M))
        for _ in range(6): p = near(X, (M, S, W), True); r = np.exp(p-p.max(1, keepdims=True)); r /= r.sum(1, keepdims=True); k = r.sum(0)+1e-3; M = (r.T@X)/k[:, None]; S = np.maximum((r.T@X**2)/k[:, None]-M**2, .06*var)+.01; W = k/k.sum()
    return M, S, W
def near(X, g, each=False):
    M, S, W = g; p = np.log(W+1e-9)-.5*(np.log(2*np.pi*S).sum(1)+((X[:, None]-M)**2/S).sum(2)); 
    if each: return p
    m = p.max(1); return m+np.log(np.exp(p-m[:, None]).sum(1))
def even(L, s, each):
    """a first guess: between two rests every sound is given its share"""
    T, N = L.shape; w = np.array([0 if q == '_' else 1.0 if q[0] in 'aiueo@' else .7 for q in s]); path, b = lay(s, L); out = path.copy(); i = 0
    # the stretches between the rests that were found; their sounds are dealt out evenly
    rest = np.array([s[p//STATES] == '_' for p in path]); t = 0
    while t < T:
        u = t
        while u < T and rest[u] == rest[t]: u += 1
        if not rest[t]: a, z = path[t]//STATES, path[u-1]//STATES; ids = [k for k in range(a, z+1) if s[k] != '_']; c = np.cumsum([0]+[w[k] for k in ids]); q = (np.arange(u-t)+.5)/(u-t)*c[-1]; j = np.clip(np.searchsorted(c, q, 'right')-1, 0, len(ids)-1); fr = (q-c[j])/np.diff(c)[j]; out[t:u] = np.array(ids)[j]*STATES+np.clip((fr*STATES).astype(int), 0, STATES-1)
        t = u
    return out, b
def pieces(path, seq):
    out = []; t = 0; ids = path//STATES
    while t < len(ids):
        u = t
        while u < len(ids) and ids[u] == ids[t]: u += 1
        out.append([seq[ids[t]], t, u]); t = u
    return out
# --- lips: while they are shut the voice loses its upper half. So the edges of every m, b and p can be found more exactly than those of the other sounds
def upper(x): P = spectrum(x, 160); f = np.arange(257)*R/512; return 10*np.log10(P[:, (f > 700) & (f < 4200)].sum(1)+1e-6)
def shut(E, a, b):
    """the edges of an m, b or p, moved to where the voice really jumps: down where the lips meet, up where they part. Never further than a few hundredths of a second"""
    d = np.zeros(len(E)); d[2:-2] = E[4:]-E[:-4]; at = lambda lo, hi, f: (lambda lo, hi: lo+int(f(d[lo:hi])) if hi > lo else lo)(max(0, lo), min(len(E), hi)); i = at(a-5, a+6, np.argmin); i = i if d[i] < -2.5 else a; j = at(max(i+5, a+4), b+4, np.argmax); j = j if d[j] > 2.5 else b; return i, max(j, i+6), -d[i], d[j]

def start(a):
    x, s, f = a; e = np.log(np.convolve(spectrum(x).sum(1), np.ones(5)/5, 'same')[:len(f)]+1e-7); quiet = e < np.percentile(e, 92)-6.2; n = len(s)*STATES; L = np.zeros((len(f), n)); rest = np.repeat([q == '_' for q in s], STATES); L[:, rest] = np.where(quiet, 1.5, -6)[:, None]; L[:, ~rest] = np.where(quiet, -1.2, .4)[:, None]
    return even(L, s, 0)[0]
def relay(a):
    s, f, G, back = a; known = {k: near(f, G[k]) if k in G else near(f, back)-3 for k in {(q, j) for q in s for j in range(STATES)}}; return lay(s, np.stack([known[(q, j)] for q in s for j in range(STATES)], 1)/3.2)
def main():
    rounds = 20; seqs = [sounds(t) for _, t, _ in LINES]; names = [n for n, _, _ in LINES]
    with ThreadPoolExecutor(6) as p: waves = list(p.map(hear, names))
    F = [features(x) for x in waves]; who = [w for _, _, w in LINES]
    for w in set(who): idx = [i for i, q in enumerate(who) if q == w]; A = np.concatenate([F[i] for i in idx]); mu, sd = A.mean(0), A.std(0)+1e-3; [F.__setitem__(i, (F[i]-mu)/sd) for i in idx]
    count = {}; few = [i for i in np.random.default_rng(1).permutation(len(LINES)) if len(seqs[i]) < 70 and count.setdefault(who[i], []).append(i) is None and len(count[who[i]]) <= 9]; print(len(LINES), 'lines, learning from', len(few), flush=True)
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        paths = list(ex.map(start, [(waves[i], seqs[i], F[i]) for i in few], chunksize=4)); back = fit(np.concatenate([F[i] for i in few])[::7], 1)
        for r in range(rounds):
            heap = {}; [heap.setdefault((seqs[i][p//STATES], p % STATES), []).append(F[i][t]) for path, i in zip(paths, few) for t, p in enumerate(path)]; m = 1 if r < 6 else 2 if r < 11 else 4 if r < 16 else 6; G = {k: fit(np.array(v), m if k[0] != '_' else m+2) for k, v in heap.items()}
            new = list(ex.map(relay, [(seqs[i], F[i], G, back) for i in few], chunksize=6)); moved = np.mean([np.abs(a//STATES-b//STATES).mean() for a, (b, _) in zip(paths, new)]); score = sum(b for _, b in new)/sum(len(F[i]) for i in few); paths = [a for a, _ in new]; print(f'  round {r+1}: fits {score:.3f}, moved {moved:.3f}', flush=True)
        last = [a for a, _ in ex.map(relay, [(seqs[i], F[i], G, back) for i in range(len(LINES))], chunksize=6)]
    notes = json.load(open(VOICE+'/voices.json')); keep = {}; off = []
    for n, s, x, p in zip(names, seqs, waves, last):
        q = pieces(p, s); E = upper(x); amp = np.sqrt(np.convolve(np.pad(x**2, (0, HOP*8)), np.ones(320)/320, 'same')[::HOP][:len(E)]); top = np.percentile(amp, 97)+1e-9
        for i, (c, a, b) in enumerate(q):      # the lips settle the matter with their neighbours
            if c not in 'mbp': continue
            a2, b2, da, db = shut(E, a, b); off.append(max(da, db))
            if i and q[i-1][0] == '_': a2 = max(a, b2-(24 if c in 'bp' else 30))
            if i: q[i-1][2] = a2; q[i-1][1] = min(q[i-1][1], a2-1)
            if i+1 < len(q): q[i+1][1] = b2; q[i+1][2] = max(q[i+1][2], b2+2)
            q[i][1:] = [a2, b2]
        for i in range(1, len(q)): q[i][1] = max(q[i-1][1]+1, q[i][1]); q[i-1][2] = q[i][1]
        keep[n] = [[c, int(a), int(b)] for c, a, b in q]; text = ''; t = 0      # two letters for each sound: what it is and how loud (four steps), and how long in fiftieths of a second
        rows = []
        for c, a, b in q:
            k = kind(c); loud = 0 if c == '_' else min(1, (amp[a:max(b, a+1)].max()/top)**.7)
            if rows and rows[-1][0] == k and k < 5: rows[-1][2] = b; rows[-1][3] = max(rows[-1][3], loud)
            else: rows.append([k, a, b, loud])
        for k, a, b, loud in rows:
            long = max(1, round(b/4)-t); t += long; text += AB[k*4+min(3, int(loud*4))]
            while long > 63: text += AB[63]+AB[k*4+min(3, int(loud*4))]; long -= 63
            text += AB[long]
        notes[n]['l'] = text; notes[n].pop('m', None)
    json.dump(notes, open(VOICE+'/voices.json', 'w'), separators=(',', ':')); os.makedirs(ROOT+'/sources/voices/build', exist_ok=True); json.dump(keep, open(ROOT+'/sources/voices/build/laid.json', 'w')); off = np.array(off); print(len(keep), 'lines,', os.path.getsize(VOICE+'/voices.json')//1000, 'kB;', f'{len(off)} times m, b or p, the voice clearly jumps there in {100*(off > 4).mean():.0f}%')
AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
if __name__ == '__main__':
    if sys.argv[1:2] == ['words']: print(' '.join(f'{w}={"".join(said(w))}' for w in sorted({w for _, t, _ in LINES for w in re.findall(r"[a-z']+", t.lower())})))
    else: main()
