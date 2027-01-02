# The steward: how to rebuild him

Everything runs offline from `sources/mpfb`, `sources/mh-assets` and `sources/cmu-mocap`.
`run.sh` starts Blender with its own settings folder (`sources/person/blender-home`); the normal Blender setup is never touched.
Scripts marked B go through `./run.sh <script>`, the others through `python3 <script>`. Working files go to `sources/person`, results to `sources/proof/person_stage2`.

1. Body: `01_base.py` B, `02_rest.py` B, `atlas.py`, `extract_mh.py` B
2. Clips: `03_walk.py` (CMU 07_02), `07_idle_turn.py` (made by hand rules)
3. Tunic: `04a_drape.py .012` B, `04b_belt.py .012` B, `04c_mend.py` (closes the left shoulder, lays the neckline on the skin), `08_sim.py walk` B, `08_sim.py stand` B (about 7 min)
4. Skin, head, leather: `05_skin.py head 2048`, `05_skin.py limbs 2048`, `06_head.py`, `09_leather.py`
5. Game parts: `10_tunic.py` (25 cloth bones, 4 weights), `cut.py` (removes hidden skin), `reduce.py limbs_cut 7000 limbs_lo` B, `bake_ao.py` B, `11_cloth_tex.py weave`, `11_cloth_tex.py garment`
6. Crowd version: `13_farparts.py`, `./far.sh`
7. Export: `12_export.py`, `12_export.py far`, then `node pack.mjs` and `node pack_weave.mjs`. Files are written under a temporary name and renamed.
8. Checks: `node check.mjs` (reads the packed files back), `14_poke.py` (cloth and skin crossing, per frame), `look_glb.py` B (renders the export)

Notes
- The delivered `person.glb` and `person_far.glb` were packed before the last edit to `cut.py`, which finds skin lying close under the shoulders more reliably. A rebuild includes that edit, so the shoulders will differ slightly.
- After that edit the limbs were not reduced again, so run step 5 from `cut.py` onwards before exporting.
- `WIDE=0 python3 12_export.py` gives the forearm swing as recorded; the default of 7 degrees keeps the hands off the skirt.
- Borrowed files and licences: `sources/person/licences.csv`.

## Clips for the household

All poses are worked out by rules in Python, with hands, elbows and feet solved onto real targets. The recordings in `sources/cmu-mocap` were used to judge timing and size (`mocap.py` reads them) and are not in the clips. Results: `sources/person/clips/<name>.npz` (same arrays as `idle.npz`) and `clips.json`, whose `note` explains every field. Things held: `tools/house/held.py`.

1. `20_sit.py` sit, then sit_down (starts on `idle`)
2. `21_recline.py` recline, then get_on, sleep and lie_down, which end or start on it
3. `22_talk.py` talk_a, talk_b, listen
4. `23_work.py` sweep, table_work, stir, tally, knead, wipe
5. `24_sit_hands.py` sit_talk, sit_read, sit_write, sit_eat, sit_sew (also writes `tools/house/mending.json`, the cloth on the lap)
6. `25_couch_hands.py` recline_eat, recline_talk
7. `26_upper.py` carry, shoulder, lantern: upper body only, solved over idle
8. `27_tasks.py` pick, dress_hair (needs `sit`), lean, tend
9. `28_check_clips.py` reads every file back and measures it

Every script takes clip names, so `python3 23_work.py stir` makes one again; all of them take about two minutes. If `idle.npz` or the skeleton changes, run them all in this order. Files are written under a temporary name and renamed.

- `motion.py` curves, solver, checks, saving; `poses.py` ways of standing, sitting and moving the hands; `grips.py` how each thing sits in the hand.
- Grips are found on the real skin and kept in `sources/person/grips.npz`. After changing a thing's thickness: `python3 grips.py out.png <name>`, then make the clips that use it again.
- The guards' grips (spear, sticks, practice sword, shield bar, shield rim) come from `fist.py`, which fits the whole hand at once, thumb over the fingers, from the starting answers in `fist_near.json`. `cast/hands.py` paints their knuckle folds, nails, palm lines and the change from hand to forearm over the skin pictures; `cast/dress.sh` runs it for guards. After packing, run `node tools/person/slim.mjs public/house/people/clips_tunic.glb`.
- To look: `python3 sheet.py stir out.png n=10 az=-35,60`; `close=r` shows a hand, `with=sit:0,-.5` adds a second person.
- `PYTHONPATH=tools/proof python3 tools/house/held.py` prints the size and triangle count of each thing.

## The household: twenty-five people from one skeleton

