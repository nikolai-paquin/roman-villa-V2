"""public/house/people/people.json from the cast table and whatever files exist there."""
import sys, os, json; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from expo import *; import cast, shutil
PUB = os.path.join(HERE, "../../public/house/people"); KEEP = os.path.join(HERE, "../../sources/person/house"); old = json.load(open(os.path.join(KEEP, "person.json"))); w = os.path.join(PUB, "weave.ktx2")
os.path.exists(w) or shutil.copyfile(os.path.join(KEEP, "weave.ktx2"), w)
META = json.load(open(os.path.join(BASE, "clips", "clips.json")))["clips"]
def about(c): return {n: dict(v, **{k: META[n][k] for k in ("layer", "from", "to", "holds", "lies", "moves", "works_on", "turn", "pull", "taken", "falls", "lands", "pours_from", "without", "moments") if n in META and k in META[n]}) for n, v in c.items()}      # what the browser has to know about a clip
fams = {}
for f in ("tunic", "dress"):
    j = os.path.join(BUILD, "clips_%s.json" % f)
    if os.path.exists(j) and os.path.exists(os.path.join(PUB, "clips_%s.glb" % f)): fams[f] = dict(file="clips_%s.glb" % f, walkSpeed=old["walkSpeed"], clips=about(json.load(open(j))), **(dict(far="far_%s.glb" % f) if os.path.exists(os.path.join(PUB, "far_%s.glb" % f)) else {}))
ppl = {}
def mantle(k): import garb; f = os.path.join(HERE, "../../sources/person/cast", k, "mantle.json"); return dict(mantle=json.load(open(f))["weave"]) if "cloak" in garb.get(k) and os.path.exists(f) else {}
def weave(k, c): import garb; q = garb.get(k); return dict(cloth=[round((4*q["HW"]+.032)/.032, 2), round((q["LEN"]+.018)/.032, 2)], **mantle(k), **c.get("weave_extra", {}))
for k, c in cast.CAST.items():
    if not os.path.exists(os.path.join(PUB, k+".glb")): continue
    s = c["height"]/1.71; ppl[k] = dict(name=c["name"], family=c["family"], file=k+".glb", height=c["height"], scale=round(s, 4), eyeHeight=round(old["eyeHeight"]*s, 4), far="far_"+k, weave=weave(k, c), **c.get("browser", {}))
d = dict(note="Every figure is modelled 1.71 m tall on one skeleton: multiply the whole figure by scale. walkSpeed is for scale 1, so multiply it by scale too. eyeHeight is already the person's own.", modelHeight=1.71, **{k: old[k] for k in ("bones", "morphs", "eyeAxis", "eyeLimitsDegrees") if k in old}, weave="weave.ktx2", families=fams, people=ppl)
f = os.path.join(PUB, "people.json"); json.dump(d, open(f+".part", "w"), indent=1); os.replace(f+".part", f); print("PEOPLE", list(ppl), "families", {k: list(v["clips"]) for k, v in fams.items()})
