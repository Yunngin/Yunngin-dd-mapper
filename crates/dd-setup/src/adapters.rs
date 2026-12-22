//! Adapters plugging the format and render crates into the application ports.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::{Mutex, PoisonError};

use dd_app::{FootprintOf, MapFiles, OpenedMap, PortError, PreviewRenderer, SaveFacts};
use dd_domain::Map;
use dd_format::FormatError;
use dd_format::export::{ExportSettings, PackManifest, export_map};
use dd_format::import::import_map;
use dd_format::model::MapFile;
use dd_render::{PreviewOptions, render};

/// A map saved by Dungeondraft 1.2, used as the skeleton of new maps.
const DEFAULT_TEMPLATE: &str = include_str!("../templates/default.dungeondraft_map");

/// Reads and writes `.dungeondraft_map` files.
pub struct DungeondraftFiles {
    default_template: MapFile,
    /// The text of each file as last read or written here, to notice edits
    /// made in Dungeondraft since.
    seen: Mutex<HashMap<PathBuf, String>>,
}

impl DungeondraftFiles {
    /// New maps are written over `default_template`.
    #[must_use]
    pub fn new(default_template: MapFile) -> Self {
        Self {
            default_template,
            seen: Mutex::default(),
        }
    }

    /// # Errors
    /// Fails if the embedded template cannot be parsed.
    pub fn with_default_template() -> Result<Self, FormatError> {
        Ok(Self::new(MapFile::parse(DEFAULT_TEMPLATE)?))
    }

    fn remember(&self, path: &Path, text: String) {
        self.seen
            .lock()
            .unwrap_or_else(PoisonError::into_inner)
            .insert(same_file(path), text);
    }

    /// Fails when `path` holds something else than when it was last read or
    /// written here: saving would lose what was done to it in the meantime.
    fn check_unchanged(&self, path: &Path) -> Result<(), PortError> {
        let seen = self.seen.lock().unwrap_or_else(PoisonError::into_inner);
        let Some(known) = seen.get(&same_file(path)) else {
            return Ok(());
        };
        match std::fs::read_to_string(path) {
            Ok(text) if text != *known => Err(PortError(format!(
                "{} was changed since it was last opened or saved here, probably in \
Dungeondraft. Open it again with map_open and make the changes on that map, so \
that the edits made there are kept",
                path.display()
            ))),
            // Unchanged, or gone: nothing to lose.
            _ => Ok(()),
        }
    }
}

/// One name per file, however its path is written.
fn same_file(path: &Path) -> PathBuf {
    std::fs::canonicalize(path).unwrap_or_else(|_| path.to_owned())
}

impl MapFiles for DungeondraftFiles {
    fn open(&self, source: &Path, footprint_of: FootprintOf) -> Result<OpenedMap, PortError> {
        let text = read_text(source)?;
        let file = parse_map(source, &text)?;
        self.remember(source, text);
        let imported = import_map(&file, footprint_of)
            .map_err(|error| PortError(format!("cannot import {}: {error}", source.display())))?;
        Ok(OpenedMap {
            map: imported.map,
            warnings: imported.warnings,
        })
    }

    fn save(
        &self,
        map: &Map,
        facts: &SaveFacts,
        template: Option<&Path>,
        destination: &Path,
    ) -> Result<(), PortError> {
        let is_new = template.is_none();
        self.check_unchanged(destination)?;
        if let Some(origin) = template {
            self.check_unchanged(origin)?;
        }
        let template = match template {
            Some(origin) => parse_map(origin, &read_text(origin)?)?,
            None => self.default_template.clone(),
        };
        let settings = ExportSettings {
            keep_originals: !is_new,
            ..export_settings(facts)
        };
        let exported =
            export_map(map, &template, &settings).map_err(|error| PortError(error.to_string()))?;
        let text = exported
            .to_text()
            .map_err(|error| PortError(error.to_string()))?;
        let text = if is_new {
            frame_whole_map(&text, map.grid().width(), map.grid().height())
        } else {
            text
        };
        std::fs::write(destination, &text).map_err(|error| {
            PortError(format!("cannot write {}: {error}", destination.display()))
        })?;
        self.remember(destination, text);
        Ok(())
    }
}

/// Where the blank template leaves the editor's view.
const TEMPLATE_CAMERA: &str = "\"camera_position\": \"Vector2( 4480, 2560 )\"";
const TEMPLATE_ZOOM: &str = "\"camera_zoom\": 4";
/// Cells the editor window shows across and down at a camera zoom of 1, with room left
/// for its toolbars (measured in Dungeondraft 1.1 at 16:9).
const CELLS_ACROSS: f64 = 6.7;
const CELLS_DOWN: f64 = 3.4;
/// The closest and farthest zooms a new map opens at.
const ZOOM_RANGE: (f64, f64) = (2.0, 40.0);

