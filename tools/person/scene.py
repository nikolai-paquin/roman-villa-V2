"""Parts (parts/*.pkl) -> Blender objects with the materials used both for checking and for export."""
from common import *; import pickle
PARTS = os.path.join(SRC, "parts")
def img(name, data=False):
    i = bpy.data.images.get(name) or bpy.data.images.load(os.path.join(TEX, name)); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i
def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; p = n.nodes["Principled BSDF"]; L = n.links.new
    def tex(f, data=False, uv=None, ext='REPEAT'): t = n.nodes.new("ShaderNodeTexImage"); t.image = img(f, data); t.extension = ext; return t
    def has(f): return os.path.exists(os.path.join(TEX, f))
    def normal(f, st=1.0): t = tex(f, True); k = n.nodes.new("ShaderNodeNormalMap"); k.inputs[0].default_value = st; L(t.outputs[0], k.inputs[1]); return k
    p.inputs["Metallic"].default_value = 0
    if name.startswith("skin_"):
        s = name; c = tex(s+"_color.png"); L(c.outputs[0], p.inputs["Base Color"]); L(tex(s+"_rough.png", True).outputs[0], p.inputs["Roughness"]); L(normal(s+"_normal.png").outputs[0], p.inputs["Normal"])
        p.inputs["Subsurface Weight"].default_value = 1; p.inputs["Subsurface Radius"].default_value = (.0030, .0011, .0006); p.inputs["Subsurface Scale"].default_value = 1; p.inputs["Specular IOR Level"].default_value = .4
    elif name == "eyes":
        L(tex("eyes_color.png").outputs[0], p.inputs["Base Color"]); L(tex("eyes_rough.png", True).outputs[0], p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value = .55
        a = n.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Color"; mx = n.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(p.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs["Base Color"])
    elif name == "eye_shadow":
        t = tex("eye_shadow.png", ext='EXTEND'); L(t.outputs[0], p.inputs["Base Color"]); L(t.outputs[1], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = .5; p.inputs["Specular IOR Level"].default_value = 0
    elif name == "hair":
        t = tex("hair_color.png"); a = n.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Color"; mx = n.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(t.outputs[0], mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs["Base Color"]); L(t.outputs[1], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = .48; p.inputs["Specular IOR Level"].default_value = .35
    elif name == "hairdo":
        L(tex("hairdo_color.png").outputs[0], p.inputs["Base Color"]); L(tex("hairdo_rough.png", True).outputs[0], p.inputs["Roughness"]); L(normal("hairdo_normal.png").outputs[0], p.inputs["Normal"]); p.inputs["Specular IOR Level"].default_value = .45
    elif name == "linen" and not has("linen_color.png"): p.inputs["Base Color"].default_value = (.55, .53, .47, 1); p.inputs["Roughness"].default_value = .9
    elif name == "leather":
        t = tex("leather_color.png"); a = n.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Color"; mx = n.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(t.outputs[0], mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs["Base Color"]); o = tex("leather_orm.png", True); sp = n.nodes.new("ShaderNodeSeparateColor"); L(o.outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs["Roughness"]); L(sp.outputs[2], p.inputs["Metallic"]); L(normal("leather_normal.png").outputs[0], p.inputs["Normal"])
    return m
def build(name, rename=None):
    d = pickle.load(open(os.path.join(PARTS, name+".pkl"), "rb")); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in d["v"]], [], d["f"]); me.validate(clean_customdata=False)
    if len(me.polygons) != len(d["f"]): print("WARN", name, "faces dropped", len(d["f"])-len(me.polygons))
    uvs = me.uv_layers.new(name="UVMap"); uvs.data.foreach_set("uv", np.array([c for q in d["uv"] for c in q], np.float32).ravel())
    ca = me.color_attributes.new("Color", 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set("color", np.asarray(d["c"], np.float32).ravel())
    mats = list(dict.fromkeys(d["mat"])); [me.materials.append(material(m)) for m in mats]; me.polygons.foreach_set("material_index", np.array([mats.index(m) for m in d["mat"]], np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(d["f"]), bool)); me.update()
    if np.isfinite(d["n"]).any():
        cur = np.empty(len(me.vertices)*3); me.vertex_normals.foreach_get("vector", cur); cur = cur.reshape(-1, 3); n = np.where(np.isfinite(d["n"]), d["n"], cur); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; me.normals_split_custom_set_from_vertices([tuple(x) for x in n])
    o = bpy.data.objects.new(rename or name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in d["W"].items():
        g = o.vertex_groups.new(name=b); w = np.asarray(w)
        for i in np.where(w > 1e-4)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    if d["morph"]:
        o.shape_key_add(name="Basis")
        for k, dv in d["morph"].items(): sk = o.shape_key_add(name=k); sk.data.foreach_set("co", (d["v"]+dv).astype(np.float32).ravel()); sk.value = 0
    return o
