//! Builds Dungeondraft asset packs (`.dungeondraft_pack`) from folders of images.
//!
//! The library on disk is sorted `Genre\Category\Set[\Variant]\image.png`, as the asset
//! catalog laid it out. [`plan_library`] turns each genre's set into one pack whose images
//! sit under `textures/objects/<Category>/<Set>[/<Variant>]/`, tagged with the genre, the
//! category, the set and the variant, so `catalog_search --tag Sci-Fi --tag Furniture` finds
//! them. Every pack allows third-party mapping software (dd-mapper) to read it.

pub mod pck;
pub mod thumbnail;

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use md5::{Digest, Md5};
use serde_json::json;
use thiserror::Error;

use crate::pck::{Content, Entry};

/// Image types Dungeondraft takes as objects.
const IMAGE_EXTENSIONS: [&str; 4] = ["png", "webp", "jpg", "jpeg"];
/// Folder names that hold variants of the same art rather than sub-sets.
const VARIANT_FOLDERS: [&str; 2] = ["Shadowed", "Shadowless"];

/// One image going into a pack.
#[derive(Debug, Clone, PartialEq)]
pub struct PackImage {
    pub source: PathBuf,
    pub size: u64,
    /// Path inside the pack, from its root, such as `textures/objects/Furniture/Benches/a.png`.
    pub inner: String,
    pub tags: Vec<String>,
    /// Size factor applied when packing: 0.25 makes each side a quarter as long.
    pub scale: f64,
}

/// Size factors per set, so that every set ends up at Dungeondraft's 256 pixels per cell.
///
/// ```toml
/// default = 1.0
/// [sets]
/// "Futuristic Benches" = 0.25          # any genre
/// "Sci-Fi - Space Colony - Ocean" = 0.5  # one genre's set
/// ```
#[derive(Debug, Clone, PartialEq, serde::Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Scales {
    #[serde(default = "one")]
    pub default: f64,
    #[serde(default)]
    pub sets: BTreeMap<String, f64>,
}

fn one() -> f64 {
    1.0
}

impl Default for Scales {
    fn default() -> Self {
        Self {
            default: 1.0,
            sets: BTreeMap::new(),
        }
    }
}

impl Scales {
    /// Reads a scales file.
    ///
    /// # Errors
    /// Fails when the file cannot be read, is not valid TOML, or holds a factor that is not
    /// above 0 and at most 1 (packs only ever shrink images).
    pub fn read(path: &Path) -> Result<Self, PackError> {
        let text = std::fs::read_to_string(path).map_err(|source| PackError::Read {
            path: path.to_owned(),
            source,
        })?;
        let scales: Self =
            toml::from_str(&text).map_err(|error| PackError::Scales(error.to_string()))?;
        for (name, factor) in std::iter::once(("default", &scales.default))
            .chain(scales.sets.iter().map(|(k, v)| (k.as_str(), v)))
        {
            if !(*factor > 0.0 && *factor <= 1.0) {
                return Err(PackError::Scales(format!(
                    "{name} = {factor}: factors must be above 0 and at most 1"
                )));
            }
        }
        Ok(scales)
    }

    /// The factor of a genre's set: `"Genre - Set"`, then `"Set"`, then the default.
    #[must_use]
    pub fn of(&self, genre: &str, set: &str) -> f64 {
        self.sets
            .get(&format!("{genre} - {set}"))
            .or_else(|| self.sets.get(set))
            .copied()
            .unwrap_or(self.default)
    }
}

/// A pack to build.
#[derive(Debug, Clone, PartialEq)]
pub struct PackPlan {
    pub name: String,
    pub id: String,
    pub author: String,
    pub version: String,
    pub images: Vec<PackImage>,
}

#[derive(Debug, Error)]
pub enum PackError {
    #[error("cannot read {path}: {source}")]
    Read {
        path: PathBuf,
        source: std::io::Error,
    },
    #[error("cannot write {path}: {source}")]
    Write {
        path: PathBuf,
        source: std::io::Error,
    },
    #[error("{0} already exists; pass --force to replace it")]
    Exists(PathBuf),
    #[error("the pack {0} has no images")]
    Empty(String),
    #[error("scales file: {0}")]
    Scales(String),
    #[error("cannot scale {path}: {reason}")]
    Scale { path: PathBuf, reason: String },
}

/// What a build produced.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct BuildReport {
    pub images: usize,
    pub thumbnails: usize,
    /// Images whose thumbnail could not be made (still packed), with the reason.
    pub thumbnail_failures: Vec<(PathBuf, String)>,
    pub bytes: u64,
}

/// A stable 8-character pack id from the pack's name, so rebuilding a pack keeps the id
/// that saved maps refer to.
#[must_use]
pub fn pack_id(name: &str) -> String {
    const ALPHABET: &[u8] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
    Md5::digest(name.as_bytes())
        .iter()
        .take(8)
        .map(|byte| ALPHABET[usize::from(*byte) % ALPHABET.len()] as char)
        .collect()
}