/// Opens a new map centered and wholly in view, instead of on the template's corner.
fn frame_whole_map(text: &str, width: u32, height: u32) -> String {
    let (width, height) = (f64::from(width), f64::from(height));
    let zoom = (width / CELLS_ACROSS)
        .max(height / CELLS_DOWN)
        .clamp(ZOOM_RANGE.0, ZOOM_RANGE.1);
    let zoom = (zoom * 100.0).round() / 100.0;
    let (x, y) = (width * 128.0, height * 128.0);
    text.replacen(
        TEMPLATE_CAMERA,
        &format!("\"camera_position\": \"Vector2( {x}, {y} )\""),
        1,
    )
    .replacen(TEMPLATE_ZOOM, &format!("\"camera_zoom\": {zoom}"), 1)
}

fn export_settings(facts: &SaveFacts) -> ExportSettings {
    let packs: HashMap<String, PackManifest> = facts
        .packs
        .iter()
        .map(|pack| {
            let manifest = PackManifest {
                name: pack.name.clone(),
                version: pack.version.clone(),
                author: pack.author.clone(),
                keywords: pack.keywords.clone(),
            };
            (pack.id.clone(), manifest)
        })
        .collect();
    ExportSettings {
        portal_radii: facts.portal_radii.clone(),
        packs,
        ..ExportSettings::default()
    }
}

fn read_text(path: &Path) -> Result<String, PortError> {
    std::fs::read_to_string(path)
        .map_err(|error| PortError(format!("cannot read {}: {error}", path.display())))
}

fn parse_map(path: &Path, text: &str) -> Result<MapFile, PortError> {
    MapFile::parse(text).map_err(|error| PortError(format!("{}: {error}", path.display())))
}

/// Draws schematic previews with `dd-render`.
pub struct SchematicRenderer;

impl PreviewRenderer for SchematicRenderer {
    fn render_png(&self, map: &Map, pixels_per_cell: u32) -> Result<Vec<u8>, PortError> {
        let options = PreviewOptions {
            pixels_per_cell,
            ..PreviewOptions::default()
        };
        render(map, &options)
            .and_then(|preview| preview.to_png())
            .map_err(|error| PortError(error.to_string()))
    }
}

#[cfg(test)]
mod tests {
    use dd_app::{MapFiles, SaveFacts};
    use dd_catalog::PackInfo;
    use dd_domain::{AssetPath, CellPosition, Footprint, GridSize, Map, Prop, Rotation};
    use dd_format::model::MapFile;

    use super::DungeondraftFiles;

    #[test]
    fn saved_maps_declare_the_packs_they_use() {
        let mut map = Map::new(GridSize::new(10, 8).unwrap());
        let thruster = "res://packs/LORESP01/textures/objects/[LORE] Spaceship Parts/Thruster_NPK_Main_Worn.webp";
        map.add_prop(Prop {
            asset: AssetPath::new(thruster).unwrap(),
            center: CellPosition::new(3.0, 3.0),
            rotation: Rotation::NONE,
            footprint: Footprint::new(1.86, 2.93).unwrap(),
            tint: None,
        })
        .unwrap();
        let facts = SaveFacts {
            packs: vec![PackInfo {
                id: "LORESP01".to_owned(),
                name: "LORE Starpunx A 3.16".to_owned(),
                version: "3.16".to_owned(),
                author: "LORE".to_owned(),
                keywords: String::new(),
            }],
            ..SaveFacts::default()
        };
        let destination = std::env::temp_dir().join(format!(
            "dd-setup-packs-{}.dungeondraft_map",
            std::process::id()
        ));
        let files = DungeondraftFiles::with_default_template().unwrap();
        files.save(&map, &facts, None, &destination).unwrap();
        let saved = MapFile::parse(&std::fs::read_to_string(&destination).unwrap()).unwrap();
        std::fs::remove_file(&destination).unwrap();
        let header = saved.header().unwrap();
        assert!(
            header
                .asset_manifest
                .iter()
                .any(|pack| pack.id == "LORESP01" && pack.name == "LORE Starpunx A 3.16")
        );
    }

    #[test]
    fn edits_made_in_dungeondraft_are_not_saved_over() {
        let destination = std::env::temp_dir().join(format!(
            "dd-setup-edited-{}.dungeondraft_map",
            std::process::id()
        ));
        let files = DungeondraftFiles::with_default_template().unwrap();
        let map = Map::new(GridSize::new(6, 6).unwrap());
        let save = |origin: Option<&std::path::Path>| {
            files.save(&map, &SaveFacts::default(), origin, &destination)
        };
        save(None).unwrap();
        save(None).unwrap();
        let text = std::fs::read_to_string(&destination).unwrap();
        std::fs::write(&destination, text.replace("camera_zoom", "camera_zoom ")).unwrap();
        let refused = save(None).unwrap_err().to_string();
        assert!(refused.contains("map_open"), "{refused}");
        files.open(&destination, &|_| None).unwrap();
        save(Some(&destination)).unwrap();
        std::fs::remove_file(&destination).unwrap();
    }

