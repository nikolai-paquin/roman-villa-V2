import numpy as np, struct
def write_mdd(path, fr, fps=24.0):
    """fr: (F,V,3) big-endian MDD"""
    F, V = fr.shape[:2]
    with open(path, "wb") as f:
        f.write(struct.pack(">2i", F, V)); f.write((np.arange(F)/fps).astype(">f4").tobytes()); f.write(np.asarray(fr).astype(">f4").tobytes())
def add(obj, path, start=1):
    m = obj.modifiers.new("cache", "MESH_CACHE"); m.cache_format = 'MDD'; m.filepath = path; m.frame_start = start; m.play_mode = 'SCENE'; m.deform_mode = 'OVERWRITE'; m.time_mode = 'FRAME'; m.interpolation = 'LINEAR'
    return m