Everything is in `cast/`; working files go to `sources/person/cast/<id>/` and `sources/person/family/`, results to `public/house/people/`. The tables to edit are `cast/cast.py` (who, height, garment family, what each wears), `cast/bodies.py` (build and face), `cast/looks.py` (skin, hair, eyes), `cast/garb.py` (cut and colour of the clothes, cloaks, extras).

1. Bodies, all at the steward's joints: `cast/b_bodies.py` (through `cast/go.sh <id> b_bodies.py`), `cast/fit.py`.
2. Head and skin of one person: `cast/head.sh <id>` (paints on the shared head, then `warp.py` fits it to the face; `hairdo.py` for long hair). `noskin` as second word rebuilds only hair and eyes. The hairline is soft in two ways: `05_skin.py` paints a fading shade and single short hairs on both sides of it, and the `hair` material in `src/render/people.ts` turns its alpha into coverage (4 samples), so the ends of the cards thin out.
   - **The heads people have now come from portraits** (`portrait/`, since January 2027; made for the temple of Kasuga and carried over). Step 2 is still needed once for a new person, because rolled hair, scarves and helmets are fitted to its head and then moved along. Each face is that of an invented person: one picture with the head from the front and from the side, in even light (`sources/person/portrait/sheets/<id>.png`). `portrait/one.sh <id>` finds the marks in it, bends a free head to them (`new.py`), makes the movements of lids, brows and mouth (`build.py`) and paints the skin from both views with the light taken out (`skin.py`); what differs from person to person stands in `portrait/who.py`. `portrait/put.sh <id>` sets the head on the body (`join.py`), darkens its hollows, exports and packs, about a minute each. Beards and cropped hair are single hairs, longer hair is cards. `sources/person/cast/<id>/before/` keeps the older head, and `join.py` always starts from it, so run it as often as you like. Afterwards `cast/far.sh` makes the distant figures anew.
3. Clothes dropped, belted and mended on the person's own body: `cast/drape.sh <id>` (about 5 minutes).
4. Dressing, checks, textures, export, packing: `cast/dress.sh <id>`; a picture sheet: `cast/one.sh <id>`. In order: `unfold.py` (opens doubled folds, hangs the left sleeve anew), `lay.py` (lays the cloth above the belt anew, see below), `tunic_fit.py`, `09_leather.py`, `cut.py`, `b_settle.py`, `extras.py` (boots, keys, studs, brooches), `belt.py`, `even.py`, for a cloak `cloak.py prep`, `b_cloak.py`, `cloak.py post`, then `b_layer.py` (keeps lower layers under upper ones), occlusion, cloth pictures, `export.py`, `pack_cast.mjs`. The cloak cloth settles a little differently every time: look at it, and raise `hold` in `garb.py` if it bunches.
   - `lay.py`: the first drape is made with the arms out and stands off the shoulders like a cushion once they hang. `lay.py` settles the part above the belt on a 6 mm grid with the arms down (solver `cloth.c`, compiled into `sources/person/build/`; about 10 s): the cloth lies on the shoulders, hangs from them, is drawn in by the belt. It keeps the neckline and the skirt. `clothM_12.npz` is what the game mesh is cut from (the untouched drape stays in `clothU_12.npz`), `clothF_6.npz` has the fine folds for the normal picture. It checks that both arms still run through their sleeves and tries again more gently if not. Set `lay=dict(...)` for one person in `garb.py` (names in its line 5), or try a value with `FOLDS=.02 cast/go.sh <id> lay.py`.
   - With a laid garment `tunic_fit.py` lets the cloth above the belt follow the nearest skin, and `b_settle.py` lets it out by 4 mm at most and slims the hidden skin instead.
   - `11_cloth_tex.py garment` adds shallow folds that fan out from the shoulders to the normal and occlusion pictures wherever the cloth has none of its own (`tex_folds` in `garb.py`, mm, 0 = none).
   - An apron under the blouse (`apron_in`) keeps inside the blouse's outer face; the belt below it is laid flat. `belt.py` (after `extras.py`) moves strap, buckle and gathers well behind the blouse wherever it hangs over them, so that nothing comes through on a seated person; a high girdle (`BELT_S` up to .45) is laid over the gathers it crosses. `even.py` evens out the bone weights above the belt where neighbouring points would be torn apart in some clip (spikes and long triangles under the arms); at rest nothing moves (`even=False` in garb.py leaves a person out: on the lady the skirt would come through the sleeve). Both take seconds, need no Blender and may be repeated on a finished person, followed by `export.py` and `pack_cast.mjs`. If the cloth hangs over a high girdle in a lump, give that person less spare width: `lay=dict(full=.06)` in `garb.py` (any setting of `lay.py` can be changed there). An apron with `apron_in` moves with the skirt; the skirt beside its edge is taken in by `b_layer.py` (fourth number of the pair in `cast.py`). `apron_lap`: how wide a strip of skirt is kept under the apron's edge; the rest is not drawn.
