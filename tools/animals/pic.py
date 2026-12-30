"""Pictures of a mesh with a measuring grid and, if wanted, its joints drawn over it."""
from beast import *
import subprocess
BL = "/Applications/Blender.app/Contents/MacOS/Blender"; HERE = os.path.dirname(os.path.abspath(__file__))
AX = dict(right=([1, 0, 0], [0, 1, 0]), left=([-1, 0, 0], [0, 1, 0]), top=([1, 0, 0], [0, 0, -1]), front=([0, 0, -1], [0, 1, 0]), back=([0, 0, 1], [0, 1, 0]), below=([1, 0, 0], [0, 0, 1]))
def render(jobs):
    p = tmp("jobs.json"); json.dump(jobs, open(p, "w")); r = subprocess.run([BL, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "look.py"), "--", p], capture_output=True, text=True)
    if r.returncode: print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit(1)
def basis(j):
    if "turn" in j: a, e = np.radians(j["turn"]), np.radians(j.get("up", 0)); d = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); return r, np.cross(d, r)
    return tuple(np.array(q, float) for q in AX[j["view"]])
def draw(j, grid=.1, joints=None, par=None, text="", ground=False):
    from PIL import Image, ImageDraw
    im = Image.open(j["out"]).convert("RGBA"); bg = Image.new("RGBA", im.size, (176, 180, 184, 255)); d = ImageDraw.Draw(bg); w, h = im.size; k = w/j["span"]; r, u = basis(j); c = np.array(j["centre"], float); at = lambda p: (w/2+k*float((np.asarray(p)-c)@r), h/2-k*float((np.asarray(p)-c)@u))
    if grid:
        cr, cu = c@r, c@u; hr, hu = w/2/k, h/2/k
        for q in np.arange(np.ceil((cr-hr)/grid), np.floor((cr+hr)/grid)+1): x = w/2+k*(q*grid-cr); big = abs(q % 5) < .01; d.line([(x, 0), (x, h)], fill=(120, 124, 130) if big else (158, 162, 167)); d.text((x+2, h-11), f"{q*grid:.2f}", fill=(60, 60, 60))
        for q in np.arange(np.ceil((cu-hu)/grid), np.floor((cu+hu)/grid)+1): y = h/2-k*(q*grid-cu); big = abs(q % 5) < .01; d.line([(0, y), (w, y)], fill=(120, 124, 130) if big else (158, 162, 167)); d.text((2, y-11), f"{q*grid:.2f}", fill=(60, 60, 60))
    if ground: y = at([0, 0, 0])[1]; d.line([(0, y), (w, y)], fill=(90, 60, 30), width=2)
    bg.alpha_composite(im); d = ImageDraw.Draw(bg)
    if joints is not None:
        for i, p in enumerate(joints.values() if isinstance(joints, dict) else joints):
            x, y = at(p)
            if par is not None and par[i] >= 0: d.line([at((list(joints.values()) if isinstance(joints, dict) else joints)[par[i]]), (x, y)], fill=(230, 40, 40), width=2)
            d.ellipse([x-3, y-3, x+3, y+3], fill=(255, 230, 0), outline=(120, 0, 0))
    if text: d.text((6, 4), text, fill=(0, 0, 0))
    return bg.convert("RGB")
def sheet(ims, cols, out, gap=4):
    from PIL import Image
    rows = [ims[i:i+cols] for i in range(0, len(ims), cols)]; W = max(sum(i.width+gap for i in r) for r in rows); H = sum(max(i.height for i in r)+gap for r in rows); o = Image.new("RGB", (W, H), "white"); y = 0
    for r in rows:
        x = 0
        for i in r: o.paste(i, (x, y)); x += i.width+gap
        y += max(i.height for i in r)+gap
    o.save(out)
