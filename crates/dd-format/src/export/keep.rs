//! Keeps what an edited map already held, exactly as Dungeondraft wrote it.
//!
//! The domain knows only part of each record: not the layer, mirroring, scale
//! or shadow of a prop, for example. When a map is opened, changed and saved,
//! records still standing for the same thing are kept whole, records the
//! domain could not read are left alone, and only new ones are built afresh.

use std::collections::HashMap;

use dd_domain::{CellPoint, GridSize, Partition, Polygon};

use crate::Preserved;
use crate::godot::{PoolVector2Array, Vector2};
use crate::import::grid_points;
use crate::model::{Level, Light, NodeId, Object, Path, Pattern, Portal, Shapes, Tiles, Wall};

/// How far apart, in pixels, two positions may be and still be the same:
/// Dungeondraft writes six significant digits.
const SAME_PLACE_PX: f64 = 0.5;
const SAME_DOOR_PX: f64 = 4.0;
const SAME_NUMBER: f64 = 1e-3;
const ROOM_WALL_TYPE: i32 = 0;

/// What to do with an original record nothing in the map stands for anymore.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Unmatched {
    /// It was removed.
    Drop,
    /// It could not be read, or the map cannot remove it.
    Keep,
}

/// The originals still in the map, in their order, then the new records.
pub fn keep<T: Clone>(
    built: Vec<T>,
    originals: &[Preserved<T>],
    same: impl Fn(&T, &T) -> bool,
    unmatched: Unmatched,
) -> Vec<Preserved<T>> {
    let mut found = vec![unmatched == Unmatched::Keep; originals.len()];
    let mut taken = vec![false; originals.len()];
    let mut fresh = Vec::new();
    // Records come back in the order they were read, so look from the last match on.
    let mut from = 0;
    for record in built {
        let order = (from..originals.len()).chain(0..from);
        let matching = order
            .into_iter()
            .find(|&index| !taken[index] && same(&originals[index], &record));
        if let Some(index) = matching {
            taken[index] = true;
            found[index] = true;
            from = index + 1;
        } else {
            fresh.push(Preserved::new(record));
        }
    }
    originals
        .iter()
        .zip(found)
        .filter(|(_, found)| *found)
        .map(|(original, _)| original.clone())
        .chain(fresh)
        .collect()
}

fn close(first: Vector2, second: Vector2) -> bool {
    (first.x - second.x).abs() < SAME_PLACE_PX && (first.y - second.y).abs() < SAME_PLACE_PX
}

fn equal(first: f64, second: f64) -> bool {
    (first - second).abs() < SAME_NUMBER
}

fn same_points(first: &[Vector2], second: &[Vector2]) -> bool {
    first.len() == second.len() && first.iter().zip(second).all(|(a, b)| close(*a, *b))
}

/// Points moved by `offset`, without the repeats Dungeondraft adds.
fn placed(points: &PoolVector2Array, offset: Vector2) -> Vec<Vector2> {
    let mut placed: Vec<Vector2> = points
        .0
        .iter()
        .map(|point| Vector2::new(point.x + offset.x, point.y + offset.y))
        .collect();
    placed.dedup();
    placed
}

pub fn same_object(original: &Object, built: &Object) -> bool {
    let (across, down) = (original.scale.x.abs(), original.scale.y.abs());
    let resized = equal(across, down) && !equal(across, built.scale.x);
    let turn = (original.rotation - built.rotation).rem_euclid(std::f64::consts::TAU);
    !resized
        && original.texture == built.texture
        && original.custom_color == built.custom_color
        && close(original.position, built.position)
        && (turn < SAME_NUMBER || std::f64::consts::TAU - turn < SAME_NUMBER)
}

pub fn same_light(original: &Light, built: &Light) -> bool {
    original.texture == built.texture
        && original.color == built.color
        && close(original.position, built.position)
        && equal(original.range, built.range)
        && equal(original.intensity, built.intensity)
}

pub fn same_pattern(original: &Pattern, built: &Pattern) -> bool {
    original.texture == built.texture
        && original.color == built.color
        && original.outline == built.outline
        && same_points(
            &placed(&original.points, original.position),
            &placed(&built.points, built.position),
        )
}

pub fn same_path(original: &Path, built: &Path) -> bool {
    original.texture == built.texture
        && original.closed_loop == built.closed_loop
        && equal(original.width, built.width)
        && same_points(
            &placed(&original.edit_points, original.position),
            &placed(&built.edit_points, built.position),
        )
}

