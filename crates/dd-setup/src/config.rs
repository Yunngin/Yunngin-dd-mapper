//! Command-line configuration, and the catalog and workspace it describes.

use std::path::{Path, PathBuf};
use std::sync::Arc;

use dd_app::Workspace;
use dd_catalog::{AssetSource, Catalog, SourceError};
use dd_catalog_io::{MapHarvester, PackIndexSource, TomlCatalogSource};
use dd_format::model::MapFile;

use crate::adapters::{DungeondraftFiles, SchematicRenderer};
use crate::library::library_packs;
use crate::sizes::{self, SizeCache};

/// Help for the options choosing where assets and templates come from.
pub const SOURCE_OPTIONS: &str = "  --config <file.toml>   read these options from a file (see forge.example.toml)
  --library <dir>        an asset library: every pack below it, tagged with its genre folder; repeatable
  --output <dir>         the only folder maps may be saved in
  --packs <dir|file>     Dungeondraft packs (.dungeondraft_pack, Dungeondraft.pck) to index; repeatable
  --maps <dir|file>      saved .dungeondraft_map files to harvest asset facts from; repeatable
  --catalog <file>       hand-written asset notes (catalog.toml)
  --template <file>      a map saved by Dungeondraft, the skeleton of new maps";

const PACK_EXTENSIONS: [&str; 2] = ["dungeondraft_pack", "pck"];
const MAP_EXTENSION: &str = "dungeondraft_map";

#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Config {
    /// Library folders, searched at any depth; packs are tagged with their genre folder.
    pub library: Vec<PathBuf>,
    /// The only folder maps may be saved in, when set.
    pub output: Option<PathBuf>,
    pub packs: Vec<PathBuf>,
    pub maps: Vec<PathBuf>,
    pub catalog: Option<PathBuf>,
    pub template: Option<PathBuf>,
}

impl Config {
    /// A configuration made of source options only.
    ///
    /// # Errors
    /// Fails on an unknown option or an option without its value.
    pub fn from_args(args: impl IntoIterator<Item = String>) -> anyhow::Result<Self> {
        let mut config = Self::default();
        let mut args = args.into_iter();
        while let Some(option) = args.next() {
            if !config.take(&option, &mut args)? {
                anyhow::bail!(
                    "unknown option {option}; the options are:
{SOURCE_OPTIONS}"
                );
            }
        }
        Ok(config)
    }

    /// Reads `option` and its value from `rest` when it is a source option;
    /// tells whether it was one.
    ///
    /// # Errors
    /// Fails when the option has no value.
    pub fn take(
        &mut self,
        option: &str,
        rest: &mut impl Iterator<Item = String>,
    ) -> anyhow::Result<bool> {
        let mut value = || {
            rest.next()
                .map(PathBuf::from)
                .ok_or_else(|| anyhow::anyhow!("{option} needs a value"))
        };
        match option {
            "--config" => self.merge_file(&value()?)?,
            "--library" => self.library.push(value()?),
            "--output" => self.output = Some(value()?),
            "--packs" => self.packs.push(value()?),
            "--maps" => self.maps.push(value()?),
            "--catalog" => self.catalog = Some(value()?),
            "--template" => self.template = Some(value()?),
            _ => return Ok(false),
        }
        Ok(true)
    }

