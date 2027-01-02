"""What all heads share, worked out once: MakeHuman's European heads (man, woman; young, old; child), the rings of points around lids and lips, and where the marks of a face lie on the mesh. -> sources/person/portrait/base.npz"""
from lib import *
N_SKIN = 13380
class Rings:
    """walks along the edges of a mesh of quads"""
    def __init__(s, B):
        s.B = B; s.E = {}; s.VE = {}
        for f, q in enumerate(B):
            c = [int(x) for x in q]; c = [c[i] for i in range(4) if c[i] != c[i-1]]
            for a, b in zip(c, c[1:]+c[:1]): s.E.setdefault((min(a, b), max(a, b)), []).append(f); s.VE.setdefault(a, set()).add(b); s.VE.setdefault(b, set()).add(a)
    def on(s, a, b):
        """straight on over b"""
        if a is None or b is None or len(s.VE[b]) != 4: return None
        near = set()
        for f in s.E[(min(a, b), max(a, b))]: near |= {int(x) for x in s.B[f]}
        r = [c for c in s.VE[b] if c not in near]; return r[0] if len(r) == 1 else None
    def loop(s, a, n):
        for b in s.VE[a]:
            o = [a, b]
            while len(o) < n+2:
                c = s.on(o[-2], o[-1])
                if c is None: break
                if c == a:
                    if len(o) == n: return o
                    break
                o.append(c)
    def across(s, k, first, most):
        """the rings beside ring k, one after the other; `first` chooses among the two sides"""
        m = len(k); side = [[b for b in s.VE[a] if b not in (k[i-1], k[(i+1) % m])] for i, a in enumerate(k)]; st = int(np.argmax([abs(first(q[0])-first(q[1])) if len(q) == 2 else 0 for q in side])); row = [None]*m; row[st] = max(side[st], key=first)      # sure at one spoke; the others go along with their neighbour
        for i in range(st+1, st+m): row[i % m] = next(b for b in side[i % m] if b in s.VE[row[(i-1) % m]])
        out = [k, row]
        while len(out) < most+1:
            c = [s.on(p, q) for p, q in zip(out[-2], out[-1])]
            if any(q is None for q in c): break
            out.append(c)
        return out[1:]
def shapes(M):
    t = lambda a, b: M.V+M.target('macrodetails/caucasian-'+a)+M.target(f'macrodetails/universal-{b}-averagemuscle-averageweight'); return {f'{g}_{a}': t(f'{g}-{a}', f'{g}-{a}') for g in ('male', 'female') for a in ('young', 'old', 'child')}
if __name__ == '__main__':
    M = Mesh(); S = shapes(M); body = M.G == 'body'; B = M.F[body]; R = Rings(B); V = S['male_young']; out = dict(V0=M.V)
    out.update({'S_'+k: v for k, v in S.items()})
    # the mouth: 38 spokes; row 0 lies outside the lips, row 6 is the border of the red, 11 and 12 are where the lips meet, the last ones lie inside the mouth
    k = R.loop(414, 38); c = V[k][:, :2].mean(0)*[0, 1]; d = lambda sg: (lambda b: sg*-np.linalg.norm((V[b][:2]-c)*[1, 1]))
    inn = R.across(k, d(1), 24); far = R.across(k, d(-1), 9); rows = far[::-1]+[k]+inn; a = np.array(rows); up = np.argmax(V[k][:, 1]-np.abs(V[k][:, 0])*9); a = np.roll(a, -up, 1)      # spoke 0 is the middle of the upper lip
    if V[a[len(far), 3], 0] < 0: a = np.roll(a[:, ::-1], 1, 1)      # then towards their left
    out['mouth'] = a; out['mouth_k'] = len(far); print('mouth', a.shape, 'row of 414:', len(far)); 
    for j, r in enumerate(a): print(j, 'top', V[r[0]].round(4), 'below', V[r[19]].round(4), 'corner', V[r[np.argmax(V[r][:, 0])]].round(4))
    for sd, sg, st in (('l', 1, 13352), ('r', -1, None)):
        if st is None: st = int(np.argmin(np.linalg.norm(V[:N_SKIN]-V[13352]*[-1, 1, 1], axis=1)))
        e = V[M.group(f'helper-{sd}-eye')].mean(0); k = R.loop(st, 28); g = lambda q: (lambda b: q*-np.linalg.norm(V[b]-e)); inn = R.across(k, lambda b: -V[b][2]-20*np.linalg.norm(V[b][:2]-e[:2]), 14); far = R.across(k, lambda b: np.linalg.norm(V[b][:2]-e[:2]), 9); a = np.array(far[::-1]+[k]+inn)
        s0 = int(np.argmin(V[k][:, 0]*sg)); a = np.roll(a, -s0, 1)      # spoke 0 is the inner corner, then along the upper lid
        if V[a[len(far), 7], 1] < V[a[len(far), 21], 1]: a = np.roll(a[:, ::-1], 1, 1)
        out['eye_'+sd] = a; out['eye_k'] = len(far); print('eye', sd, a.shape, 'rim row', len(far)); p = V[a[len(far)]]; print('  outer corner spoke', int(np.argmax(p[:, 0]*sg)), 'rows', [(j, V[r][:, 2].mean().round(4), np.ptp(V[r][:, 1]).round(4)) for j, r in enumerate(a)])
    # marks: what the Mac's own finder sees on the drawn head, tied to the mesh
    uv = M.T.copy(); uv[:, 1] = 1-uv[:, 1]; eye = np.isin(M.G, ['helper-l-eye', 'helper-r-eye']); Fa, FTa = quads(M.F[body | eye]), quads(M.FT[body | eye])
    for sex, skin in (('male', 'young_caucasian_male/young_lightskinned_male_diffuse.png'), ('female', 'young_caucasian_female/young_lightskinned_female_diffuse.png')):
        v = S[sex+'_young']; pic = np.asarray(Image.open(f'{MH}/mh/skins/{skin}').convert('RGB')); mid = (0, v[:N_SKIN, 1].max()-.13, 0); W = 1200; im = shade(v, Fa, normals(v, M.F[body | eye]), uv=uv, pic=pic, fuv=FTa, mid=mid, size=.34, W=W, H=W, light=(0, .3, 1)); f = f'{WORK}/base-{sex}.png'; png(f, im)
        L = json.loads(subprocess.run([WORK+'/bin/marks', f], capture_output=True, text=True).stdout)['parts']; Fb = quads(B); t, b, _ = raster(view(v, mid=mid, size=.34, W=W, H=W), Fb, W, W)
        for n, q in L.items():
            if n[:3] in ('eye', 'pup'): continue
            ij = np.array(q); x, y = np.clip(ij[:, 0].astype(int), 0, W-1), np.clip(ij[:, 1].astype(int), 0, W-1)
            if n == 'contour':      # where the outline runs past the cheek, take the last point on it
                for i in range(len(x)):
                    while t[y[i], x[i]] < 0: x[i] += int(np.sign(W/2-x[i]))
            out[f'{sex}_{n}_v'] = Fb[t[y, x]]; out[f'{sex}_{n}_b'] = b[y, x]
        print(sex, {k: len(q) for k, q in L.items()})
    np.savez(WORK+'/base.npz', **out)
