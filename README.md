# Roman villa

A Roman country villa you can walk around in, in the browser: the house with its painted rooms, the farm, the gardens, the vineyard and the hills behind. It is the grape harvest of 39 BC. The owner was Julius Caesar's engineer in Gaul and came home rich, so the house is full of statues, skins, ivory and the spoils of his war, and armed men keep the gate and walk the walls. The people who live and work there keep to their own day, from the baker before dawn to the night watch, and you can talk to them, pick things up, open doors, tread grapes and stay for dinner.

**[Walk in](https://roman-villa.roman-villa.workers.dev/)**. It works in a recent Chrome, Edge, Safari or Firefox. A first visit fetches about 360 MB on a computer and 70 MB on a phone, so give it a minute.

![The colonnade and garden court of the villa](public/title/garden.webp)

It is the first of a series of walkable worlds, built with [three.js](https://threejs.org) on WebGPU (with WebGL where a browser has no WebGPU).

```bash
npm install
npm run dev        # http://localhost:5180
```

The house and its people are invented. The voices, and many of the pictures, objects, sounds and the music, were made with AI; [the credits page](public/credits.html) says what came from where. The project was largely built with an AI coding agent (Claude Code), directed and reviewed by a person.

**What is not in the repository:** the raw downloads and working files that the models, pictures and sounds were made from (13 GB, `sources/`). Everything the villa needs to run, build and pass its tests is here. The scripts in `tools/` that make models and pictures anew need those files and [Blender](https://www.blender.org).

## Run it

- `npm run dev` starts it at http://localhost:5180
- `npm test` checks walking, doors, carrying, saving, a whole day in the house and on the farm, the vintage, the gardens, the animals and the building itself
- `node tools/check-world.ts` refuses a world with a missing seat, a room nobody can reach, a line nobody recorded, or too big a download
- `node tools/day.ts 6 2 steward` lets the household live from six o'clock for two hours and prints what the steward does
- `node tools/bake-harvest.ts --dry` lives through one harvest day and prints how full every vat and jar is, half hour by half hour
- `npm run build` makes the version to put online, in `dist/`
- `node tools/weigh.mjs dist` adds up the core that every device needs before anything can be drawn (limit: 50 MB). The menu fetches more: about 360 MB on a computer and 70 MB on a phone, see Loading

Add to the address: `?quality=phone` for the phone version (phones get it by themselves), `?touch` for its controls, `?quality=lite` for weaker laptops, `?quality=full` to insist on the full picture, `?webgl` to force the older graphics mode, `?blocks` for the plain grey estate, `?fresh` to ignore the last visit.

A visit is saved in the browser it was made in, every eight seconds and on leaving: the hour, the doors, everything that was moved, whom you have met and what they have told you. "Start again" forgets it.

The picture gets less sharp by itself when a computer falls below about 33 pictures a second, and sharpens again when there is room. A computer that still struggles gets the lighter picture on its next visit.

## Say what is wrong

Press C while walking, or the Screenshot button. The picture stands still; draw on it, write a note, press Enter. It is kept in `review/` as a picture and a small text file with the place, the hour, who was near and how fast it ran. This only exists while developing (`npm run dev`, or add `?review`); `tools/review-server.ts` saves the files, `src/review.ts` is the screen.

While developing, `src/pauses.ts` also writes down every picture that came late (more than 42 ms after the one before) in `review/pauses.txt`: when, where, and what was being prepared just then. Read it first when somebody says the walk froze.

## Loading

The menu is a small program of its own (`src/front.ts`, about 50 kB) and comes first, with its letters and the map: every panel is complete within the first second. Only then does it send for the estate (`src/main.ts`, with three.js, the physics and the house). Nothing in `front.ts` may import any of that; `tests/front.test.ts` checks it. A place picked on the map while the estate loads is where the walk begins.

The menu waits until the whole estate is in and every piece has been drawn once, so that nothing has to be made ready during the walk. After 30 seconds (12 on a phone) one may go in anyway and the rest follows. `warm()` in `src/render/view.ts` does the first drawing a few pieces per picture. Anything new that is added to the scene later should go through it too, or it will hold up the walk by half a second: a thing must be in the scene, with a shape, before the menu opens. What people hold hangs on a hidden rack for that (`rack()` in `src/render/people.ts`).

The bar on the menu (`src/loading.ts`) shows how much is done, what is coming in with its number, and the time left. `parts()` in `src/render/view.ts` counts the kinds; give a new kind of thing a line there. The time comes from how long each twentieth of the work took on the last visit, kept in the browser, and from how fast this visit goes.

Small things far away are left out of the costly passes, and out of the picture once they are a speck (`src/render/thin.ts`). It must never touch anything that moves by itself, such as herds: those are drawn in one go, and the place of their shape says nothing about where they are (`tests/thin.test.ts`).

Having everything ready has its price: a computer fetches about 360 MB before the walk (people 112, objects and animals 80, surfaces 70, rooms 65, land 23). At 50 megabits a second that is about a minute, on the first visit only.

Most of the waiting is the graphics card's driver making a program for each kind of surface, so the fewer kinds there are, the sooner one walks in: use a material that exists before making another. A program also depends on the lights, the number of samples and the pass it is drawn in, so a thing rehearsed in one pass is not ready for another. Numbers that are the same for a whole picture (daylight, lamps, a place's brightness) belong in the `uniform` of `src/render/shared.ts`, which is sent once per picture and not once per thing drawn.

## The main screen

`src/menu.ts` opens one panel at a time over pictures of the villa taken here (`public/title/`, each also upright for phones). The map is a photograph from above without roofs. When the estate changes, make it again while `npm run dev` runs: `node tools/title/above.mjs <folder>`, then `python3 tools/title/map.py <folder>`.

## How it fits together

- `worlds/roman-villa/` describes the estate: buildings, rooms, doors, things you can move, people and their rounds. Everything else is reusable for the next world.
- `src/engine/` runs the world without any graphics (walking, doors, carrying, people). The tests use it directly.
- `src/render/` draws it. `hero.ts` draws the rooms that come first, `house.ts` brings in the others (all of them on a computer, nearest first; only those near you on a phone), `objects.ts` the things you can pick up, `people.ts` and `motion.ts` the people, `view.ts` puts it together.
- `src/voice.ts` plays the recorded lines from where people stand.
- Units are metres. +x runs from the road through the house to the vineyard, +z to the right, y up.

## Finished rooms (atrium, study, inner garden)

Order of work, only needed when the model or its light changes:

1. `tools/proof/export-shell.ts`, then `room.py` in Blender, builds the rooms from the plan
2. `bake.py` in Blender works out bounced light for eight hours of the day, night and lamps
3. `python3 tools/proof/pack_light.py`, then `node tools/proof/pack_light.mjs`, cleans and compresses that light
4. `pack_mesh.mjs`, `pack_room.mjs` and `pack_tex.mjs` compress shapes and surfaces; `plants.mjs` places the plants

Sunlight and its shadows are live. Everything baked is only bounced light, lamplight and sky.

A lamp's `always` value says when it burns: 0 only in the evening, 1 all day, and a fraction all day but that much weaker (corridors use .3, so daylight still wins at their open ends).

Four traps in baked light, all handled by the tools: a dark piece must be filled only from its own patch of the light map, since its neighbour there may be a lamp (`fill_own` in `tools/proof/oidn.py`); a meter buried in furniture reads far too dark and one beside a flame far too bright, so both are judged against their neighbours in the same room (`tools/house/meters.py pack`); and a door reads its light 80 cm in front of each face, because it hangs on one side of a thick wall and its other face belongs to the next room. The fourth: two faces must never share a patch of the light map, or the hidden one paints the visible one black; `bake.py` prints how much of each surface came out with no light at all.

To look at someone doing something, use the page's console while developing: `await villa.act('cook', 'knead', 9.9)` runs the day on until it happens and stands you in front of them.

Only what can be seen gets drawn. `src/engine/sight.ts` works out which rooms are in view through doorways, windows and places where two rooms simply meet; for gardens and yards seen from outside it checks whether the house stands in the way (`Horizon`). Each wing's model is cut up by room as it loads (`src/render/house.ts`), so one open door does not draw a whole wing, and rooms no sunlight reaches cast no sun shadows.

Three savings to keep in mind when adding to it. Things far off sit on a layer of their own (`AFAR` in `src/render/hero.ts`), which the pass for soft corner shade leaves out. Fine shadows are drawn only for the parts of the house you are near. And `steady` in `src/render/view.ts` keeps the shade and shadow passes still while something new is being prepared; without it every loading room makes the whole picture stutter for as long as it loads.

Four more, for everything large or out of doors. `src/render/veil.ts` asks, a few things with every picture, whether the walls of the house hide a thing from where the visitor stands and from a few steps to each side, and leaves it out if they do; large shapes are cut into squares first, so that this is worth asking. `src/render/still.ts` keeps three.js from sending the settings of things that never move to the graphics chip again and again. `LeanShadow` in `src/render/sun.ts` redraws near shadows every second picture and far ones twice a second. And bushes more than some ten metres away show a third of their leaves, each a little larger. None of this may change what one sees: switch `hidden`, `still.on` and `LeanShadow.sparing` off in the page's console and compare.

The visitor starts on the road, so the large pictures and the baked light of the main rooms are fetched last. Until they are in, plain colours stand in (`INDOORS` and `indoors` in `src/render/hero.ts`; the same list is in `tools/weigh.mjs`). Someone who left off inside the house waits for them.

## Gardens and land

`worlds/roman-villa/planting.ts` says what grows where, `ground.ts` what the soil is like, `creatures.ts` and `perches.ts` where animals live. `tools/land/LAND.md` says what stands behind each choice.

1. `node tools/land/grow.mjs` grows the plants: trunk, twigs and leaf cards in four levels of detail, into `public/land/plants.bin`
2. `node tools/land/bake.mjs` lays out the ground: which soil, how worn, how wet, how much open sky (run it after changing `planting.ts` or `ground.ts`)
3. `python3 -I tools/land/surfaces.py <name>` and `python3 -I tools/land/atlas.py <sheet>` make the pictures, `node tools/land/pack.mjs <name>` compresses each
4. `aviary`, `terrace`, `kgarden`, `granary` and `fold` are built like the rooms, with `zsh tools/house/make.sh <piece>`
5. `node tools/animals/perches.mjs` finds the ledges and branches where birds sit (run it after the aviary has changed)
6. The far country beyond the wall, in this order: `node tools/land/relief.mjs` (the mountains), `node tools/land/far.mjs` (pictures of the trees for far away), `python3 -I tools/land/country.py`, `node tools/land/lay.mjs`, then `node tools/land/pack.mjs` for each new picture
7. `python3 -I tools/land/sky.py` makes the shapes of the clouds (`public/land/sky.bin`); `src/render/sky.ts` draws sky, clouds, haze and the glow of the hour from them

`src/render/land/` draws ground, grass and country, `src/render/flora.ts` the plants, `src/render/garden.ts` what moves in the gardens: the turning table, the fountain, the fruit and the gate of the fold. What a visitor can do outdoors is the list `outdoors` in `estate.ts`: cut grapes along any row and tip them in at the row's end, pick fruit, turn the table in the aviary, throw grain to the songbirds and the geese.

The aviary follows the measurements Varro gives for his own (On Farming, book 3, chapter 5). The country is invented: an estate a few miles from the coast, with the sea on one side and hills on the other.

## Water and fire

`src/render/alive.ts` draws all small waters, falling threads of water and open fires. A zone file says where they are with `water`, `stream`, `disc` and `fire` from `tools/house/lib.py`, and models the basin, the bed of coals and so on under them; they come with the zone's `room.json`. A fire can be given hours. Falling water must receive shadows, or the sun lights it through the roof.

## Doors

`tools/house/doors.sh` makes every size of door leaf. House doors have frames and panels; those of farm, service rooms and garden walls are planks (`boards` in `estate.ts` says which, and which side is out).

## Objects

Put a model in `sources/objects/<name>.glb`, add its real size to `tools/objects/intake.mjs`, run `node tools/objects/intake.mjs <name>`, then give the thing `model: '<name>'` in `worlds/roman-villa/estate.ts`.

## The other rooms

`tools/house/` makes them, one piece at a time: `dine`, `books`, `beds`, `walk`, `cook`, `bath`, `wine`, `work` and `front` in the house, `yard`, `cells` and `barns` on the farm. Each has its own file in `tools/house/zones/`; `ROOMS.md` says what stands where and why.

1. `zsh tools/house/make.sh <piece>` builds it in Blender, works out its light for every hour, and packs it into `public/house/<piece>/`
2. `zsh tools/house/meters.sh` measures the light for people and things that move (run it after any room has changed)
3. `node tools/bake-nav.ts` works out where people can walk (run it after furniture has moved in `estate.ts`)
4. `node tools/house/check.ts` finds furniture that sticks into walls, doorways or other furniture

`zsh tools/house/held.sh` makes the small things: what people hold, the tables beside the couches, the dishes of food.

What makes the house rich is in one list, `worlds/roman-villa/riches.ts`: statues, trophies, skins, carpets, hangings and where each stands. Skins, carpets, hangings and plinths are made by `tools/objects/cloths.py`; `zsh tools/objects/drape.sh` throws a skin over a piece of furniture by letting it fall. After anything new has come in, `zsh tools/objects/shade.sh` writes the simple shapes that cast its shadow in the baked light, and the rooms it stands in need `tools/house/make.sh` again (for the entry, atrium, study and garden court: `tools/proof/bake.py`).

## People

Who lives here, what they do all day and what they say is in `worlds/roman-villa/household.ts`. A day is a list of blocks, a block is a list of steps, and a step is a place, a movement and a time. `src/engine/people.ts` walks them there and keeps seats from being taken twice. `tools/person/cast/` makes their bodies, clothes and movements in Blender (`tools/house/CAST.md` says who looks like what), and `src/render/people.ts` draws them.

The guards have a file of their own, `worlds/roman-villa/guards.ts`: their posts, the walk round the walls and the watches. Two people who go somewhere side by side name each other in `pair`; each then waits at every stop until the other has come (`expects` in `people.ts`).

Two things the page does to people as they are drawn (`src/render/people.ts`). Each person's skin has its own brightness in `SKIN`, because the pictures differ a lot: one setting for all turned the fair ones to chalk. Give a new person a line there. And clothes are modelled standing with the arms down, so a raised arm opens cloth that was crushed under it: the page leans on the real surface wherever the stored folds point the wrong way, and never lets the stored shading go black. How a guard sets his shield down and takes it up again is worked out in `src/render/handover.ts`: the movements on both sides know nothing of it, and `tests/handover.test.ts` sees that no finger goes through the board.

## The harvest

`worlds/roman-villa/harvest.ts` holds the vintage: where grapes, pulp and juice are kept and how much each place holds, the ox cart and its road, what a visitor may lend a hand with, and the animals. `workers.ts` holds the days of the six people who do the work. Nothing is for show: `src/engine/harvest.ts` moves every kilo from the vines to the cart, the treading tank, the presses, the vat and the jars, and the tests check that none goes missing. `src/render/harvest.ts` only draws what is there.

- The clock can be moved by hand, so the levels of an ordinary day are written down once in `public/baked/harvest.json`. `node tools/bake-harvest.ts` makes it again after anything about people or places has changed.
- The cart follows a fixed line and waits for whoever stands in its way. A step with `drive` needs the carter; if the clock is moved while it is on the road, the carter's own list picks it up again (`onToVines`, `onToPress`).
- A movement's note in `public/house/people/people.json` says under `works_on` where the pot, rim or peg must be for the hands to meet it. Measure from the person's place before moving a vat, hearth or mill. The hand mill's upper stone is cut from the model as it loads (`TURNS` in `src/render/objects.ts`) and goes round with the hand (`grind` in `src/render/house.ts`).
- When a movement in Blender changes length, change `TIMES` in `harvest.ts` and the marks in `src/render/harvest.ts` with it: that is when the grapes leave the basket.

## Animals

`tools/animals/` gives a still model bones and packs it. `src/render/animals.ts` moves them: feet are planted from the distance walked, so they never slide. `src/engine/flock.ts` is the hens. `src/render/herd.ts` puts them in the villa: two oxen under the yoke by day and in their stalls at night (they change places only while nobody looks), an old ox, the mule, and the hens with their grain.

`src/engine/creatures.ts` runs everything outdoors: the shepherd's flock and dog (`sheep.ts`), geese, ducks, peafowl, doves and songbirds (`birds.ts`), the starlings before sunset and the bees. They keep hours of their own, know the visitor is there, and are the same at the same hour of the same day. What they sound like is in `sounds.ts` (below).

## Voices

`node tools/voices/lines.ts` lists every line. Each person and each conversation was recorded in one take (`sources/voices/takes/`), `sources/voices/cuts.txt` says where each line begins and ends, and `python3 tools/voices/cut.py` cuts them, evens them out and measures how the mouth should move.

## The evening and the night

`worlds/roman-villa/evening.ts` holds the dinner: who comes, who serves, where each of them stands at which hour, and the scenes. Guests arrive a little after two, dinner runs from three to six, there is music in the painted hall until after eight, and then the house shuts: the bar goes across the front door, the dog is let off his chain and four watches are called.

- A lamp burns because somebody lit it. `src/engine/lamps.ts` keeps the round of the person with the taper; when the clock is moved by hand it works out which lamps would be burning by then. A lamp that is carried or moved can follow another room's lamps (`with`).
- Dishes come and go with the meal (`laid: [from, to]` on a thing in `estate.ts`), but never while the visitor is looking, unless somebody is serving beside them.
- The bar of the front door (`src/render/doorbar.ts`) lies in its brackets while the door is barred and leans by the wall otherwise.
- `src/engine/watchdog.ts` is the dog: chained by day, loose at night, quiet for the household and loud for a stranger. He never bites.
- `src/engine/night.ts` works out the sky over Latium in October 39 BC: the moon's phase, the planets and the bright stars, turning through the night. Faint stars are only a likeness.
- Outdoor surfaces are lifted a little after dark (`hero.open`), so that the night is dim and never plain black.

## Sound

`worlds/roman-villa/sounds.ts` says what is heard where: beds of air, water and insects, sounds that belong to a movement (kneading, sweeping, pressing), steps on each kind of floor, doors, animals and the three pieces of music. `src/sound.ts` mixes them, `src/ears.ts` muffles what is behind walls. The files are made by `python3 tools/sounds/make.py` from the recordings in `sources/sounds/`. In the page's console, `villa.sounds.state` and `villa.sounds.log` show what is playing.

## The notes

`worlds/roman-villa/notes.ts` holds every "how do we know this?" card: where it is offered, what it says, how sure it is and where it comes from. A test checks that each one can be reached and names a source. No historian has reviewed the villa yet.

## The phone version

Same villa, less of it at a time: `src/render/ease.ts` is the one switch, and the drawing files ask it. Pictures are half as wide and half as high, from a second set in `public/phone/`. **Run `node tools/phone.ts` after changing any picture or model**, or phones will show the old one.

Safari may close a page that takes too much memory. So on a phone a wing that is out of sight and more than 28 metres away (40 out of doors) gives its shapes and its light back, and stands as plain blocks until someone comes near again (`rest` and `wake` in `src/render/house.ts`). `src/render/sun.ts` replaces a part of three.js r188 that never let go of memory; when three.js is updated, check whether it is still needed.

## Putting it online

1. `node tools/phone.ts`, `npm test`, `node tools/check-world.ts`, `npm run build`
2. `npx wrangler deploy` sends `dist/` to Cloudflare, where the live villa is (`wrangler.jsonc`; it asks you to sign in the first time). In the first minute after an upload some files may still be missing there; the villa asks for them again (`src/steady.ts`, and the script at the top of `index.html` for the program itself).
3. A push to `main` also puts a second copy on GitHub Pages: `.github/workflows/pages.yml` builds it for the address `/<repository>/`, and `tests.yml` runs the checks beside it. (Once, in the repository's Settings, Pages, set the source to "GitHub Actions", not "Deploy from a branch".) Every file's address goes through `home` in `src/home.ts`, so the villa can live in any folder of a site.
4. To use another host, send it the folder `dist/`. It is only files; nothing runs on a server. `_headers` in it holds the caching rules for Cloudflare and Netlify; on another host set them by hand. Let the host squeeze `.bin` and `.json` files.
5. It must be served over https, or browsers fall back to the slower graphics mode.

The credits page (`public/credits.html`) and the texts in `public/licences/` must stay online with the villa.

## Things worth knowing

- three.js only rewrites a bone when its clip value changes. Anything added on top, such as turning the head towards a visitor, must be taken off again first or it piles up.
- The clothes have their own bones, so do not twist the spine in code: the body would poke through the cloth.
- A surface may read at most 16 pictures in WebGPU. One more and it is simply not drawn.
- Small and living things sit on layer 1, which the far half of the sun's shadow leaves out. A pool mirror only draws what its water can show.
- One picture of the surroundings serves a whole wing. Where a wing is part open yard and part dark rooms (`yard`, `cells`), what a surface mirrors is dimmed by how much darker its place is than where the picture was taken; without that, dark rooms shine blue with the sky.
- People who meet in a doorway turn sideways and slip past. Only when furniture is in the way, or slipping past fails, do they take the long way round (`balk` in `src/engine/people.ts`).
- Texture slots that change separately must be marked `mergeable = false`, or three.js ties together any that hold the same picture when a material is first built.
- Furniture casts shadows from its undersides and walls from their faces. The other way round, tables shade themselves and sun creeps in at corners.
- Rooms that are still plain are toned down when seen from a finished one (`plainRooms` in `view.ts`).
- An object made of many loose pieces (wicker, fruit, charcoal) cannot be thinned out by collapsing edges: its picture gets scrambled. `zsh tools/objects/far.sh <name>` builds its light version afresh; `tools/objects/intake.mjs` then uses it.
- A point in the thickness of a wall is in no room (`roomAt` gives null). A doorway therefore borrows the light of the rooms it joins (`hero.later` in `src/render/house.ts`); otherwise the eye would switch to its outdoor setting on every threshold.
- The first visit to a place is slower, because its pictures and light are still being fetched. The speed test goes round once before it measures. Close other pages that draw 3D first, a simulator included.
- A callback written inside a function that also holds a three.js `builder` keeps that builder alive for good, about a megabyte each. Make such callbacks in a function of their own (see `src/render/sun.ts`).

## Licence and credits

The code is under the [MIT licence](LICENSE). That licence covers the code only, not the models, pictures, voices, sounds, music and fonts in `public/`: those come from many sources, each with its own terms.

Every downloaded or generated file, its source and its licence is listed in `sources/ASSET_LICENCES.csv`. The person's own list is `sources/person/licences.csv`.

The walk and most other movements come from Carnegie Mellon University, which asks for this credit wherever the villa is shown (it is at the foot of the start screen and on the credits page): "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
