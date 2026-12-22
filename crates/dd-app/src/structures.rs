//! Structure shapes: walls laid out to make cover by design.
//!
//! A room with a couch in the middle and two L-shaped walls inside it already gives
//! cover; no asset needs a "cover" value for that. These shapes turn such ideas into
//! free-standing wall polylines (the same walls as `wall_add`): an L, a U, a straight
//! or bent wall with gaps, a room inside a room with openings, and a broken barricade line.
//!
//! Every shape is a path along grid vertices, walked one cell edge at a time; gaps remove
//! edges, and what is left is joined back into as few polylines as possible.

use serde::Deserialize;
use thiserror::Error;

/// A grid vertex, in cells.
pub type Vertex = (i32, i32);

/// A side of a rectangle; `north`, `east`, `south` and `west` are accepted too.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Side {
    #[serde(alias = "north")]
    Top,
    #[serde(alias = "east")]
    Right,
    #[serde(alias = "south")]
    Bottom,
    #[serde(alias = "west")]
    Left,
}

/// An opening in a wall path: `width` cells, starting `at` cells from the path's start.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
pub struct Gap {
    pub at: i32,
    pub width: i32,
}

/// An opening in one side of a rectangle, `offset` cells from that side's left
/// (top and bottom sides) or top (left and right sides) end.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
pub struct Opening {
    pub side: Side,
    #[serde(default)]
    pub offset: i32,
    #[serde(default = "one")]
    pub width: i32,
}

fn one() -> i32 {
    1
}

/// A structure, laid out on grid vertices.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum StructureShape {
    /// Two arms meeting at `corner`; negative lengths point left or up.
    LWall {
        corner: Vertex,
        x_arm: i32,
        y_arm: i32,
    },
    /// Three sides of the rectangle at `origin`, `width` x `height`; `open` is left out.
    UWall {
        origin: Vertex,
        width: i32,
        height: i32,
        open: Side,
    },
    /// Any axis-aligned polyline, with optional gaps measured along it.
    Wall {
        points: Vec<Vertex>,
        #[serde(default)]
        gaps: Vec<Gap>,
    },
    /// A closed rectangle of walls with openings: a room inside a room.
    InnerRoom {
        origin: Vertex,
        width: i32,
        height: i32,
        #[serde(default)]
        openings: Vec<Opening>,
    },
    /// A straight line of short wall pieces, `segment` long with `gap` between them.
    BrokenLine {
        from: Vertex,
        to: Vertex,
        segment: i32,
        gap: i32,
    },
}

#[derive(Debug, Clone, Error, PartialEq, Eq)]
pub enum StructureError {
    #[error("walls follow grid lines: ({0}, {1}) to ({2}, {3}) is not horizontal or vertical")]
    NotAxisAligned(i32, i32, i32, i32),
    #[error("{0} must be at least 1 cell")]
    TooSmall(&'static str),
    #[error("a wall needs at least two points")]
    TooFewPoints,
    #[error("the gaps leave no wall at all")]
    NothingLeft,
}

/// A structure to build with one wall texture.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct StructureRequest {
    pub shape: StructureShape,
    /// Asset path of the wall texture.
    pub wall: String,
    /// `RRGGBB` or `AARRGGBB`; the wall's own default color when unset.
    pub color: Option<String>,
}

impl StructureShape {
    /// The wall polylines of this shape, each with at least two vertices.
    ///
    /// # Errors
    /// Fails on sizes under one cell, diagonal segments, or gaps that remove every wall.
    pub fn polylines(&self) -> Result<Vec<Vec<Vertex>>, StructureError> {
        match self {
            Self::LWall {
                corner: (x, y),
                x_arm,
                y_arm,
            } => {
                if *x_arm == 0 || *y_arm == 0 {
                    return Err(StructureError::TooSmall("each arm of an L"));
                }
                cut(&[(x + x_arm, *y), (*x, *y), (*x, y + y_arm)], false, &[])
            }
            Self::UWall {
                origin,
                width,
                height,
                open,
            } => {
                let corners = rectangle(*origin, *width, *height)?;
                // Start the path just after the open side, so it is the one left out.
                let start = match open {
                    Side::Top => 1,
                    Side::Right => 2,
                    Side::Bottom => 3,
                    Side::Left => 0,
                };
                let path: Vec<Vertex> = (0..4).map(|i| corners[(start + i) % 4]).collect();
                cut(&path, false, &[])
            }
            Self::Wall { points, gaps } => cut(points, false, gaps),
            Self::InnerRoom {
                origin,
                width,
                height,
                openings,
            } => {
                let corners = rectangle(*origin, *width, *height)?;
                let gaps: Vec<Gap> = openings
                    .iter()
                    .map(|opening| perimeter_gap(*opening, *width, *height))
                    .collect();
                cut(&corners, true, &gaps)
            }
            Self::BrokenLine {
                from,
                to,
                segment,
                gap,
            } => {
                if *segment < 1 {
                    return Err(StructureError::TooSmall("segment"));
                }
                if *gap < 1 {
                    return Err(StructureError::TooSmall("gap"));
                }
                let length = (to.0 - from.0).abs() + (to.1 - from.1).abs();
                let mut gaps = Vec::new();
                let mut at = *segment;
                while at < length {
                    gaps.push(Gap { at, width: *gap });
                    at += segment + gap;
                }
                cut(&[*from, *to], false, &gaps)
            }
        }
    }
}

