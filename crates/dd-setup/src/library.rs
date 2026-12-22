//! The asset library on disk: every pack below a library folder, wherever it sits.
//!
//! The library is sorted `Genre\...`, so each pack found under a genre folder is tagged with
//! that genre (`Sci-Fi`, `Fantasy`...): `catalog_search --tag Sci-Fi` then spans the packs
//! built from loose images and the bought packs alike. Folders starting with `_` are
//! searched too but give no genre. A pack that cannot be read is skipped with a warning
//! instead of stopping the whole catalog: one whose author forbids third-party reading,
//! an older one whose `pack.json` does not say (treated as a no), or a damaged one.

use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};

use dd_catalog::{Asset, AssetSource, PackInfo, SourceError};
use dd_catalog_io::PackIndexSource;

use crate::sizes::SizeCache;

const PACK_EXTENSIONS: [&str; 2] = ["dungeondraft_pack", "pck"];

/// One pack of the library, with the tags its location gives it.
pub struct LibraryPack {
    file: PathBuf,
    source: PackIndexSource,
    tags: Vec<String>,
    skipped: Mutex<Option<String>>,
    sizes: Option<Arc<SizeCache>>,
}

impl LibraryPack {
    #[must_use]
    pub fn new(file: PathBuf, tags: Vec<String>) -> Self {
        Self {
            source: PackIndexSource::new(file.clone()),
            file,
            tags,
            skipped: Mutex::new(None),
            sizes: None,
        }
    }

    /// Takes image sizes from `sizes` when the pack has not changed, and adds them to it.
    #[must_use]
    pub fn remembering(mut self, sizes: Arc<SizeCache>) -> Self {
        self.sizes = Some(sizes);
        self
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

impl AssetSource for LibraryPack {
    fn assets(&self) -> Result<Vec<Asset>, SourceError> {
        let read = match &self.sizes {
            Some(sizes) => self.source.assets_with_sizes(&sizes.known(&self.file)),
            None => self.source.assets(),
        };
        match read {
            Ok(mut assets) => {
                if let Some(sizes) = &self.sizes {
                    sizes.remember(&self.file, &assets);
                }
                for asset in &mut assets {
                    asset.tags.extend(self.tags.iter().cloned());
                }
                Ok(assets)
            }
            Err(error) => {
                if let Ok(mut reason) = self.skipped.lock() {
                    *reason = Some(explain(&error.reason));
                }
                Ok(Vec::new())
            }
        }
    }

    fn packs(&self) -> Result<Vec<PackInfo>, SourceError> {
        if self.skipped().is_some() {
            return Ok(Vec::new());
        }
        Ok(self.source.packs().unwrap_or_default())
    }
}

/// A plain reason for a skipped pack.
fn explain(reason: &str) -> String {
    if reason.contains("allow_3rd_party_mapping_software_to_read") {
        "its pack.json does not say whether mapping tools may read it (an older pack), so it \
         is treated as a no"
            .to_owned()
    } else if reason.contains("does not allow third-party") {
        "its author does not allow mapping tools to read it".to_owned()
    } else {
        reason.to_owned()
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
