# MEFO World

A 3D world for MEFO characters that runs in the browser, on phones and computers. There are 8 places to explore, buggy racing, and castle wars with armies.

![A battle outside Redfang Keep](docs/castle-war.png)
![Castle Island after winning rival castles](docs/won-castles.png)

## Run it

The game is plain HTML and JavaScript, so there is nothing to build. It has to be opened through a web server, not by double-clicking the file.

```
cd web
python3 -m http.server 8000
```

Then open http://localhost:8000. To put it online, host the `web` folder on any static host. On Vercel, set the root directory to `web`.

## Places

Castle Island, MEFO Island with its casino, Sunken City, Volcano Cave, Cloud World, Pirate Cove, Frost Peaks and Haunted Isle. Open the map with the map button or M.

## Controls

| | Laptop | Phone |
|---|---|---|
| Move and look | WASD or arrows, drag to look | Left stick, drag to look |
| Drive | W gas, S brake, A and D steer, Space drift, Shift boost | Steer on the left, pedals on the right |
| In a race | E power-up, R back on the road | Power-up and reset buttons |
| Fight | Click attack, right click block, F dodge, Q bow, G call your soldiers | Attack, Block, Dodge, Bow and Follow me buttons |

## What is in the repo

| Folder | What it holds |
|---|---|
| `web` | The game. This is the only folder that goes online |
| `web/d`, `web/t` | 3D models and textures |
| `builder` | Python scripts that make the islands, castles, buggies and soldiers |
| `tests` | A robot player that walks, races and fights to find bugs |
| `docs` | Pictures |

Main files in `web`: `main.js` (game loop, controls, screens), `world.js` and `places.js` (the islands), `hero.js` (the character), `car.js` and `race.js` (racing), `war.js` and `army.js` (castle wars), `isles.js` (castles you have won), `save.js` (gold and progress).

## Saves and gold

Gold, hired soldiers and won castles are saved in the player's own browser. They are game coins with no real value. There is no wallet or NFT login in this version, and rivals are played by the computer.

## Builder and tests

The builder scripts need Python with `bpy` 5.3, numpy and Pillow. They still use fixed folder paths from the machine they were made on, and the original downloaded models are not included because they are 1.7 GB. Links to them are in [CREDITS.md](CREDITS.md). You only need the builder to change the shape of the world.

To run a test: `npm install`, `npx playwright install chromium`, `mkdir -p tests/out`, then for example:

```
node tests/play.mjs tests/out/a 1000 560 tests/war.mjs
```

## Plan

See [CHANGELOG.md](CHANGELOG.md) for what is done and what comes next.
