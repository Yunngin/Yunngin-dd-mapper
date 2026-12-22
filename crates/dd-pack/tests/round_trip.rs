//! Packs built here are read back by dd-mapper's own pack reader, as maps will use them.

use std::fs::File;
use std::path::{Path, PathBuf};

use dd_catalog::AssetKind;
use dd_catalog_io::assets_from_archive;
use dd_pack::{Scales, build, file_name, pack_id, plan_library};

fn write_png(path: &Path, width: u32, height: u32) {
    std::fs::create_dir_all(path.parent().unwrap()).unwrap();
    let file = File::create(path).unwrap();
    let mut encoder = png::Encoder::new(file, width, height);
    encoder.set_color(png::ColorType::Rgba);
    encoder.set_depth(png::BitDepth::Eight);
    let pixels = vec![200_u8; (width * height * 4) as usize];
    encoder
        .write_header()
        .unwrap()
        .write_image_data(&pixels)
        .unwrap();
}

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("dd-pack-{name}-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

#[test]
fn library_packs_are_tagged_sized_and_readable_by_dd_mapper() {
    let root = scratch("library");
    let library = root.join("library");
    // Genre\Category\Set[\Variant]\image, as the asset catalog sorted F:\Dungeondraft Assets.
    write_png(
        &library
            .join("Sci-Fi/Buildings and Structures/Space Colony - Ocean/Shadowed/59A Colony.png"),
        512,
        768,
    );
    write_png(
        &library
            .join("Sci-Fi/Buildings and Structures/Space Colony - Ocean/Shadowless/59A Colony.png"),
        512,
        768,
    );
    write_png(
        &library.join("Sci-Fi/Furniture/Futuristic Benches/Bench.png"),
        256,
        128,
    );
    write_png(&library.join("_Catalog/ignored.png"), 8, 8);

    let plans = plan_library(&library, "Unknown", "", &Scales::default()).unwrap();
    let names: Vec<&str> = plans.iter().map(|p| p.name.as_str()).collect();
    assert_eq!(
        names,
        [
            "Sci-Fi - Futuristic Benches",
            "Sci-Fi - Space Colony - Ocean"
        ]
    );

    let colony = &plans[1];
    let out = root.join(file_name(colony));
    let report = build(colony, &out, true, false).unwrap();
    assert_eq!((report.images, report.thumbnails), (2, 2));
    // Building again without --force is refused rather than overwriting.
    assert!(build(colony, &out, true, false).is_err());

    let assets = assets_from_archive(&mut File::open(&out).unwrap()).unwrap();
    assert_eq!(assets.len(), 2);
    let shadowed = assets
        .iter()
        .find(|a| a.path.as_str().contains("/Shadowed/"))
        .unwrap();
    assert_eq!(shadowed.kind, AssetKind::Object);
    assert_eq!(shadowed.pack, pack_id("Sci-Fi - Space Colony - Ocean"));
    for tag in [
        "Sci-Fi",
        "Buildings and Structures",
        "Space Colony - Ocean",
        "Shadowed",
    ] {
        assert!(
            shadowed.tags.contains(tag),
            "missing tag {tag}: {:?}",
            shadowed.tags
        );
    }
    // 256 pixels per cell: a 512 x 768 image is 2 x 3 cells.
    let size = shadowed.metrics.size.unwrap();
    assert!((size.width - 2.0).abs() < 1e-9 && (size.height - 3.0).abs() < 1e-9);

    let _ = std::fs::remove_dir_all(&root);
}

#[test]
fn pack_ids_are_stable_and_eight_characters() {
    let id = pack_id("Sci-Fi - Space Colony - Ocean");
    assert_eq!(id.len(), 8);
    assert_eq!(id, pack_id("Sci-Fi - Space Colony - Ocean"));
    assert_ne!(id, pack_id("Sci-Fi - Space Colony - Dark"));
}

#[test]
fn the_library_tags_packs_by_genre_and_skips_locked_packs() {
    use dd_pack::pck::{Content, Entry, write_pck};

    let root = scratch("catalog");
    let library = root.join("library");
    write_png(
        &library.join("Sci-Fi/Furniture/Benches/Bench.png"),
        256,
        256,
    );
    let plans = plan_library(&library, "Unknown", "", &Scales::default()).unwrap();
    let packs = library.join("Sci-Fi/_Dungeondraft Packs/Library");
    std::fs::create_dir_all(&packs).unwrap();
    build(&plans[0], &packs.join(file_name(&plans[0])), false, false).unwrap();

    // A bought pack whose author forbids third-party reading.
    let locked = library.join("Fantasy/_Dungeondraft Packs/Someone/locked.dungeondraft_pack");
    std::fs::create_dir_all(locked.parent().unwrap()).unwrap();
    let manifest = br#"{"name": "Locked", "id": "LOCKED01", "allow_3rd_party_mapping_software_to_read": false}"#;
    write_pck(
        &[
            Entry {
                path: "res://packs/LOCKED01.json".to_owned(),
                content: Content::Bytes(manifest.to_vec()),
            },
            Entry {
                path: "res://packs/LOCKED01/pack.json".to_owned(),
                content: Content::Bytes(manifest.to_vec()),
            },
        ],
        &locked,
    )
    .unwrap();

    // An older pack whose pack.json predates the third-party setting.
    let old = library.join("Fantasy/_Dungeondraft Packs/2MT/old.dungeondraft_pack");
    std::fs::create_dir_all(old.parent().unwrap()).unwrap();
    let old_manifest = br#"{"name": "Old", "id": "OLDPACK1", "version": "1", "author": "2MT"}"#;
    write_pck(
        &[
            Entry {
                path: "res://packs/OLDPACK1.json".to_owned(),
                content: Content::Bytes(old_manifest.to_vec()),
            },
            Entry {
                path: "res://packs/OLDPACK1/pack.json".to_owned(),
                content: Content::Bytes(old_manifest.to_vec()),
            },
        ],
        &old,
    )
    .unwrap();

    let config = dd_setup::Config {
        library: vec![library.clone()],
        ..dd_setup::Config::default()
    };
    let catalog = config.build_catalog().unwrap();
    assert_eq!(catalog.len(), 1);
    // The genre/category filter Claude uses: every asset tagged Sci-Fi and Furniture.
    let query = dd_catalog::AssetQuery {
        tags: vec!["sci-fi".to_owned(), "Furniture".to_owned()],
        ..dd_catalog::AssetQuery::default()
    };
    let found = catalog.search(&query);
    assert_eq!(found.len(), 1);
    assert!(found[0].tags.contains("Benches"), "{:?}", found[0].tags);
    let _ = std::fs::remove_dir_all(&root);
}

#[test]
fn scaled_sets_are_shrunk_in_the_pack_and_measure_smaller() {
    let root = scratch("scaled");
    let library = root.join("library");
    // A bench drawn four times too big: 1024 x 512 pixels would be 4 x 2 cells.
    write_png(
        &library.join("Sci-Fi/Furniture/Futuristic Benches/Shadowed/Bench.png"),
        1024,
        512,
    );
    let scales: Scales = toml::from_str("[sets]\n\"Futuristic Benches\" = 0.25\n").unwrap();
    let plans = plan_library(&library, "Unknown", "", &scales).unwrap();
    assert!((plans[0].images[0].scale - 0.25).abs() < 1e-12);
    let out = root.join(file_name(&plans[0]));
    let report = build(&plans[0], &out, true, false).unwrap();
    assert_eq!((report.images, report.thumbnails), (1, 1));
    let assets = assets_from_archive(&mut File::open(&out).unwrap()).unwrap();
    let size = assets[0].metrics.size.unwrap();
    assert!(
        (size.width - 1.0).abs() < 1e-9 && (size.height - 0.5).abs() < 1e-9,
        "{size:?}"
    );
    let _ = std::fs::remove_dir_all(&root);
}

#[test]
fn scales_files_refuse_enlarging() {
    let root = scratch("scales-file");
    let file = root.join("scales.toml");
    std::fs::write(&file, "[sets]\n\"Benches\" = 2.0\n").unwrap();
    assert!(Scales::read(&file).is_err());
    std::fs::write(
        &file,
        "default = 1.0\n[sets]\n\"Sci-Fi - Benches\" = 0.5\n\"Benches\" = 0.25\n",
    )
    .unwrap();
    let scales = Scales::read(&file).unwrap();
    assert!((scales.of("Sci-Fi", "Benches") - 0.5).abs() < 1e-12);
    assert!((scales.of("Modern", "Benches") - 0.25).abs() < 1e-12);
    assert!((scales.of("Modern", "Lamps") - 1.0).abs() < 1e-12);
    let _ = std::fs::remove_dir_all(&root);
}

#[test]
fn sizes_set_the_longest_side_in_cells_and_maps_add_a_scale_tag() {
    let root = scratch("sizes");
    let library = root.join("library");
    // Auto-framed renders: a barrel and a table drawn at the same 1024 pixels.
    write_png(
        &library.join("Modern/Containers/TDV Props - Stylized/TDV1_1_barrel_1.png"),
        1024,
        1024,
    );
    write_png(
        &library.join("Modern/Furniture/TDV Props - Stylized/TDV2_1_table_1.png"),
        1024,
        512,
    );
    write_png(
        &library.join("Modern/Furniture/TDV Props - Stylized/TDV3_1_tankcontainer_1.png"),
        2048,
        512,
    );
    let scales: Scales = toml::from_str(
        "[sizes]\n\"TDV Props*\" = 1.0\n\"TDV Props*/barrel\" = 0.5\n\"TDV Props*/tank\" = 2.0\n\"TDV Props*/tankcontainer\" = 4.0\n[maps]\n\"TDV Props*\" = \"Battle\"\n",
    )
    .unwrap();
    let plans = plan_library(&library, "Unknown", "", &scales).unwrap();
    let out = root.join(file_name(&plans[0]));
    build(&plans[0], &out, true, false).unwrap();
    let assets = assets_from_archive(&mut File::open(&out).unwrap()).unwrap();
    let size_of = |name: &str| {
        let asset = assets
            .iter()
            .find(|a| a.path.as_str().contains(name))
            .unwrap();
        assert!(asset.tags.contains("Battle Scale"), "{:?}", asset.tags);
        let size = asset.metrics.size.unwrap();
        (size.width, size.height)
    };
    // The longest side lands on the target; the longest matching keyword wins.
    assert_eq!(size_of("barrel"), (0.5, 0.5));
    assert_eq!(size_of("table"), (1.0, 0.5));
    assert_eq!(size_of("tankcontainer"), (4.0, 1.0));
    let _ = std::fs::remove_dir_all(&root);
}

/// Writes a transparent PNG with opaque rectangles `(x, y, width, height)`.
fn write_png_with(path: &Path, width: u32, height: u32, boxes: &[(u32, u32, u32, u32)]) {
    std::fs::create_dir_all(path.parent().unwrap()).unwrap();
    let mut pixels = vec![0_u8; (width * height * 4) as usize];
    for &(x0, y0, w, h) in boxes {
        for y in y0..y0 + h {
            for x in x0..x0 + w {
                let at = ((y * width + x) * 4) as usize;
                pixels[at..at + 4].copy_from_slice(&[120, 90, 60, 255]);
            }
        }
    }
    let mut encoder = png::Encoder::new(File::create(path).unwrap(), width, height);
    encoder.set_color(png::ColorType::Rgba);
    encoder.set_depth(png::BitDepth::Eight);
    encoder
        .write_header()
        .unwrap()
        .write_image_data(&pixels)
        .unwrap();
}

#[test]
fn sets_sized_by_piece_size_each_object_in_an_arrangement() {
    let root = scratch("pieces");
    let library = root.join("library");
    // Three 512-pixel crates stacked in one 1536-pixel-tall image.
    let crates = [(0, 0, 512, 480), (0, 528, 512, 480), (0, 1056, 512, 480)];
    write_png_with(
        &library.join("Modern/Containers/TDV Props - Realistic/TDV64_1_crate_1.png"),
        512,
        1536,
        &crates,
    );
    write_png_with(
        &library.join("Modern/Containers/Other Crates/crate_pile.png"),
        512,
        1536,
        &crates,
    );
    let scales: Scales = toml::from_str(
        "pieces = [\"TDV Props*\"]\n[sizes]\n\"TDV Props*/crate\" = 1.0\n\"Other Crates\" = 1.0\n",
    )
    .unwrap();
    let mut sizes = Vec::new();
    for plan in plan_library(&library, "Unknown", "", &scales).unwrap() {
        let out = root.join(file_name(&plan));
        build(&plan, &out, true, false).unwrap();
        let assets = assets_from_archive(&mut File::open(&out).unwrap()).unwrap();
        let size = assets[0].metrics.size.unwrap();
        sizes.push((plan.name.clone(), size.width, size.height));
    }
    sizes.sort_by(|a, b| a.0.cmp(&b.0));
    // By piece: each crate is one cell, so the stack of three is three cells tall.
    // Without it, the whole image is one cell and each crate a third of one.
    assert_eq!(sizes[0].0, "Modern - Other Crates");
    assert!((sizes[0].2 - 1.0).abs() < 0.01, "{sizes:?}");
    assert!(
        (sizes[1].1 - 1.0).abs() < 0.01 && (sizes[1].2 - 3.0).abs() < 0.01,
        "{sizes:?}"
    );
    let _ = std::fs::remove_dir_all(&root);
}

/// The scales file shipped with the fork, on names taken from the real library.
#[test]
fn color_names_never_decide_a_size() {
    let file = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../scales.toml");
    let scales: Scales = toml::from_str(&std::fs::read_to_string(file).unwrap()).unwrap();
    for (name, cells) in [
        ("TDV1_1_box_3-Stylized-02-WhiteBoard.png", 0.5),
        ("TDV1_1_box_3-Stylized-02-DarkKraftDarkPallet.png", 0.5),
        ("TDV1_1_basket_2-Realistic-03-GreenBarrel.png", 0.4),
        ("TDV1_1_pole_2-CelShade-01-SignalRed.png", 0.3),
        ("TDV1566_1_road_cone_1-CelShade-01-SignalRed.png", 0.3),
        ("TDV1_1_table_2-CelShade-01-BlackTopGreyChair.png", 1.3),
        ("TDV1_1_tank__container_2-CelShade-00-Original.png", 4.0),
        ("TDV1_1_tankcontainer_2-CelShade-00-Original.png", 4.0),
        ("TDV52_1_43-CelShade-00-Original.png", 4.0),
        ("TDV737_1_cannonballs-StylizedDepth-04-StoneShot.png", 0.3),
        ("TDV1_1_trashbag_1-CelShade-00-Original.png", 0.4),
    ] {
        assert_eq!(
            scales.cells("Modern", "TDV Props - Any", name),
            Some(cells),
            "{name}"
        );
    }
    assert_eq!(
        scales.cells("Horror", "Halloween Assets", "Potion Cooking Pot2.png"),
        Some(0.8)
    );
}
