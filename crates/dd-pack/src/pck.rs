//! Writes a Godot 3 PCK archive the way Dungeondraft's own pack tool does.
//!
//! Layout, all little-endian: `GDPC`, format 1, engine version 3.2.1, 16 reserved u32,
//! file count, then per file its path length, path, offset, size and a zeroed MD5; then
//! the file contents back to back. Measured on packs made by Dungeondraft: paths are not
//! padded, data is not aligned, and the MD5 field is left at zero.

use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::path::{Path, PathBuf};

const MAGIC: &[u8; 4] = b"GDPC";
const FORMAT: u32 = 1;
const ENGINE: [u32; 3] = [3, 2, 1];
const RESERVED: usize = 16;

/// Where an entry's bytes come from.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Content {
    Bytes(Vec<u8>),
    /// Copied from a file when the archive is written, so big images are never held in memory.
    File {
        path: PathBuf,
        size: u64,
    },
}

impl Content {
    fn size(&self) -> u64 {
        match self {
            Self::Bytes(bytes) => bytes.len() as u64,
            Self::File { size, .. } => *size,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Entry {
    /// Full Godot path, such as `res://packs/AbCd1234/pack.json`.
    pub path: String,
    pub content: Content,
}

/// Writes `entries` as a PCK archive at `destination`, through a temporary file that only
/// replaces the destination once complete.
///
/// # Errors
/// Fails when a source file cannot be read or changed size, or the archive cannot be written.
pub fn write_pck(entries: &[Entry], destination: &Path) -> io::Result<()> {
    let header = 4 + 4 * (1 + ENGINE.len() + RESERVED) as u64 + 4;
    let index: u64 = entries
        .iter()
        .map(|entry| 4 + entry.path.len() as u64 + 8 + 8 + 16)
        .sum();
    let temporary = destination.with_extension("dungeondraft_pack.part");
    let file = File::create(&temporary)?;
    let mut out = BufWriter::with_capacity(1 << 20, file);

    out.write_all(MAGIC)?;
    out.write_all(&FORMAT.to_le_bytes())?;
    for part in ENGINE {
        out.write_all(&part.to_le_bytes())?;
    }
    out.write_all(&[0_u8; RESERVED * 4])?;
    let count = u32::try_from(entries.len())
        .map_err(|_| io::Error::other("too many files for one pack"))?;
    out.write_all(&count.to_le_bytes())?;

    let mut offset = header + index;
    for entry in entries {
        let length =
            u32::try_from(entry.path.len()).map_err(|_| io::Error::other("path too long"))?;
        out.write_all(&length.to_le_bytes())?;
        out.write_all(entry.path.as_bytes())?;
        out.write_all(&offset.to_le_bytes())?;
        out.write_all(&entry.content.size().to_le_bytes())?;
        out.write_all(&[0_u8; 16])?;
        offset += entry.content.size();
    }

    for entry in entries {
        match &entry.content {
            Content::Bytes(bytes) => out.write_all(bytes)?,
            Content::File { path, size } => {
                let copied = io::copy(&mut File::open(path)?, &mut out)?;
                if copied != *size {
                    return Err(io::Error::other(format!(
                        "{} changed size while packing",
                        path.display()
                    )));
                }
            }
        }
    }
    out.flush()?;
    drop(out);
    std::fs::rename(&temporary, destination)
}
