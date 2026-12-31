# MEFO World

16 maps and 5 interiors for MEFO Island, made to be imported, with real photographed skies, scanned ground and rock, and trees with real leaves. There are no characters in here: you fly, walk or take a guided tour, play the rules of each map, win coins and spend them in the showroom on every island.

![All the maps](docs/maps.jpg)

**MEFO team: start with [docs/IMPORT.md](docs/IMPORT.md).** It shows how to load any map into your own game in about ten lines.

## Look round

Everything is plain HTML and JavaScript, so there is nothing to build. It has to be opened through a web server, not by double-clicking the file.

```
cd web
python3 -m http.server 8000
```

Then open http://localhost:8000. To put it online, host the `web` folder on any static host. On Vercel, set the root directory to `web`.

| | Laptop | Phone | Game controller |
|---|---|---|---|
| Move | WASD or arrows | Put your left thumb down anywhere on the left | Left stick |
| Look | Drag, or press L for mouse look | Drag with your right thumb | Right stick |
| Go somewhere | Click the place | Tap the place | |
| Faster | Shift | Push the stick right out, or the Fast button | Press the left stick |
| Up and down, jump | E and Q, Space | Up, Down and Jump buttons | A and B |
| Use a door, take or buy a thing | F, or click it | The gold button, or tap it | X |
| Your things | B | Bag button | View |
| Fly, walk, tour | 1, 2, 3 | Buttons at the top | Y |
| Maps, rules | M, R | Buttons on screen | Menu |
| Clean picture for recording | H | Corner button | |

Look speed, left-handed controls, a steady camera and picture quality are in Settings.

## Maps

| Map | Rules |
|---|---|
| Castle Island, with a throne room and a King's Hall | Crown Run |
| MEFO Island, with a race track and a casino | Golden Lap, Lucky Seven |
| Volcano Cave | The Mountain Wakes |
| Serpent Temple | The Serpent's Eye |
| Cloud World, with a sky hall | Ring of Storms |
| Titan Canyon | Last in the Storm |
| Sunken City | One Breath |
| Crown Arena | King of the Crown |
| Pirate Cove | Dead Man's Map |
| Frost Peaks, with an ice hall | Whiteout |
| Haunted Isle | Lanterns till Sunrise |
| Redfang Keep | Steal the Fangs |
| Dune Crown | Eye of the Sun |
| Blackfrost Hold | Hold the Hold |
| Legion (new) | The Empty Army |
| Blossom Valley (new) | The Last Petal |

[docs/RULES.md](docs/RULES.md) has every rule in full.

## What is in the repo

| Folder | What it holds |
|---|---|
| `web/kit` | The import kit: every map, its models, collision and rules |
| `web` | The explorer. It uses only what the kit offers |
| `export` | Every map as plain `.glb` files for any engine |
| `examples` | A small three.js game that uses the kit |
| `docs` | Import guide, rules, pictures |
| `tools` | Makes the files in `export` |
| `tests` | Robots that check every map |
| `builder` | Scripts that shape the maps, lay the castle walls and grow the trees |

## Characters

The version with MEFO characters, racing and castle wars is on the branch `with-characters`.

## Checks

```
npm install
npx playwright install chromium
mkdir -p tests/out
node tests/play.mjs tests/out/m 640 360 tests/check-maps.mjs
```

This checks that every start point is on the ground, every goal can be reached on foot, no tour goes through a wall, and a robot can win every map.

## Builder

You only need this to change the shape of a map. The scripts need Python with `bpy` 5.3, numpy and Pillow, and still use fixed folder paths from the machine they were made on. The downloaded models are not included because they are 1.7 GB. Links to them are in [CREDITS.md](CREDITS.md).
