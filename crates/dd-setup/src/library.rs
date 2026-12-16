//! The asset library on disk: every pack below a library folder, wherever it sits.
//!
//! The library is sorted `Genre\...`, so each pack found under a genre folder is tagged with
//! that genre (`Sci-Fi`, `Fantasy`...): `catalog_search --tag Sci-Fi` then spans the packs
//! built from loose images and the bought packs alike. Folders starting with `_` are
//! searched too but give no genre. A pack whose author forbids third-party reading is
//! skipped with a warning instead of stopping the whole catalog.

use std::path::{Path, PathBuf};
use std::sync::Mutex;

use dd_catalog::{Asset, AssetSource, PackInfo, SourceError};
use dd_catalog_io::PackIndexSource;

const PACK_EXTENSIONS: [&str; 2] = ["dungeondraft_pack", "pck"];

/// One pack of the library, with the tags its location gives it.
pub struct LibraryPack {
    file: PathBuf,
    source: PackIndexSource,
    tags: Vec<String>,
    skipped: Mutex<Option<String>>,
}

impl LibraryPack {
    #[must_use]
    pub fn new(file: PathBuf, tags: Vec<String>) -> Self {
        Self {
            source: PackIndexSource::new(file.clone()),
            file,
            tags,
            skipped: Mutex::new(None),
        }
    }

    #[must_use]
    pub fn file(&self) -> &Path {
        &self.file
    }

    /// Why the pack was left out of the catalog, if it was.
    #[must_use]
    pub fn skipped(&self) -> Option<String> {
        self.skipped.lock().ok().and_then(|reason| reason.clone())
    }
}

fn forbids_reading(error: &SourceError) -> bool {
    error.reason.contains("does not allow third-party")
}

impl AssetSource for LibraryPack {
    fn assets(&self) -> Result<Vec<Asset>, SourceError> {
        match self.source.assets() {
            Ok(mut assets) => {
                for asset in &mut assets {
                    asset.tags.extend(self.tags.iter().cloned());
                }
                Ok(assets)
            }
            Err(error) if forbids_reading(&error) => {
                if let Ok(mut reason) = self.skipped.lock() {
                    *reason = Some(error.reason.clone());
                }
                Ok(Vec::new())
            }
            Err(error) => Err(error),
        }
    }

    fn packs(&self) -> Result<Vec<PackInfo>, SourceError> {
        self.source.packs()
    }
}

/// Every pack below `root`, at any depth, tagged with the genre folder it sits in.
///
/// # Errors
/// Fails when a folder cannot be listed.
pub fn library_packs(root: &Path) -> Result<Vec<LibraryPack>, SourceError> {
    let mut packs = Vec::new();
    let mut stack = vec![root.to_owned()];
    while let Some(dir) = stack.pop() {
        let failure = |error: std::io::Error| SourceError {
            source_name: dir.display().to_string(),
            reason: error.to_string(),
        };
        for entry in std::fs::read_dir(&dir).map_err(failure)? {
            let path = entry.map_err(failure)?.path();
            if path.is_dir() {
                stack.push(path);
                continue;
            }
            let is_pack = path
                .extension()
                .and_then(|e| e.to_str())
                .is_some_and(|e| PACK_EXTENSIONS.contains(&e));
            if is_pack {
                let tags = genre_of(root, &path).into_iter().collect();
                packs.push(LibraryPack::new(path, tags));
            }
        }
    }
    packs.sort_by(|a, b| a.file.cmp(&b.file));
    Ok(packs)
}

/// The first folder between `root` and `file`, unless it starts with `_` or is the file.
fn genre_of(root: &Path, file: &Path) -> Option<String> {
    let relative = file.strip_prefix(root).ok()?;
    let mut parts = relative.components();
    let first = parts.next()?.as_os_str().to_string_lossy().into_owned();
    // A pack right at the root has no genre.
    parts.next()?;
    (!first.starts_with('_')).then_some(first)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn genre_is_the_first_folder_of_the_library() {
        let root = Path::new("/lib");
        assert_eq!(
            genre_of(
                root,
                Path::new("/lib/Sci-Fi/_Dungeondraft Packs/GF/a.dungeondraft_pack")
            ),
            Some("Sci-Fi".to_owned())
        );
        assert_eq!(
            genre_of(root, Path::new("/lib/_Built Packs/b.dungeondraft_pack")),
            None
        );
        assert_eq!(genre_of(root, Path::new("/lib/c.dungeondraft_pack")), None);
    }
}
