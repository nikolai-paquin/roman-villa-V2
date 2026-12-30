# Modelling a zone of the house

The villa (early October, 39 BC, a working country estate near Rome, harvest time) is drawn from plain solid blocks in `worlds/roman-villa/estate.ts`. The blocks are what people walk on and touch.
A zone file `tools/house/zones/<zone>.py` draws the finished rooms over exactly those blocks. `zones/dine.py` is the finished example: read it and `lib.py` first.

- `tools/house/look.sh <zone> <step 0-7> <out.png> x,z,yaw,pitch[,fov[,exposure]] ...` models the zone and lays test pictures on one sheet (about 15 s). House metres (world minus 64, 33.5), yaw 0 looks along +x, 90 along +z. Step 3 is late morning. Exposure 2-3 for bright rooms, 4-5 for dim ones. `LIT=1` lights the evening lamps too.
- `tools/house/make.sh <zone>` models it, bakes its light (10 steps, about 2 minutes) and packs it into `public/house/<zone>/`. Run it once a zone is finished, and never two at a time.
- `python3` surfaces are in `sources/proof/tex/<name>_c.png`. New ones for the house: fresco_dining, _library, _lady, _owner, _children, _hall, _bath (3 m high, 4 m repeat), _court (3.2 m high, 7.45 m repeat), _frieze; limewash, clay, brick, dirt, herringbone, wool, sacking, leather, straw, sectile, mosaic_sea (2.4 m repeat), mosaic_wave (1.2 x .3 border). Older: stucco, marble, terracotta, bronze, cocciopesto, floor_cubes, mosaic_white, mosaic_border, wood_beam, wood_boards, wood_fine, linen, gravel, soil, fresco_study, fresco_garden.

Rules
1. Every block with a `look` in the zone (see `each('bench')`) is drawn at its exact place and size (within about 3 cm), facing the way its front points. Blocks with a `model` are finished objects placed by the engine: leave them out, but set the table for them (they stand at their `y`). `lampstand` blocks: call `lampstand(x,z)`. `pot` blocks (planted pots) are drawn by the engine: leave them out.
2. Things people could bump into must have a block. Small things on tables, shelves, walls and ceilings, or flat on the floor (rugs, a few cm high), need none. If a room needs another solid piece, or a block is in a bad place, do not edit estate.ts: say so in your report.
3. Every room needs light at night: lampstands in fine rooms, `bracket(...)` clay lamps on the walls in working rooms. Rooms with hardly any daylight keep one or two burning all day (`bracket` does by default; pass always=False for the others). About one lamp per 10-15 m2.
4. Look: real Roman country house, 1st century BC, from archaeology. Rich, saturated, worn paintings; soot over lamps and stoves; working rooms plain, used and full of things. No window glass, no all-white marble, nothing medieval or modern, no printed books (scrolls only), no copying of any film or game. Nothing sexual or gory.
5. Things must read as really made: planks with gaps, rounded edges, turned legs, cloth with folds, pots with lips. No textured boxes standing in for objects.
6. Budget per zone: under 170,000 triangles, 2.5 MB of room.bin, and the light map must stay above 12 points per metre (make.sh prints all three). Use `dens=.3-.6` for small busy pieces, few segments for far or tiny things.
7. Leave `lib.py`, `dine.py`, `src/`, `worlds/`, `tests/`, `tools/proof/` and the other zones' files alone. Extra furniture functions go in your own zone file. If `lib.py` has a bug, work around it and report it.

Traps
- A shape given to `poly` with one tint per corner and a normal: give the corners anticlockwise as seen from that side. When the kit has to turn them round it turns the points, not the tints, and the surface comes out striped.
- Two pieces meeting at a wall: end each inside the wall, never on its far side, or one shows as a bright line in the other's room.
- A stone whose sides are mostly buried takes its light from the open side next to it (`shared` in `stonebox`), or its visible lip comes out black.
- While a zone is being packed its new shapes are already there with the old light, so pictures taken then show wrong light. Wait for the end of `make.sh`.
- Test pictures show no water, streams or fires; those are drawn by the page.
- Every place one can walk must have ground: `tests/floor.test.ts` looks for holes, also in doorways and on steps.
