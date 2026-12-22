//! Wires the format, render and catalog crates into a [`dd_app::Workspace`],
//! from the options every binary shares.

pub mod adapters;
mod config;
pub mod library;
pub mod sizes;

pub use config::{Config, SOURCE_OPTIONS};
pub use library::{LibraryPack, library_packs};