    /// Adds the options of a TOML file: `library`, `packs`, `maps` (lists of folders),
    /// `catalog`, `template` and `output`. Relative paths start at the file's folder.
    ///
    /// # Errors
    /// Fails when the file cannot be read or has unknown keys.
    pub fn merge_file(&mut self, file: &Path) -> anyhow::Result<()> {
        #[derive(serde::Deserialize)]
        #[serde(deny_unknown_fields)]
        struct FileConfig {
            #[serde(default)]
            library: Vec<PathBuf>,
            #[serde(default)]
            packs: Vec<PathBuf>,
            #[serde(default)]
            maps: Vec<PathBuf>,
            catalog: Option<PathBuf>,
            template: Option<PathBuf>,
            output: Option<PathBuf>,
        }
        let text = std::fs::read_to_string(file)
            .map_err(|error| anyhow::anyhow!("cannot read {}: {error}", file.display()))?;
        let parsed: FileConfig = toml::from_str(&text)
            .map_err(|error| anyhow::anyhow!("{}: {error}", file.display()))?;
        let base = file.parent().unwrap_or_else(|| Path::new("."));
        let at = |path: PathBuf| {
            if path.is_absolute() {
                path
            } else {
                base.join(path)
            }
        };
        self.library.extend(parsed.library.into_iter().map(at));
        self.packs.extend(parsed.packs.into_iter().map(at));
        self.maps.extend(parsed.maps.into_iter().map(at));
        if let Some(catalog) = parsed.catalog {
            self.catalog = Some(at(catalog));
        }
        if let Some(template) = parsed.template {
            self.template = Some(at(template));
        }
        if let Some(output) = parsed.output {
            self.output = Some(at(output));
        }
        Ok(())
    }

    /// The catalog of every configured source: library and packs, then maps, then notes.
    ///
    /// # Errors
    /// Fails when a source cannot be read.
    pub fn build_catalog(&self) -> Result<Catalog, SourceError> {
        let packs: Vec<PackIndexSource> = files_with_extensions(&self.packs, &PACK_EXTENSIONS)?
            .into_iter()
            .map(PackIndexSource::new)
            .collect();
        let mut library = Vec::new();
        let sizes = self
            .output
            .as_ref()
            .map(|output| Arc::new(SizeCache::load(output.join(sizes::FILE_NAME))));
        for root in &self.library {
            for pack in library_packs(root)? {
                library.push(match &sizes {
                    Some(sizes) => pack.remembering(Arc::clone(sizes)),
                    None => pack,
                });
            }
        }
        let harvester = MapHarvester::new(files_with_extensions(&self.maps, &[MAP_EXTENSION])?);
        let notes = self.catalog.as_ref().map(TomlCatalogSource::new);
        let mut sources: Vec<&dyn AssetSource> = library
            .iter()
            .map(|pack| pack as &dyn AssetSource)
            .collect();
        sources.extend(packs.iter().map(|pack| pack as &dyn AssetSource));
        sources.push(&harvester);
        if let Some(notes) = &notes {
            sources.push(notes);
        }
        let catalog = Catalog::from_sources(&sources)?;
        if let Some(sizes) = &sizes
            && !library.is_empty()
            && let Err(error) = sizes.save()
        {
            eprintln!("cannot remember the image sizes: {error}");
        }
        // Stdout may carry a protocol: warnings go to stderr.
        for pack in &library {
            if let Some(reason) = pack.skipped() {
                eprintln!("skipped {}: {reason}", pack.file().display());
            }
        }
        Ok(catalog)
    }

    /// # Errors
    /// Fails when the catalog or the template cannot be read.
    pub fn build_workspace(&self) -> anyhow::Result<Workspace> {
        let files = match &self.template {
            Some(path) => DungeondraftFiles::new(MapFile::parse(&std::fs::read_to_string(path)?)?),
            None => DungeondraftFiles::with_default_template()?,
        };
        Ok(Workspace::new(
            self.build_catalog()?,
            Box::new(files),
            Box::new(SchematicRenderer),
        ))
    }
}

/// The given files, plus the files of the given directories with one of `extensions`.
fn files_with_extensions(
    paths: &[PathBuf],
    extensions: &[&str],
) -> Result<Vec<PathBuf>, SourceError> {
    let mut files = Vec::new();
    for path in paths {
        if path.is_dir() {
            files.extend(directory_files(path, extensions)?);
        } else {
            files.push(path.clone());
        }
    }
    Ok(files)
}

