"""Scanned grounds, barks and stone, balanced to one light and one season. python3 -I tools/land/surfaces.py [name...] -> sources/land/pack/<name>_{c,n}.png (c: colour + height, n: facing x, y + roughness)"""
import sys, site, os; sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
R = os.path.dirname(os.path.abspath(__file__)) + '/../../sources/'; O = R + 'land/pack/'
# name: scan, mean colour wanted (sRGB 0-255), how strongly to keep its own colours, contrast
S = dict(ground0=('withered_grass', (168, 146, 98), .9, 1), ground1=('forrest_ground_01', (116, 116, 62), .85, 1), ground2=('dirt_floor', (164, 134, 100), .7, 1.05), ground3=('brown_mud_dry', (122, 95, 68), .9, .95), ground4=('gravel_floor_02', (176, 162, 138), 1, 1), ground5=('dry_decay_leaves', (122, 84, 56), .85, .9), ground6=('stony_dirt_path', (128, 106, 82), .8, .75), ground7=('farm_soil', (92, 68, 49), .9, 1.1),
  bark0=('bark_willow_02', (122, 112, 98), .8, 1), bark1=('pine_bark', (128, 106, 88), .55, 1.15), bark2=('chinese_cedar_bark', (112, 88, 72), .8, 1.1), bark3=('bark_brown_02', (104, 90, 72), .35, 1), stone0=('rustic_stone_wall', (158, 146, 124), .75, .95))
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
FACES = [(556, 84, 924, 236), (1040, 88, 1386, 232), (222, 296, 618, 526), (1238, 292, 1512, 520), (96, 756, 648, 916), (712, 752, 1046, 918), (1100, 744, 1436, 912), (424, 976, 872, 1140)] # single stones in the scan of the wall, in 1600ths of its width
def faces(): # eight bare faces of stone without their joints, for the stones that lie loose on top of the wall: two across, four down
    d = R + 'polyhaven/rustic_stone_wall/'; W, H = 512, 256; C, N = np.zeros((H * 4, W * 2, 4), np.float32), np.zeros((H * 4, W * 2, 3), np.float32); src = {f: Image.open(d + f).convert('RGB') for f in ('diffuse.jpg', 'arm.jpg', 'nor_gl.jpg')}; want = lin(np.array((160, 149, 128), np.float32) / 255)
    for i, q in enumerate(FACES):
        box = [v * src['diffuse.jpg'].size[0] / 1600 for v in q]; c, arm, nor = [np.asarray(src[f].resize((W, H), Image.LANCZOS, box=box)).astype(np.float32) / 255 for f in ('diffuse.jpg', 'arm.jpg', 'nor_gl.jpg')]; c = lin(c); m = c.mean((0, 1)); hue = c / (c @ np.array([.2126, .7152, .0722], np.float32))[..., None]; mean = m / (m @ [.2126, .7152, .0722]); l = (c @ np.array([.2126, .7152, .0722], np.float32)); l = (l / l.mean()) ** 1.12; out = l[..., None] * (mean + (hue - mean) * .8); out *= (want / out.mean((0, 1))) ** .8; y, x = i // 2 * H, i % 2 * W; C[y:y + H, x:x + W] = np.dstack([srgb(np.clip(out * .9, 0, 1)), np.ones((H, W))]); N[y:y + H, x:x + W] = np.dstack([nor[..., 0], nor[..., 1], arm[..., 1]])
    Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)[..., :3]).save(O + 'stone1_c.png'); Image.fromarray((np.clip(N, 0, 1) * 255 + .5).astype(np.uint8)).save(O + 'stone1_n.png'); return 'stone1'
def one(k):
    if k == 'stone1': return faces()
    n, want, keep, con = S[k]; d = R + 'polyhaven/' + n + '/'; N = 1024; im = lambda f, m='RGB': np.asarray(Image.open(d + f).convert(m).resize((N, N), Image.LANCZOS)).astype(np.float32) / 255
    c, arm, nor = lin(im('diffuse.jpg')), im('arm.jpg'), im('nor_gl.jpg'); h = np.asarray(Image.open(d + next(f for f in os.listdir(d) if f.startswith('displacement'))).convert('I;16' if n != 'dirt_floor' else 'L').resize((N, N))).astype(np.float32); lo, hi = np.percentile(h, (1, 99)); h = np.clip((h - lo) / (hi - lo + 1e-6), 0, 1)
    l = c @ np.array([.2126, .7152, .0722], np.float32); m = c.mean((0, 1)); w = lin(np.array(want, np.float32) / 255); hue = c / (l[..., None] + 1e-5); mean = m / (m @ [.2126, .7152, .0722]); hue = mean + (hue - mean) * keep; l2 = (l / l.mean()) ** con; out = l2[..., None] * hue * (.55 + .45 * arm[..., :1] ** 1.3); out *= w / out.mean((0, 1))
    if k == 'bark3': g = np.clip(out[..., 1] - np.maximum(out[..., 0], out[..., 2]), 0, 1); out[..., 1] -= g * .9
    rgba = np.dstack([srgb(np.clip(out, 0, 1)), h * .98 + .02]); Image.fromarray((np.clip(rgba, 0, 1) * 255 + .5).astype(np.uint8)).save(O + k + '_c.png', compress_level=1); Image.fromarray((np.dstack([nor[..., 0], nor[..., 1], arm[..., 1]]) * 255 + .5).astype(np.uint8)).save(O + k + '_n.png', compress_level=1); return k
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); names = sys.argv[1:] or [*S, 'stone1']
    with ProcessPoolExecutor(8) as p: print(*p.map(one, names))