/// Corners of a rectangle, clockwise from the top-left.
fn rectangle(origin: Vertex, width: i32, height: i32) -> Result<[Vertex; 4], StructureError> {
    if width < 1 {
        return Err(StructureError::TooSmall("width"));
    }
    if height < 1 {
        return Err(StructureError::TooSmall("height"));
    }
    let (x, y) = origin;
    Ok([
        (x, y),
        (x + width, y),
        (x + width, y + height),
        (x, y + height),
    ])
}

/// An opening on a side, as a gap along the clockwise perimeter from the top-left corner.
fn perimeter_gap(opening: Opening, width: i32, height: i32) -> Gap {
    let Opening {
        side,
        offset,
        width: w,
    } = opening;
    let at = match side {
        Side::Top => offset,
        Side::Right => width + offset,
        // Bottom and left run backwards when walking clockwise.
        Side::Bottom => width + height + (width - offset - w),
        Side::Left => 2 * width + height + (height - offset - w),
    };
    Gap { at, width: w }
}

/// Walks `points` one cell edge at a time, drops the edges inside `gaps`, and joins
/// what is left into polylines without redundant middle points.
fn cut(points: &[Vertex], closed: bool, gaps: &[Gap]) -> Result<Vec<Vec<Vertex>>, StructureError> {
    if points.len() < 2 {
        return Err(StructureError::TooFewPoints);
    }
    let mut path = points.to_vec();
    if closed {
        path.push(points[0]);
    }
    let mut edges: Vec<(Vertex, Vertex)> = Vec::new();
    for pair in path.windows(2) {
        let ((x0, y0), (x1, y1)) = (pair[0], pair[1]);
        if x0 != x1 && y0 != y1 {
            return Err(StructureError::NotAxisAligned(x0, y0, x1, y1));
        }
        let (dx, dy) = ((x1 - x0).signum(), (y1 - y0).signum());
        let mut at = (x0, y0);
        while at != (x1, y1) {
            let next = (at.0 + dx, at.1 + dy);
            edges.push((at, next));
            at = next;
        }
    }
    let total = i32::try_from(edges.len()).unwrap_or(i32::MAX);
    let kept: Vec<bool> = (0..total)
        .map(|i| {
            !gaps.iter().any(|g| {
                let at = if closed {
                    g.at.rem_euclid(total.max(1))
                } else {
                    g.at
                };
                // A gap may wrap past the start of a closed path.
                let inside = |i: i32| i >= at && i < at + g.width;
                inside(i) || (closed && inside(i + total))
            })
        })
        .collect();

    // Group kept edges into runs; on a closed path a run may continue past the start.
    let mut runs: Vec<Vec<(Vertex, Vertex)>> = Vec::new();
    let mut current: Vec<(Vertex, Vertex)> = Vec::new();
    for (edge, keep) in edges.iter().zip(&kept) {
        if *keep {
            current.push(*edge);
        } else if !current.is_empty() {
            runs.push(std::mem::take(&mut current));
        }
    }
    if !current.is_empty() {
        runs.push(current);
    }
    if runs.is_empty() {
        return Err(StructureError::NothingLeft);
    }
    if closed && runs.len() > 1 && kept[0] && kept[kept.len() - 1] {
        let last = runs.pop().unwrap_or_default();
        runs[0].splice(0..0, last);
    }
    if closed && runs.len() == 1 && kept.iter().all(|k| *k) {
        // A whole closed rectangle: one polyline ending where it started.
        let mut line: Vec<Vertex> = runs[0].iter().map(|e| e.0).collect();
        line.push(runs[0][0].0);
        return Ok(vec![simplify(line)]);
    }
    Ok(runs
        .into_iter()
        .map(|run| {
            let mut line: Vec<Vertex> = run.iter().map(|e| e.0).collect();
            line.push(run[run.len() - 1].1);
            simplify(line)
        })
        .collect())
}

