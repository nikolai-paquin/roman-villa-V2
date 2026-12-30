"""Small glTF 2.0 binary writer: skinned meshes, morph targets, clips, embedded pictures. Blender axes in, glTF axes (+Y up, facing +Z) out."""
import numpy as np, json, struct, io
from PIL import Image
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); ax = lambda v: np.asarray(v)@C.T; axR = lambda R: np.einsum('ij,...jk,lk->...il', C, R, C)
class G:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version="2.0", generator="roman-villa tools/person"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], skins=[], animations=[], buffers=[{}]); s.tx = {}; s.ext = set()
    def view(s, data, target=None):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b += data; v = dict(buffer=0, byteOffset=o, byteLength=len(data)); target and v.update(target=target); s.j["bufferViews"].append(v); return len(s.j["bufferViews"])-1
    def acc(s, a, typ, comp=np.float32, target=None, mm=False, norm=False):
        a = np.ascontiguousarray(np.asarray(a, comp)); ct = {np.float32: 5126, np.uint16: 5123, np.uint8: 5121, np.uint32: 5125, np.int16: 5122}[comp]; d = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if mm: q = a.reshape(len(a), -1); d["min"] = [float(x) for x in q.min(0)]; d["max"] = [float(x) for x in q.max(0)]
        if norm: d["normalized"] = True
        s.j["accessors"].append(d); return len(s.j["accessors"])-1
    def image(s, src, size=None):
        """png for the packer; src: path or (name, PIL image)"""
        name = src.split("/")[-1].split(".")[0] if isinstance(src, str) else src[0]
        if (name, size) in s.tx: return s.tx[(name, size)]
        im = Image.open(src) if isinstance(src, str) else src[1]; im = im.resize(size, Image.LANCZOS) if size and im.size != size else im; o = io.BytesIO(); im.save(o, "PNG", compress_level=3)
        s.j["images"].append(dict(bufferView=s.view(o.getvalue()), mimeType="image/png", name=name)); s.j["textures"].append(dict(sampler=0, source=len(s.j["images"])-1, name=name)); s.tx[(name, size)] = len(s.j["textures"])-1; return s.tx[(name, size)]
    def material(s, name, **k): s.j["materials"].append(dict(name=name, **k)); [s.ext.add(e) for e in k.get("extensions", {})]; return len(s.j["materials"])-1
    def save(s, path):
        s.j["buffers"][0]["byteLength"] = len(s.b)
        if s.ext: s.j["extensionsUsed"] = sorted(s.ext)
        for k in [k for k, v in s.j.items() if v == []]: del s.j[k]
        js = json.dumps(s.j, separators=(",", ":")).encode(); js += b" "*(-len(js) % 4); b = bytes(s.b)+b"\0"*(-len(s.b) % 4); open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12+8+len(js)+8+len(b))+struct.pack("<I4s", len(js), b"JSON")+js+struct.pack("<I4s", len(b), b"BIN\0")+b)
