# Yunngin's fork of dd-mapper

Upstream: <https://github.com/doomtr666/dd-mapper> (MIT). This fork plugs it into the asset
library sorted on `F:\Dungeondraft Assets` (`Genre\Category\Set\[Shadowed|Shadowless]\image`).

## What the fork adds

| Piece | Where | What it does |
|---|---|---|
| `dd-pack` | `crates/dd-pack` | Builds `.dungeondraft_pack` files from the loose library images: one pack per genre and set, images under `textures/objects/<Category>/<Set>/`, tagged with genre, category, set and Shadowed/Shadowless, 64 x 64 browser thumbnails, third-party reading allowed. Pack ids are stable, so rebuilding a pack never breaks saved maps. |
| Sizes and map scale | `scales.toml`, `dd-pack --scales` | Rendered sets are auto-framed, so sizes are set per set or per kind of object (`"TDV Props*/barrel" = 0.5`) as the longest side in 5-ft cells, never enlarging. Each set gets a map-scale tag (`Battle Scale`, `City Scale`, `Regional Scale`). Sets listed under `pieces` (TDV) size the largest single object in an image, so a file with three crates gives three one-cell crates. |
| Blank template | `crates/dd-setup/templates/default.dungeondraft_map` | Emptied: upstream's template declared the original author's LORE packs, floors and a demo room in every new map. New maps now declare only the packs they use. |
| Library source | `crates/dd-setup/src/library.rs` | `--library <dir>` indexes every pack below a folder at any depth and tags it with its genre folder, so `catalog_search` can filter `Sci-Fi` + `Furniture` across built and bought packs. Packs that forbid third-party reading are skipped with a warning instead of stopping the catalog. |
| Quick starts | `crates/dd-setup/src/sizes.rs` | Image sizes are remembered in `_dd-mapper-sizes.json` in the `output` folder, so only new or rebuilt packs are read in full. Run `dd-mapper catalog --config forge.toml --limit 1` once after building packs, before opening Claude Desktop. |
| Config file | `--config forge.toml` | All source options in one file (see `forge.example.toml`). |
| Safe saving | `dd-mcp` `map_save` | Only `.dungeondraft_map` files, never through `..`, only inside `output` when set, never over an existing file unless `overwrite=true`. |
| Structures | `crates/dd-app/src/structures.rs`, tool `structure_add`, plan `[[structure]]` | Cover by design: `l_wall`, `u_wall`, `wall` with gaps, `inner_room` with openings (a room inside a room), `broken_line` barricades. Each becomes free-standing walls that take doors. |
| Design guidance | `crates/dd-mcp/src/guidance.rs` step 5b | Tells the model to build cover into the layout: break long sightlines, cover within 2-3 cells of every fighting position, several routes, heights as an exposed reward. The server instructions tell the model to pick the map scale first and search with that tag, and no longer send it to upstream's LORE packs. |
| Editing keeps what was there | `crates/dd-format/src/export/keep.rs` | A map opened, changed and saved keeps every record still standing exactly as Dungeondraft wrote it: layers, mirroring, scale, shadows, door settings, off-grid walls, node ids. Opened and saved untouched, a map comes back identical. |
| No lost edits | `crates/dd-setup/src/adapters.rs` | A file changed in Dungeondraft since it was last opened or saved here is not written over; the tool asks to open it again first. |
| Colors | `floor_color`, `wall_color`, `color` | Built-in floors, walls and Colorable props are line art that Dungeondraft tints. They take Dungeondraft's own default color unless given another. |
| Prop scale | `prop_place` `scale` | Draws one prop larger or smaller than its asset, without rebuilding packs. |
| Square corners | `crates/dd-format/src/export/tracks.rs` | Straight-edged paths write every corner twice: Dungeondraft cuts them otherwise. |
| Opening view | `frame_whole_map` | New maps open centered and wholly in view. |
| Map kit | `mapkit/` | Python helpers that furnish whole maps, draw them with their real art and check them, with 16 example maps. See `mapkit/README.md`. |
| Windows build | `.github/workflows/windows-build.yml` | Builds the three `.exe` files on GitHub and offers them as a download. |

Assets carry no tactical values: cover comes from how the map is laid out.

## Use

1. Build the packs (dry run first; it prints what it would build):

   ```
   dd-pack library "F:\Dungeondraft Assets" --out "F:\Dungeondraft Assets\_Built Packs" --scales "F:\Dungeondraft Assets\_Catalog\scales.toml" --dry-run
   dd-pack library "F:\Dungeondraft Assets" --out "F:\Dungeondraft Assets\_Built Packs" --scales "F:\Dungeondraft Assets\_Catalog\scales.toml" --only "Space Colony"
   ```

   Open one built pack in Dungeondraft before building them all.

2. Copy `forge.example.toml` to `forge.toml` and adjust the paths.

3. Claude Desktop (`%APPDATA%\Claude\claude_desktop_config.json`):

   ```json
   {
     "mcpServers": {
       "dd-mapper": {
         "command": "C:\\dd-forge\\dd-mcp.exe",
         "args": ["--config", "C:\\dd-forge\\forge.toml"]
       }
     }
   }
   ```

   Restart Claude Desktop, then ask for a map.

4. Without Claude: `dd-mapper generate plan.toml --out map.dungeondraft_map --config forge.toml`.

## Checked in Dungeondraft 1.1.0.6

- All 79 built packs and the ADA pack load, even all 80 in one map (under 40 seconds).
- Every built-in wall, door, floor, pattern, terrain, path and light; caves; rooms with
  pillars; maps from 1 x 1 to 200 x 150 cells; 1500 props in one map.
- A map edited and saved in Dungeondraft, then changed here, then opened there again.

Known limits: no water tool yet; only the ground level is edited (others are kept).
Dungeondraft itself closed once after some 35 maps opened in a row; the same map opened
fine after a restart.
