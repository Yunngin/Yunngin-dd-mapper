//! `dd-pack`: builds Dungeondraft asset packs from folders of images.

use std::path::PathBuf;
use std::process::ExitCode;

use anyhow::{Context as _, bail};
use dd_pack::{BuildReport, PackPlan, Scales, build, file_name, plan_folder, plan_library};

const USAGE: &str = "\
usage:
  dd-pack library <library folder> --out <packs folder> [options]
      one pack per genre and set of a library sorted Genre\\Category\\Set\\image,
      tagged with the genre, category, set and Shadowed/Shadowless
  dd-pack folder <folder> --name <pack name> --out <file.dungeondraft_pack> [--tag <tag>]... [options]
      one pack with every image below a folder, tagged with its sub-folder names

options:
  --author <name>       pack author (default: Unknown)
  --prefix <text>       text before each library pack name (default: none)
  --only <text>         library: build only packs whose name contains this (repeatable)
  --scales <file.toml>  library: shrink each set's images by its factor (see scales.example.toml)
  --scale <factor>      folder: shrink every image by this factor (0 < factor <= 1)
  --dry-run             list what would be built, write nothing
  --no-thumbnails       skip the 64 x 64 browser thumbnails (faster; Dungeondraft shows blanks)
  --force               replace packs that already exist";

struct Options {
    command: String,
    input: PathBuf,
    out: PathBuf,
    name: Option<String>,
    author: String,
    prefix: String,
    only: Vec<String>,
    tags: Vec<String>,
    scales: Option<PathBuf>,
    scale: f64,
    dry_run: bool,
    thumbnails: bool,
    force: bool,
}

fn parse(args: &[String]) -> anyhow::Result<Options> {
    let mut iter = args.iter();
    let command = iter.next().context(USAGE)?.clone();
    if command == "help" || command == "--help" {
        bail!("{USAGE}");
    }
    let mut options = Options {
        command,
        input: PathBuf::new(),
        out: PathBuf::new(),
        name: None,
        author: "Unknown".to_owned(),
        prefix: String::new(),
        only: Vec::new(),
        tags: Vec::new(),
        scales: None,
        scale: 1.0,
        dry_run: false,
        thumbnails: true,
        force: false,
    };
    let mut input = None;
    let mut out = None;
    while let Some(arg) = iter.next() {
        let mut value = |flag: &str| {
            iter.next()
                .cloned()
                .with_context(|| format!("{flag} needs a value"))
        };
        match arg.as_str() {
            "--out" => out = Some(PathBuf::from(value("--out")?)),
            "--name" => options.name = Some(value("--name")?),
            "--author" => options.author = value("--author")?,
            "--prefix" => options.prefix = value("--prefix")?,
            "--only" => options.only.push(value("--only")?),
            "--tag" => options.tags.push(value("--tag")?),
            "--scales" => options.scales = Some(PathBuf::from(value("--scales")?)),
            "--scale" => {
                options.scale = value("--scale")?
                    .parse()
                    .context("--scale needs a number such as 0.25")?;
                if !(options.scale > 0.0 && options.scale <= 1.0) {
                    bail!("--scale must be above 0 and at most 1");
                }
            }
            "--dry-run" => options.dry_run = true,
            "--no-thumbnails" => options.thumbnails = false,
            "--force" => options.force = true,
            other if other.starts_with("--") => bail!("unknown option {other}\n\n{USAGE}"),
            other if input.is_none() => input = Some(PathBuf::from(other)),
            other => bail!("unexpected argument {other}\n\n{USAGE}"),
        }
    }
    options.input = input.context(USAGE)?;
    options.out = out.with_context(|| format!("--out is required\n\n{USAGE}"))?;
    Ok(options)
}

fn run(options: &Options) -> anyhow::Result<()> {
    let plans: Vec<(PackPlan, PathBuf)> = match options.command.as_str() {
        "library" => {
            let scales = match &options.scales {
                Some(path) => Scales::read(path)?,
                None => Scales::default(),
            };
            let plans = plan_library(&options.input, &options.author, &options.prefix, &scales)?;
            plans
                .into_iter()
                .filter(|plan| {
                    options.only.is_empty() || options.only.iter().any(|o| plan.name.contains(o))
                })
                .map(|plan| {
                    let path = options.out.join(file_name(&plan));
                    (plan, path)
                })
                .collect()
        }
        "folder" => {
            let name = options.name.clone().context("folder needs --name")?;
            let plan = plan_folder(
                &options.input,
                &name,
                &options.author,
                &options.tags,
                options.scale,
            )?;
            vec![(plan, options.out.clone())]
        }
        other => bail!("unknown command {other}\n\n{USAGE}"),
    };
    if plans.is_empty() {
        bail!("nothing to build");
    }
    let total_bytes: u64 = plans
        .iter()
        .map(|(p, _)| p.images.iter().map(|i| i.size).sum::<u64>())
        .sum();
    println!(
        "{} pack(s), {} images, {:.1} GB",
        plans.len(),
        plans.iter().map(|(p, _)| p.images.len()).sum::<usize>(),
        gigabytes(total_bytes)
    );
    if options.dry_run {
        for (plan, path) in &plans {
            let scale = plan.images.first().map_or(1.0, |image| image.scale);
            println!(
                "  {} [{}] {} images, scale {scale} -> {}",
                plan.name,
                plan.id,
                plan.images.len(),
                path.display()
            );
        }
        return Ok(());
    }
    if options.command == "library" {
        std::fs::create_dir_all(&options.out)
            .with_context(|| format!("cannot create {}", options.out.display()))?;
    }
    let mut failures = 0;
    for (index, (plan, path)) in plans.iter().enumerate() {
        print!("[{}/{}] {} ... ", index + 1, plans.len(), plan.name);
        match build(plan, path, options.thumbnails, options.force) {
            Ok(report) => print_report(&report),
            Err(error) => {
                failures += 1;
                println!("FAILED: {error}");
            }
        }
    }
    if failures > 0 {
        bail!("{failures} pack(s) failed");
    }
    Ok(())
}

fn print_report(report: &BuildReport) {
    println!(
        "{} images, {} thumbnails, {:.2} GB",
        report.images,
        report.thumbnails,
        gigabytes(report.bytes)
    );
    for (path, reason) in report.thumbnail_failures.iter().take(5) {
        println!("    no thumbnail for {}: {reason}", path.display());
    }
    if report.thumbnail_failures.len() > 5 {
        println!("    ... and {} more", report.thumbnail_failures.len() - 5);
    }
}

/// Bytes as gigabytes, for display only.
#[allow(clippy::cast_precision_loss, reason = "a rounded size for display")]
fn gigabytes(bytes: u64) -> f64 {
    bytes as f64 / 1e9
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match parse(&args).and_then(|options| run(&options)) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("{error:#}");
            ExitCode::FAILURE
        }
    }
}
