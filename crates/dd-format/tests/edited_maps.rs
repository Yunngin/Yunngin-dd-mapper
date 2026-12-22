//! Opening a map, changing it and saving it keeps what was already there.

use dd_domain::{AssetPath, CellPosition, Footprint, Map, Prop, Rotation};
use dd_format::export::{ExportSettings, export_map};
use dd_format::import::import_map;
use dd_format::model::MapFile;

const FIXTURES: [(&str, &str); 4] = [
    (
        "cave_and_paths",
        include_str!("../../../fixtures/cave_and_paths.dungeondraft_map"),
    ),
    (
        "doors_and_free_walls",
        include_str!("../../../fixtures/doors_and_free_walls.dungeondraft_map"),
    ),
    (
        "test",
        include_str!("../../../fixtures/test.dungeondraft_map"),
    ),
    (
        "test2",
        include_str!("../../../fixtures/test2.dungeondraft_map"),
    ),
];

fn editing() -> ExportSettings {
    ExportSettings {
        keep_originals: true,
        ..ExportSettings::default()
    }
}

fn open(text: &str) -> (MapFile, Map) {
    let file = MapFile::parse(text).unwrap();
    let map = import_map(&file, &|_| None).unwrap().map;
    (file, map)
}

fn crate_at(x: f64, y: f64) -> Prop {
    Prop {
        asset: AssetPath::new("res://textures/objects/crate.png").unwrap(),
        center: CellPosition::new(x, y),
        rotation: Rotation::NONE,
        footprint: Footprint::new(1.0, 1.0).unwrap(),
        tint: None,
    }
}

#[test]
fn an_untouched_map_is_written_back_unchanged() {
    for (name, text) in FIXTURES {
        let (file, map) = open(text);
        let saved = export_map(&map, &file, &editing())
            .unwrap()
            .to_text()
            .unwrap();
        let original = file.to_text().unwrap();
        if let Some((line, (before, after))) = original
            .lines()
            .zip(saved.lines())
            .enumerate()
            .find(|(_, (before, after))| before != after)
        {
            let cut = |text: &str| text.chars().take(300).collect::<String>();
            panic!("{name}, line {line}:\n{}\n{}", cut(before), cut(after));
        }
        assert_eq!(original.len(), saved.len(), "{name}");
    }
}

#[test]
fn hand_made_settings_survive_an_addition_and_a_removal() {
    let (file, mut map) = open(FIXTURES[0].1);
    map.add_prop(crate_at(3.0, 3.0)).unwrap();
    map.add_prop(crate_at(5.0, 3.0)).unwrap();
    let mut placed = export_map(&map, &file, &editing()).unwrap();
    let objects = &mut placed.world_mut().levels["0"].objects;
    let count = objects.len();
    let crate_ = &mut objects[count - 1];
    crate_.mirror = true;
    crate_.shadow = false;
    crate_.layer = 400;
    crate_.scale.x = 2.5;
    crate_.scale.y = 2.5;
    let styled = objects[count - 1].clone();
    let text = placed.to_text().unwrap();

    let (file, mut map) = open(&text);
    let first = map
        .props()
        .find(|(_, prop)| prop.center == CellPosition::new(3.0, 3.0))
        .map(|(id, _)| id)
        .unwrap();
    map.remove_prop(first).unwrap();
    map.add_prop(crate_at(8.0, 8.0)).unwrap();
    let saved = export_map(&map, &file, &editing()).unwrap();
    let objects = &saved.world().levels["0"].objects;
    assert_eq!(objects.len(), count);
    assert_eq!(*objects[count - 2], *styled);
    assert_eq!(objects[count - 1].node_id, file.world().next_node_id);
    assert_eq!(
        saved.world().next_node_id.0,
        file.world().next_node_id.0 + 1
    );
}

#[test]
fn a_prop_put_back_larger_replaces_the_original() {
    let (file, mut map) = open(FIXTURES[0].1);
    map.add_prop(crate_at(3.0, 3.0)).unwrap();
    let text = export_map(&map, &file, &editing())
        .unwrap()
        .to_text()
        .unwrap();
    let (file, mut map) = open(&text);
    let (id, mut prop) = map
        .props()
        .find(|(_, prop)| prop.center == CellPosition::new(3.0, 3.0))
        .map(|(id, prop)| (id, prop.clone()))
        .unwrap();
    map.remove_prop(id).unwrap();
    prop.footprint = prop.footprint.scaled(2.0).unwrap();
    map.add_prop(prop).unwrap();
    let text = export_map(&map, &file, &editing())
        .unwrap()
        .to_text()
        .unwrap();
    let (_, map) = open(&text);
    let (_, prop) = map
        .props()
        .find(|(_, prop)| prop.center == CellPosition::new(3.0, 3.0))
        .unwrap();
    assert!((prop.footprint.scale() - 2.0).abs() < 1e-9);
    assert!((prop.footprint.width() - 2.0).abs() < 1e-9);
}

#[test]
fn maps_using_old_packs_without_keywords_open_and_stay_the_same() {
    let text = FIXTURES[3]
        .1
        .replacen("\"keywords\": \"", "\"keywords\": null, \"unused\": \"", 1);
    assert_ne!(text, FIXTURES[3].1);
    let (file, map) = open(&text);
    let saved = export_map(&map, &file, &editing()).unwrap();
    assert_eq!(saved.to_text().unwrap(), file.to_text().unwrap());
    assert!(saved.to_text().unwrap().contains("\"keywords\": null"));
}