/// Plans one pack per genre and set under `root` (`Genre\Category\Set[\Variant]\image`).
/// Top-level folders starting with `_` (catalog, original archives, packs) are skipped.
///
/// # Errors
/// Fails when a folder cannot be listed.
pub fn plan_library(
    root: &Path,
    author: &str,
    prefix: &str,
    scales: &Scales,
) -> Result<Vec<PackPlan>, PackError> {
    let mut packs: BTreeMap<(String, String), Vec<PackImage>> = BTreeMap::new();
    for genre in folders(root)? {
        let genre_name = name_of(&genre);
        if genre_name.starts_with('_') {
            continue;
        }
        for category in folders(&genre)? {
            let category_name = name_of(&category);
            if category_name.starts_with('_') {
                continue;
            }
            for set in folders(&category)? {
                let set_name = name_of(&set);
                for (source, size, below) in images_below(&set)? {
                    let mut tags =
                        vec![genre_name.clone(), category_name.clone(), set_name.clone()];
                    if let Some(variant) = below
                        .first()
                        .filter(|v| VARIANT_FOLDERS.contains(&v.as_str()))
                    {
                        tags.push(variant.clone());
                    }
                    let file = name_of(&source);
                    let mut inner = format!("textures/objects/{category_name}/{set_name}");
                    for folder in &below {
                        inner.push('/');
                        inner.push_str(folder);
                    }
                    inner.push('/');
                    inner.push_str(&file);
                    packs
                        .entry((genre_name.clone(), set_name.clone()))
                        .or_default()
                        .push(PackImage {
                            source,
                            size,
                            inner,
                            tags,
                            scale: scales.of(&genre_name, &set_name),
                        });
                }
            }
        }
    }
    Ok(packs
        .into_iter()
        .map(|((genre, set), images)| {
            let name = format!("{prefix}{genre} - {set}");
            PackPlan {
                id: pack_id(&name),
                name,
                author: author.to_owned(),
                version: "1".to_owned(),
                images,
            }
        })
        .collect())
}

/// Plans one pack holding every image below `folder`, tagged with `tags` and with the names
/// of the folders they sit in.
///
/// # Errors
/// Fails when a folder cannot be listed.
pub fn plan_folder(
    folder: &Path,
    name: &str,
    author: &str,
    tags: &[String],
    scale: f64,
) -> Result<PackPlan, PackError> {
    let images = images_below(folder)?
        .into_iter()
        .map(|(source, size, below)| {
            let mut inner = String::from("textures/objects");
            for part in &below {
                inner.push('/');
                inner.push_str(part);
            }
            inner.push('/');
            inner.push_str(&name_of(&source));
            let mut all = tags.to_vec();
            all.extend(below.iter().cloned());
            PackImage {
                source,
                size,
                inner,
                tags: all,
                scale,
            }
        })
        .collect();
    Ok(PackPlan {
        name: name.to_owned(),
        id: pack_id(name),
        author: author.to_owned(),
        version: "1".to_owned(),
        images,
    })
}

/// Builds `plan` into a `.dungeondraft_pack` at `destination`.
///
/// # Errors
/// Fails when the destination exists (unless `force`), the pack is empty, or files
/// cannot be read or written. An image whose thumbnail cannot be made is still packed.
pub fn build(
    plan: &PackPlan,
    destination: &Path,
    thumbnails: bool,
    force: bool,
) -> Result<BuildReport, PackError> {
    if plan.images.is_empty() {
        return Err(PackError::Empty(plan.name.clone()));
    }
    if destination.exists() && !force {
        return Err(PackError::Exists(destination.to_owned()));
    }
    let root = format!("res://packs/{}", plan.id);
    let manifest = manifest(plan);
    let mut entries = vec![
        Entry {
            path: format!("res://packs/{}.json", plan.id),
            content: Content::Bytes(manifest.clone()),
        },
        Entry {
            path: format!("{root}/data/default.dungeondraft_tags"),
            content: Content::Bytes(tags_file(plan)),
        },
        Entry {
            path: format!("{root}/pack.json"),
            content: Content::Bytes(manifest),
        },
    ];
    let mut report = BuildReport::default();
    let mut thumbs = Vec::new();
    for image in &plan.images {
        let res_path = format!("{root}/{}", image.inner);
        let thumbnail_path = format!("{root}/thumbnails/{}", thumbnail::file_name(&res_path));
        let is_png = image
            .source
            .extension()
            .is_some_and(|e| e.eq_ignore_ascii_case("png"));
        if image.scale < 1.0 {
            // Shrunk images are decoded once and give their own thumbnail.
            if !is_png {
                return Err(PackError::Scale {
                    path: image.source.clone(),
                    reason: "only PNG images can be scaled".to_owned(),
                });
            }
            let failed = |error: thumbnail::ThumbnailError| PackError::Scale {
                path: image.source.clone(),
                reason: error.to_string(),
            };
            let decoded = thumbnail::decode(&image.source).map_err(failed)?;
            let small = thumbnail::scale(&decoded, image.scale).map_err(failed)?;
            let bytes = thumbnail::encode(&small).map_err(failed)?;
            report.images += 1;
            report.bytes += bytes.len() as u64;
            entries.push(Entry {
                path: res_path,
                content: Content::Bytes(bytes),
            });
            if thumbnails {
                thumbs.push(Entry {
                    path: thumbnail_path,
                    content: Content::Bytes(thumbnail::of_image(&small).map_err(failed)?),
                });
            }
            continue;
        }
        entries.push(Entry {
            path: res_path.clone(),
            content: Content::File {
                path: image.source.clone(),
                size: image.size,
            },
        });
        report.images += 1;
        report.bytes += image.size;
        if thumbnails {
            if !is_png {
                report.thumbnail_failures.push((
                    image.source.clone(),
                    "only PNG thumbnails are made".to_owned(),
                ));
                continue;
            }
            match thumbnail::of_png(&image.source) {
                Ok((png, _)) => thumbs.push(Entry {
                    path: thumbnail_path,
                    content: Content::Bytes(png),
                }),
                Err(error) => report
                    .thumbnail_failures
                    .push((image.source.clone(), error.to_string())),
            }
        }
    }
    report.thumbnails = thumbs.len();
    entries.extend(thumbs);
    pck::write_pck(&entries, destination).map_err(|source| PackError::Write {
        path: destination.to_owned(),
        source,
    })?;
    Ok(report)
}