fn directory_files(directory: &Path, extensions: &[&str]) -> Result<Vec<PathBuf>, SourceError> {
    let failure = |error: std::io::Error| SourceError {
        source_name: directory.display().to_string(),
        reason: error.to_string(),
    };
    let mut files = Vec::new();
    for entry in std::fs::read_dir(directory).map_err(failure)? {
        let path = entry.map_err(failure)?.path();
        let wanted = path
            .extension()
            .and_then(|extension| extension.to_str())
            .is_some_and(|extension| extensions.contains(&extension));
        if wanted {
            files.push(path);
        }
    }
    files.sort();
    Ok(files)
}

#[cfg(test)]
mod tests {
    use std::path::{Path, PathBuf};

    use super::Config;

    fn args(text: &str) -> impl Iterator<Item = String> {
        text.split_whitespace().map(str::to_owned)
    }

    #[test]
    fn reads_repeatable_and_single_options() {
        let config = Config::from_args(args(
            "--packs a --packs b.pck --maps m --catalog c.toml --template t.dungeondraft_map",
        ))
        .unwrap();
        assert_eq!(
            config,
            Config {
                library: vec![],
                output: None,
                packs: vec![PathBuf::from("a"), PathBuf::from("b.pck")],
                maps: vec![PathBuf::from("m")],
                catalog: Some(PathBuf::from("c.toml")),
                template: Some(PathBuf::from("t.dungeondraft_map")),
            }
        );
        assert_eq!(Config::from_args(args("")).unwrap(), Config::default());
    }

    #[test]
    fn rejects_unknown_options_and_missing_values() {
        let unknown = Config::from_args(args("--pack a")).unwrap_err().to_string();
        assert!(
            unknown.contains("unknown option --pack;") && unknown.contains("--packs <dir|file>"),
            "{unknown}"
        );
        let missing = Config::from_args(args("--maps")).unwrap_err().to_string();
        assert!(missing.contains("--maps needs a value"), "{missing}");
    }

    #[test]
    fn leaves_other_options_to_the_caller() {
        let mut config = Config::default();
        let mut rest = args("out.png --scale 8");
        assert!(config.take("--maps", &mut rest).unwrap());
        assert!(!config.take("--scale", &mut rest).unwrap());
        assert_eq!(config.maps, [PathBuf::from("out.png")]);
        assert_eq!(rest.collect::<Vec<_>>(), ["--scale", "8"]);
    }

    #[test]
    fn harvests_every_map_of_a_directory() {
        let fixtures = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../fixtures");
        let config = Config {
            maps: vec![fixtures],
            ..Config::default()
        };
        let catalog = config.build_catalog().unwrap();
        let door = catalog
            .get("res://packs/LOREGD01/textures/portals/Door_Underhive_Industrial.webp")
            .unwrap();
        assert_eq!(door.metrics.portal_radius, Some(154.0));
    }

    #[test]
    fn reads_a_config_file_relative_to_itself() {
        let dir = std::env::temp_dir().join(format!("dd-setup-config-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let file = dir.join("forge.toml");
        // An absolute path on this system (Windows needs a drive letter, Unix a leading /).
        let absolute = std::env::temp_dir().join("elsewhere").join("catalog.toml");
        let text = format!(
            "library = [\"assets\"]\noutput = \"maps\"\ncatalog = {:?}\n",
            absolute.display().to_string()
        );
        std::fs::write(&file, text).unwrap();
        let config = Config::from_args(args(&format!("--config {}", file.display()))).unwrap();
        assert_eq!(config.library, [dir.join("assets")]);
        assert_eq!(config.output, Some(dir.join("maps")));
        assert_eq!(config.catalog, Some(absolute));
        std::fs::write(&file, "packz = []\n").unwrap();
        assert!(Config::from_args(args(&format!("--config {}", file.display()))).is_err());
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn builds_a_workspace_with_the_default_template() {
        let workspace = Config::default().build_workspace().unwrap();
        assert!(workspace.catalog().is_empty());
    }
}
