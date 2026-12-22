//! Image sizes remembered between runs.
//!
//! Finding the size of every image means one small read per image; with tens of thousands
//! of images on a hard disk that takes minutes, at every start. The sizes are kept in one
//! file, and a pack is only read again when its file size or date has changed.

use std::collections::{BTreeMap, HashMap};
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::UNIX_EPOCH;

use dd_catalog::{Asset, CellSize};
use serde::{Deserialize, Serialize};

/// Name of the file, kept in the maps folder.
pub const FILE_NAME: &str = "_dd-mapper-sizes.json";

#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
struct PackSizes {
    bytes: u64,
    modified: u64,
    /// Width and height in cells, by asset path.
    sizes: BTreeMap<String, (f64, f64)>,
}

/// The remembered sizes of every pack, by pack file.
#[derive(Debug)]
pub struct SizeCache {
    file: PathBuf,
    packs: Mutex<BTreeMap<String, PackSizes>>,
}

/// File size and date, which change when a pack is rebuilt.
fn stamp(pack: &Path) -> Option<(u64, u64)> {
    let facts = std::fs::metadata(pack).ok()?;
    let modified = facts.modified().ok()?.duration_since(UNIX_EPOCH).ok()?;
    Some((
        facts.len(),
        u64::try_from(modified.as_millis()).unwrap_or(u64::MAX),
    ))
}

impl SizeCache {
    /// The sizes remembered in `file`; empty when it is missing or damaged.
    #[must_use]
    pub fn load(file: PathBuf) -> Self {
        let packs = std::fs::read(&file)
            .ok()
            .and_then(|bytes| serde_json::from_slice(&bytes).ok())
            .unwrap_or_default();
        Self {
            file,
            packs: Mutex::new(packs),
        }
    }

    /// The remembered sizes of `pack`, if it has not changed since.
    #[must_use]
    pub fn known(&self, pack: &Path) -> HashMap<String, CellSize> {
        let Ok(packs) = self.packs.lock() else {
            return HashMap::new();
        };
        match (packs.get(&key(pack)), stamp(pack)) {
            (Some(entry), Some(now)) if (entry.bytes, entry.modified) == now => entry
                .sizes
                .iter()
                .map(|(path, &(width, height))| (path.clone(), CellSize { width, height }))
                .collect(),
            _ => HashMap::new(),
        }
    }

    /// Remembers the sizes of the assets just read from `pack`.
    pub fn remember(&self, pack: &Path, assets: &[Asset]) {
        let (Some((bytes, modified)), Ok(mut packs)) = (stamp(pack), self.packs.lock()) else {
            return;
        };
        let sizes = assets
            .iter()
            .filter_map(|asset| {
                let size = asset.metrics.size?;
                Some((asset.path.as_str().to_owned(), (size.width, size.height)))
            })
            .collect();
        packs.insert(
            key(pack),
            PackSizes {
                bytes,
                modified,
                sizes,
            },
        );
    }

    /// Writes the file, without the packs that are gone. Failing to is only a slower start.
    ///
    /// # Errors
    /// Fails when the file cannot be written.
    pub fn save(&self) -> std::io::Result<()> {
        let Ok(mut packs) = self.packs.lock() else {
            return Ok(());
        };
        packs.retain(|pack, _| Path::new(pack).exists());
        let bytes = serde_json::to_vec(&*packs)?;
        if std::fs::read(&self.file).is_ok_and(|old| old == bytes) {
            return Ok(());
        }
        if let Some(folder) = self.file.parent() {
            std::fs::create_dir_all(folder)?;
        }
        // Written aside then renamed, so an interrupted write never leaves half a file.
        let aside = self
            .file
            .with_extension(format!("{}.tmp", std::process::id()));
        std::fs::write(&aside, bytes)?;
        std::fs::rename(&aside, &self.file)
    }
}

fn key(pack: &Path) -> String {
    pack.to_string_lossy().into_owned()
}

#[cfg(test)]
mod tests {
    use super::*;
    use dd_catalog::{AssetKind, AssetMetrics};
    use dd_domain::AssetPath;

    #[test]
    fn sizes_last_until_the_pack_changes() {
        let dir = std::env::temp_dir().join(format!("dd-sizes-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let pack = dir.join("a.dungeondraft_pack");
        std::fs::write(&pack, b"one").unwrap();
        let path = "res://packs/AAAAAAAA/textures/objects/crate.png";
        let asset = Asset {
            path: AssetPath::new(path).unwrap(),
            kind: AssetKind::Object,
            pack: "AAAAAAAA".to_owned(),
            name: "crate".to_owned(),
            folders: Vec::new(),
            tags: std::collections::BTreeSet::default(),
            metrics: AssetMetrics {
                size: Some(CellSize {
                    width: 1.0,
                    height: 0.75,
                }),
                ..AssetMetrics::default()
            },
        };
        let file = dir.join("maps").join(FILE_NAME);
        let cache = SizeCache::load(file.clone());
        assert!(cache.known(&pack).is_empty());
        cache.remember(&pack, &[asset]);
        cache.save().unwrap();

        let again = SizeCache::load(file.clone());
        assert!((again.known(&pack)[path].height - 0.75).abs() < 1e-9);
        std::fs::write(&pack, b"rebuilt").unwrap();
        assert!(again.known(&pack).is_empty());

        std::fs::write(&file, b"{ damaged").unwrap();
        assert!(SizeCache::load(file).known(&pack).is_empty());
        std::fs::remove_dir_all(&dir).unwrap();
    }
}
