"""What head and body agree on where they meet (the contract is work/faces/NECK.md): both are the same free mesh, so a point is named by its number there. The head keeps the faces in `quads`; the body leaves exactly these out and puts its own points of that list where the head says.
python3 neck.py -> necks/shared.npz; python3 neck.py <name> … -> necks/<name>.npz"""
from lib import *; from who import WHO; import collections
OUT = os.environ.get('NECKS', os.path.abspath(ROOT+'/../necks')); BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'armL', 'foreL', 'handL', 'fingL', 'thumL', 'slvL', 'clavR', 'armR', 'foreR', 'handR', 'fingR', 'thumR', 'slvR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR']
def bone(k):
    s = k[-1] if k[-2:-1] == '.' else ''
    if k.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')): return 'arm'+s
    if k.startswith(('clavicle', 'shoulder01')): return 'clav'+s
    if k.startswith('neck0'): return 'neck'
    if k in ('spine01', 'spine02') or k.startswith('breast'): return 'chest'
    if k.startswith(('spine', 'root', 'pelvis')): return 'spine'
    return 'head'
def weights(n):
    """how much each point follows the bones; what little the arms pull at the last points goes to the collarbones, so that lowering the arms leaves the join alone"""
    w = json.load(open(MPFB+'/rigs/standard/weights.default.json'))['weights']; W = np.zeros((n, 27))
    for k, v in w.items():
        b = BONES.index(bone(k))
        for i, q in v: W[int(i), b] += q
    return W/np.maximum(W.sum(1, keepdims=True), 1e-9)
def edge(F): return [k for k, c in collections.Counter(tuple(sorted((int(a), int(b)))) for f in F for a, b in zip(f, np.roll(f, -1))).items() if c == 1]
def shared(rows=6):
    """the faces of the head: from the lower rim of the atlas ten rows are peeled off, up to the first clean ring on the throat, and from there six rows go down again: a closed ring of 42 points round the root of the neck, in front at the pit of the throat"""
    M = Mesh(); W = weights(M.n); FQ = np.load(MH+'/atlas.npz')['head_v']; use = np.ones(len(FQ), bool)
    for _ in range(10): use &= ~np.isin(FQ, np.unique(edge(FQ[use]))).any(1)
    for _ in range(rows): b = set(np.unique(edge(FQ[use])).tolist()); use |= np.array([any(int(f[i]) in b and int(f[(i+1) % 4]) in b for i in range(4)) for f in FQ])
    e = edge(FQ[use]); nb = collections.defaultdict(list); [(nb[a].append(b), nb[b].append(a)) for a, b in e]; rim = [e[0][0]]
    while True:
        q = [x for x in nb[rim[-1]] if x not in rim]
        if not q: break
        rim.append(q[0])
    assert len(rim) == len(nb) and rim[0] in nb[rim[-1]], 'the ring is not closed'
    for s, c in (('L', 'clavL'), ('R', 'clavR')): W[:, BONES.index(c)] += W[:, BONES.index('arm'+s)]; W[:, BONES.index('arm'+s)] = 0
    v = np.unique(FQ[use]); wide = np.unique(FQ); return dict(v=v, quads=FQ[use], use=use, rim=np.array(rim), W=W[v].astype(np.float32), bones=BONES, wide=wide)
# the first twenty (freed.py): their ages as in LIFE.md; where nothing is written there, as they look
FIRST = dict(shue=31, ryojun=55, kakuen=81, ryukei=64, monk=35, fuku=48, nun=62, pilgrimwoman=40, girl=8, genzo=60, yagoro=50, retainer=38, tobei=53, pilgrim=45, soshichi=46, takematsu=12, kihachi=34, matahachi=41, farmer=50, mother=30)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); S = shared(); print('points', len(S['v']), 'faces', len(S['quads']), 'ring', len(S['rim']), 'and wider', len(S['wide'])); np.savez(OUT+'/shared.npz', **S)
    for n in sys.argv[1:]:
        z = np.load(f'{WORK}/{n}/fit.npz'); P = WHO[n]; col = json.load(open(f'{WORK}/{n}/skin.json')) if os.path.exists(f'{WORK}/{n}/skin.json') else {}
        np.savez(f'{OUT}/{n}.npz', X=z['X'][S['v']].astype(np.float32), wide=z['X'][S['wide']].astype(np.float32), neck=z['neck'], shaved=bool(P.get('shaved')), sex=P['sex'], years=P.get('years') or FIRST[n], **{k: np.array(v) for k, v in col.items()}); print(n, 'neck joint', z['neck'].round(4))
