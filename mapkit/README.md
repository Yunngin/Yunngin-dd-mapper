# mapkit

Python helpers for furnishing whole maps with `dd-mapper generate`, and for looking at them
without opening Dungeondraft. Written for one library (`F:\Dungeondraft Assets`), so the asset
names in `kit.py` and `examples/` only resolve with those packs. No art is included.

| File | What it does |
|---|---|
| `setup.sh` | Links the packs and writes the asset catalog into `work/`. Run once, and again after packs change. |
| `lib.py` | `M`: a map as Python calls, written out as a plan and generated. `find`/`one`/`D` look assets up. |
| `kit.py` | `B(M)`: scorch marks, bullet holes, blood, glass, chairs round a table; `a` ADA, `s` 201 Sci-Fi, `t(number, variant)` TDV CelShade, `d` Dungeondraft's own. |
| `art.py` | Reads images out of packs; `sheet(...)` makes contact sheets for choosing props. |
| `view.py` | Draws a map with its real art, tints, lights and wall shadows. |
| `previews.py` | Draws every map in the output folder to `Previews/`. |
| `check.py` | Lists sealed-off floor and props sunk in rock. |
| `mcp.py`, `reopen.py` | Open and save every map through `dd-mcp`; each must come back identical. |
| `examples/` | Four maps with three variants each: bar, desert camp, hallway, mine. The `*2.py` files build a whole set. |

## Use (Linux, Python 3 with numpy, opencv-python and Pillow)

`dd-mapper` and `dd-mcp` built for Linux go in the home folder, or set `DD_BIN`.

```
./setup.sh
export DD_OUT="$HOME/some/folder"             # where maps go; default is _Maps/_TEST. Same-named maps are replaced!
PYTHONPATH=. python3 examples/bar2.py
python3 check.py && python3 reopen.py && python3 previews.py
```

Other settings: `DD_PACKS`, `DD_INSTALL` (Dungeondraft's folder), `DD_WORK`.

## Learned the hard way

- Draw order is the order added: rugs, tarps and stains before furniture. Layer 100 is under walls.
- About 10 props per 100 squares indoors as a floor, cover every 2-3 squares; let the fight set the map size.
- Cliff paths have an inside and an outside: reverse the points if the edge faces the wrong way.
- Mirror repeated rooms and vary their contents, or they look cloned.
- Mine beams go across the rails, and every lantern belongs on floor, not in rock.
- After any change: `check.py`, then look at the preview.