5. Cloth of a garment family (`tunic` is modelled on the steward, `dress` on the hairdresser): `cast/go.sh <model> b_sim.py seat|couch|talk|work|tend|stand|harvest|harvest2|hens [clip ...]`, then `cast/go.sh <model> fit_clips.py refit` (joint weights and all tracks) or `fit_clips.py <clip ...>` (tracks only), and `python3 cast/steady.py <family>` (calms joints that swing round within a frame). After a refit everybody of that family has to be dressed again.
6. Clips: `python3 cast/clips.py tunic`, `node tools/person/cast/pack_cast.mjs clips_tunic`, `python3 cast/people.py` (writes `people.json`).
7. Light figures for the distance: `cast/far.sh` (everybody) or `cast/far.sh <id ...>`; run `cast/go.sh <id> export.py <id>` first if the raw file in `build/house` is old or holds clips.
8. `node cast/check.mjs` reads every packed file back.
9. `python3 cast/act.py <id> <picture.jpg> 420x560 winch:1.0:-60:2.6:1.5:.9:50 ...` renders the finished person doing a clip, with the held things and stand-ins for the cart, tank or windlass (what the numbers mean is at the top of the file).

The harvest clips are written by `29_harvest.py` (one function per clip; `python3 29_harvest.py <clip>`), their grips are in `grips.py`, the things held in `../house/held.py`. Barefoot people have `shoes="bare"` in `garb.py`; `stain` in `looks.py` colours feet and shins, `splash` in `garb.py` the hem.
The garden clips are written the same way by `30_garden.py`; their cloth is simulated with `cast/b_sim.py garden` (tunic) and `vines` (dress), where the shoulders of the shirt follow the skin under them (`standing(raw=True)`), so a deep bend does not pull the shirt off. `extras.py` knows a straw hat (`hat=dict(straw=True)`), a leather apron (`apron_leather`) and a cloth cap (`cap`).

The dinner clips are written by `31_dinner.py`; their cloth: `cast/b_sim.py evening`, `seat_b`, `couch_b`. `cast/feast.py` makes wreaths, ribbon, beads, long sleeves, ring and wristband (`feast=` in `garb.py`), `cloak.py` the wrapped mantle (`cloak=dict(kind="wrap")`: laid as cords drawn round the trunk from the left shoulder under the right arm, then settled; not over a high girdle, whose gathers come through it when she sits) and the mantle over one shoulder (`kind="mantle"`), `11_cloth_tex.py` the stripes all over a cloth (`bands`). `LUMP` in `bodies.py` beats an ear flat. `less` under `sizes` in `cast.py` says how much of each part's triangles a person keeps when packed; `node tools/person/cast/unpack.mjs <id> <out.glb>` writes the packed figure as a plain file without pictures, to look at the thinned mesh.

The steward: `cast/steward.sh` makes his household file from his accepted parts. `HOUSE=1 cast/go.sh steward ...` works on the steward's copy for the household; without it the accepted original is used. `people.py` takes its fixed values and the wool tile from `sources/person/house/`; only the steward's first scripts (`12_export.py`, `pack.mjs`, `pack_weave.mjs`, `check.mjs`) still write to `sources/proof/person_stage2/`.

The guards: `GUARD` in `garb.py` marks who wears mail. `cast/mail.py` (after `even.py`) lays the mail shirt as a sheet round the trunk over the settled tunic, with the doubling, leather edges, belt plates and clasp, and takes away what tunic it hides; `cast/wool.py` then makes afresh what shows of the tunic, with clean hems: two sleeves, the skirt from under the mail's edge down, the cloth in the opening of the neck (`parts/wool.pkl`, drawn in place of the tunic; the old loose tunic squeezed in under the mail looked torn at its edges); its uv is metres / 1.70, so the ring picture (`cast/rings.py`, `rings.mjs` -> `rings.ktx2`) repeats the same everywhere. `cast/medals.py` strikes the captain's silver discs from two models. `cast/gear.sh` makes `gear.glb` (helmets, swords, shield, spear, greaves, sticks; `cast/gear.py` says in which axes) from `sources/objects/guard_*.glb`. `cast/dress.sh <id> fit` runs only the last part of dressing (after new movements), `cast/dress.sh <id> wool` makes mail, sleeves and skirt again (about six minutes). Their clips are in `32_guards.py`, the grips for spear, shield bar, sticks in `grips.py`, the cloth in `cast/b_sim.py watch` and `arms`.