/// A file name for a pack: its name with characters Windows refuses removed.
#[must_use]
pub fn file_name(plan: &PackPlan) -> String {
    let safe: String = plan
        .name
        .chars()
        .filter(|c| !matches!(c, '<' | '>' | ':' | '"' | '/' | '\\' | '|' | '?' | '*'))
        .collect();
    format!("{}.dungeondraft_pack", safe.trim())
}

fn manifest(plan: &PackPlan) -> Vec<u8> {
    let value = json!({
        "name": plan.name,
        "id": plan.id,
        "version": plan.version,
        "author": plan.author,
        "keywords": "",
        "allow_3rd_party_mapping_software_to_read": true,
        "custom_color_overrides": {
            "enabled": false,
            "min_redness": 0.1,
            "min_saturation": 0,
            "red_tolerance": 0.04
        }
    });
    serde_json::to_vec_pretty(&value).unwrap_or_default()
}

/// `{"tags": {tag: [inner paths]}, "sets": {pack name: [tags]}}`, as Dungeondraft writes it.
fn tags_file(plan: &PackPlan) -> Vec<u8> {
    let mut tags: BTreeMap<&str, Vec<&str>> = BTreeMap::new();
    for image in &plan.images {
        for tag in &image.tags {
            tags.entry(tag.as_str()).or_default().push(&image.inner);
        }
    }
    let names: Vec<&str> = tags.keys().copied().collect();
    let value = json!({ "tags": tags, "sets": { plan.name.as_str(): names } });
    serde_json::to_vec_pretty(&value).unwrap_or_default()
}

fn name_of(path: &Path) -> String {
    path.file_name()
        .map(|name| name.to_string_lossy().into_owned())
        .unwrap_or_default()
}

fn read_dir(dir: &Path) -> Result<Vec<PathBuf>, PackError> {
    let mut paths: Vec<PathBuf> = std::fs::read_dir(dir)
        .and_then(|entries| entries.map(|e| e.map(|e| e.path())).collect())
        .map_err(|source| PackError::Read {
            path: dir.to_owned(),
            source,
        })?;
    paths.sort();
    Ok(paths)
}

fn folders(dir: &Path) -> Result<Vec<PathBuf>, PackError> {
    Ok(read_dir(dir)?.into_iter().filter(|p| p.is_dir()).collect())
}

/// Every image below `dir`, with its size and the folders between `dir` and it.
fn images_below(dir: &Path) -> Result<Vec<(PathBuf, u64, Vec<String>)>, PackError> {
    let mut found = Vec::new();
    let mut stack = vec![(dir.to_owned(), Vec::<String>::new())];
    while let Some((current, below)) = stack.pop() {
        for path in read_dir(&current)? {
            if path.is_dir() {
                let mut deeper = below.clone();
                deeper.push(name_of(&path));
                stack.push((path, deeper));
            } else if path
                .extension()
                .and_then(|e| e.to_str())
                .is_some_and(|e| IMAGE_EXTENSIONS.contains(&e.to_ascii_lowercase().as_str()))
            {
                let size = std::fs::metadata(&path)
                    .map_err(|source| PackError::Read {
                        path: path.clone(),
                        source,
                    })?
                    .len();
                found.push((path, size, below.clone()));
            }
        }
    }
    found.sort();
    Ok(found)
}