    #[test]
    fn the_blank_template_carries_no_packs_floors_or_walls() {
        // A new map must ask Dungeondraft only for the packs it actually
        // uses; the upstream template once shipped the author's own packs.
        let blank = MapFile::parse(super::DEFAULT_TEMPLATE).unwrap();
        assert!(blank.header().unwrap().asset_manifest.is_empty());
        assert!(!super::DEFAULT_TEMPLATE.contains("res://packs/"));

        let map = Map::new(GridSize::new(6, 6).unwrap());
        let destination = std::env::temp_dir().join(format!(
            "dd-setup-blank-{}.dungeondraft_map",
            std::process::id()
        ));
        let files = DungeondraftFiles::with_default_template().unwrap();
        files
            .save(&map, &SaveFacts::default(), None, &destination)
            .unwrap();
        let text = std::fs::read_to_string(&destination).unwrap();
        std::fs::remove_file(&destination).unwrap();
        assert!(!text.contains("res://packs/"));
        // 6 x 6 cells: centered at 3 cells of 256 pixels, zoomed in as far as allowed.
        assert!(text.contains("\"camera_position\": \"Vector2( 768, 768 )\""));
        assert!(text.contains("\"camera_zoom\": 2"));
        let saved = MapFile::parse(&text).unwrap();
        assert!(saved.header().unwrap().asset_manifest.is_empty());
    }
}

#[cfg(test)]
mod color_tests {
    use dd_app::{FloorRequest, RoomRequest, Shape, WallRequest, Workspace};
    use dd_catalog::{Asset, Catalog};
    use dd_domain::AssetPath;
    use dd_format::model::{Color, MapFile};

    use super::{DungeondraftFiles, SchematicRenderer};

    const PLANKS: &str = "res://textures/tilesets/smart/tileset_wood_vertical.png";
    const STONE: &str = "res://textures/walls/stone.png";

    fn catalog() -> Catalog {
        let mut catalog = Catalog::default();
        for (path, color) in [(PLANKS, 0xffb2_8f6f), (STONE, 0xff60_5f58)] {
            let mut asset = Asset::from_path(AssetPath::new(path).unwrap()).unwrap();
            asset.metrics.color = Some(color);
            catalog.add(asset);
        }
        catalog
    }

    fn workspace() -> Workspace {
        Workspace::new(
            catalog(),
            Box::new(DungeondraftFiles::with_default_template().unwrap()),
            Box::new(SchematicRenderer),
        )
    }

    fn square(x: i32) -> Shape {
        Shape::Rectangle {
            x,
            y: 0,
            width: 2,
            height: 2,
        }
    }

    /// Dungeondraft's floors and walls are line art: they need their usual color, a color
    /// asked for wins, and opening a map then saving it must not wash its colors out.
    #[test]
    fn floors_and_walls_are_colored_and_stay_so() {
        let mut first = workspace();
        let map = first.new_map(6, 2).unwrap();
        let room = |x, floor_color: Option<&str>, wall_color: Option<&str>| RoomRequest {
            shape: square(x),
            pillars: Vec::new(),
            floor: PLANKS.to_owned(),
            wall: STONE.to_owned(),
            floor_color: floor_color.map(str::to_owned),
            wall_color: wall_color.map(str::to_owned),
        };
        first.add_room(&map, &room(0, None, None)).unwrap();
        first
            .add_room(&map, &room(3, Some("102030"), Some("405060")))
            .unwrap();
        first
            .add_wall(
                &map,
                &WallRequest {
                    points: vec![(5, 0), (6, 0)],
                    wall: STONE.to_owned(),
                    color: None,
                },
            )
            .unwrap();
        first
            .paint_floor(
                &map,
                &FloorRequest {
                    shape: Shape::Rectangle {
                        x: 5,
                        y: 0,
                        width: 1,
                        height: 1,
                    },
                    tileset: PLANKS.to_owned(),
                    color: Some("ff0000".to_owned()),
                },
            )
            .unwrap();
        let file = |name: &str| {
            std::env::temp_dir().join(format!(
                "dd-setup-color-{name}-{}.dungeondraft_map",
                std::process::id()
            ))
        };
        let (one, two) = (file("one"), file("two"));
        first.save(&map, &one).unwrap();
        let mut second = workspace();
        let opened = second.open_map(&one).unwrap();
        second.save(&opened.id, &two).unwrap();
        for path in [&one, &two] {
            let saved = MapFile::parse(&std::fs::read_to_string(path).unwrap()).unwrap();
            let level = &saved.world().levels["0"];
            let row: Vec<u32> = level.tiles.colors[..6]
                .iter()
                .map(|color| color.0)
                .collect();
            assert_eq!(
                row,
                [
                    0xffb2_8f6f,
                    0xffb2_8f6f,
                    Color::WHITE.0,
                    0xff10_2030,
                    0xff10_2030,
                    0xffff_0000
                ]
            );
            let walls: Vec<u32> = level.walls.iter().map(|wall| wall.color.0).collect();
            assert_eq!(walls, [0xff60_5f58, 0xff40_5060, 0xff60_5f58]);
        }
        std::fs::remove_file(one).unwrap();
        std::fs::remove_file(two).unwrap();
    }
}