/// Removes middle points that lie on a straight run.
fn simplify(line: Vec<Vertex>) -> Vec<Vertex> {
    let mut out: Vec<Vertex> = Vec::with_capacity(line.len());
    for point in line {
        if out.len() >= 2 {
            let (a, b) = (out[out.len() - 2], out[out.len() - 1]);
            let straight = (a.0 == b.0 && b.0 == point.0) || (a.1 == b.1 && b.1 == point.1);
            if straight {
                out.pop();
            }
        }
        out.push(point);
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn lines(shape: &StructureShape) -> Vec<Vec<Vertex>> {
        shape.polylines().unwrap()
    }

    #[test]
    fn an_l_wall_is_one_polyline_through_its_corner() {
        let shape = StructureShape::LWall {
            corner: (4, 4),
            x_arm: 3,
            y_arm: -2,
        };
        assert_eq!(lines(&shape), vec![vec![(7, 4), (4, 4), (4, 2)]]);
    }

    #[test]
    fn a_u_wall_leaves_out_its_open_side() {
        let shape = StructureShape::UWall {
            origin: (0, 0),
            width: 4,
            height: 3,
            open: Side::Top,
        };
        assert_eq!(lines(&shape), vec![vec![(4, 0), (4, 3), (0, 3), (0, 0)]]);
    }

    #[test]
    fn gaps_split_a_wall() {
        let shape = StructureShape::Wall {
            points: vec![(0, 0), (6, 0)],
            gaps: vec![Gap { at: 2, width: 2 }],
        };
        assert_eq!(
            lines(&shape),
            vec![vec![(0, 0), (2, 0)], vec![(4, 0), (6, 0)]]
        );
    }

    #[test]
    fn a_room_inside_a_room_keeps_its_corners_around_a_doorway() {
        let shape = StructureShape::InnerRoom {
            origin: (2, 2),
            width: 4,
            height: 3,
            openings: vec![Opening {
                side: Side::Bottom,
                offset: 1,
                width: 2,
            }],
        };
        // One wall from the left of the doorway, around the room, to its right.
        assert_eq!(
            lines(&shape),
            vec![vec![(3, 5), (2, 5), (2, 2), (6, 2), (6, 5), (5, 5)]]
        );
    }

    #[test]
    fn an_inner_room_without_openings_closes() {
        let shape = StructureShape::InnerRoom {
            origin: (0, 0),
            width: 2,
            height: 2,
            openings: vec![],
        };
        assert_eq!(
            lines(&shape),
            vec![vec![(0, 0), (2, 0), (2, 2), (0, 2), (0, 0)]]
        );
    }

    #[test]
    fn openings_on_each_side_land_where_asked() {
        for (side, expected_gap_edge) in [
            (Side::Top, ((1, 0), (2, 0))),
            (Side::Right, ((4, 1), (4, 2))),
            (Side::Bottom, ((1, 4), (2, 4))),
            (Side::Left, ((0, 1), (0, 2))),
        ] {
            let shape = StructureShape::InnerRoom {
                origin: (0, 0),
                width: 4,
                height: 4,
                openings: vec![Opening {
                    side,
                    offset: 1,
                    width: 1,
                }],
            };
            let walls = lines(&shape);
            let covers = |a: Vertex, b: Vertex| {
                walls.iter().any(|line| {
                    line.windows(2).any(|s| {
                        let (p, q) = (s[0], s[1]);
                        let on = |v: Vertex| {
                            (p.0 == q.0 && v.0 == p.0 && v.1 >= p.1.min(q.1) && v.1 <= p.1.max(q.1))
                                || (p.1 == q.1
                                    && v.1 == p.1
                                    && v.0 >= p.0.min(q.0)
                                    && v.0 <= p.0.max(q.0))
                        };
                        on(a) && on(b)
                    })
                })
            };
            let (a, b) = expected_gap_edge;
            assert!(!covers(a, b), "{side:?}: the opening is walled over");
        }
    }

    #[test]
    fn a_broken_line_alternates_wall_and_gap() {
        let shape = StructureShape::BrokenLine {
            from: (0, 3),
            to: (7, 3),
            segment: 2,
            gap: 1,
        };
        assert_eq!(
            lines(&shape),
            vec![
                vec![(0, 3), (2, 3)],
                vec![(3, 3), (5, 3)],
                vec![(6, 3), (7, 3)]
            ]
        );
    }

    #[test]
    fn diagonals_and_empty_results_are_refused() {
        let diagonal = StructureShape::Wall {
            points: vec![(0, 0), (2, 2)],
            gaps: vec![],
        };
        assert!(matches!(
            diagonal.polylines(),
            Err(StructureError::NotAxisAligned(..))
        ));
        let gone = StructureShape::Wall {
            points: vec![(0, 0), (2, 0)],
            gaps: vec![Gap { at: 0, width: 2 }],
        };
        assert_eq!(gone.polylines(), Err(StructureError::NothingLeft));
    }
}