/// Cells without a floor may still hold the color of the one they had.
pub fn keep_bare_colors(built: &mut Tiles, original: &Tiles) {
    if built.cells.0.len() != original.cells.0.len() {
        return;
    }
    let colors = built.colors.iter_mut().zip(&original.colors);
    for ((cell, before), (color, original)) in
        built.cells.0.iter().zip(&original.cells.0).zip(colors)
    {
        if *cell < 0 && *before < 0 {
            *color = *original;
        }
    }
}

/// The walls of an edited map, with the floor shapes and wall list that go with them.
pub struct KeptWalls {
    pub walls: Vec<Preserved<Wall>>,
    pub shapes: Shapes,
}

/// Keeps the original walls still standing, with their doors, and hangs the
/// new doors on them.
pub fn keep_walls(
    built: Vec<Wall>,
    built_shapes: &Shapes,
    originals: &[Preserved<Wall>],
    original_shapes: &Shapes,
    grid: GridSize,
) -> KeptWalls {
    let doors: Vec<&Preserved<Portal>> = originals
        .iter()
        .flat_map(|wall| wall.portals.iter())
        .collect();
    let traces: Vec<Option<Trace>> = originals.iter().map(|wall| trace(wall)).collect();
    let mut kept: Vec<Option<Preserved<Wall>>> = originals
        .iter()
        .zip(&traces)
        .map(|(wall, trace)| (!was_read(trace.as_ref(), grid)).then(|| wall.clone()))
        .collect();
    let mut taken = vec![false; originals.len()];
    let mut fresh = Vec::new();
    for mut wall in built {
        let shape = trace(&wall);
        let matching = (0..originals.len()).find(|&index| {
            !taken[index]
                && originals[index].texture == wall.texture
                && originals[index].color == wall.color
                && traces[index].is_some()
                && traces[index] == shape
        });
        if let Some(index) = matching {
            taken[index] = true;
            let mut original = originals[index].clone();
            for door in std::mem::take(&mut wall.portals) {
                if !original.portals.iter().any(|old| same_door(old, &door)) {
                    let door = rehang(door, &original);
                    original.portals.push(door);
                }
            }
            kept[index] = Some(original);
        } else {
            for door in &mut wall.portals {
                if let Some(old) = doors.iter().find(|old| same_door(old, door)) {
                    *door = restyle(door, old);
                }
            }
            fresh.push(Preserved::new(wall));
        }
    }
    let walls: Vec<Preserved<Wall>> = kept.into_iter().flatten().chain(fresh).collect();
    let listed = |id: &NodeId| walls.iter().any(|wall| wall.node_id == *id);
    let mut wall_ids: Vec<NodeId> = original_shapes
        .walls
        .iter()
        .copied()
        .filter(listed)
        .collect();
    for id in built_shapes.walls.iter().copied().filter(listed) {
        if !wall_ids.contains(&id) {
            wall_ids.push(id);
        }
    }
    let shapes = Shapes {
        polygons: keep_outlines(built_shapes, original_shapes),
        walls: wall_ids,
    };
    KeptWalls { walls, shapes }
}

/// Floor outlines as they were drawn, even off the grid, when still the same.
fn keep_outlines(built: &Shapes, originals: &Shapes) -> Vec<PoolVector2Array> {
    let known: Vec<Option<Vec<CellPoint>>> = originals.polygons.iter().map(ring).collect();
    let mut standing = vec![false; known.len()];
    let mut fresh = Vec::new();
    for outline in &built.polygons {
        let shape = ring(outline);
        match (0..known.len())
            .find(|&at| !standing[at] && known[at].is_some() && known[at] == shape)
        {
            Some(at) => standing[at] = true,
            None => fresh.push(outline.clone()),
        }
    }
    let kept = originals.polygons.iter().zip(standing);
    kept.filter(|(_, standing)| *standing)
        .map(|(outline, _)| outline.clone())
        .chain(fresh)
        .collect()
}

/// The corners of a closed outline, clockwise from the leftmost: Dungeondraft
/// may start a floor and its walls from different corners.
fn ring(points: &PoolVector2Array) -> Option<Vec<CellPoint>> {
    let polygon = Polygon::new(grid_points(points).0).ok()?;
    let mut corners = polygon.vertices().to_vec();
    let first = (0..corners.len()).min_by_key(|&at| (corners[at].x, corners[at].y))?;
    corners.rotate_left(first);
    Some(corners)
}

