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

## Still to verify on the real library

- Dungeondraft loads the packs `dd-pack` builds: confirmed with Futuristic Benches
  (tags and size correct).
- How Dungeondraft finds packs spread over several folders (it may want them in one).
- Load time and memory with very large packs (some building sets are several GB).
