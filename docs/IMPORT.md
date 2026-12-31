# Bring the maps into MEFO Island

There are two ways. Use the first one if your game runs on three.js, which MEFO Island does.

| | A. The kit | B. Plain files |
|---|---|---|
| For | three.js games | Any engine: Unity, Unreal, Godot, Blender, three.js |
| Where | `web/kit` | `export/<map>/` |
| You get | Moving water, lava, weather, animals, collision and rules, all working | The scenery with its light painted in, a collision model, and a data file |
| You write | About ten lines | Your own water, animals and rules |

Tested on three.js 0.160, 0.170, 0.180, 0.186 and 0.188.

## A. The kit

**1. Copy** the folder `web/kit` into your project, next to your own code. Keep the `d` and `t` folders inside it: those are the models and pictures.

**2. Install** the one library it needs besides three:

```
npm install three-mesh-bvh
```

**3. Load a map** and use its scene in place of yours:

```js
import { loadMap, Rules } from './kit/index.js';

const map = await loadMap('volcano', { renderer });

const start = map.spawn();                       // { x, y, z, heading }
player.position.set(start.x, start.y, start.z);
map.scene.add(player);

const body = map.walker(player.position);        // walls, stairs, jumping, swimming, diving

function frame(dt) {
  body.move(dt, velocity);                       // velocity is a THREE.Vector3 in metres a second
  map.update(dt, { camera, position: player.position, body });
  map.prepare(camera);                           // water reflection, just before you draw
  renderer.render(map.scene, camera);            // or picture.render(map, camera), see below
}
```

`examples/three-game.html` is a whole small game made this way. Start a web server in this folder and open it.

### The camera finish

For computers and strong phones. It adds soft shade where things meet, glow, sun rays and film-like colour. The maps work without it.

```js
import { Picture } from './kit/index.js';
const picture = new Picture(renderer);           // once
picture.render(map, camera, { time });           // instead of renderer.render
```

### Shop and showroom

Every island has a showroom you can walk into. It shows everything the player owns, what this island sells, and dark shapes of what is sold elsewhere.

```js
import { Purse, Gear, ITEMS, makeItem, PRIZE } from './kit/index.js';

const purse = new Purse();                       // coins, things owned, things picked
map.showroom.attach(purse);                      // after each loadMap

game.on('win', e => purse.earn(PRIZE[e.medal]));

const see = map.showroom.look(camera);           // the thing in front of the player, or null
if (see && pressed) see.act === 'buy' ? purse.buy(see.id, map.id) : purse.pick(see.id);

const gear = new Gear(purse);                    // shows picked things: in hand, beside you, or as a trail
gear.update(time, dt, camera, { walking: true, scene: map.scene });
```

- **Keep it in your own system.** Give your own store: `new Purse({ store: { load: async () => data, save: async data => {} } })`. `data` is `{ coins, owned: ['kingsblade'], worn: { hand: 'kingsblade' } }`. For real safety check every purchase on your server and call `purse.set(answer)`.
- **Put a thing in a character's hand.** `makeItem('kingsblade')` gives an ordinary `THREE.Group` about one metre tall. Add it to the hand bone.
- **Add your own things.** Add a line to `ITEMS` in `items.js`: a name, a price, the map that sells it, and a function that builds the model.
- Coins are game coins. They are won by playing and have no money value. Nothing here touches wallets.

### If your bundler moves files

The kit finds `d` and `t` next to itself. If they end up somewhere else, for example on a CDN, say where:

```js
await loadMap('volcano', { renderer, base: 'https://cdn.example.com/mefo-kit/' });
```

With Vite, keep the kit's `.js` files in `src`, copy only the folders `d` and `t` to `public/mefo-kit`, and pass `base: '/mefo-kit/'`.

### loadMap options

| Option | Default | What it does |
|---|---|---|
| `renderer` | needed | Your `THREE.WebGLRenderer` |
| `quality` | `'high'` | `'low'` for phones: fewer blades of grass, lighter trees, smaller reflections |
| `animals` | `true` | Dragon, gryphon, whale, fish and the others |
| `shadows` | `false` | Live shadow under your characters. Turn on `renderer.shadowMap` as well |
| `castles` | `true` | On Castle Island, show the three castles beside it |
| `base` | the kit folder | Address of the `d` and `t` folders |
| `onProgress` | none | Called with 0 to 1 while loading |

### What a map can do

| Call | What it gives you |
|---|---|
| `map.scene` | The finished scene, with sky, fog and light |
| `map.spawn(name)` | A start point. Names are in `map.info.spawns` |
| `map.info.doors` | Doors between maps: `{ x, y, z, r, label, to }`. `to` is empty at a harbour, where you open your own map screen |
| `map.walker(position)` | Moves a character with walls, steps, jumping and water. It changes the position you give it |
| `map.ground(x, z, fromY)` | Height of the floor under a point |
| `map.ray(from, direction, far)` | Metres to the first wall or ground |
| `map.sphere(position, radius)` | Pushes a camera, ball or vehicle out of walls |
| `map.allowed(x, z)` | Whether a point is inside the playable area |
| `map.danger(position)` | A short text when a point is in lava or a long fall |
| `map.matchLight(material)` | Lights your character the same way as the map |
| `map.showroom` | The showroom: `attach`, `look`, `spawn`. Empty inside buildings |
| `map.castle('redfang', false)` | Hides a castle beside Castle Island. Also `'dune'` and `'black'` |
| `map.dispose()` | Frees memory when you leave |

`MAPS` lists every map with its title, start points, doors and rules, before anything is loaded.

### Rules

```js
const game = new Rules(map);
game.on('win', e => givePrize(e.medal));
game.start();
// every frame
game.update(dt, player.position);
```

The rules only need a position, so they work for a character, a car or a gryphon. [RULES.md](RULES.md) explains every map and how to change a rule or keep score on a server.

### Good to know

- One unit is one metre. Up is y, and north is minus z.
- Maps are made to be their own scene. Do not move or scale `map.scene`. To place a map inside another world, use the plain files.
- Things you add show in the water if you call `object.layers.enable(1)`.
- The colours were made for `THREE.ACESFilmicToneMapping` at exposure 0.9. `look(renderer)` sets that. With another setting the maps look a little different but work the same.
- The kit does not touch wallets, NFT login or money.

## B. Plain files

Each folder in `export` has three files:

| File | What it holds |
|---|---|
| `map.glb` | Scenery as ordinary meshes and pictures. The sunlight and shade are already in the colours, so it needs no lamps |
| `collision.glb` | A simple model for physics: `walls` and `ground`. Do not draw it |
| `map.json` | Start points, doors, rules, tour path, water height, sun, fog and sky colours |

`export/animals` has the dragon, gryphon, phoenix, whale and fish, with their animations.

In three.js:

```js
const { scene } = await new GLTFLoader().loadAsync('export/volcano/map.glb');
world.add(scene);            // this one you can move, turn and scale
```

In Unity use glTFast, in Unreal the glTF importer, in Godot and Blender drag the file in. The materials are unlit, because the light is painted in.

Trees are the lighter version, and grass, mist and flames are left out. Water, lava and waterfalls are flat meshes named `sea`, `water` and `lava`. Give them your own moving material.

To make the files again after changing a map: `npm install`, `npx playwright install chromium`, then `node tools/export.mjs` or `node tools/export.mjs volcano`.

## Credits

Some models are used under CC BY 4.0. Keep the list in [CREDITS.md](../CREDITS.md) somewhere players can find it, such as a credits screen.