/// A wall as the import reads it.
#[derive(PartialEq)]
enum Trace {
    Room(Vec<CellPoint>),
    Free(Partition),
}

fn trace(wall: &Wall) -> Option<Trace> {
    if wall.wall_type == ROOM_WALL_TYPE {
        return if wall.closed_loop {
            ring(&wall.points).map(Trace::Room)
        } else {
            None
        };
    }
    let (mut points, _) = grid_points(&wall.points);
    if wall.closed_loop {
        points.extend(points.first().copied());
    }
    let texture = dd_domain::AssetPath::new(wall.texture.clone()).ok()?;
    Partition::new(points, texture).ok().map(Trace::Free)
}

/// Whether the import turned the wall into a room. A room no longer there was
/// merged into another; any other wall missing from the map was never read.
fn was_read(trace: Option<&Trace>, grid: GridSize) -> bool {
    let Some(Trace::Room(corners)) = trace else {
        return false;
    };
    corners.iter().all(|vertex| {
        let inside = |at: i32, side: u32| u32::try_from(at).is_ok_and(|at| at <= side);
        inside(vertex.x, grid.width()) && inside(vertex.y, grid.height())
    })
}

/// A door is read onto the nearest wall, so it may have moved a little farther
/// than other things.
fn same_door(original: &Portal, built: &Portal) -> bool {
    let apart =
        (original.position.x - built.position.x).hypot(original.position.y - built.position.y);
    original.texture == built.texture && apart < SAME_DOOR_PX
}

/// `door`, with the size and settings `original` had.
fn restyle(door: &Preserved<Portal>, original: &Preserved<Portal>) -> Preserved<Portal> {
    let mut styled = original.clone();
    styled.position = door.position;
    styled.rotation = door.rotation;
    styled.direction = door.direction;
    styled.point_index = door.point_index;
    styled.wall_id = door.wall_id;
    styled.wall_distance = door.wall_distance;
    styled
}

/// `door` on the nearest stretch of `wall`, whose points may be listed in
/// another order than in the map.
fn rehang(mut door: Preserved<Portal>, wall: &Wall) -> Preserved<Portal> {
    let points = &wall.points.0;
    let segments = if wall.closed_loop {
        points.len()
    } else {
        points.len().saturating_sub(1)
    };
    let mut nearest = f64::INFINITY;
    let at = door.position;
    for index in 0..segments {
        let (start, end) = (points[index], points[(index + 1) % points.len()]);
        let (dx, dy) = (end.x - start.x, end.y - start.y);
        let length = dx.hypot(dy);
        if length <= 0.0 {
            continue;
        }
        let t = ((at.x - start.x) * dx + (at.y - start.y) * dy) / (length * length);
        let t = t.clamp(0.0, 1.0);
        let on_wall = Vector2::new(start.x + dx * t, start.y + dy * t);
        let distance = (on_wall.x - at.x).hypot(on_wall.y - at.y);
        if distance + 1e-6 < nearest {
            nearest = distance;
            let point_index = u32::try_from(index).unwrap_or_default();
            door.position = on_wall;
            door.rotation = dy.atan2(dx);
            door.direction = Vector2::new(dx / length, dy / length);
            door.point_index = point_index;
            door.wall_distance = f64::from(point_index) + t;
        }
    }
    door.wall_id = wall.node_id;
    door
}

/// Numbers the new records of a level, whose ids start at `first`, without the
/// gaps left by the records that were kept. Returns the next free id.
pub fn renumber(level: &mut Level, first: NodeId) -> NodeId {
    let mut numbers: HashMap<u32, u32> = HashMap::new();
    let mut next = first.0;
    let mut settle = |id: &mut NodeId| {
        if id.0 >= first.0 {
            id.0 = *numbers.entry(id.0).or_insert_with(|| {
                let number = next;
                next += 1;
                number
            });
        }
    };
    for wall in &mut level.walls {
        settle(&mut wall.node_id);
    }
    for wall in &mut level.walls {
        for door in &mut wall.portals {
            settle(&mut door.wall_id);
            settle(&mut door.node_id);
        }
    }
    level.shapes.walls.iter_mut().for_each(&mut settle);
    for object in &mut level.objects {
        settle(&mut object.node_id);
    }
    for light in &mut level.lights {
        settle(&mut light.node_id);
    }
    for pattern in &mut level.patterns {
        settle(&mut pattern.node_id);
    }
    for path in &mut level.paths {
        settle(&mut path.node_id);
    }
    NodeId(next)
}
